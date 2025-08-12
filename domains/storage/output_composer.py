"""
📦 OUTPUT COMPOSER SERVICE
==========================

Service for composing and organizing final outputs with story-based folder structure.
Integrates all pipeline results into clean, organized deliverables.

Author: AI Assistant for Novatide Labs
"""

import time
import json
from pathlib import Path
from typing import Dict, Any
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent
from domains.storage.story_folder_organizer import StoryFolderOrganizer


class OutputComposerService:
    """Service for composing final outputs with organized folder structure."""
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        self.config = config
        self.logger = logger
        self.folder_organizer = StoryFolderOrganizer()
        print("📦 Output Composer Service initialized with story folder organization")
    
    async def compose_outputs(self,
                            story_file: Path,
                            analysis_data: Dict[str, Any],
                            prompt_data: Dict[str, Any],
                            validation_data: Dict[str, Any],
                            generation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Compose final outputs with organized folder structure."""
        
        start_time = time.time()
        story_name = analysis_data.get("story_name", story_file.stem)
        
        try:
            print(f"📦 Composing outputs for: {story_name}")
            
            # Create story-specific folder
            story_folder = self.folder_organizer.create_story_folder(story_name, story_file)
            print(f"📁 Created story folder: {story_folder.name}")
            
            # Organize generated images
            generated_images = generation_data.get("generated_images", [])
            if generated_images:
                organization_result = self.folder_organizer.organize_generated_images(
                    story_folder, generated_images, story_name
                )
                print(f"🖼️ Organized {organization_result['total_organized']} images")
            else:
                organization_result = {"organized_images": [], "total_organized": 0}
            
            # Prepare story data
            story_content = ""
            if story_file.exists():
                story_content = story_file.read_text(encoding='utf-8')
            
            story_data = {
                "story_name": story_name,
                "story_file": str(story_file),
                "content": story_content
            }
            
            # Save comprehensive metadata
            self.folder_organizer.save_story_metadata(
                story_folder=story_folder,
                story_data=story_data,
                analysis_data=analysis_data,
                prompt_data=prompt_data,
                validation_data=validation_data,
                generation_data=generation_data
            )
            
            execution_time = time.time() - start_time
            
            # Create composition summary
            composition_summary = {
                "story_folder": str(story_folder),
                "story_name": story_name,
                "images_organized": organization_result["total_organized"],
                "files_created": self._count_files_in_folder(story_folder),
                "folder_size_mb": self._calculate_folder_size(story_folder),
                "composition_time": execution_time,
                "pipeline_summary": {
                    "analysis_success": analysis_data.get("success", False),
                    "prompts_generated": len(prompt_data.get("generated_prompts", [])),
                    "validation_score": validation_data.get("average_score", 0),
                    "images_generated": len(generation_data.get("generated_images", [])),
                    "methodology_used": prompt_data.get("methodology", "Standard")
                }
            }
            
            result = {
                "success": True,
                "data": composition_summary
            }
            
            # Log composition results
            self.logger.log_agent_interaction(
                "OutputComposer",
                "compose_outputs",
                {
                    "story_name": story_name,
                    "images_to_organize": len(generated_images)
                },
                composition_summary,
                execution_time,
                story_name
            )
            
            # Print completion summary
            print(f"✅ Output composition completed!")
            print(f"📁 Story folder: {story_folder.name}")
            print(f"🖼️ Images organized: {composition_summary['images_organized']}")
            print(f"📄 Files created: {composition_summary['files_created']}")
            print(f"💾 Folder size: {composition_summary['folder_size_mb']:.1f} MB")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Output composition failed: {str(e)}"
            
            self.logger.log_error("OutputComposer", error_msg, "", story_name)
            
            return {
                "success": False,
                "error": error_msg,
                "execution_time": execution_time
            }
    
    def _count_files_in_folder(self, folder: Path) -> int:
        """Count total files in folder and subfolders."""
        return sum(1 for _ in folder.rglob('*') if _.is_file())
    
    def _calculate_folder_size(self, folder: Path) -> float:
        """Calculate total folder size in MB."""
        total_size = sum(f.stat().st_size for f in folder.rglob('*') if f.is_file())
        return total_size / (1024 * 1024)  # Convert to MB
    
    def get_output_summary(self) -> Dict[str, Any]:
        """Get summary of all generated outputs."""
        story_folders = self.folder_organizer.get_story_folders()
        
        total_images = sum(folder.get("images_generated", 0) for folder in story_folders)
        total_stories = len(story_folders)
        
        return {
            "total_stories_processed": total_stories,
            "total_images_generated": total_images,
            "story_folders": story_folders,
            "last_processed": story_folders[0].get("processed_at") if story_folders else None
        }
    
    def cleanup_outputs(self) -> Dict[str, Any]:
        """Clean up empty folders and organize outputs."""
        cleaned_folders = self.folder_organizer.cleanup_empty_folders()
        
        return {
            "empty_folders_cleaned": cleaned_folders,
            "output_directory": str(self.folder_organizer.base_output_dir)
        }