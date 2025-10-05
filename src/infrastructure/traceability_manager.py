"""
Traceability Manager
===================

Advanced traceability system for organizing generated images and their metadata
into structured folders with complete JSON documentation for full traceability.
"""

import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
import logging

from ..domain.entities.visual_concept import VisualConcept


logger = logging.getLogger(__name__)


class TraceabilityManager:
    """
    Advanced traceability manager for organizing generated content with complete
    documentation and folder structure for maximum traceability.
    """
    
    def __init__(self, base_output_directory: Path):
        self.base_output_directory = Path(base_output_directory)
        self.sessions_directory = self.base_output_directory / "sessions"
        self.examples_directory = self.base_output_directory / "examples"
        
        # Ensure directories exist
        self.sessions_directory.mkdir(parents=True, exist_ok=True)
        self.examples_directory.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Traceability Manager initialized with base directory: {self.base_output_directory}")
    
    def create_session_folder(self, session_id: str, story_title: str) -> Path:
        """
        Create a dedicated session folder with proper naming and structure.
        
        Args:
            session_id: Unique session identifier
            story_title: Title of the processed story
            
        Returns:
            Path to the created session folder
        """
        
        # Create safe folder name
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_title = self._sanitize_filename(story_title)
        
        folder_name = f"{timestamp}_{session_id[:8]}_{safe_title}"
        session_folder = self.sessions_directory / folder_name
        
        # Create folder structure
        session_folder.mkdir(parents=True, exist_ok=True)
        (session_folder / "images").mkdir(exist_ok=True)
        (session_folder / "prompts").mkdir(exist_ok=True)
        (session_folder / "metadata").mkdir(exist_ok=True)
        
        logger.info(f"Created session folder: {session_folder}")
        
        return session_folder
    
    def create_example_folder(self, example_name: str, metaphor_type: str) -> Path:
        """
        Create a dedicated example folder for structured prompt examples.
        
        Args:
            example_name: Name of the example
            metaphor_type: Type of metaphor used
            
        Returns:
            Path to the created example folder
        """
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = self._sanitize_filename(example_name)
        
        folder_name = f"{timestamp}_{metaphor_type}_{safe_name}"
        example_folder = self.examples_directory / folder_name
        
        # Create folder structure
        example_folder.mkdir(parents=True, exist_ok=True)
        (example_folder / "images").mkdir(exist_ok=True)
        (example_folder / "prompts").mkdir(exist_ok=True)
        (example_folder / "metadata").mkdir(exist_ok=True)
        
        logger.info(f"Created example folder: {example_folder}")
        
        return example_folder
    
    def save_complete_traceability_data(
        self,
        session_folder: Path,
        visual_concept: VisualConcept,
        generated_images: Dict[str, List[str]],
        processing_results: Dict[str, Any],
        story_content: Optional[str] = None
    ) -> Dict[str, Path]:
        """
        Save complete traceability data with full documentation.
        
        Args:
            session_folder: Path to the session folder
            visual_concept: The generated visual concept
            generated_images: Dictionary of provider -> image paths
            processing_results: Complete processing results
            story_content: Optional story content for reference
            
        Returns:
            Dictionary of saved file paths
        """
        
        saved_files = {}
        
        # 1. Save Visual Concept JSON
        concept_data = {
            "visual_concept": visual_concept.to_dict(),
            "structured_prompt": visual_concept.generate_structured_prompt(),
            "generation_timestamp": datetime.now().isoformat(),
            "concept_summary": {
                "title": visual_concept.title,
                "metaphor": visual_concept.conceptual_metaphor.value,
                "style": visual_concept.visual_style.value,
                "rhetorical_devices": [device.value for device in visual_concept.rhetorical_devices],
                "color_palette": visual_concept.color_palette.to_dict()
            }
        }
        
        concept_file = session_folder / "metadata" / "visual_concept.json"
        with open(concept_file, 'w', encoding='utf-8') as f:
            json.dump(concept_data, f, indent=2, ensure_ascii=False)
        saved_files["visual_concept"] = concept_file
        
        # 2. Save Provider-Specific Prompts
        for provider in ["reve_ai", "midjourney"]:
            if provider in generated_images and generated_images[provider]:
                prompt_data = self._generate_provider_prompt(visual_concept, provider)
                
                prompt_file = session_folder / "prompts" / f"{provider}_prompt.json"
                with open(prompt_file, 'w', encoding='utf-8') as f:
                    json.dump(prompt_data, f, indent=2, ensure_ascii=False)
                saved_files[f"{provider}_prompt"] = prompt_file
        
        # 3. Save Processing Results
        results_file = session_folder / "metadata" / "processing_results.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(processing_results, f, indent=2, ensure_ascii=False)
        saved_files["processing_results"] = results_file
        
        # 4. Save Story Content (if provided)
        if story_content:
            story_file = session_folder / "metadata" / "story_content.txt"
            with open(story_file, 'w', encoding='utf-8') as f:
                f.write(story_content)
            saved_files["story_content"] = story_file
        
        # 5. Copy and organize generated images
        organized_images = self._organize_generated_images(session_folder, generated_images)
        saved_files.update(organized_images)
        
        # 6. Create comprehensive README
        readme_file = self._create_session_readme(session_folder, visual_concept, processing_results)
        saved_files["readme"] = readme_file
        
        logger.info(f"Saved complete traceability data to: {session_folder}")
        
        return saved_files
    
    def _generate_provider_prompt(self, visual_concept: VisualConcept, provider: str) -> Dict[str, Any]:
        """Generate provider-specific prompt data"""
        
        structured_data = visual_concept.generate_structured_prompt()
        
        if provider == "reve_ai":
            return {
                "provider": "REVE AI",
                "api_endpoint": "https://api.reve.com/v1/image/create",
                "prompt": structured_data["final_prompt"],
                "parameters": {
                    "aspect_ratio": visual_concept.composition.aspect_ratio,
                    "version": "latest"
                },
                "request_format": {
                    "prompt": structured_data["final_prompt"],
                    "aspect_ratio": visual_concept.composition.aspect_ratio,
                    "version": "latest"
                },
                "structured_data": structured_data
            }
        
        elif provider == "midjourney":
            # Generate Midjourney-optimized prompt
            midjourney_prompt = self._optimize_for_midjourney(structured_data["final_prompt"], visual_concept)
            
            return {
                "provider": "Midjourney via Discord",
                "discord_command": f"/imagine prompt: {midjourney_prompt}",
                "base_prompt": structured_data["final_prompt"],
                "midjourney_optimized": midjourney_prompt,
                "parameters": {
                    "aspect_ratio": f"--ar {visual_concept.composition.aspect_ratio}",
                    "style": "--style raw",
                    "stylize": "--stylize 200",
                    "quality": "--q 2",
                    "version": "--v 6.1"
                },
                "structured_data": structured_data
            }
        
        return {}
    
    def _optimize_for_midjourney(self, base_prompt: str, visual_concept: VisualConcept) -> str:
        """Optimize prompt for Midjourney with proper parameters"""
        
        # Add Midjourney parameters
        params = [
            f"--ar {visual_concept.composition.aspect_ratio}",
            "--style raw",
            "--stylize 200",
            "--q 2",
            "--v 6.1"
        ]
        
        return f"{base_prompt} {' '.join(params)}"
    
    def _organize_generated_images(self, session_folder: Path, generated_images: Dict[str, List[str]]) -> Dict[str, Path]:
        """Organize generated images into provider-specific folders"""
        
        organized_files = {}
        
        for provider, image_paths in generated_images.items():
            if not image_paths:
                continue
            
            provider_folder = session_folder / "images" / provider
            provider_folder.mkdir(exist_ok=True)
            
            for i, image_path in enumerate(image_paths, 1):
                if Path(image_path).exists():
                    # Create descriptive filename
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    extension = Path(image_path).suffix
                    new_filename = f"{provider}_image_{i:02d}_{timestamp}{extension}"
                    
                    # Copy image to organized location
                    new_path = provider_folder / new_filename
                    shutil.copy2(image_path, new_path)
                    
                    organized_files[f"{provider}_image_{i}"] = new_path
                    
                    logger.info(f"Organized image: {new_path}")
        
        return organized_files
    
    def _create_session_readme(
        self, 
        session_folder: Path, 
        visual_concept: VisualConcept, 
        processing_results: Dict[str, Any]
    ) -> Path:
        """Create comprehensive README for the session"""
        
        readme_content = f"""# Image Generation Session

## Overview
- **Session ID**: {visual_concept.id}
- **Story Title**: {visual_concept.title}
- **Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Processing Time**: {processing_results.get('processing_summary', {}).get('processing_time_seconds', 'N/A')} seconds

## Visual Concept
- **Metaphor**: {visual_concept.conceptual_metaphor.value}
- **Style**: {visual_concept.visual_style.value}
- **Narrative Objective**: {visual_concept.narrative_objective}

## Rhetorical Devices
{chr(10).join(f'- {device.value.replace("_", " ").title()}' for device in visual_concept.rhetorical_devices)}

## Color Palette
- **Background**: {visual_concept.color_palette.background}
- **Primary Dark**: {visual_concept.color_palette.primary_dark}
- **Secondary Dark**: {visual_concept.color_palette.secondary_dark}
- **Accent Color**: {visual_concept.color_palette.accent_color}
- **Highlight Color**: {visual_concept.color_palette.highlight_color or 'N/A'}

## Generated Images
{self._format_image_summary(processing_results.get('generated_images', {}))}

## Folder Structure
```
{session_folder.name}/
├── images/           # Generated images organized by provider
├── prompts/          # Provider-specific prompts and parameters
├── metadata/         # Complete processing data and visual concept
└── README.md         # This file
```

## Files Description
- **visual_concept.json**: Complete visual concept entity and structured prompt data
- **processing_results.json**: Full processing results and timing information
- **story_content.txt**: Original story content (if available)
- **[provider]_prompt.json**: Provider-specific prompt and parameters

## Usage
This session folder contains complete traceability data for reproducing the image generation process. All prompts, parameters, and metadata are preserved for future reference and analysis.
"""
        
        readme_file = session_folder / "README.md"
        with open(readme_file, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        return readme_file
    
    def _format_image_summary(self, generated_images: Dict[str, List[str]]) -> str:
        """Format image summary for README"""
        
        if not generated_images:
            return "- No images generated"
        
        summary_lines = []
        for provider, images in generated_images.items():
            count = len(images) if images else 0
            summary_lines.append(f"- **{provider.upper()}**: {count} image(s)")
        
        return '\n'.join(summary_lines)
    
    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for safe filesystem usage"""
        
        # Remove or replace problematic characters
        safe_chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"
        sanitized = ''.join(c if c in safe_chars else '_' for c in filename)
        
        # Limit length and remove multiple underscores
        sanitized = sanitized[:50]
        while '__' in sanitized:
            sanitized = sanitized.replace('__', '_')
        
        return sanitized.strip('_')
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get summary of all sessions"""
        
        sessions = []
        
        if self.sessions_directory.exists():
            for session_folder in self.sessions_directory.iterdir():
                if session_folder.is_dir():
                    readme_file = session_folder / "README.md"
                    metadata_file = session_folder / "metadata" / "processing_results.json"
                    
                    session_info = {
                        "folder_name": session_folder.name,
                        "path": str(session_folder),
                        "has_readme": readme_file.exists(),
                        "has_metadata": metadata_file.exists(),
                        "created": session_folder.stat().st_ctime if session_folder.exists() else None
                    }
                    
                    # Try to load basic info from metadata
                    if metadata_file.exists():
                        try:
                            with open(metadata_file, 'r') as f:
                                metadata = json.load(f)
                                session_info.update({
                                    "story_title": metadata.get('visual_concept', {}).get('title', 'Unknown'),
                                    "processing_time": metadata.get('processing_summary', {}).get('processing_time_seconds', 0),
                                    "images_generated": metadata.get('processing_summary', {}).get('total_images_generated', 0)
                                })
                        except Exception as e:
                            logger.warning(f"Could not load metadata for {session_folder.name}: {e}")
                    
                    sessions.append(session_info)
        
        return {
            "total_sessions": len(sessions),
            "sessions_directory": str(self.sessions_directory),
            "examples_directory": str(self.examples_directory),
            "sessions": sorted(sessions, key=lambda x: x.get('created', 0), reverse=True)
        }




