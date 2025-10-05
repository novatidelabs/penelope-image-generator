"""
REVE AI Client Adapter
======================

Adapter for REVE AI image generation service.
Implements the domain interface for image generation using REVE AI's API.
"""

import asyncio
import aiohttp
import aiofiles
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
import time

from ..core.entities import VisualPrompt, GeneratedImage, ImageProvider
from ..infrastructure.config import ReveAIConfig
from ..infrastructure.observability import ObservabilityLogger


logger = logging.getLogger(__name__)


class ReveAIClient:
    """
    REVE AI API client for image generation.
    
    Handles authentication, image generation requests, and result processing
    for the REVE AI service using their official API.
    """
    
    def __init__(
        self, 
        config: ReveAIConfig, 
        output_directory: Path,
        observability_logger: ObservabilityLogger
    ):
        self.config = config
        self.output_directory = output_directory
        self.logger = observability_logger
        
        # API configuration
        self.base_url = "https://api.reve.com"  # Override config with correct endpoint
        self.api_key = config.api_key
        self.session = None
        
        # Request headers
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "Novatide-ImageGen/2.0"
        }
        
        # Rate limiting
        self.rate_limit_delay = 2.0  # seconds between requests
        self.last_request_time = 0
        
        logger.info("REVE AI client initialized")
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            headers=self.headers,
            timeout=aiohttp.ClientTimeout(total=300)  # 5 minute timeout
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def generate_image(self, prompt: VisualPrompt) -> Optional[GeneratedImage]:
        """
        Generate an image using REVE AI API.
        
        Args:
            prompt: VisualPrompt entity containing the prompt and parameters
            
        Returns:
            GeneratedImage entity with the result, or None if generation failed
        """
        start_time = time.time()
        
        # Create GeneratedImage entity to track the process
        generated_image = GeneratedImage(
            story_id=prompt.story_id,
            prompt_id=prompt.id,
            provider=ImageProvider.REVE_AI,
            status="pending"
        )
        
        try:
            self.logger.log_event(
                "image_generation_started",
                "reve_ai_client",
                {
                    "prompt_id": prompt.id,
                    "story_id": prompt.story_id,
                    "prompt_text": prompt.prompt_text[:100] + "..." if len(prompt.prompt_text) > 100 else prompt.prompt_text
                },
                story_id=prompt.story_id
            )
            
            # Rate limiting
            await self._apply_rate_limit()
            
            # Prepare generation request
            generation_payload = self._prepare_generation_payload(prompt)
            
            # Send generation request
            generation_response = await self._send_generation_request(generation_payload)
            
            if not generation_response:
                generated_image.mark_failed("Failed to send generation request")
                return generated_image
            
            # Wait for generation completion
            image_url = await self._wait_for_generation_completion(
                generation_response.get("job_id") or generation_response.get("id"),
                timeout_seconds=180
            )
            
            if not image_url:
                generated_image.mark_failed("Image generation timed out or failed")
                return generated_image
            
            # Download the generated image
            local_path = await self._download_image(image_url, prompt)
            
            if local_path:
                generated_image.mark_completed(image_url, local_path)
                generated_image.generation_time_seconds = time.time() - start_time
                generated_image.provider_job_id = generation_response.get("job_id") or generation_response.get("id")
                
                self.logger.log_event(
                    "image_generation_completed",
                    "reve_ai_client",
                    {
                        "prompt_id": prompt.id,
                        "story_id": prompt.story_id,
                        "generation_time_seconds": generated_image.generation_time_seconds,
                        "local_path": local_path,
                        "image_url": image_url
                    },
                    story_id=prompt.story_id
                )
                
                logger.info(f"Successfully generated image for prompt {prompt.id}")
            else:
                generated_image.mark_failed("Failed to download generated image")
            
        except Exception as e:
            error_msg = f"REVE AI generation failed: {str(e)}"
            generated_image.mark_failed(error_msg)
            
            self.logger.log_error(
                e,
                "reve_ai_client",
                {"prompt_id": prompt.id, "story_id": prompt.story_id},
                story_id=prompt.story_id
            )
            
            logger.error(f"Error generating image with REVE AI: {str(e)}")
        
        return generated_image
    
    def _prepare_generation_payload(self, prompt: VisualPrompt) -> Dict[str, Any]:
        """Prepare the API payload for image generation"""
        # Get optimized prompt for REVE AI
        optimized_prompt = prompt.optimize_for_provider(ImageProvider.REVE_AI)
        
        # Base payload structure for REVE AI
        payload = {
            "prompt": optimized_prompt,
            "aspect_ratio": "16:9",
            "version": "latest"
        }
        
        # Apply technical parameters from prompt if available
        if prompt.technical_parameters:
            # Handle aspect ratio
            if "aspect_ratio" in prompt.technical_parameters:
                payload["aspect_ratio"] = prompt.technical_parameters["aspect_ratio"]
            elif "width" in prompt.technical_parameters and "height" in prompt.technical_parameters:
                # Convert width/height to aspect ratio
                width = prompt.technical_parameters["width"]
                height = prompt.technical_parameters["height"]
                payload["aspect_ratio"] = f"{width}:{height}"
        
        return payload
    
    def _parse_aspect_ratio(self, aspect_ratio: str) -> tuple:
        """Parse aspect ratio string to width/height"""
        try:
            if ":" in aspect_ratio:
                w, h = aspect_ratio.split(":")
                w, h = int(w), int(h)
                
                # Scale to reasonable dimensions
                if w > h:  # Landscape
                    return (1024, int(1024 * h / w))
                else:  # Portrait or square
                    return (int(1024 * w / h), 1024)
        except:
            pass
        
        return None, None
    
    async def _send_generation_request(self, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Send image generation request to REVE AI API"""
        try:
            async with self.session.post(f"{self.base_url}/v1/image/create", json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    logger.debug(f"REVE AI generation request successful: {result}")
                    return result
                else:
                    error_text = await response.text()
                    logger.error(f"REVE AI API error {response.status}: {error_text}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error sending REVE AI generation request: {str(e)}")
            return None
    
    async def _wait_for_generation_completion(
        self, 
        job_id: str, 
        timeout_seconds: int = 180
    ) -> Optional[str]:
        """Wait for image generation to complete and return image URL"""
        if not job_id:
            logger.error("No job ID provided for generation tracking")
            return None
        
        start_time = time.time()
        check_interval = 5  # Check every 5 seconds
        
        logger.info(f"Waiting for REVE AI generation completion: {job_id}")
        
        while (time.time() - start_time) < timeout_seconds:
            try:
                # Check job status
                async with self.session.get(f"{self.base_url}/status/{job_id}") as response:
                    if response.status == 200:
                        status_data = await response.json()
                        status = status_data.get("status", "unknown")
                        
                        logger.debug(f"REVE AI job {job_id} status: {status}")
                        
                        if status == "completed":
                            image_url = status_data.get("result", {}).get("image_url")
                            if image_url:
                                logger.info(f"REVE AI generation completed: {image_url}")
                                return image_url
                        
                        elif status == "failed":
                            error_msg = status_data.get("error", "Unknown error")
                            logger.error(f"REVE AI generation failed: {error_msg}")
                            return None
                        
                        elif status in ["pending", "processing", "queued"]:
                            # Still processing, wait more
                            await asyncio.sleep(check_interval)
                            continue
                        else:
                            logger.warning(f"Unknown REVE AI status: {status}")
                            await asyncio.sleep(check_interval)
                    
                    else:
                        logger.warning(f"Error checking REVE AI status: {response.status}")
                        await asyncio.sleep(check_interval)
                        
            except Exception as e:
                logger.error(f"Error checking REVE AI generation status: {str(e)}")
                await asyncio.sleep(check_interval)
        
        logger.warning(f"REVE AI generation timed out: {job_id}")
        return None
    
    async def _download_image(self, image_url: str, prompt: VisualPrompt) -> Optional[str]:
        """Download generated image and save to local filesystem"""
        try:
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_prompt = "".join(c for c in prompt.prompt_text[:30] if c.isalnum() or c in (' ', '-', '_'))
            safe_prompt = safe_prompt.replace(' ', '_').strip('_')
            filename = f"reve_ai_{safe_prompt}_{timestamp}_{prompt.id[:8]}.png"
            
            filepath = self.output_directory / filename
            
            logger.info(f"Downloading REVE AI image: {filename}")
            
            # Download image
            async with self.session.get(image_url) as response:
                if response.status == 200:
                    async with aiofiles.open(filepath, 'wb') as f:
                        async for chunk in response.content.iter_chunked(8192):
                            await f.write(chunk)
                    
                    logger.info(f"Image downloaded successfully: {filepath}")
                    return str(filepath)
                else:
                    logger.error(f"Failed to download image: HTTP {response.status}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error downloading REVE AI image: {str(e)}")
            return None
    
    async def _apply_rate_limit(self):
        """Apply rate limiting between requests"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.rate_limit_delay:
            wait_time = self.rate_limit_delay - time_since_last
            logger.debug(f"Rate limiting: waiting {wait_time:.2f} seconds")
            await asyncio.sleep(wait_time)
        
        self.last_request_time = time.time()
    
    async def test_connection(self) -> bool:
        """Test connection to REVE AI API"""
        try:
            # Test with a simple generation request to verify API access
            test_payload = {
                "prompt": "test connection",
                "aspect_ratio": "1:1",
                "version": "latest"
            }
            
            async with self.session.post(f"{self.base_url}/v1/image/create", json=test_payload) as response:
                if response.status in [200, 201, 202]:
                    logger.info("REVE AI connection test successful")
                    return True
                elif response.status == 401:
                    logger.error("REVE AI authentication failed - check API key")
                    return False
                else:
                    logger.error(f"REVE AI connection test failed: HTTP {response.status}")
                    error_text = await response.text()
                    logger.error(f"Response: {error_text}")
                    return False
                    
        except Exception as e:
            logger.error(f"REVE AI connection test error: {str(e)}")
            return False
    
    def get_client_info(self) -> Dict[str, Any]:
        """Get client configuration information"""
        return {
            "provider": "REVE AI",
            "base_url": self.base_url,
            "api_key_configured": bool(self.api_key),
            "output_directory": str(self.output_directory),
            "rate_limit_delay": self.rate_limit_delay
        }
