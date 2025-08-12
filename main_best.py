#!/usr/bin/env python3
"""
🎨 SIMPLIFIED TOP STORY VISUAL GENERATION PIPELINE
==================================================

Simplified, production-ready pipeline for generating 2D branded visuals 
from top news stories using the new simplified system.

This version uses:
1. CreativeImagePipeline with 2D focus
2. Banned words filtering (AI Alpha Glossary 2.0)
3. Simplified brand validation (2D + colors only)
4. Direct RevAI integration for real image generation
5. Streamlined observability

Author: AI Assistant for Novatide Labs
Version: 2.0.0 - Simplified 2D System
License: MIT
"""

import asyncio
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import json
import glob

# Import our simplified system
from creative_image_pipeline import CreativeImagePipeline
from reve_ai_generator import ReveAIImageGenerator
from domains.validation.banned_words_filter import filter_banned_words, check_prompt_compliance
from domains.validation.branding_validator_optimized import BrandRuleEngine

# Import utilities
from utils.config_loader import load_configuration
from utils.output_formatter import PipelineOutputFormatter, get_consistent_story_path, ensure_story_exists


class SimplifiedVisualPipeline:
    """
    Simplified pipeline orchestrator using the new 2D system.
    
    This class processes top stories through the simplified workflow:
    1. Creative concept generation (2D focused)
    2. Visual enhancement (flat design)  
    3. Prompt validation (banned words + 2D compliance)
    4. Image generation via RevAI
    5. Results organization and logging
    """
    
    def __init__(self, config_path: str = "config.env"):
        """Initialize the simplified pipeline."""
        print("🚀 Initializing Simplified Visual Generation Pipeline")
        print("🎨 Focus: 2D News Illustrations with Brand Compliance")
        
        # Load configuration
        self.config = load_configuration(config_path)
        
        # Initialize simplified components
        self.creative_pipeline = CreativeImagePipeline(config_path)
        self.reve_generator = ReveAIImageGenerator()
        self.brand_validator = BrandRuleEngine()
        
        # Initialize output formatter
        self.output_formatter = PipelineOutputFormatter("main_best")
        
        # Pipeline state
        self.processed_stories_file = Path("processed_top_stories.txt")
        self.session_start_time = datetime.now()
        self.session_id = f"simplified_{int(time.time())}"
        
        # Results tracking
        self.session_results = {
            "session_id": self.session_id,
            "start_time": self.session_start_time.isoformat(),
            "stories_processed": [],
            "total_images_generated": 0,
            "compliance_scores": [],
            "banned_words_violations": []
        }
        
        print("✅ Simplified Pipeline initialization complete")
    
    async def run_full_pipeline(self) -> Dict[str, Any]:
        """
        Execute the complete simplified visual generation pipeline.
        
        Returns:
            Dict containing pipeline execution results and metrics
        """
        pipeline_start = time.time()
        
        try:
            print("\n🔧 STEP 1: System Initialization")
            await self._initialize_system()
            
            print("\n📁 STEP 2: Story Discovery")
            stories_to_process = await self._discover_stories()
            
            if not stories_to_process:
                print("ℹ️  No stories found to process")
                return self._generate_completion_report(0, 0, 0)
            
            print(f"📚 Found {len(stories_to_process)} stories to process")
            
            print(f"\n🎯 STEP 3: Processing {len(stories_to_process)} Stories")
            processed_count = 0
            failed_count = 0
            
            for story_file in stories_to_process:
                try:
                    success = await self._process_single_story(story_file)
                    if success:
                        processed_count += 1
                        self._mark_story_as_processed(story_file)
                    else:
                        failed_count += 1
                        
                except Exception as e:
                    print(f"❌ Story {story_file.name} failed: {e}")
                    failed_count += 1
            
            print("\n📊 STEP 4: Pipeline Completion")
            total_time = time.time() - pipeline_start
            
            return self._generate_completion_report(
                processed_count, failed_count, total_time
            )
            
        except Exception as e:
            print(f"💥 Pipeline execution failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def _initialize_system(self):
        """Initialize system and prepare for processing."""
        print("⚙️ Setting up simplified pipeline environment...")
        
        # Create output directories
        output_dirs = [
            "data/outputs_simplified",
            "data/logs_simplified",
            "generated_visuals_simplified"
        ]
        
        for directory in output_dirs:
            Path(directory).mkdir(parents=True, exist_ok=True)
        
        print("✅ Environment setup complete")
    
    async def _discover_stories(self) -> List[Path]:
        """Use consistent story for comparison across all pipelines."""
        if not ensure_story_exists():
            print("❌ Consistent story not found!")
            return []
        
        # Always use the same consistent story
        consistent_story = get_consistent_story_path()
        
        print(f"📄 Using consistent story: {consistent_story.name}")
        print(f"🎯 Focus: Bitcoin Treasury analysis for pipeline comparison")
        
        return [consistent_story]
    
    async def _process_single_story(self, story_file: Path) -> bool:
        """
        Process a single story through the simplified pipeline.
        
        Args:
            story_file: Path to the story file
            
        Returns:
            bool: True if processing was successful
        """
        story_name = story_file.stem
        print(f"\n📖 Processing: {story_name}")
        
        story_start_time = time.time()
        story_result = {
            "story_name": story_name,
            "file_path": str(story_file),
            "start_time": datetime.now().isoformat(),
            "success": False,
            "error": None,
            "metrics": {}
        }
        
        try:
            # STEP 1: Creative Pipeline Processing
            print(f"🎨 Running simplified creative pipeline...")
            creative_result = await self.creative_pipeline.process_story(story_file)
            
            final_prompt = creative_result["final_prompt"]
            print(f"✅ Creative pipeline complete")
            print(f"📝 Final prompt: {final_prompt[:100]}...")
            
            # STEP 2: Additional Compliance Validation
            print(f"🔍 Running compliance validation...")
            
            # Check banned words compliance
            banned_words_check = check_prompt_compliance(final_prompt)
            story_result["banned_words_compliance"] = banned_words_check
            
            if banned_words_check["violations"]:
                print(f"⚠️ Banned words violations found: {len(banned_words_check['violations'])}")
                self.session_results["banned_words_violations"].extend(banned_words_check["violations"])
            
            # Check brand compliance
            brand_check = self.brand_validator.validate_prompt_compliance(final_prompt)
            story_result["brand_compliance"] = brand_check
            self.session_results["compliance_scores"].append(brand_check["score"])
            
            print(f"📊 Compliance Score: {brand_check['score']}/100")
            print(f"✅ 2D Compliant: {brand_check['2d_compliant']}")
            
            # STEP 3: Image Generation
            print(f"🖼️ Generating images via RevAI...")
            
            # Generate images
            generation_result = await self.reve_generator.generate_image(final_prompt)
            
            if generation_result and generation_result.success and generation_result.images:
                print(f"✅ Image generation successful - {len(generation_result.images)} images generated")
                story_result["images_generated"] = True
                story_result["generated_image_count"] = len(generation_result.images)
                story_result["generated_image_paths"] = [img.local_path for img in generation_result.images]
                self.session_results["total_images_generated"] += len(generation_result.images)
            else:
                error_msg = generation_result.error_message if generation_result else "Unknown error"
                print(f"❌ Image generation failed: {error_msg}")
                story_result["images_generated"] = False
                story_result["generation_error"] = error_msg
            
            # STEP 4: Save Results
            story_processing_time = time.time() - story_start_time
            story_result["processing_time"] = story_processing_time
            story_result["success"] = True
            story_result["metrics"] = {
                "prompt_length": len(final_prompt),
                "compliance_score": brand_check["score"],
                "banned_words_violations": len(banned_words_check["violations"]),
                "processing_time": story_processing_time
            }
            
            # Save detailed results
            await self._save_story_results(story_result, creative_result)
            
            print(f"✅ {story_name} completed successfully in {story_processing_time:.2f}s")
            return True
            
        except Exception as e:
            story_result["error"] = str(e)
            story_result["success"] = False
            print(f"❌ Story processing failed: {e}")
            return False
        
        finally:
            self.session_results["stories_processed"].append(story_result)
    
    async def _save_story_results(self, story_result: Dict, creative_result: Dict):
        """Save detailed results for a processed story."""
        story_name = story_result["story_name"]
        
        # Create story-specific output directory
        output_dir = Path(f"data/outputs_simplified/{story_name}_{self.session_id}")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save story processing results
        story_file = output_dir / "story_results.json"
        with open(story_file, 'w', encoding='utf-8') as f:
            json.dump(story_result, f, indent=2, ensure_ascii=False)
        
        # Save creative pipeline results
        creative_file = output_dir / "creative_pipeline_results.json"
        with open(creative_file, 'w', encoding='utf-8') as f:
            json.dump(creative_result, f, indent=2, ensure_ascii=False)
        
        # Save final prompt separately for easy access
        prompt_file = output_dir / "final_prompt.txt"
        with open(prompt_file, 'w', encoding='utf-8') as f:
            f.write(creative_result["final_prompt"])
        
        # Generate standardized agent responses JSON
        agent_responses_json = self.output_formatter.generate_agent_responses_json(
            story_title=story_name,
            agent_responses=creative_result.get("agent_responses", {}),
            image_paths=story_result.get("generated_image_paths", []),
            additional_data={
                "story_processing": story_result,
                "creative_pipeline": creative_result,
                "compliance_scores": {
                    "brand_compliance": story_result.get("brand_compliance", {}),
                    "banned_words": story_result.get("banned_words_compliance", {})
                }
            }
        )
        
        # Save agent responses JSON with standardized naming
        agent_responses_path = self.output_formatter.save_json_output(
            agent_responses_json, 
            output_dir="."
        )
        
        print(f"💾 Results saved to: {output_dir}")
        print(f"📊 Agent responses JSON: {agent_responses_path}")
        
        # ALSO save with standardized naming for main_best.py
        standardized_json = {
            "pipeline_name": "main_best",
            "execution_timestamp": time.time(),
            "story_title": story_name,
            "agent_responses": creative_result.get("agent_responses", {}),
            "final_prompt": creative_result.get("final_prompt", ""),
            "images_generated": story_result.get("images_generated", False),
            "generated_image_count": story_result.get("generated_image_count", 0),
            "generated_image_paths": story_result.get("generated_image_paths", []),
            "generated_image_links": story_result.get("generated_image_paths", []),
            "generation_time": story_result.get("processing_time", 0),
            "pipeline_version": "simplified_2d",
            "compliance_scores": {
                "brand_compliance": story_result.get("brand_compliance", {}),
                "banned_words": story_result.get("banned_words_compliance", {})
            }
        }
        
        agent_responses_filename = "agent_responses_main_best.json"
        with open(agent_responses_filename, 'w', encoding='utf-8') as f:
            json.dump(standardized_json, f, indent=2, ensure_ascii=False)
        print(f"📊 Standardized agent responses JSON: {agent_responses_filename}")
    
    def _get_processed_stories(self) -> set:
        """Get list of already processed stories."""
        if self.processed_stories_file.exists():
            with open(self.processed_stories_file, 'r') as f:
                return set(line.strip() for line in f if line.strip())
        return set()
    
    def _mark_story_as_processed(self, story_file: Path):
        """Mark a story as processed."""
        with open(self.processed_stories_file, 'a') as f:
            f.write(f"{story_file.name}\n")
    
    def _generate_completion_report(self, processed: int, failed: int, total_time: float) -> Dict[str, Any]:
        """Generate pipeline completion report."""
        total_stories = processed + failed
        success_rate = (processed / total_stories * 100) if total_stories > 0 else 0
        
        # Calculate metrics
        avg_compliance_score = sum(self.session_results["compliance_scores"]) / len(self.session_results["compliance_scores"]) if self.session_results["compliance_scores"] else 0
        total_violations = len(self.session_results["banned_words_violations"])
        
        report = {
            "success": True,
            "session_id": self.session_id,
            "execution_time": total_time,
            "stories": {
                "total_processed": processed,
                "total_failed": failed,
                "success_rate_pct": round(success_rate, 2)
            },
            "images": {
                "total_generated": self.session_results["total_images_generated"]
            },
            "compliance": {
                "average_score": round(avg_compliance_score, 2),
                "total_banned_words_violations": total_violations,
                "unique_violations": len(set(self.session_results["banned_words_violations"]))
            },
            "performance": {
                "avg_story_time": round(total_time / total_stories, 2) if total_stories > 0 else 0,
                "images_per_minute": round(self.session_results["total_images_generated"] / (total_time / 60), 2) if total_time > 0 else 0
            }
        }
        
        # Save session report
        session_file = Path(f"data/logs_simplified/session_{self.session_id}.json")
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump({
                "report": report,
                "detailed_results": self.session_results
            }, f, indent=2, ensure_ascii=False)
        
        # Print summary
        print("\n" + "="*60)
        print("📊 PIPELINE EXECUTION SUMMARY")
        print("="*60)
        print(f"✅ Stories Processed: {processed}")
        print(f"❌ Stories Failed: {failed}")
        print(f"🎯 Success Rate: {success_rate:.1f}%")
        print(f"🖼️ Images Generated: {self.session_results['total_images_generated']}")
        print(f"📈 Avg Compliance Score: {avg_compliance_score:.1f}/100")
        print(f"🚫 Banned Words Violations: {total_violations}")
        print(f"⏱️ Total Time: {total_time:.2f}s")
        print(f"💾 Session Data: data/logs_simplified/session_{self.session_id}.json")
        print("="*60)
        
        return report


async def main():
    """Main entry point for the simplified visual generation pipeline."""
    print("🎨 SIMPLIFIED TOP STORY VISUAL GENERATION PIPELINE")
    print("="*60)
    print("🎯 2D News Illustrations with Brand Compliance")
    print("🚫 AI Alpha Banned Words Filtering")
    print("🖼️ Direct RevAI Image Generation")
    print("="*60)
    
    try:
        # Initialize and run simplified pipeline
        pipeline = SimplifiedVisualPipeline()
        results = await pipeline.run_full_pipeline()
        
        if results["success"]:
            print("\n🎉 Simplified pipeline execution completed successfully!")
            return 0
        else:
            print(f"\n💥 Pipeline execution failed: {results.get('error')}")
            return 1
            
    except KeyboardInterrupt:
        print("\n⏹️ Pipeline execution interrupted by user")
        return 130
    except Exception as e:
        print(f"\n💥 Unexpected pipeline error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))