"""
Main Application Orchestrator
=============================

The main application class that orchestrates the entire image generation pipeline.
Implements the complete workflow from story reading to image generation
using Domain-Driven Design principles.
"""

import asyncio
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

from .core.entities import ProcessingSession, ImageProvider, StoryStatus
from .core.services import StoryProcessingService, PromptGenerationService, ImageGenerationOrchestrator
from .infrastructure.config import ConfigurationManager, ApplicationConfig
from .infrastructure.story_reader import StoryReader
from .infrastructure.observability import ObservabilityLogger
from .engines.precision_prompt_engine import PrecisionPromptEngine
from .engines.visual_analogies_engine import VisualAnalogiesEngine
from .adapters.reve_ai_client import ReveAIClient
from .adapters.midjourney_client import MidjourneyClient


logger = logging.getLogger(__name__)


class NovatideImageGenerator:
    """
    Main application orchestrator for the Novatide Image Generation Platform.
    
    Coordinates all components to provide a complete image generation pipeline:
    1. Story reading and parsing
    2. Prompt generation using multiple strategies
    3. Image generation using available providers
    4. Result aggregation and reporting
    """
    
    def __init__(self, config_file: Optional[Path] = None):
        """Initialize the application with configuration"""
        # Load configuration
        self.config_manager = ConfigurationManager(config_file)
        self.config = self.config_manager.load_configuration()
        
        # Validate configuration
        if not self.config_manager.validate_configuration(self.config):
            raise ValueError("Invalid configuration - check logs for details")
        
        # Initialize observability
        session_id = f"novatide_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.observability = ObservabilityLogger(self.config.logs_directory, session_id)
        
        # Initialize infrastructure components
        self.story_reader = StoryReader()
        
        # Initialize engines
        self.precision_engine = None
        self.visual_analogies_engine = None
        if self.config.openai:
            self.precision_engine = PrecisionPromptEngine(self.config.openai, self.observability)
            self.visual_analogies_engine = VisualAnalogiesEngine(self.config.openai, self.observability)
        
        # Initialize prompt generation service
        self.prompt_service = PromptGenerationService(
            self.precision_engine,
            self.visual_analogies_engine,
            self.observability
        )
        
        # Initialize story processing service
        self.story_service = StoryProcessingService(
            self.story_reader,
            self.prompt_service,
            self.observability
        )
        
        # Initialize image generation clients
        self.reve_client = None
        self.midjourney_client = None
        
        # Initialize image generation orchestrator
        self.image_orchestrator = ImageGenerationOrchestrator(
            self.reve_client,
            self.midjourney_client,
            self.observability
        )
        
        logger.info("Novatide Image Generator initialized successfully")
        self.observability.log_session_event("application_initialized", {
            "available_providers": self.config_manager.get_available_providers(self.config),
            "session_id": session_id
        })
    
    async def __aenter__(self):
        """Async context manager entry - initialize clients"""
        # Initialize REVE AI client if configured
        if self.config.reve_ai:
            self.reve_client = ReveAIClient(
                self.config.reve_ai,
                self.config.output_directory,
                self.observability
            )
            await self.reve_client.__aenter__()
        
        # Initialize Midjourney client if configured
        if self.config.midjourney:
            self.midjourney_client = MidjourneyClient(
                self.config.midjourney,
                self.config.output_directory,
                self.observability
            )
            await self.midjourney_client.__aenter__()
        
        # Update orchestrator with initialized clients
        self.image_orchestrator = ImageGenerationOrchestrator(
            self.reve_client,
            self.midjourney_client,
            self.observability
        )
        
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit - cleanup clients"""
        if self.reve_client:
            await self.reve_client.__aexit__(exc_type, exc_val, exc_tb)
        
        if self.midjourney_client:
            await self.midjourney_client.__aexit__(exc_type, exc_val, exc_tb)
        
        # Close observability session
        self.observability.close_session()
    
    async def process_all_stories(
        self, 
        target_provider: ImageProvider = ImageProvider.REVE_AI,
        session_name: Optional[str] = None
    ) -> ProcessingSession:
        """
        Process all stories in the stories directory.
        
        Args:
            target_provider: The image generation provider to use
            session_name: Optional custom name for the processing session
            
        Returns:
            ProcessingSession with complete results
        """
        if not session_name:
            session_name = f"all_stories_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        logger.info(f"Starting complete story processing session: {session_name}")
        
        # Create processing session
        session = self.story_service.create_processing_session(
            session_name,
            target_provider
        )
        
        # Load all stories
        stories = self.story_service.load_stories_from_directory(
            self.config.stories_directory,
            session
        )
        
        if not stories:
            logger.warning("No stories found to process")
            return session
        
        # Process stories through prompt generation
        session = await self.story_service.process_stories_in_session(session)
        
        # Generate images for all prompts
        for story in session.stories:
            if story.status == StoryStatus.PROMPT_GENERATED and story.generated_prompts:
                try:
                    generated_images = await self.image_orchestrator.generate_images_for_story(story)
                    
                    if generated_images:
                        logger.info(f"Generated {len(generated_images)} images for story: {story.title}")
                    else:
                        logger.warning(f"No images generated for story: {story.title}")
                        story.update_status(StoryStatus.FAILED)
                        
                except Exception as e:
                    logger.error(f"Failed to generate images for story {story.title}: {str(e)}")
                    story.update_status(StoryStatus.FAILED)
        
        # Update session progress
        session.update_progress()
        
        # Generate comprehensive report
        await self._generate_session_report(session)
        
        logger.info(f"Completed processing session: {session_name}")
        return session
    
    async def process_single_story(
        self,
        story_file: Path,
        target_provider: ImageProvider = ImageProvider.REVE_AI,
        session_name: Optional[str] = None
    ) -> ProcessingSession:
        """
        Process a single story file.
        
        Args:
            story_file: Path to the story file
            target_provider: The image generation provider to use
            session_name: Optional custom name for the processing session
            
        Returns:
            ProcessingSession with results
        """
        if not session_name:
            session_name = f"single_story_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        logger.info(f"Processing single story: {story_file.name}")
        
        # Create processing session
        session = self.story_service.create_processing_session(
            session_name,
            target_provider
        )
        
        # Load single story
        story = self.story_service.load_single_story(story_file, session)
        
        # Process story through complete pipeline
        await self.story_service.process_single_story(story, session)
        
        # Generate images
        if story.status == StoryStatus.PROMPT_GENERATED and story.generated_prompts:
            generated_images = await self.image_orchestrator.generate_images_for_story(story)
            
            if generated_images:
                logger.info(f"Generated {len(generated_images)} images for story: {story.title}")
        
        # Update session progress
        session.update_progress()
        
        # Generate report
        await self._generate_session_report(session)
        
        return session
    
    async def test_providers(self) -> Dict[str, bool]:
        """Test all configured image generation providers"""
        results = {}
        
        logger.info("Testing image generation providers...")
        
        if self.reve_client:
            try:
                results["reve_ai"] = await self.reve_client.test_connection()
            except Exception as e:
                logger.error(f"REVE AI test failed: {str(e)}")
                results["reve_ai"] = False
        
        if self.midjourney_client:
            try:
                results["midjourney"] = await self.midjourney_client._test_discord_connection()
            except Exception as e:
                logger.error(f"Midjourney test failed: {str(e)}")
                results["midjourney"] = False
        
        self.observability.log_session_event("providers_tested", results)
        return results
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        available_providers = []
        
        if self.reve_client:
            available_providers.append("REVE AI")
        
        if self.midjourney_client:
            available_providers.append("Midjourney")
        
        return {
            "system_name": "Novatide Image Generation Platform",
            "version": "2.0.0",
            "session_id": self.observability.session_id,
            "available_providers": available_providers,
            "engines_configured": {
                "precision_prompt_engine": self.precision_engine is not None,
                "visual_analogies_engine": self.visual_analogies_engine is not None
            },
            "configuration": {
                "stories_directory": str(self.config.stories_directory),
                "output_directory": str(self.config.output_directory),
                "max_concurrent_generations": self.config.max_concurrent_generations
            },
            "directories_status": {
                "stories_exist": self.config.stories_directory.exists(),
                "output_ready": self.config.output_directory.exists()
            }
        }
    
    async def _generate_session_report(self, session: ProcessingSession) -> Path:
        """Generate comprehensive session report"""
        report_data = {
            "session_summary": session.get_session_summary(),
            "system_status": self.get_system_status(),
            "story_details": []
        }
        
        # Add detailed story information
        for story in session.stories:
            story_detail = {
                "story_summary": story.get_processing_summary(),
                "prompts": [
                    {
                        "id": prompt.id,
                        "method": prompt.generation_method,
                        "prompt_text": prompt.prompt_text[:200] + "..." if len(prompt.prompt_text) > 200 else prompt.prompt_text,
                        "metaphor_domain": prompt.metaphor_domain,
                        "target_provider": prompt.target_provider.value
                    }
                    for prompt in story.generated_prompts
                ],
                "images": [
                    {
                        "id": image.id,
                        "provider": image.provider.value,
                        "status": image.status,
                        "local_path": image.local_file_path,
                        "generation_time_seconds": image.generation_time_seconds
                    }
                    for image in story.generated_images
                ]
            }
            report_data["story_details"].append(story_detail)
        
        # Save report
        report_file = self.config.output_directory / f"session_report_{session.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        import json
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"Session report generated: {report_file}")
        return report_file


