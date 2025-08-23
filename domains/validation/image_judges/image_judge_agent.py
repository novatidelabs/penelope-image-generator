"""
🏛️ IMAGE JUDGE AGENT
====================

Main integration agent that orchestrates the complete Image-as-a-Judge system.
Provides a clean interface for the Novatide pipeline to use the judge system.

Usage:
    judge_agent = ImageJudgeAgent(config, logger)
    result = await judge_agent.process_story_with_judges(story_data, prompt_data)

Author: AI Assistant for Novatide Labs
"""

import time
import json
import asyncio
import numpy as np
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from pathlib import Path
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent

# Import the RBIX system
from .rbix_orchestrator import RBIXOrchestrator, RBIXRequest, RBIXResult
from .memory_store import LetterAgentMemoryStore


@dataclass
class StoryData:
    """Input story data for judge processing."""
    story_id: str
    headline: str
    content: str
    tags: List[str] = None
    key_metrics: List[Dict[str, Any]] = None
    visual_type: str = "general"


@dataclass
class JudgeProcessingResult:
    """Result of complete judge processing."""
    success: bool
    final_score: float
    final_image_path: str
    final_prompt: str
    judge_scores: Dict[str, float]
    iterations_summary: Dict[str, int]
    execution_time: float
    quality_metrics: Dict[str, Any]
    memory_entries_created: int
    feedback: str
    error_message: str = ""


