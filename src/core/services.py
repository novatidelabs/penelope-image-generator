"""
Core Domain Services
===================

Domain services containing business logic that doesn't belong to a specific entity.
These services orchestrate complex business operations across multiple entities.
"""

import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

from .entities import Story, VisualPrompt, ProcessingSession, StoryStatus, ImageProvider
from ..infrastructure.story_reader import StoryReader
from ..infrastructure.observability import ObservabilityLogger


logger = logging.getLogger(__name__)


class StoryProcessingService:
    """
    Core service for processing stories through the complete pipeline.
    
    Orchestrates the entire workflow from story reading to image generation,
    coordinating between different domain components.
    """
    
    def __init__(
        self,
        story_reader: StoryReader,
        prompt_generator: 'PromptGenerationService',
        observability_logger: ObservabilityLogger
    ):
        self.story_reader = story_reader
        self.prompt_generator = prompt_generator
        self.logger = observability_logger
    
    def create_processing_session(
        self, 
        session_name: str,
        target_provider: ImageProvider = ImageProvider.REVE_AI,
        processing_options: Optional[Dict[str, Any]] = None
    ) -> ProcessingSession:
        """Create a new processing session"""
        session = ProcessingSession(
            name=session_name,
            target_provider=target_provider,
            processing_options=processing_options or {}
        )
        
        logger.info(f"Created processing session: {session.name} ({session.id})")
        return session
    
    def load_stories_from_directory(
        self, 
        stories_directory: Path,
        session: ProcessingSession
    ) -> List[Story]:
        """Load all stories from the top_stories directory"""
        try:
            stories = self.story_reader.read_all_stories(stories_directory)
            
            for story in stories:
                session.add_story(story)
            
            self.logger.log_session_event(
                "stories_loaded",
                {"session_id": session.id, "count": len(stories), "directory": str(stories_directory)}
            )
            
            logger.info(f"Loaded {len(stories)} stories into session {session.name}")
            return stories
            
        except Exception as e:
            logger.error(f"Failed to load stories from {stories_directory}: {str(e)}")
            raise
    
    def load_single_story(
        self, 
        story_file: Path,
        session: ProcessingSession
    ) -> Story:
        """Load a single story file"""
        try:
            story = self.story_reader.read_single_story(story_file)
            session.add_story(story)
            
            self.logger.log_session_event(
                "story_loaded",
                {"session_id": session.id, "title": story.title, "file": str(story_file)}
            )
            
            logger.info(f"Loaded story '{story.title}' into session {session.name}")
            return story
            
        except Exception as e:
            logger.error(f"Failed to load story from {story_file}: {str(e)}")
            raise
    
    async def process_stories_in_session(self, session: ProcessingSession) -> ProcessingSession:
        """Process all stories in a session through the complete pipeline"""
        logger.info(f"Starting processing session: {session.name}")
        
        for story in session.stories:
            try:
                await self.process_single_story(story, session)
            except Exception as e:
                logger.error(f"Failed to process story {story.title}: {str(e)}")
                story.update_status(StoryStatus.FAILED)
            
            session.update_progress()
        
        self.logger.log_session_event(
            "session_completed",
            session.get_session_summary()
        )
        
        logger.info(f"Completed processing session: {session.name}")
        return session
    
    async def process_single_story(self, story: Story, session: ProcessingSession) -> Story:
        """Process a single story through the complete pipeline"""
        if not story.is_ready_for_processing():
            raise ValueError(f"Story '{story.title}' is not ready for processing")
        
        story.update_status(StoryStatus.PROCESSING)
        
        self.logger.log_story_event(
            story.id,
            "processing_started",
            {"title": story.title, "session": session.id}
        )
        
        # Generate visual prompts
        prompts = await self.prompt_generator.generate_prompts_for_story(
            story, 
            session.target_provider
        )
        
        for prompt in prompts:
            story.add_prompt(prompt)
        
        self.logger.log_story_event(
            story.id,
            "prompts_generated",
            {"count": len(prompts), "story": story.title}
        )
        
        logger.info(f"Generated {len(prompts)} prompts for story: {story.title}")
        return story


