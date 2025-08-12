"""
📁 STORY FOLDER ORGANIZER
=========================

Service for organizing generated images into story-specific folders.
Implements clean folder structure for better identification and management.

Author: AI Assistant for Novatide Labs
"""

import os
import shutil
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import json


class StoryFolderOrganizer:
    """Service for organizing images by story with clean folder structure."""
    
    def __init__(self, base_output_dir: str = "data/outputs"):
        self.base_output_dir = Path(base_output_dir)
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        
    def create_story_folder(self, story_name: str, story_file: Path = None) -> Path:
        """Create organized folder structure for a story."""
        
        # Clean story name for folder
        clean_name = self._clean_story_name(story_name)
        
        # Create timestamped folder
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        story_folder = self.base_output_dir / f"{clean_name}_{timestamp}"
        
        # Create folder structure
        story_folder.mkdir(parents=True, exist_ok=True)
        (story_folder / "images").mkdir(exist_ok=True)
        (story_folder / "prompts").mkdir(exist_ok=True)
        (story_folder / "analysis").mkdir(exist_ok=True)
        
        # Copy original story file if provided
        if story_file and story_file.exists():
            shutil.copy2(story_file, story_folder / "original_story.txt")
        
        return story_folder
    
    def organize_generated_images(self, 
                                story_folder: Path,
                                generated_images: List[Dict[str, Any]],
                                story_name: str) -> Dict[str, Any]:
        """Move and organize generated images into story folder."""
        
        organized_images = []
        images_folder = story_folder / "images"
        
        for i, image_data in enumerate(generated_images):
            original_path = Path(image_data.get("image_path", ""))
            
            if not original_path.exists():
                continue
                
            # Create new filename with better naming
            prompt_index = image_data.get("prompt_index", i)
            image_id = image_data.get("image_id", f"img_{i+1}")
            extension = original_path.suffix
            
            new_filename = f"{self._clean_story_name(story_name)}_prompt_{prompt_index+1}_{image_id}{extension}"
            new_path = images_folder / new_filename
            
            try:
                # Move image to organized location
                shutil.move(str(original_path), str(new_path))
                
                # Update image data with new path
                organized_image = image_data.copy()
                organized_image["organized_path"] = str(new_path)
                organized_image["organized_filename"] = new_filename
                organized_images.append(organized_image)
                
            except Exception as e:
                print(f"⚠️ Failed to move image {original_path}: {e}")
                # Keep original data if move fails
                organized_images.append(image_data)
        
        return {
            "organized_images": organized_images,
            "images_folder": str(images_folder),
            "total_organized": len(organized_images)
        }
    
    def save_story_metadata(self,
                           story_folder: Path,
                           story_data: Dict[str, Any],
                           analysis_data: Dict[str, Any],
                           prompt_data: Dict[str, Any],
                           validation_data: Dict[str, Any],
                           generation_data: Dict[str, Any]) -> None:
        """Save comprehensive story metadata and results."""
        
        # Save analysis data
        analysis_file = story_folder / "analysis" / "story_analysis.json"
        with open(analysis_file, 'w') as f:
            json.dump(analysis_data, f, indent=2)
        
        # Save prompt data
        prompts_file = story_folder / "prompts" / "generated_prompts.json"
        with open(prompts_file, 'w') as f:
            json.dump(prompt_data, f, indent=2)
        
        # Save validation data
        validation_file = story_folder / "prompts" / "validation_results.json"
        with open(validation_file, 'w') as f:
            json.dump(validation_data, f, indent=2)
        
        # Save generation results
        generation_file = story_folder / "images" / "generation_results.json"
        with open(generation_file, 'w') as f:
            json.dump(generation_data, f, indent=2)
        
        # Create comprehensive summary
        summary = {
            "story_info": {
                "name": story_data.get("story_name", "unknown"),
                "processed_at": datetime.now().isoformat(),
                "story_length": len(story_data.get("content", "")),
                "word_count": len(story_data.get("content", "").split())
            },
            "pipeline_results": {
                "analysis_success": analysis_data.get("success", False),
                "prompts_generated": len(prompt_data.get("generated_prompts", [])),
                "validation_score": validation_data.get("average_score", 0),
                "images_generated": len(generation_data.get("generated_images", [])),
                "total_execution_time": (
                    analysis_data.get("analysis_time", 0) +
                    prompt_data.get("design_time", 0) +
                    validation_data.get("validation_time", 0) +
                    generation_data.get("generation_time", 0)
                )
            },
            "folder_structure": {
                "story_folder": str(story_folder),
                "images_folder": str(story_folder / "images"),
                "prompts_folder": str(story_folder / "prompts"),
                "analysis_folder": str(story_folder / "analysis")
            }
        }
        
        summary_file = story_folder / "story_summary.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        # Create human-readable summary
        readme_content = f"""# {story_data.get('story_name', 'Unknown Story')} - Generated Images

## Story Information
- **Processed**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Word Count**: {len(story_data.get('content', '').split())} words
- **Visual Complexity**: {analysis_data.get('visual_complexity', 'Unknown')}

## Generation Results
- **Prompts Generated**: {len(prompt_data.get('generated_prompts', []))}
- **Images Generated**: {len(generation_data.get('generated_images', []))}
- **Average Validation Score**: {validation_data.get('average_score', 0):.1f}/100
- **Total Processing Time**: {summary['pipeline_results']['total_execution_time']:.1f}s

## Folder Structure
```
{story_folder.name}/
├── original_story.txt          # Original story content
├── story_summary.json          # This summary in JSON format
├── images/                     # Generated images
│   ├── generation_results.json
│   └── *.png                   # Individual generated images
├── prompts/                    # Prompt generation data
│   ├── generated_prompts.json
│   └── validation_results.json
└── analysis/                   # Story analysis data
    └── story_analysis.json
```

## Notes
Generated using Novatide Enhanced Visual Generation Pipeline with:
- {'Two-Shot Prompting Method' if prompt_data.get('methodology') == 'Two-Shot Prompting' else 'Visual Hooks Templates'}
- Advanced Brand Validation Engine
- Story-based folder organization
"""
        
        readme_file = story_folder / "README.md"
        readme_file.write_text(readme_content)
    
    def _clean_story_name(self, story_name: str) -> str:
        """Clean story name for use in file/folder names."""
        import re
        
        # Remove file extensions
        clean_name = story_name.replace('.txt', '').replace('.md', '')
        
        # Remove leading numbers and dashes (e.g., "1 - Story Title" -> "Story Title")
        clean_name = re.sub(r'^\d+\s*-\s*', '', clean_name)
        
        # Replace spaces and special characters with underscores
        clean_name = re.sub(r'[^\w\s-]', '', clean_name)
        clean_name = re.sub(r'[-\s]+', '_', clean_name)
        
        # Limit length and clean up
        clean_name = clean_name[:50].strip('_')
        
        return clean_name or "unknown_story"
    
    def cleanup_empty_folders(self) -> int:
        """Clean up empty folders in the output directory."""
        cleaned = 0
        
        for folder in self.base_output_dir.rglob('*'):
            if folder.is_dir():
                try:
                    # Check if folder is empty
                    if not any(folder.iterdir()):
                        folder.rmdir()
                        cleaned += 1
                except OSError:
                    pass  # Folder not empty or other error
        
        return cleaned
    
    def get_story_folders(self) -> List[Dict[str, Any]]:
        """Get list of all story folders with metadata."""
        story_folders = []
        
        for folder in self.base_output_dir.iterdir():
            if folder.is_dir():
                summary_file = folder / "story_summary.json"
                if summary_file.exists():
                    try:
                        with open(summary_file, 'r') as f:
                            summary = json.load(f)
                        
                        story_folders.append({
                            "folder_name": folder.name,
                            "folder_path": str(folder),
                            "story_name": summary.get("story_info", {}).get("name", "Unknown"),
                            "processed_at": summary.get("story_info", {}).get("processed_at"),
                            "images_generated": summary.get("pipeline_results", {}).get("images_generated", 0)
                        })
                    except Exception as e:
                        print(f"⚠️ Error reading summary for {folder.name}: {e}")
        
        return sorted(story_folders, key=lambda x: x.get("processed_at", ""), reverse=True)