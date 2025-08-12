"""
🖼️ REVE AI CONNECTOR AGENT  
============================

Domain service for generating images via Reve AI platform.
Integrates with the existing automated Reve AI generator.

Author: AI Assistant for Novatide Labs
"""

import asyncio
import time
import os
from typing import Dict, List, Any
from pathlib import Path
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent

# Import the existing generator
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from reve_ai_generator import ReveAIImageGenerator, GenerationResult


class RevAIConnectorAgent:
    """Agent for connecting to Reve AI image generation service."""
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        self.config = config
        self.logger = logger
        self.generator = None
        print("🖼️ Reve AI Connector Agent initialized")
    
    async def generate_images(self, validated_prompts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate images using validated prompts."""
        start_time = time.time()
        
        try:
            if not validated_prompts:
                return {
                    "success": False,
                    "error": "No validated prompts provided"
                }
            
            # Initialize generator if needed
            if not self.generator:
                self.generator = ReveAIImageGenerator()
            
            generated_images = []
            generation_results = []
            
            print(f"🎨 Starting generation for {len(validated_prompts)} prompts...")
            
            for i, prompt_data in enumerate(validated_prompts):
                prompt = prompt_data.get("prompt", "")
                if not prompt:
                    print(f"⚠️ Skipping empty prompt at index {i}")
                    continue
                
                # Compress prompt for RevAI's 850-character limit (safe buffer from 1024 max)
                compressed_prompt = self._compress_prompt_for_revai(prompt)
                
                print(f"🖼️ Generating image {i+1}/{len(validated_prompts)}...")
                print(f"📝 Prompt: {compressed_prompt[:100]}...")
                
                try:
                    # Generate image using the existing generator with compressed prompt
                    result = await self.generator.generate_image(compressed_prompt)
                    
                    if result.success and result.images:
                        for image in result.images:
                            generated_images.append({
                                "image_path": image.local_path,
                                "image_url": image.url,
                                "file_size": image.file_size,
                                "prompt": compressed_prompt,
                                "original_prompt": prompt,
                                "prompt_index": i,
                                "image_id": image.image_id,
                                "filename": image.filename,
                                "insertion_point": prompt_data.get("insertion_point", {})
                            })
                        
                        generation_results.append({
                            "prompt_index": i,
                            "success": True,
                            "images_generated": len(result.images),
                            "execution_time": result.execution_time
                        })
                        
                        print(f"✅ Generated {len(result.images)} images successfully")
                        
                    else:
                        print(f"❌ Generation failed: {result.error_message}")
                        generation_results.append({
                            "prompt_index": i,
                            "success": False,
                            "error": result.error_message,
                            "execution_time": result.execution_time
                        })
                
                except Exception as e:
                    print(f"❌ Error generating image: {e}")
                    generation_results.append({
                        "prompt_index": i,
                        "success": False,
                        "error": str(e),
                        "execution_time": 0
                    })
                
                # Add delay between generations to avoid rate limiting
                if i < len(validated_prompts) - 1:
                    print("⏳ Waiting 3 seconds before next generation...")
                    await asyncio.sleep(3)
            
            execution_time = time.time() - start_time
            
            result = {
                "success": len(generated_images) > 0,
                "data": {
                    "generated_images": generated_images,
                    "generation_results": generation_results,
                    "total_images": len(generated_images),
                    "successful_prompts": sum(1 for r in generation_results if r.get("success", False)),
                    "failed_prompts": sum(1 for r in generation_results if not r.get("success", False)),
                    "generation_time": execution_time
                }
            }
            
            if not generated_images:
                result["error"] = "No images were successfully generated"
            
            # Log generation results
            self.logger.log_agent_interaction(
                "RevAIConnector",
                "generate_images",
                {"prompt_count": len(validated_prompts)},
                result["data"],
                execution_time
            )
            
            print(f"🎉 Image generation completed!")
            print(f"📊 Generated {len(generated_images)} total images")
            print(f"✅ Successful prompts: {result['data']['successful_prompts']}")
            print(f"❌ Failed prompts: {result['data']['failed_prompts']}")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Image generation failed: {str(e)}"
            
            self.logger.log_error("RevAIConnector", error_msg)
            
            return {
                "success": False,
                "error": error_msg,
                "execution_time": execution_time
            }
    
    def _compress_prompt_for_revai(self, full_prompt: str) -> str:
        """
        Intelligently optimize prompts for RevAI's 850-character limit (safe buffer from 1024 max)
        while preserving professional photography elements and branding.
        """
        if len(full_prompt) <= 850:
            return full_prompt
        
        # Extract key visual elements for professional photography
        photography_elements = []
        subject_elements = []
        brand_elements = []
        
        # Photography technical elements
        if any(word in full_prompt.lower() for word in ["shot on", "camera", "lens", "sony", "canon"]):
            photography_elements.append("shot on professional camera")
        if any(word in full_prompt.lower() for word in ["lighting", "golden hour", "natural"]):
            photography_elements.append("natural lighting")
        if any(word in full_prompt.lower() for word in ["depth of field", "f/", "85mm", "50mm"]):
            photography_elements.append("shallow depth of field")
        if any(word in full_prompt.lower() for word in ["editorial", "commercial", "corporate"]):
            photography_elements.append("editorial photography style")
        
        # Subject and scene elements
        if any(word in full_prompt.lower() for word in ["poker", "table", "cards", "chips"]):
            subject_elements.append("corporate poker scene")
        if any(word in full_prompt.lower() for word in ["bitcoin", "crypto", "financial"]):
            subject_elements.append("Bitcoin financial theme")
        if any(word in full_prompt.lower() for word in ["office", "boardroom", "conference"]):
            subject_elements.append("professional office setting")
        if any(word in full_prompt.lower() for word in ["executives", "business", "corporate"]):
            subject_elements.append("business executives")
        
        # Brand elements (no brand names mentioned)
        if any(word in full_prompt.lower() for word in ["navy", "#171717", "dark"]):
            brand_elements.append("dark navy backgrounds")
        if any(word in full_prompt.lower() for word in ["orange", "#F98404", "bright"]):
            brand_elements.append("bright orange accents")
        if any(word in full_prompt.lower() for word in ["gold", "#F9B208"]):
            brand_elements.append("gold highlights")
        
        # Build optimized prompt
        tech_specs = photography_elements[:2]  # Max 2 technical elements
        main_subject = subject_elements[:2]    # Max 2 subject elements
        colors = brand_elements[:3]            # All color elements
        
        # Create professional photography prompt
        compressed_parts = []
        
        if tech_specs:
            compressed_parts.append(", ".join(tech_specs))
        if main_subject:
            compressed_parts.append(", ".join(main_subject))
        if colors:
            compressed_parts.append(", ".join(colors))
        
        # Add professional quality markers
        compressed_parts.append("professional business photography")
        compressed_parts.append("high-end commercial style")
        compressed_parts.append("natural authentic look")
        
        compressed = ". ".join(compressed_parts)
        
        # Final safety check and truncation
        if len(compressed) > 850:
            compressed = compressed[:847] + "..."
        
        return compressed