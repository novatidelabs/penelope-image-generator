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
    
    async def generate_images(self, validated_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate images using validated prompts."""
        start_time = time.time()
        
        try:
            # Extract prompts from validated data structure
            visual_dna_prompts = validated_data.get("visual_dna_prompts", [])
            
            if not visual_dna_prompts:
                return {
                    "success": False,
                    "error": "No validated prompts provided"
                }
            
            # Initialize generator if needed
            if not self.generator:
                self.generator = ReveAIImageGenerator()
            
            generated_images = []
            generation_results = []
            
            print(f"🎨 Starting generation for {len(visual_dna_prompts)} prompts...")
            
            for i, prompt_data in enumerate(visual_dna_prompts):
                # Handle both string prompts and dict objects
                if isinstance(prompt_data, str):
                    prompt = prompt_data
                elif isinstance(prompt_data, dict):
                    prompt = prompt_data.get("prompt", "")
                else:
                    print(f"⚠️ Unexpected prompt data type at index {i}: {type(prompt_data)}")
                    continue
                    
                if not prompt:
                    print(f"⚠️ Skipping empty prompt at index {i}")
                    continue
                
                # Compress prompt for RevAI's 850-character limit (safe buffer from 1024 max)
                compressed_prompt = self._compress_prompt_for_revai(prompt)
                
                print(f"🖼️ Generating image {i+1}/{len(visual_dna_prompts)}...")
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
                {"prompt_count": len(visual_dna_prompts)},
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
        Optimize prompts for RevAI while ENFORCING Visual DNA compliance.
        
        CRITICAL: Must preserve Visual DNA rules and REMOVE photography elements.
        """
        if len(full_prompt) <= 850:
            return full_prompt
        
        # Extract ONLY Visual DNA compliant elements
        visual_dna_elements = []
        brand_elements = []
        forbidden_elements = []
        
        prompt_lower = full_prompt.lower()
        
        # MANDATORY Visual DNA elements to preserve
        if "#000000" in full_prompt or "black background" in prompt_lower:
            brand_elements.append("#000000 background")
        if "#ff6c0d" in full_prompt or "pumpkin" in prompt_lower:
            brand_elements.append("#ff6c0d orange")
        if "#f9b208" in full_prompt or "yellow" in prompt_lower:
            brand_elements.append("#f9b208 yellow")
        if "blueprint" in prompt_lower or "technical" in prompt_lower:
            visual_dna_elements.append("blueprint technical style")
        if "flat design" in prompt_lower or "vector" in prompt_lower:
            visual_dna_elements.append("flat vector design")
        if "orthographic" in prompt_lower or "diagram" in prompt_lower:
            visual_dna_elements.append("orthographic diagram")
        
        # Content detection for Visual DNA themes
        
        # Brand elements (no brand names mentioned)
        if any(word in full_prompt.lower() for word in ["navy", "#171717", "dark"]):
            brand_elements.append("dark navy backgrounds")
        if any(word in full_prompt.lower() for word in ["orange", "#F98404", "bright"]):
            brand_elements.append("bright orange accents")
        if any(word in full_prompt.lower() for word in ["gold", "#F9B208"]):
            brand_elements.append("gold highlights")
        
        # Build VISUAL DNA COMPLIANT prompt only
        content_elements = []
        if "bitcoin" in prompt_lower:
            content_elements.append("Bitcoin financial diagram")
        if "ethereum" in prompt_lower:
            content_elements.append("Ethereum technical diagram")
        
        # Create STRICT Visual DNA compliant prompt
        compressed_parts = []
        
        # MANDATORY: Background and colors
        compressed_parts.append("#000000 deep black background")
        
        # Add brand colors if detected
        if brand_elements:
            compressed_parts.extend(brand_elements[:2])
        else:
            compressed_parts.append("#ff6c0d orange accents")
        
        # MANDATORY: Visual DNA style
        compressed_parts.append("flat vector design")
        compressed_parts.append("blueprint technical diagram")
        compressed_parts.append("orthographic projection")
        
        # Content specific
        if content_elements:
            compressed_parts.extend(content_elements[:1])
        
        # CRITICAL: Enforce Visual DNA rules
        compressed_parts.append("NO photography NO 3D NO gradients")
        compressed_parts.append("geometric shapes white outlines")
        compressed_parts.append("technical schematic style")
        
        compressed = ", ".join(compressed_parts)
        
        # Final safety check and truncation
        if len(compressed) > 850:
            compressed = compressed[:847] + "..."
        
        return compressed