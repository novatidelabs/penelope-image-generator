"""
🎭 RBIX ORCHESTRATOR
===================

Rubric-Based Iterative eXecution (RBIX) orchestration pattern.
The supervisor logic that uses judges' rubric scores to decide whether to accept 
an output or loop back for refinement.

RBIX Flow:
1. Story → Prompt Generation → Prompt Quality Judge (loop until pass)
2. Validated Prompt → Image Generation → Brand Compliance Judge (loop until pass)  
3. Brand-Approved Image → Content Alignment Judge (loop until pass)
4. All judges pass → Publish

Each loop stores decisions in letter-agent memory for future learning.

Author: AI Assistant for Novatide Labs
"""

import time
import json
import asyncio
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent

# Import the three judges
from .prompt_quality_judge import PromptQualityJudge, PromptQualityResult
from .brand_compliance_judge import BrandComplianceJudge, BrandComplianceResult
from .content_alignment_judge import ContentAlignmentJudge, ContentAlignmentResult
from .memory_store import LetterAgentMemoryStore


@dataclass
class RBIXRequest:
    """Request object for RBIX orchestration."""
    story_content: str
    story_headline: str
    story_id: str
    visual_type: str = "general"
    max_prompt_iterations: int = 3
    max_image_iterations: int = 3
    initial_prompt: str = ""
    negative_prompt: str = ""


@dataclass 
class RBIXResult:
    """Result of RBIX orchestration."""
    success: bool
    final_score: float
    final_image_path: str
    final_prompt: str
    iterations_used: Dict[str, int]
    judge_scores: Dict[str, float]
    total_execution_time: float
    feedback: str
    memory_entries_created: int
    error_message: str = ""


