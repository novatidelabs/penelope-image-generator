"""
Image Generation Domain - Core business logic for managing image generation workflow

This module contains the domain logic for:
- Image generation request management
- Generation result tracking and validation
- Image metadata and quality assurance
- Generation session management
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union
from enum import Enum
from datetime import datetime
import uuid


class GenerationStatus(Enum):
    """Status of image generation request"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CREDIT_EXHAUSTED = "credit_exhausted"


class ImageProvider(Enum):
    """Supported image generation providers"""
    REVE_AI = "reve_ai"
    MIDJOURNEY = "midjourney"


@dataclass
class GenerationRequest:
    """Represents an image generation request"""
    request_id: str
    story_id: str
    story_title: str
    prompt_text: str
    provider: ImageProvider
    parameters: Dict[str, Any]
    status: GenerationStatus = GenerationStatus.PENDING
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def update_status(self, new_status: GenerationStatus):
        """Update request status with timestamp"""
        self.status = new_status
        self.updated_at = datetime.now().isoformat()


@dataclass
class GenerationResult:
    """Represents the result of an image generation"""
    request_id: str
    status: GenerationStatus
    image_path: Optional[str] = None
    image_filename: Optional[str] = None
    provider_response: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    credits_used: Optional[int] = None
    credits_remaining: Optional[int] = None
    generation_time_seconds: Optional[float] = None
    completed_at: Optional[str] = None
    
    @property
    def is_successful(self) -> bool:
        """Check if generation was successful"""
        return self.status == GenerationStatus.COMPLETED and self.image_path is not None
    
    @property
    def has_credit_issue(self) -> bool:
        """Check if generation failed due to credit exhaustion"""
        return self.status == GenerationStatus.CREDIT_EXHAUSTED


@dataclass
class ImageMetadata:
    """Comprehensive metadata for generated images"""
    image_id: str
    filename: str
    file_path: str
    story_id: str
    story_title: str
    provider: ImageProvider
    generation_request_id: str
    prompt_text: str
    file_size_bytes: int
    dimensions: Dict[str, int]  # {"width": 1080, "height": 1920}
    aspect_ratio: str
    format: str  # "png", "jpg", etc.
    created_at: str
    provider_metadata: Dict[str, Any]
    quality_metrics: Optional[Dict[str, Any]] = None
    
    @classmethod
    def from_generation_result(cls, result: GenerationResult, 
                              additional_metadata: Dict[str, Any]) -> 'ImageMetadata':
        """Create ImageMetadata from GenerationResult"""
        return cls(
            image_id=str(uuid.uuid4()),
            filename=result.image_filename or "",
            file_path=result.image_path or "",
            story_id=additional_metadata.get('story_id', ''),
            story_title=additional_metadata.get('story_title', ''),
            provider=additional_metadata.get('provider', ImageProvider.REVE_AI),
            generation_request_id=result.request_id,
            prompt_text=additional_metadata.get('prompt_text', ''),
            file_size_bytes=additional_metadata.get('file_size_bytes', 0),
            dimensions=additional_metadata.get('dimensions', {}),
            aspect_ratio=additional_metadata.get('aspect_ratio', '9:16'),
            format=additional_metadata.get('format', 'png'),
            created_at=result.completed_at or datetime.now().isoformat(),
            provider_metadata=result.provider_response or {},
            quality_metrics=additional_metadata.get('quality_metrics')
        )


