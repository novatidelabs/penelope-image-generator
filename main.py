#!/usr/bin/env python3
"""
🎨 TOP STORY VISUAL GENERATION PIPELINE
=======================================

Production-grade, observable, multi-agent system for generating branded visuals 
from top news stories using domain-driven design principles.

This is the main orchestrator that coordinates all domains and agents to:
1. Discover new top stories
2. Analyze content for visual opportunities  
3. Generate branded image prompts
4. Validate branding compliance
5. Generate high-quality images via Reve AI
6. Log complete observability data
7. Organize outputs by story

Author: AI Assistant for Novatide Labs
Version: 1.0.0 - Production DDD Architecture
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

# Import domain modules
from domains.ingestion.story_discovery import StoryDiscoveryService
from domains.analysis.story_analyzer import TopStoryAnalyzerAgent
from domains.prompt_generation.prompt_designer import ImagePromptDesignerAgent
from domains.validation.branding_validator import BrandingValidatorAgent
from domains.image_generation.revai_connector import RevAIConnectorAgent
from domains.storage.output_composer import OutputComposerService
from domains.orchestration.langgraph_pipeline import LangGraphPipelineOrchestrator

# Import agents
from agents.observability_logger import ObservabilityLoggerAgent

# Import utilities
from utils.environment_setup import setup_environment, clean_previous_runs
from utils.config_loader import load_configuration

class TopStoryVisualPipeline:
    """
    Main pipeline orchestrator implementing domain-driven design.
    
    This class coordinates all domains and agents to process top stories
    through the complete visual generation workflow with full observability.
    """
    
    def __init__(self, config_path: str = "config.env", use_langgraph: bool = True):
        """Initialize the pipeline with configuration and agents."""
        print("🚀 Initializing Top Story Visual Generation Pipeline")
        
        # Load configuration
        self.config = load_configuration(config_path)
        
        # Initialize observability first
        self.logger = ObservabilityLoggerAgent()
        
        # Initialize domain services
        self.story_discovery = StoryDiscoveryService(self.config)
        self.story_analyzer = TopStoryAnalyzerAgent(self.config, self.logger)
        self.prompt_designer = ImagePromptDesignerAgent(self.config, self.logger)
        self.branding_validator = BrandingValidatorAgent(self.config, self.logger)
        self.revai_connector = RevAIConnectorAgent(self.config, self.logger)
        self.output_composer = OutputComposerService(self.config, self.logger)
        
        # Initialize LangGraph orchestrator if enabled
        self.use_langgraph = use_langgraph
        if use_langgraph:
            self.langgraph_orchestrator = LangGraphPipelineOrchestrator(self.config, self.logger)
            print("🔀 LangGraph orchestration enabled")
        else:
            self.langgraph_orchestrator = None
            print("📋 Using traditional sequential orchestration")
        
        # Pipeline state
        self.processed_stories_file = Path("processed_top_stories.txt")
        self.session_start_time = datetime.now()
        
        print("✅ Pipeline initialization complete")
    
    async def run_full_pipeline(self) -> Dict[str, Any]:
        """
        Execute the complete top story visual generation pipeline.
        
        Returns:
            Dict containing pipeline execution results and metrics
        """
        pipeline_start = time.time()
        
        try:
            # 1. INITIALIZATION
            print("\n🔧 STEP 1: System Initialization")
            await self._initialize_system()
            
            # 2. FILE DISCOVERY & DISPATCH  
            print("\n📁 STEP 2: Story Discovery & Dispatch")
            new_stories = await self._discover_new_stories()
            
            if not new_stories:
                print("ℹ️  No new stories found to process")
                return self._generate_completion_report(0, 0, 0)
            
            print(f"📚 Found {len(new_stories)} new stories to process")
            
            # 3. PROCESS EACH STORY THROUGH PIPELINE
            print(f"\n🎯 STEP 3: Processing {len(new_stories)} Stories")
            processed_count = 0
            failed_count = 0
            
            for story_file in new_stories:
                try:
                    success = await self._process_single_story(story_file)
                    if success:
                        processed_count += 1
                        self._mark_story_as_processed(story_file)
                    else:
                        failed_count += 1
                        
                except Exception as e:
                    print(f"❌ Story {story_file.name} failed: {e}")
                    self.logger.log_error("Pipeline", f"Story processing failed: {e}")
                    failed_count += 1
            
            # 4. COMPLETION CHECK
            print("\n📊 STEP 4: Pipeline Completion")
            total_time = time.time() - pipeline_start
            
            return self._generate_completion_report(
                processed_count, failed_count, total_time
            )
            
        except Exception as e:
            print(f"💥 Pipeline execution failed: {e}")
            self.logger.log_error("Pipeline", f"Pipeline execution failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def _initialize_system(self):
        """Initialize system and clean previous runs."""
        print("🧹 Cleaning previous execution data...")
        clean_previous_runs()
        
        print("⚙️ Setting up environment...")
        setup_environment()
        
        print("📄 Initializing processed stories tracking...")
        if not self.processed_stories_file.exists():
            self.processed_stories_file.write_text("")
        
        self.logger.start_session("top_story_pipeline")
        print("✅ System initialization complete")
    
    async def _discover_new_stories(self) -> List[Path]:
        """Discover new story files that haven't been processed."""
        return await self.story_discovery.find_new_stories(
            self.processed_stories_file
        )
    
    async def _process_single_story(self, story_file: Path) -> bool:
        """
        Process a single story through the complete pipeline.
        
        Args:
            story_file: Path to the story text file
            
        Returns:
            bool: True if processing was successful
        """
        story_name = story_file.stem
        print(f"\n📖 Processing: {story_name}")
        
        try:
            if self.use_langgraph and self.langgraph_orchestrator:
                # Use LangGraph orchestration for enhanced resilience
                print(f"🔀 Using LangGraph multi-agent orchestration...")
                
                result = await self.langgraph_orchestrator.execute_pipeline(story_file)
                
                if result.get("success"):
                    print(f"✅ {story_name} completed successfully with LangGraph orchestration")
                    return True
                else:
                    print(f"❌ LangGraph pipeline failed: {result.get('error', 'Unknown error')}")
                    return False
            
            else:
                # Use traditional sequential processing
                print(f"📋 Using traditional sequential processing...")
                
                # STEP 3A: Top Story Analysis
                print(f"🔍 Analyzing story content...")
                analysis_result = await self.story_analyzer.analyze_story(story_file)
                
                if not analysis_result["success"]:
                    print(f"❌ Story analysis failed: {analysis_result.get('error')}")
                    return False
                
                # STEP 3B: Image Prompt Design
                print(f"✍️ Designing image prompts...")
                prompt_result = await self.prompt_designer.design_prompts(
                    story_file, analysis_result["data"]
                )
                
                if not prompt_result["success"]:
                    print(f"❌ Prompt design failed: {prompt_result.get('error')}")
                    return False
                
                # STEP 3C: Branding Validation
                print(f"🎨 Validating branding compliance...")
                validation_result = await self.branding_validator.validate_prompts(
                    prompt_result["data"]
                )
                
                if not validation_result["success"]:
                    print(f"❌ Branding validation failed: {validation_result.get('error')}")
                    return False
                
                # STEP 3D: Image Generation
                print(f"🖼️ Generating images via Reve AI...")
                generation_result = await self.revai_connector.generate_images(
                    validation_result["data"]["validated_prompts"]
                )
                
                if not generation_result["success"]:
                    print(f"❌ Image generation failed: {generation_result.get('error')}")
                    return False
                
                # STEP 3E: Output Composition
                print(f"📦 Composing final outputs...")
                composition_result = await self.output_composer.compose_outputs(
                    story_file=story_file,
                    analysis_data=analysis_result["data"],
                    prompt_data=prompt_result["data"],
                    validation_data=validation_result["data"],
                    generation_data=generation_result["data"]
                )
                
                if composition_result["success"]:
                    print(f"✅ {story_name} completed successfully")
                    return True
                else:
                    print(f"❌ Output composition failed: {composition_result.get('error')}")
                    return False
                
        except Exception as e:
            print(f"💥 Unexpected error processing {story_name}: {e}")
            self.logger.log_error("Pipeline", f"Unexpected error: {e}")
            return False
    
    def _mark_story_as_processed(self, story_file: Path):
        """Mark a story as processed in the tracking file."""
        with open(self.processed_stories_file, "a") as f:
            f.write(f"{story_file.name}\n")
    
    def _generate_completion_report(self, processed: int, failed: int, total_time: float) -> Dict[str, Any]:
        """Generate final completion report."""
        total_stories = processed + failed
        success_rate = (processed / total_stories * 100) if total_stories > 0 else 0
        
        report = {
            "success": True,
            "execution_time": total_time,
            "session_start": self.session_start_time.isoformat(),
            "session_end": datetime.now().isoformat(),
            "statistics": {
                "total_stories": total_stories,
                "processed_successfully": processed,
                "failed": failed,
                "success_rate": f"{success_rate:.1f}%"
            },
            "observability": {
                "log_files_created": len(list(Path("data/logs").glob("*.json"))),
                "output_folders_created": len(list(Path("data/outputs").glob("*"))),
                "session_log": self.logger.get_session_file()
            }
        }
        
        # Print summary
        print("\n" + "="*60)
        print("🎯 PIPELINE COMPLETION SUMMARY")
        print("="*60)
        print(f"⏱️  Total execution time: {total_time:.1f}s")
        print(f"📊 Stories processed: {processed}")
        print(f"❌ Stories failed: {failed}")
        print(f"📈 Success rate: {success_rate:.1f}%")
        print(f"📁 Output folders created: {report['observability']['output_folders_created']}")
        print(f"📄 Log files created: {report['observability']['log_files_created']}")
        print("="*60)
        
        # Save completion report
        report_file = Path("data/logs") / f"pipeline_completion_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, "w") as f:
            json.dump(report, f, indent=2)
        
        self.logger.close_session()
        
        return report

async def main():
    """Main entry point for the top story visual generation pipeline."""
    print("🎨 TOP STORY VISUAL GENERATION PIPELINE")
    print("="*50)
    print("🏗️ Production-grade DDD Architecture")
    print("📊 Full Observability & Traceability")
    print("🎯 High-quality Branded Visual Generation")
    print("="*50)
    
    try:
        # Initialize and run pipeline
        pipeline = TopStoryVisualPipeline()
        results = await pipeline.run_full_pipeline()
        
        if results["success"]:
            print("\n🎉 Pipeline execution completed successfully!")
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