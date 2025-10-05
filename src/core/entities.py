"""
Core Domain Entities
====================

Domain entities representing the core business concepts.
These are rich objects with business logic and invariants.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum
import uuid


class StoryStatus(Enum):
    """Story processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    PROMPT_GENERATED = "prompt_generated"
    IMAGE_GENERATING = "image_generating"
    COMPLETED = "completed"
    FAILED = "failed"


class ImageProvider(Enum):
    """Available image generation providers"""
    REVE_AI = "reve_ai"
    MIDJOURNEY = "midjourney"


@dataclass
class Story:
    """
    Core Story entity representing a news story to be processed.
    
    This is the main aggregate root containing all story-related data
    and business logic for story processing workflow.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    title: str = ""
    content: str = ""
    source_file: Optional[str] = None
    status: StoryStatus = StoryStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    # Processing results
    analysis_result: Optional[Dict[str, Any]] = None
    generated_prompts: List['VisualPrompt'] = field(default_factory=list)
    generated_images: List['GeneratedImage'] = field(default_factory=list)
    
    def update_status(self, new_status: StoryStatus) -> None:
        """Update story status with timestamp"""
        self.status = new_status
        self.updated_at = datetime.now()
    
    def add_prompt(self, prompt: 'VisualPrompt') -> None:
        """Add a generated prompt to the story"""
        self.generated_prompts.append(prompt)
        self.update_status(StoryStatus.PROMPT_GENERATED)
    
    def add_image(self, image: 'GeneratedImage') -> None:
        """Add a generated image to the story"""
        self.generated_images.append(image)
        if len(self.generated_images) == len(self.generated_prompts):
            self.update_status(StoryStatus.COMPLETED)
    
    def is_ready_for_processing(self) -> bool:
        """Check if story has minimum required data for processing"""
        return bool(self.title and self.content)
    
    def get_processing_summary(self) -> Dict[str, Any]:
        """Get summary of processing results"""
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status.value,
            "prompts_count": len(self.generated_prompts),
            "images_count": len(self.generated_images),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


@dataclass
class VisualPrompt:
    """
    Visual prompt entity containing the generated prompt for image creation.
    
    Represents the output of the prompt generation process, optimized
    for specific image generation providers.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    story_id: str = ""
    prompt_text: str = ""
    style_instructions: str = ""
    technical_parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    generation_method: str = ""  # e.g., "precision_prompt_engine", "visual_analogies"
    metaphor_domain: Optional[str] = None
    visual_concept: Optional[str] = None
    target_provider: ImageProvider = ImageProvider.REVE_AI
    
    created_at: datetime = field(default_factory=datetime.now)
    
    def get_full_prompt(self) -> str:
        """Get the complete prompt including style instructions"""
        if self.style_instructions:
            return f"{self.prompt_text} {self.style_instructions}"
        return self.prompt_text
    
    def optimize_for_provider(self, provider: ImageProvider) -> str:
        """Optimize prompt for specific image generation provider"""
        base_prompt = self.get_full_prompt()
        
        if provider == ImageProvider.MIDJOURNEY:
            # Add Midjourney-specific parameters
            params = []
            if self.technical_parameters.get("aspect_ratio"):
                params.append(f"--ar {self.technical_parameters['aspect_ratio']}")
            if self.technical_parameters.get("quality"):
                params.append(f"--q {self.technical_parameters['quality']}")
            if self.technical_parameters.get("style"):
                params.append(f"--style {self.technical_parameters['style']}")
            
            return f"{base_prompt} {' '.join(params)}" if params else base_prompt
        
        elif provider == ImageProvider.REVE_AI:
            # REVE AI typically works better with cleaner prompts
            return base_prompt
        
        return base_prompt


@dataclass
class GeneratedImage:
    """
    Generated image entity containing the result of image generation.
    
    Represents the final output of the image generation process,
    including metadata and file information.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    story_id: str = ""
    prompt_id: str = ""
    provider: ImageProvider = ImageProvider.REVE_AI
    
    # Image data
    image_url: Optional[str] = None
    local_file_path: Optional[str] = None
    file_size: Optional[int] = None
    dimensions: Optional[Dict[str, int]] = None  # {"width": 1024, "height": 1024}
    
    # Generation metadata
    generation_time_seconds: Optional[float] = None
    provider_job_id: Optional[str] = None
    generation_parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Status
    status: str = "pending"  # pending, generating, completed, failed
    error_message: Optional[str] = None
    
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    
    def mark_completed(self, image_url: str, local_path: str) -> None:
        """Mark image generation as completed"""
        self.status = "completed"
        self.image_url = image_url
        self.local_file_path = local_path
        self.completed_at = datetime.now()
    
    def mark_failed(self, error: str) -> None:
        """Mark image generation as failed"""
        self.status = "failed"
        self.error_message = error
        self.completed_at = datetime.now()
    
    def is_successful(self) -> bool:
        """Check if image generation was successful"""
        return self.status == "completed" and bool(self.local_file_path)


@dataclass
class ProcessingSession:
    """
    Processing session entity to track batch operations.
    
    Represents a complete processing session that can contain
    multiple stories being processed together.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    stories: List[Story] = field(default_factory=list)
    
    # Configuration
    target_provider: ImageProvider = ImageProvider.REVE_AI
    processing_options: Dict[str, Any] = field(default_factory=dict)
    
    # Session status
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    total_stories: int = 0
    processed_stories: int = 0
    failed_stories: int = 0
    
    def add_story(self, story: Story) -> None:
        """Add story to processing session"""
        self.stories.append(story)
        self.total_stories = len(self.stories)
    
    def update_progress(self) -> None:
        """Update session progress based on story statuses"""
        completed = sum(1 for s in self.stories if s.status == StoryStatus.COMPLETED)
        failed = sum(1 for s in self.stories if s.status == StoryStatus.FAILED)
        
        self.processed_stories = completed
        self.failed_stories = failed
        
        if completed + failed == self.total_stories:
            self.completed_at = datetime.now()
    
    def get_success_rate(self) -> float:
        """Calculate success rate of the session"""
        if self.total_stories == 0:
            return 0.0
        return (self.processed_stories / self.total_stories) * 100
    
    def is_completed(self) -> bool:
        """Check if session is completed"""
        return self.completed_at is not None
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get comprehensive session summary"""
        return {
            "id": self.id,
            "name": self.name,
            "total_stories": self.total_stories,
            "processed_stories": self.processed_stories,
            "failed_stories": self.failed_stories,
            "success_rate": self.get_success_rate(),
            "target_provider": self.target_provider.value,
            "started_at": self.started_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "is_completed": self.is_completed()
        }