@dataclass
class GenerationSession:
    """Represents a complete image generation session"""
    session_id: str
    session_name: str
    created_at: str
    requests: List[GenerationRequest] = field(default_factory=list)
    results: List[GenerationResult] = field(default_factory=list)
    metadata: List[ImageMetadata] = field(default_factory=list)
    session_config: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def total_requests(self) -> int:
        """Total number of generation requests"""
        return len(self.requests)
    
    @property
    def successful_generations(self) -> int:
        """Number of successful generations"""
        return len([r for r in self.results if r.is_successful])
    
    @property
    def failed_generations(self) -> int:
        """Number of failed generations"""
        return len([r for r in self.results if not r.is_successful and not r.has_credit_issue])
    
    @property
    def credit_exhausted_generations(self) -> int:
        """Number of generations that failed due to credit exhaustion"""
        return len([r for r in self.results if r.has_credit_issue])
    
    @property
    def success_rate(self) -> float:
        """Success rate as percentage"""
        if self.total_requests == 0:
            return 0.0
        return (self.successful_generations / self.total_requests) * 100
    
    @property
    def total_credits_used(self) -> int:
        """Total credits used in session"""
        return sum(r.credits_used or 0 for r in self.results if r.credits_used)
    
    def add_request(self, request: GenerationRequest):
        """Add generation request to session"""
        self.requests.append(request)
    
    def add_result(self, result: GenerationResult):
        """Add generation result to session"""
        self.results.append(result)
        
        # Update corresponding request status
        for request in self.requests:
            if request.request_id == result.request_id:
                request.update_status(result.status)
                break
    
    def add_metadata(self, metadata: ImageMetadata):
        """Add image metadata to session"""
        self.metadata.append(metadata)
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get comprehensive session summary"""
        return {
            'session_info': {
                'session_id': self.session_id,
                'session_name': self.session_name,
                'created_at': self.created_at,
                'duration': self._calculate_session_duration()
            },
            'statistics': {
                'total_requests': self.total_requests,
                'successful_generations': self.successful_generations,
                'failed_generations': self.failed_generations,
                'credit_exhausted_generations': self.credit_exhausted_generations,
                'success_rate_percent': round(self.success_rate, 2),
                'total_credits_used': self.total_credits_used
            },
            'generated_images': [
                {
                    'image_id': img.image_id,
                    'filename': img.filename,
                    'story_title': img.story_title,
                    'provider': img.provider.value,
                    'file_size_mb': round(img.file_size_bytes / (1024 * 1024), 2),
                    'dimensions': img.dimensions
                }
                for img in self.metadata
            ],
            'configuration': self.session_config
        }
    
    def _calculate_session_duration(self) -> Optional[str]:
        """Calculate session duration if results are available"""
        if not self.results:
            return None
        
        completed_results = [r for r in self.results if r.completed_at]
        if not completed_results:
            return None
        
        start_time = datetime.fromisoformat(self.created_at)
        end_time = max(datetime.fromisoformat(r.completed_at) for r in completed_results)
        duration = end_time - start_time
        
        return str(duration)


class ImageQualityValidator:
    """Validates generated images meet quality standards"""
    
    def __init__(self):
        self.min_file_size = 50 * 1024  # 50KB minimum
        self.max_file_size = 10 * 1024 * 1024  # 10MB maximum
        self.expected_aspect_ratio = (9, 16)  # Instagram Stories
        self.aspect_ratio_tolerance = 0.05  # 5% tolerance
    
    def validate_image_metadata(self, metadata: ImageMetadata) -> Dict[str, Any]:
        """Validate image metadata and return quality metrics"""
        
        quality_metrics = {
            'is_valid': True,
            'validation_errors': [],
            'warnings': [],
            'quality_score': 100.0
        }
        
        # Validate file size
        if metadata.file_size_bytes < self.min_file_size:
            quality_metrics['validation_errors'].append(
                f"File size too small: {metadata.file_size_bytes} bytes"
            )
            quality_metrics['is_valid'] = False
            quality_metrics['quality_score'] -= 30
        
        if metadata.file_size_bytes > self.max_file_size:
            quality_metrics['warnings'].append(
                f"File size very large: {metadata.file_size_bytes} bytes"
            )
            quality_metrics['quality_score'] -= 10
        
        # Validate dimensions and aspect ratio
        if metadata.dimensions:
            width = metadata.dimensions.get('width', 0)
            height = metadata.dimensions.get('height', 0)
            
            if width > 0 and height > 0:
                actual_ratio = width / height
                expected_ratio = self.expected_aspect_ratio[0] / self.expected_aspect_ratio[1]
                ratio_difference = abs(actual_ratio - expected_ratio) / expected_ratio
                
                if ratio_difference > self.aspect_ratio_tolerance:
                    quality_metrics['warnings'].append(
                        f"Aspect ratio deviation: {actual_ratio:.3f} vs expected {expected_ratio:.3f}"
                    )
                    quality_metrics['quality_score'] -= 15
                
                # Check minimum resolution for Instagram Stories
                min_width, min_height = 1080, 1920
                if width < min_width or height < min_height:
                    quality_metrics['warnings'].append(
                        f"Resolution below recommended: {width}x{height} vs {min_width}x{min_height}"
                    )
                    quality_metrics['quality_score'] -= 10
        
        # Validate file format
        if metadata.format.lower() not in ['png', 'jpg', 'jpeg']:
            quality_metrics['warnings'].append(
                f"Unusual file format: {metadata.format}"
            )
            quality_metrics['quality_score'] -= 5
        
        return quality_metrics
    
    def validate_prompt_compliance(self, prompt_text: str) -> Dict[str, Any]:
        """Validate prompt compliance with Saul Bass standards"""
        
        compliance_metrics = {
            'is_compliant': True,
            'compliance_errors': [],
            'compliance_score': 100.0
        }
        
        prompt_lower = prompt_text.lower()
        
        # Required elements for Saul Bass style
        required_elements = [
            ("9:16 aspect ratio", "aspect ratio specification"),
            ("saul bass", "saul bass style reference"),
            ("geometric", "geometric design elements"),
            ("editorial", "editorial design approach"),
            ("instagram stories", "format specification"),
            ("no gradients", "gradient prohibition"),
            ("flat vector", "flat design requirement"),
            ("minimal color palette", "color palette restriction")
        ]
        
        for element, description in required_elements:
            if element not in prompt_lower:
                compliance_metrics['compliance_errors'].append(
                    f"Missing {description}: '{element}'"
                )
                compliance_metrics['compliance_score'] -= 12.5
        
        # Check for prohibited elements
        prohibited_elements = [
            ("3d", "3D effects prohibition"),
            ("photographic", "photographic elements prohibition"),
            ("realistic", "realistic rendering prohibition")
        ]
        
        for element, description in prohibited_elements:
            if element in prompt_lower:
                compliance_metrics['compliance_errors'].append(
                    f"Contains prohibited element: {description}"
                )
                compliance_metrics['compliance_score'] -= 10
        
        # Set compliance status
        compliance_metrics['is_compliant'] = len(compliance_metrics['compliance_errors']) == 0
        
        return compliance_metrics


class GenerationSessionManager:
    """Manages image generation sessions"""
    
    def __init__(self):
        self.current_session: Optional[GenerationSession] = None
        self.quality_validator = ImageQualityValidator()
    
    def create_session(self, session_name: str, config: Dict[str, Any] = None) -> GenerationSession:
        """Create new generation session"""
        
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self.current_session = GenerationSession(
            session_id=session_id,
            session_name=session_name,
            created_at=datetime.now().isoformat(),
            session_config=config or {}
        )
        
        return self.current_session
    
    def add_generation_request(self, story_id: str, story_title: str, 
                              prompt_text: str, provider: ImageProvider,
                              parameters: Dict[str, Any] = None) -> GenerationRequest:
        """Add generation request to current session"""
        
        if not self.current_session:
            raise ValueError("No active session. Create session first.")
        
        request = GenerationRequest(
            request_id=str(uuid.uuid4()),
            story_id=story_id,
            story_title=story_title,
            prompt_text=prompt_text,
            provider=provider,
            parameters=parameters or {}
        )
        
        self.current_session.add_request(request)
        return request
    
    def record_generation_result(self, result: GenerationResult, 
                                additional_metadata: Dict[str, Any] = None) -> Optional[ImageMetadata]:
        """Record generation result and create metadata if successful"""
        
        if not self.current_session:
            raise ValueError("No active session.")
        
        self.current_session.add_result(result)
        
        # Create image metadata for successful generations
        if result.is_successful and additional_metadata:
            metadata = ImageMetadata.from_generation_result(result, additional_metadata)
            
            # Validate image quality
            quality_metrics = self.quality_validator.validate_image_metadata(metadata)
            metadata.quality_metrics = quality_metrics
            
            # Validate prompt compliance
            prompt_compliance = self.quality_validator.validate_prompt_compliance(
                additional_metadata.get('prompt_text', '')
            )
            metadata.quality_metrics['prompt_compliance'] = prompt_compliance
            
            self.current_session.add_metadata(metadata)
            return metadata
        
        return None
    
    def get_current_session(self) -> Optional[GenerationSession]:
        """Get current active session"""
        return self.current_session
    
    def finalize_session(self) -> Dict[str, Any]:
        """Finalize current session and return summary"""
        
        if not self.current_session:
            raise ValueError("No active session to finalize.")
        
        summary = self.current_session.get_session_summary()
        
        # Add quality analysis
        if self.current_session.metadata:
            quality_analysis = self._analyze_session_quality()
            summary['quality_analysis'] = quality_analysis
        
        return summary
    
    def _analyze_session_quality(self) -> Dict[str, Any]:
        """Analyze overall quality of session images"""
        
        if not self.current_session or not self.current_session.metadata:
            return {}
        
        quality_scores = []
        compliance_scores = []
        total_errors = 0
        total_warnings = 0
        
        for metadata in self.current_session.metadata:
            if metadata.quality_metrics:
                quality_scores.append(metadata.quality_metrics.get('quality_score', 0))
                total_errors += len(metadata.quality_metrics.get('validation_errors', []))
                total_warnings += len(metadata.quality_metrics.get('warnings', []))
                
                prompt_compliance = metadata.quality_metrics.get('prompt_compliance', {})
                compliance_scores.append(prompt_compliance.get('compliance_score', 0))
        
        return {
            'average_quality_score': round(sum(quality_scores) / len(quality_scores), 2) if quality_scores else 0,
            'average_compliance_score': round(sum(compliance_scores) / len(compliance_scores), 2) if compliance_scores else 0,
            'total_validation_errors': total_errors,
            'total_warnings': total_warnings,
            'images_analyzed': len(self.current_session.metadata)
        }
