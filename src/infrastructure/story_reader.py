"""
Story Reading Infrastructure
============================

Infrastructure for reading and parsing story files from the filesystem.
Supports various file formats and provides consistent story entity creation.
"""

import logging
from pathlib import Path
from typing import List, Optional
import re

from ..core.entities import Story, StoryStatus


logger = logging.getLogger(__name__)


class StoryReader:
    """
    Infrastructure service for reading story files.
    
    Handles file I/O operations and converts raw file content
    into properly structured Story entities.
    """
    
    def __init__(self):
        self.supported_extensions = {'.txt', '.md'}
    
    def read_all_stories(self, stories_directory: Path) -> List[Story]:
        """Read all story files from a directory"""
        if not stories_directory.exists():
            raise FileNotFoundError(f"Stories directory not found: {stories_directory}")
        
        stories = []
        story_files = []
        
        # Find all supported story files
        for ext in self.supported_extensions:
            story_files.extend(stories_directory.glob(f"*{ext}"))
        
        # Sort files for consistent processing order
        story_files.sort()
        
        logger.info(f"Found {len(story_files)} story files in {stories_directory}")
        
        for file_path in story_files:
            try:
                story = self.read_single_story(file_path)
                stories.append(story)
                logger.debug(f"Successfully read story: {story.title}")
            except Exception as e:
                logger.error(f"Failed to read story file {file_path}: {str(e)}")
                continue
        
        logger.info(f"Successfully loaded {len(stories)} stories")
        return stories
    
    def read_single_story(self, file_path: Path) -> Story:
        """Read a single story file and create Story entity"""
        if not file_path.exists():
            raise FileNotFoundError(f"Story file not found: {file_path}")
        
        if file_path.suffix not in self.supported_extensions:
            raise ValueError(f"Unsupported file extension: {file_path.suffix}")
        
        try:
            # Read file content
            content = file_path.read_text(encoding='utf-8')
            
            # Extract title from filename
            title = self._extract_title_from_filename(file_path.name)
            
            # Clean and validate content
            content = self._clean_content(content)
            
            if not content.strip():
                raise ValueError(f"Story file is empty: {file_path}")
            
            # Create Story entity
            story = Story(
                title=title,
                content=content,
                source_file=str(file_path),
                status=StoryStatus.PENDING
            )
            
            return story
            
        except Exception as e:
            logger.error(f"Error reading story file {file_path}: {str(e)}")
            raise
    
    def _extract_title_from_filename(self, filename: str) -> str:
        """Extract clean title from filename"""
        # Remove file extension
        title = Path(filename).stem
        
        # Remove leading numbers and separators (e.g., "1 - Title" -> "Title")
        title = re.sub(r'^\d+\s*-\s*', '', title)
        
        # Replace underscores with spaces
        title = title.replace('_', ' ')
        
        # Clean up multiple spaces
        title = re.sub(r'\s+', ' ', title).strip()
        
        return title
    
    def _clean_content(self, content: str) -> str:
        """Clean and normalize story content"""
        # Remove excessive whitespace
        content = re.sub(r'\n\s*\n\s*\n', '\n\n', content)
        content = re.sub(r'[ \t]+', ' ', content)
        
        # Remove any BOM or special characters at the beginning
        content = content.lstrip('\ufeff\r\n ')
        
        return content.strip()
    
    def get_story_preview(self, file_path: Path, max_chars: int = 200) -> str:
        """Get a preview of story content without fully loading it"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read(max_chars + 100)  # Read a bit more for better truncation
            
            if len(content) > max_chars:
                content = content[:max_chars] + "..."
            
            return self._clean_content(content)
            
        except Exception as e:
            logger.error(f"Failed to get preview for {file_path}: {str(e)}")
            return f"Error reading file: {str(e)}"
    
    def validate_story_file(self, file_path: Path) -> bool:
        """Validate if a file can be processed as a story"""
        try:
            if not file_path.exists():
                return False
            
            if file_path.suffix not in self.supported_extensions:
                return False
            
            # Check if file is readable and not empty
            content = file_path.read_text(encoding='utf-8')
            if not content.strip():
                return False
            
            # Check minimum content length (at least 50 characters)
            if len(content.strip()) < 50:
                logger.warning(f"Story file too short: {file_path}")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating story file {file_path}: {str(e)}")
            return False
    
    def get_available_stories_summary(self, stories_directory: Path) -> dict:
        """Get summary information about available stories"""
        if not stories_directory.exists():
            return {"error": f"Directory not found: {stories_directory}", "stories": []}
        
        story_files = []
        for ext in self.supported_extensions:
            story_files.extend(stories_directory.glob(f"*{ext}"))
        
        stories_info = []
        valid_count = 0
        
        for file_path in sorted(story_files):
            is_valid = self.validate_story_file(file_path)
            if is_valid:
                valid_count += 1
            
            stories_info.append({
                "filename": file_path.name,
                "title": self._extract_title_from_filename(file_path.name),
                "size_bytes": file_path.stat().st_size,
                "is_valid": is_valid,
                "preview": self.get_story_preview(file_path, 100) if is_valid else "Invalid file"
            })
        
        return {
            "directory": str(stories_directory),
            "total_files": len(story_files),
            "valid_stories": valid_count,
            "invalid_stories": len(story_files) - valid_count,
            "stories": stories_info
        }