class RBIXOrchestrator:
    """
    RBIX Orchestrator - The Supervisor Agent
    
    Manages the three-judge quality assurance system with iterative refinement.
    Implements the Judge → Score → (if sub-threshold) Feedback → Retry pattern.
    """
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent,
                 prompt_generator_func=None, image_generator_func=None):
        """
        Initialize RBIX Orchestrator.
        
        Args:
            config: Pipeline configuration
            logger: Observability logger
            prompt_generator_func: Function to generate/improve prompts
            image_generator_func: Function to generate images
        """
        self.config = config
        self.logger = logger
        
        # Initialize the three judges
        self.prompt_judge = PromptQualityJudge(config, logger, threshold=8.0)
        self.brand_judge = BrandComplianceJudge(config, logger, threshold=8.0) 
        self.content_judge = ContentAlignmentJudge(config, logger, threshold=8.0)
        
        # Initialize memory store
        self.memory = LetterAgentMemoryStore(config, logger)
        
        # External functions for generation (injected dependencies)
        self.prompt_generator_func = prompt_generator_func
        self.image_generator_func = image_generator_func
        
        # State tracking
        self.current_session_id = None
        self.execution_metrics = {}
        
        print("🎭 RBIX Orchestrator initialized with 3-judge quality system")
    
    async def execute_rbix_pipeline(self, request: RBIXRequest) -> RBIXResult:
        """
        Execute the complete RBIX pipeline with all quality gates.
        
        Args:
            request: RBIX request containing story and parameters
            
        Returns:
            RBIXResult with final outputs and execution metrics
        """
        start_time = time.time()
        self.current_session_id = f"rbix_{request.story_id}_{int(start_time)}"
        
        # Initialize tracking
        iterations_used = {"prompt": 0, "image": 0}
        judge_scores = {"prompt": 0.0, "brand": 0.0, "content": 0.0}
        memory_entries = 0
        
        try:
            print(f"🎭 Starting RBIX pipeline for story: {request.story_id}")
            
            # Log pipeline start
            await self.memory.store_decision(
                f"pipeline/{request.story_id}/start",
                {
                    "request": asdict(request),
                    "session_id": self.current_session_id,
                    "timestamp": time.time()
                }
            )
            memory_entries += 1
            
            # STAGE 1: PROMPT QUALITY LOOP
            print("\n🧑‍⚖️ STAGE 1: Prompt Quality Gate")
            prompt_result = await self._execute_prompt_quality_loop(request, iterations_used)
            judge_scores["prompt"] = prompt_result.score
            memory_entries += 1
            
            if not prompt_result.passed:
                return self._create_failure_result(
                    "Prompt quality threshold not met",
                    iterations_used, judge_scores, time.time() - start_time, memory_entries
                )
            
            validated_prompt = prompt_result.feedback if hasattr(prompt_result, 'final_prompt') else request.initial_prompt
            
            # STAGE 2: IMAGE GENERATION + BRAND COMPLIANCE LOOP  
            print("\n🧑‍⚖️ STAGE 2: Image Generation + Brand Compliance Gate")
            brand_result, image_path = await self._execute_brand_compliance_loop(
                request, validated_prompt, iterations_used
            )
            judge_scores["brand"] = brand_result.score
            memory_entries += 2
            
            if not brand_result.passed:
                return self._create_failure_result(
                    "Brand compliance threshold not met",
                    iterations_used, judge_scores, time.time() - start_time, memory_entries
                )
            
            # STAGE 3: CONTENT ALIGNMENT VALIDATION
            print("\n🧑‍⚖️ STAGE 3: Content Alignment Gate")
            content_result = await self._execute_content_alignment_validation(
                request, image_path, validated_prompt
            )
            judge_scores["content"] = content_result.score
            memory_entries += 1
            
            if not content_result.passed:
                # For content failures, we might regenerate with modified prompt
                if iterations_used["image"] < request.max_image_iterations:
                    print("🔄 Content alignment failed - attempting regeneration with improved prompt")
                    improved_prompt = await self._improve_prompt_for_content(
                        validated_prompt, content_result
                    )
                    return await self._execute_rbix_pipeline_retry(
                        request, improved_prompt, iterations_used, judge_scores, memory_entries
                    )
                else:
                    return self._create_failure_result(
                        "Content alignment threshold not met",
                        iterations_used, judge_scores, time.time() - start_time, memory_entries
                    )
            
            # SUCCESS: All judges passed
            final_score = (judge_scores["prompt"] + judge_scores["brand"] + judge_scores["content"]) / 3
            execution_time = time.time() - start_time
            
            # Log successful completion
            await self.memory.store_decision(
                f"pipeline/{request.story_id}/success",
                {
                    "final_scores": judge_scores,
                    "iterations": iterations_used,
                    "final_prompt": validated_prompt,
                    "final_image": image_path,
                    "execution_time": execution_time
                }
            )
            memory_entries += 1
            
            success_feedback = self._compile_success_feedback(
                prompt_result, brand_result, content_result, iterations_used
            )
            
            result = RBIXResult(
                success=True,
                final_score=final_score,
                final_image_path=image_path,
                final_prompt=validated_prompt,
                iterations_used=iterations_used,
                judge_scores=judge_scores,
                total_execution_time=execution_time,
                feedback=success_feedback,
                memory_entries_created=memory_entries
            )
            
            print(f"🎉 RBIX Pipeline SUCCESS!")
            print(f"   Final Score: {final_score:.1f}/10")
            print(f"   Iterations: Prompt={iterations_used['prompt']}, Image={iterations_used['image']}")
            print(f"   Execution Time: {execution_time:.1f}s")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"RBIX pipeline failed: {str(e)}"
            
            self.logger.log_error("RBIXOrchestrator", error_msg, self.current_session_id, "rbix_execution")
            
            return RBIXResult(
                success=False,
                final_score=0.0,
                final_image_path="",
                final_prompt="",
                iterations_used=iterations_used,
                judge_scores=judge_scores,
                total_execution_time=execution_time,
                feedback="",
                memory_entries_created=memory_entries,
                error_message=error_msg
            )
    
    async def _execute_prompt_quality_loop(self, request: RBIXRequest, 
                                         iterations_used: Dict[str, int]) -> PromptQualityResult:
        """Execute the prompt quality validation loop."""
        
        current_prompt = request.initial_prompt
        if not current_prompt and self.prompt_generator_func:
            # Generate initial prompt if not provided
            current_prompt = await self.prompt_generator_func(
                request.story_content, request.story_headline, request.visual_type
            )
        
        for iteration in range(request.max_prompt_iterations):
            iterations_used["prompt"] = iteration + 1
            
            print(f"  🔄 Prompt iteration {iteration + 1}/{request.max_prompt_iterations}")
            
            # Evaluate current prompt
            result = await self.prompt_judge.evaluate_prompt(
                current_prompt, request.negative_prompt, request.visual_type
            )
            
            # Log this iteration
            await self.memory.store_decision(
                f"prompt_judge/{request.story_id}/iteration_{iteration + 1}",
                {
                    "prompt": current_prompt,
                    "score": result.score,
                    "passed": result.passed,
                    "violations": result.violations,
                    "suggestions": result.suggestions
                }
            )
            
            if result.passed:
                print(f"  ✅ Prompt approved with score {result.score:.1f}/10")
                return result
            
            # Generate improved prompt if failed and iterations remain
            if iteration < request.max_prompt_iterations - 1:
                print(f"  ❌ Prompt failed (score: {result.score:.1f}) - generating improvement")
                
                if self.prompt_generator_func:
                    current_prompt = await self.prompt_generator_func(
                        request.story_content, request.story_headline, request.visual_type,
                        improvement_feedback=result.feedback
                    )
                else:
                    # Fallback: use judge's improvement suggestion
                    current_prompt = await self.prompt_judge.suggest_improvements(current_prompt, result)
        
        # Return last result even if failed
        return result
    
    async def _execute_brand_compliance_loop(self, request: RBIXRequest, validated_prompt: str,
                                           iterations_used: Dict[str, int]) -> Tuple[BrandComplianceResult, str]:
        """Execute the brand compliance validation loop."""
        
        current_prompt = validated_prompt
        image_path = ""
        
        for iteration in range(request.max_image_iterations):
            iterations_used["image"] = iteration + 1
            
            print(f"  🔄 Image iteration {iteration + 1}/{request.max_image_iterations}")
            
            # Generate image
            if self.image_generator_func:
                image_path = await self.image_generator_func(current_prompt, request.negative_prompt)
            else:
                # Mock image generation for testing
                image_path = f"mock_image_{request.story_id}_{iteration}.png"
            
            print(f"  🖼️ Generated image: {image_path}")
            
            # Evaluate brand compliance
            result = await self.brand_judge.evaluate_image(
                image_path, current_prompt, request.visual_type
            )
            
            # Log this iteration
            await self.memory.store_decision(
                f"brand_judge/{request.story_id}/iteration_{iteration + 1}",
                {
                    "image_path": image_path,
                    "prompt_used": current_prompt,
                    "score": result.score,
                    "passed": result.passed,
                    "violations": result.violations,
                    "color_compliant": result.color_analysis.get("overall_compliant", False),
                    "logo_detected": result.logo_detected
                }
            )
            
            if result.passed:
                print(f"  ✅ Brand compliance approved with score {result.score:.1f}/10")
                return result, image_path
            
            # Generate improved prompt if failed and iterations remain
            if iteration < request.max_image_iterations - 1:
                print(f"  ❌ Brand compliance failed (score: {result.score:.1f}) - improving prompt")
                current_prompt = await self._improve_prompt_for_brand(current_prompt, result)
        
        # Return last result even if failed
        return result, image_path
    
    async def _execute_content_alignment_validation(self, request: RBIXRequest, 
                                                  image_path: str, validated_prompt: str) -> ContentAlignmentResult:
        """Execute content alignment validation (single check, no loop)."""
        
        print(f"  🔍 Evaluating content alignment...")
        
        # Evaluate content alignment
        result = await self.content_judge.evaluate_alignment(
            image_path, 
            request.story_content,
            request.story_headline,
            validated_prompt
        )
        
        # Log evaluation
        await self.memory.store_decision(
            f"content_judge/{request.story_id}/evaluation",
            {
                "image_path": image_path,
                "story_id": request.story_id,
                "score": result.score,
                "passed": result.passed,
                "violations": result.violations,
                "semantic_similarity": result.semantic_similarity,
                "entities_found": result.entities_found,
                "entities_missing": result.entities_missing,
                "tone_alignment": result.tone_alignment
            }
        )
        
        if result.passed:
            print(f"  ✅ Content alignment approved with score {result.score:.1f}/10")
        else:
            print(f"  ❌ Content alignment failed (score: {result.score:.1f})")
        
        return result
    
    async def _improve_prompt_for_brand(self, current_prompt: str, 
                                      brand_result: BrandComplianceResult) -> str:
        """Improve prompt based on brand compliance feedback."""
        
        improvements = []
        
        # Color improvements
        if not brand_result.color_analysis.get("overall_compliant", True):
            improvements.append("STRICT color compliance: black background #000000, orange accents #ff6c0d only")
        
        # Logo improvements  
        if not brand_result.logo_detected:
            improvements.append("include Novatide logo placement")
        
        # Style improvements
        if brand_result.composition_score < 7:
            improvements.append("flat design, minimal composition, no 3D effects")
        
        # Apply improvements
        if improvements:
            improved_prompt = f"{current_prompt}, {', '.join(improvements)}"
        else:
            improved_prompt = current_prompt
        
        return improved_prompt
    
    async def _improve_prompt_for_content(self, current_prompt: str,
                                        content_result: ContentAlignmentResult) -> str:
        """Improve prompt based on content alignment feedback."""
        
        improvements = []
        
        # Add missing entities
        if content_result.entities_missing:
            missing_entities = content_result.entities_missing[:3]  # Top 3 missing
            improvements.append(f"include representations of: {', '.join(missing_entities)}")
        
        # Tone alignment
        if content_result.tone_alignment == "misaligned":
            improvements.append("adjust visual tone to match story sentiment")
        
        # Apply improvements
        if improvements:
            improved_prompt = f"{current_prompt}, {', '.join(improvements)}"
        else:
            improved_prompt = current_prompt
        
        return improved_prompt
    
    async def _execute_rbix_pipeline_retry(self, request: RBIXRequest, improved_prompt: str,
                                         iterations_used: Dict[str, int], judge_scores: Dict[str, float],
                                         memory_entries: int) -> RBIXResult:
        """Retry pipeline with improved prompt (for content failures)."""
        
        # Create new request with improved prompt
        retry_request = RBIXRequest(
            story_content=request.story_content,
            story_headline=request.story_headline,
            story_id=f"{request.story_id}_retry",
            visual_type=request.visual_type,
            max_prompt_iterations=1,  # Use improved prompt directly
            max_image_iterations=request.max_image_iterations - iterations_used["image"],
            initial_prompt=improved_prompt,
            negative_prompt=request.negative_prompt
        )
        
        return await self.execute_rbix_pipeline(retry_request)
    
    def _create_failure_result(self, error_msg: str, iterations_used: Dict[str, int],
                             judge_scores: Dict[str, float], execution_time: float,
                             memory_entries: int) -> RBIXResult:
        """Create a failure result."""
        
        return RBIXResult(
            success=False,
            final_score=0.0,
            final_image_path="",
            final_prompt="",
            iterations_used=iterations_used,
            judge_scores=judge_scores,
            total_execution_time=execution_time,
            feedback=error_msg,
            memory_entries_created=memory_entries,
            error_message=error_msg
        )
    
    def _compile_success_feedback(self, prompt_result: PromptQualityResult,
                                brand_result: BrandComplianceResult,
                                content_result: ContentAlignmentResult,
                                iterations_used: Dict[str, int]) -> str:
        """Compile comprehensive success feedback."""
        
        feedback_parts = [
            f"✅ All quality gates passed!",
            f"📝 Prompt Quality: {prompt_result.score:.1f}/10 ({iterations_used['prompt']} iterations)",
            f"🎨 Brand Compliance: {brand_result.score:.1f}/10",
            f"🎯 Content Alignment: {content_result.score:.1f}/10 (similarity: {content_result.semantic_similarity:.2f})",
            f"🔄 Total iterations: {sum(iterations_used.values())}"
        ]
        
        if content_result.entities_found:
            feedback_parts.append(f"📋 Entities represented: {', '.join(content_result.entities_found[:3])}")
        
        return " | ".join(feedback_parts)
    
    async def get_pipeline_metrics(self, story_id: str) -> Dict[str, Any]:
        """Get comprehensive metrics for a completed pipeline run."""
        
        try:
            # Retrieve all memory entries for this story
            memory_entries = await self.memory.retrieve_story_memories(story_id)
            
            # Compile metrics
            metrics = {
                "story_id": story_id,
                "total_memory_entries": len(memory_entries),
                "judge_evaluations": [],
                "iteration_details": {},
                "performance_summary": {}
            }
            
            # Process memory entries
            for entry in memory_entries:
                if "prompt_judge" in entry.key:
                    metrics["judge_evaluations"].append({
                        "judge": "prompt",
                        "iteration": entry.key.split("_")[-1],
                        "score": entry.content.get("score", 0),
                        "passed": entry.content.get("passed", False)
                    })
                elif "brand_judge" in entry.key:
                    metrics["judge_evaluations"].append({
                        "judge": "brand", 
                        "iteration": entry.key.split("_")[-1],
                        "score": entry.content.get("score", 0),
                        "passed": entry.content.get("passed", False)
                    })
                elif "content_judge" in entry.key:
                    metrics["judge_evaluations"].append({
                        "judge": "content",
                        "score": entry.content.get("score", 0),
                        "passed": entry.content.get("passed", False)
                    })
            
            return metrics
            
        except Exception as e:
            self.logger.log_error("RBIXOrchestrator", f"Failed to get metrics: {e}", story_id, "metrics")
            return {"error": str(e)}