class ImageJudgeAgent:
    """
    Image Judge Agent - Complete Integration Interface
    
    Provides a unified interface to the Image-as-a-Judge system for the Novatide pipeline.
    Handles story processing, prompt generation, image generation, and quality validation.
    """
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        """
        Initialize the Image Judge Agent.
        
        Args:
            config: Pipeline configuration
            logger: Observability logger
        """
        self.config = config
        self.logger = logger
        
        # Initialize RBIX orchestrator
        self.rbix_orchestrator = RBIXOrchestrator(
            config, logger,
            prompt_generator_func=self._default_prompt_generator,
            image_generator_func=self._default_image_generator
        )
        
        # Initialize memory store
        self.memory = LetterAgentMemoryStore(config, logger)
        
        # Configuration
        self.max_prompt_iterations = int(config.get_env_var("MAX_PROMPT_ITERATIONS", "3"))
        self.max_image_iterations = int(config.get_env_var("MAX_IMAGE_ITERATIONS", "3"))
        self.enable_learning = config.get_env_var("ENABLE_JUDGE_LEARNING", "true").lower() == "true"
        
        # External function hooks (can be overridden)
        self.custom_prompt_generator = None
        self.custom_image_generator = None
        
        print("🏛️ Image Judge Agent initialized - ready for story processing")
    
    def set_prompt_generator(self, generator_func: Callable):
        """Set custom prompt generator function."""
        self.custom_prompt_generator = generator_func
        self.rbix_orchestrator.prompt_generator_func = generator_func
        print("🔧 Custom prompt generator registered")
    
    def set_image_generator(self, generator_func: Callable):
        """Set custom image generator function."""
        self.custom_image_generator = generator_func
        self.rbix_orchestrator.image_generator_func = generator_func
        print("🔧 Custom image generator registered")
    
    async def process_story_with_judges(self, story_data: StoryData, 
                                      initial_prompt: str = "",
                                      negative_prompt: str = "") -> JudgeProcessingResult:
        """
        Process a complete story through the judge system.
        
        Args:
            story_data: Story information and metadata
            initial_prompt: Optional initial prompt (will generate if not provided)
            negative_prompt: Optional negative prompt
            
        Returns:
            JudgeProcessingResult with complete processing results
        """
        start_time = time.time()
        
        try:
            print(f"🏛️ Processing story through Image-as-a-Judge system: {story_data.story_id}")
            
            # Check for similar past stories if learning is enabled
            if self.enable_learning:
                similar_stories = await self._find_similar_stories(story_data)
                if similar_stories:
                    print(f"🧠 Found {len(similar_stories)} similar past stories for reference")
            
            # Create RBIX request
            rbix_request = RBIXRequest(
                story_content=story_data.content,
                story_headline=story_data.headline,
                story_id=story_data.story_id,
                visual_type=story_data.visual_type,
                max_prompt_iterations=self.max_prompt_iterations,
                max_image_iterations=self.max_image_iterations,
                initial_prompt=initial_prompt,
                negative_prompt=negative_prompt
            )
            
            # Execute RBIX pipeline
            rbix_result = await self.rbix_orchestrator.execute_rbix_pipeline(rbix_request)
            
            # Calculate quality metrics
            quality_metrics = self._calculate_quality_metrics(rbix_result)
            
            # Store learning data if enabled
            if self.enable_learning and rbix_result.success:
                await self._store_learning_data(story_data, rbix_result)
            
            # Create final result
            execution_time = time.time() - start_time
            
            result = JudgeProcessingResult(
                success=rbix_result.success,
                final_score=rbix_result.final_score,
                final_image_path=rbix_result.final_image_path,
                final_prompt=rbix_result.final_prompt,
                judge_scores=rbix_result.judge_scores,
                iterations_summary=rbix_result.iterations_used,
                execution_time=execution_time,
                quality_metrics=quality_metrics,
                memory_entries_created=rbix_result.memory_entries_created,
                feedback=rbix_result.feedback,
                error_message=rbix_result.error_message
            )
            
            # Log final result
            self.logger.log_agent_interaction(
                "ImageJudgeAgent",
                "process_story_with_judges",
                {
                    "story_id": story_data.story_id,
                    "story_length": len(story_data.content),
                    "initial_prompt_provided": len(initial_prompt) > 0
                },
                {
                    "success": result.success,
                    "final_score": result.final_score,
                    "total_iterations": sum(result.iterations_summary.values()),
                    "execution_time": execution_time,
                    "memory_entries": result.memory_entries_created
                },
                execution_time,
                story_data.story_id
            )
            
            # Print summary
            if result.success:
                print(f"✅ Story processing completed successfully!")
                print(f"   📊 Final Quality Score: {result.final_score:.1f}/10")
                print(f"   🎯 Judge Scores - Prompt: {result.judge_scores.get('prompt', 0):.1f}, "
                      f"Brand: {result.judge_scores.get('brand', 0):.1f}, "
                      f"Content: {result.judge_scores.get('content', 0):.1f}")
                print(f"   🔄 Total Iterations: {sum(result.iterations_summary.values())}")
                print(f"   ⏱️ Execution Time: {execution_time:.1f}s")
                print(f"   🖼️ Final Image: {result.final_image_path}")
            else:
                print(f"❌ Story processing failed: {result.error_message}")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Image judge processing failed: {str(e)}"
            
            self.logger.log_error("ImageJudgeAgent", error_msg, story_data.story_id, "process_story")
            
            return JudgeProcessingResult(
                success=False,
                final_score=0.0,
                final_image_path="",
                final_prompt="",
                judge_scores={},
                iterations_summary={},
                execution_time=execution_time,
                quality_metrics={},
                memory_entries_created=0,
                feedback="",
                error_message=error_msg
            )
    
    async def get_judge_analytics(self, days_back: int = 30) -> Dict[str, Any]:
        """Get analytics and performance metrics for all judges."""
        try:
            analytics = {
                "analysis_period_days": days_back,
                "timestamp": time.time(),
                "judge_performance": {},
                "overall_metrics": {}
            }
            
            # Get patterns for each judge
            for judge_name in ["PromptQualityJudge", "BrandComplianceJudge", "ContentAlignmentJudge"]:
                patterns = await self.memory.get_judge_patterns(judge_name, days_back)
                analytics["judge_performance"][judge_name] = patterns
            
            # Calculate overall metrics
            all_scores = []
            total_evaluations = 0
            
            for judge_data in analytics["judge_performance"].values():
                if isinstance(judge_data, dict) and "total_evaluations" in judge_data:
                    total_evaluations += judge_data["total_evaluations"]
                    if "average_score" in judge_data and judge_data["average_score"] > 0:
                        all_scores.append(judge_data["average_score"])
            
            analytics["overall_metrics"] = {
                "total_evaluations": total_evaluations,
                "average_score_across_judges": sum(all_scores) / len(all_scores) if all_scores else 0,
                "system_health": "healthy" if total_evaluations > 0 else "no_data"
            }
            
            return analytics
            
        except Exception as e:
            self.logger.log_error("ImageJudgeAgent", f"Analytics generation failed: {e}", "", "analytics")
            return {"error": str(e)}
    
    async def cleanup_old_data(self, days_to_keep: int = 90) -> Dict[str, int]:
        """Clean up old memory data."""
        try:
            deleted_count = await self.memory.cleanup_old_memories(days_to_keep)
            
            cleanup_result = {
                "deleted_entries": deleted_count,
                "days_kept": days_to_keep,
                "cleanup_timestamp": time.time()
            }
            
            self.logger.log_agent_interaction(
                "ImageJudgeAgent",
                "cleanup_old_data",
                {"days_to_keep": days_to_keep},
                cleanup_result,
                0.1,
                "system_maintenance"
            )
            
            return cleanup_result
            
        except Exception as e:
            error_msg = f"Data cleanup failed: {str(e)}"
            self.logger.log_error("ImageJudgeAgent", error_msg, "", "cleanup")
            return {"error": error_msg}
    
    async def _find_similar_stories(self, story_data: StoryData) -> List[Any]:
        """Find similar past stories for learning."""
        try:
            search_text = f"{story_data.headline} {story_data.content[:200]}"
            similar_entries = await self.memory.search_similar_decisions(
                search_text, limit=3
            )
            return [entry for entry, similarity in similar_entries if similarity > 0.4]
        except Exception as e:
            print(f"⚠️ Similar story search failed: {e}")
            return []
    
    async def _store_learning_data(self, story_data: StoryData, rbix_result: RBIXResult):
        """Store successful processing data for future learning."""
        try:
            learning_data = {
                "story_metadata": asdict(story_data),
                "final_result": {
                    "score": rbix_result.final_score,
                    "prompt": rbix_result.final_prompt,
                    "image_path": rbix_result.final_image_path,
                    "iterations": rbix_result.iterations_used,
                    "judge_scores": rbix_result.judge_scores
                },
                "success_pattern": True,
                "timestamp": time.time()
            }
            
            await self.memory.store_decision(
                f"learning/{story_data.story_id}/success_pattern",
                learning_data
            )
            
        except Exception as e:
            print(f"⚠️ Learning data storage failed: {e}")
    
    def _calculate_quality_metrics(self, rbix_result: RBIXResult) -> Dict[str, Any]:
        """Calculate comprehensive quality metrics."""
        
        metrics = {
            "overall_quality": rbix_result.final_score,
            "efficiency_score": 0,
            "consistency_score": 0,
            "judge_alignment": 0
        }
        
        # Calculate efficiency (fewer iterations = higher efficiency)
        total_iterations = sum(rbix_result.iterations_used.values())
        max_possible_iterations = 6  # 3 prompt + 3 image
        metrics["efficiency_score"] = max(0, 10 - (total_iterations / max_possible_iterations) * 10)
        
        # Calculate consistency (how close judge scores are to each other)
        judge_scores = list(rbix_result.judge_scores.values())
        if len(judge_scores) > 1:
            score_variance = np.var(judge_scores)
            metrics["consistency_score"] = max(0, 10 - score_variance)
        else:
            metrics["consistency_score"] = 10
        
        # Calculate judge alignment (all judges above threshold)
        above_threshold = sum(1 for score in judge_scores if score >= 8)
        metrics["judge_alignment"] = (above_threshold / len(judge_scores)) * 10 if judge_scores else 0
        
        return metrics
    
    async def _default_prompt_generator(self, story_content: str, story_headline: str, 
                                      visual_type: str, improvement_feedback: str = "") -> str:
        """Default prompt generator (fallback implementation)."""
        
        # Basic prompt generation logic
        if improvement_feedback:
            # Try to improve based on feedback
            base_prompt = f"Create a {visual_type} visualization for: {story_headline}. "
            base_prompt += f"Addressing feedback: {improvement_feedback}. "
        else:
            base_prompt = f"Create a {visual_type} visualization for: {story_headline}. "
        
        # Add Novatide branding
        base_prompt += "Style: flat design, black background #000000, orange accents #ff6c0d, minimal composition, 2D only"
        
        return base_prompt
    
    async def _default_image_generator(self, prompt: str, negative_prompt: str = "") -> str:
        """Default image generator (mock implementation)."""
        
        # This is a mock implementation - replace with actual image generation
        timestamp = int(time.time())
        mock_filename = f"mock_generated_image_{timestamp}.png"
        
        print(f"🎨 Mock image generation with prompt: {prompt[:100]}...")
        
        # In a real implementation, this would call the actual image generator
        # (e.g., Reve AI, Stable Diffusion, etc.)
        
        return f"downloaded-images/{mock_filename}"