class PromptGenerationService:
    """
    Service for generating visual prompts from stories.
    
    Coordinates between different prompt generation strategies and
    optimizes prompts for specific image generation providers.
    """
    
    def __init__(
        self,
        precision_engine: 'PrecisionPromptEngine',
        visual_analogies_engine: 'VisualAnalogiesEngine',
        observability_logger: ObservabilityLogger
    ):
        self.precision_engine = precision_engine
        self.visual_analogies_engine = visual_analogies_engine
        self.logger = observability_logger
    
    async def generate_prompts_for_story(
        self, 
        story: Story, 
        target_provider: ImageProvider
    ) -> List[VisualPrompt]:
        """Generate optimized prompts for a story using multiple strategies"""
        prompts = []
        
        try:
            # Strategy 1: Precision Prompt Engine
            precision_prompt = await self.precision_engine.generate_prompt(
                story.title, 
                story.content
            )
            
            if precision_prompt:
                prompt = VisualPrompt(
                    story_id=story.id,
                    prompt_text=precision_prompt["final_prompt"],
                    style_instructions=precision_prompt.get("style_instructions", ""),
                    technical_parameters=precision_prompt.get("technical_parameters", {}),
                    generation_method="precision_prompt_engine",
                    metaphor_domain=precision_prompt.get("metaphor_domain"),
                    visual_concept=precision_prompt.get("visual_concept"),
                    target_provider=target_provider
                )
                prompts.append(prompt)
            
            # Strategy 2: Visual Analogies Engine
            analogies_prompt = await self.visual_analogies_engine.generate_prompt(
                story.title,
                story.content
            )
            
            if analogies_prompt:
                prompt = VisualPrompt(
                    story_id=story.id,
                    prompt_text=analogies_prompt["final_prompt"],
                    style_instructions=analogies_prompt.get("style_instructions", ""),
                    technical_parameters=analogies_prompt.get("technical_parameters", {}),
                    generation_method="visual_analogies_engine",
                    metaphor_domain=analogies_prompt.get("metaphor_domain"),
                    visual_concept=analogies_prompt.get("visual_concept"),
                    target_provider=target_provider
                )
                prompts.append(prompt)
            
            self.logger.log_story_event(
                story.id,
                "prompts_generated",
                {
                    "strategies_used": ["precision_engine", "visual_analogies"],
                    "prompts_count": len(prompts),
                    "target_provider": target_provider.value
                }
            )
            
        except Exception as e:
            logger.error(f"Failed to generate prompts for story {story.title}: {str(e)}")
            raise
        
        return prompts


class ImageGenerationOrchestrator:
    """
    Service for orchestrating image generation across multiple providers.
    
    Manages the image generation workflow, provider selection,
    and result aggregation.
    """
    
    def __init__(
        self,
        reve_client: 'ReveAIClient',
        midjourney_client: 'MidjourneyClient',
        observability_logger: ObservabilityLogger
    ):
        self.reve_client = reve_client
        self.midjourney_client = midjourney_client
        self.logger = observability_logger
    
    async def generate_images_for_story(self, story: Story) -> List['GeneratedImage']:
        """Generate images for all prompts in a story"""
        generated_images = []
        
        for prompt in story.generated_prompts:
            try:
                if prompt.target_provider == ImageProvider.REVE_AI:
                    image = await self.reve_client.generate_image(prompt)
                elif prompt.target_provider == ImageProvider.MIDJOURNEY:
                    image = await self.midjourney_client.generate_image(prompt)
                else:
                    raise ValueError(f"Unsupported provider: {prompt.target_provider}")
                
                if image:
                    story.add_image(image)
                    generated_images.append(image)
                
            except Exception as e:
                logger.error(f"Failed to generate image for prompt {prompt.id}: {str(e)}")
                continue
        
        return generated_images
