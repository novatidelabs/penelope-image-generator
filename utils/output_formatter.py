#!/usr/bin/env python3
"""
📊 OUTPUT FORMATTER UTILITY
===========================

Utility for generating consistent JSON outputs with agent responses 
and image links across all pipeline implementations.

Author: AI Assistant for Novatide Labs
Version: 1.0.0
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional


class PipelineOutputFormatter:
    """Generates consistent JSON outputs for all pipeline implementations."""
    
    def __init__(self, pipeline_name: str):
        """Initialize formatter with pipeline name."""
        self.pipeline_name = pipeline_name
        self.timestamp = int(time.time())
        self.session_start = datetime.now().isoformat()
    
    def generate_agent_responses_json(
        self,
        story_title: str,
        agent_responses: Dict[str, Any],
        image_paths: List[str] = None,
        generation_result: Any = None,
        additional_data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate standardized agent responses JSON.
        
        Args:
            story_title: Title of the processed story
            agent_responses: Responses from all agents in the pipeline
            image_paths: List of generated image file paths
            generation_result: Result object from image generation
            additional_data: Any additional pipeline-specific data
            
        Returns:
            Dict containing standardized JSON structure
        """
        
        # Extract image information
        image_info = self._extract_image_info(image_paths, generation_result)
        
        # Build standard JSON structure
        output = {
            "pipeline_info": {
                "name": self.pipeline_name,
                "version": "1.0.0",
                "execution_timestamp": self.timestamp,
                "session_start": self.session_start,
                "story_processed": story_title
            },
            "agent_responses": agent_responses,
            "image_generation": {
                "success": len(image_info["paths"]) > 0,
                "image_count": len(image_info["paths"]),
                "image_paths": image_info["paths"],
                "image_urls": image_info["urls"],
                "generation_metadata": image_info["metadata"]
            },
            "execution_summary": {
                "total_agents": len(agent_responses),
                "images_generated": len(image_info["paths"]),
                "processing_completed": True,
                "session_id": f"{self.pipeline_name}_{self.timestamp}"
            }
        }
        
        # Add additional data if provided
        if additional_data:
            output["additional_data"] = additional_data
            
        return output
    
    def _extract_image_info(self, image_paths: List[str] = None, generation_result: Any = None) -> Dict[str, Any]:
        """Extract image information from various sources."""
        paths = []
        urls = []
        metadata = {}
        
        # From direct paths
        if image_paths:
            paths.extend(image_paths)
        
        # From generation result
        if generation_result:
            if hasattr(generation_result, 'images') and generation_result.images:
                for img in generation_result.images:
                    if hasattr(img, 'local_path'):
                        paths.append(img.local_path)
                    if hasattr(img, 'url'):
                        urls.append(img.url)
            
            # Extract metadata
            if hasattr(generation_result, 'success'):
                metadata["generation_success"] = generation_result.success
            if hasattr(generation_result, 'error'):
                metadata["generation_error"] = generation_result.error
        
        return {
            "paths": list(set(paths)),  # Remove duplicates
            "urls": list(set(urls)),
            "metadata": metadata
        }
    
    def save_json_output(self, output_data: Dict[str, Any], output_dir: str = ".") -> str:
        """
        Save JSON output to file with standardized naming.
        
        Args:
            output_data: The JSON data to save
            output_dir: Directory to save the file
            
        Returns:
            Path to the saved file
        """
        filename = f"agent_responses_{self.pipeline_name}.json"
        filepath = Path(output_dir) / filename
        
        # Ensure directory exists
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Save JSON with pretty formatting
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        return str(filepath)


def get_consistent_story_path() -> Path:
    """Get the path to the consistent story used across all pipelines."""
    return Path("top_stories/2 - How Long Before the Bitcoin Treasury Boom Bites Back_.txt")


def ensure_story_exists() -> bool:
    """Ensure the consistent story file exists."""
    story_path = get_consistent_story_path()
    return story_path.exists()