"""
Midjourney Client Adapter
=========================

Adapter for Midjourney image generation service via Discord.
Implements the domain interface for image generation using Midjourney Pro
through Discord bot integration.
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
import re

from ..core.entities import VisualPrompt, GeneratedImage, ImageProvider
from ..infrastructure.config import MidjourneyConfig
from ..infrastructure.observability import ObservabilityLogger


logger = logging.getLogger(__name__)


class MidjourneyClient:
    """
    Midjourney client for image generation via Discord.
    
    Handles Discord bot communication, Midjourney command execution,
    and result processing for professional image generation.
    """
    
    def __init__(
        self, 
        config: MidjourneyConfig, 
        output_directory: Path,
        observability_logger: ObservabilityLogger
    ):
        self.config = config
        self.output_directory = output_directory
        self.logger = observability_logger
        
        # Discord API configuration
        self.discord_api = "https://discord.com/api/v10"
        self.headers = {
            "Authorization": f"Bot {config.discord_token}",
            "Content-Type": "application/json",
            "User-Agent": "Novatide-ImageGen/2.0"
        }
        
        # Midjourney Bot ID (official)
        self.midjourney_bot_id = "936929561302675456"
        
        # Session and state
        self.session = None
        self.pending_jobs = {}  # Track pending generation jobs
        
        # Rate limiting
        self.rate_limit_delay = 3.0  # seconds between requests
        self.last_request_time = 0
        
        logger.info("Midjourney client initialized")
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            headers=self.headers,
            timeout=aiohttp.ClientTimeout(total=600)  # 10 minute timeout
        )
        
        # Test Discord connection
        connection_ok = await self._test_discord_connection()
        if not connection_ok:
            logger.warning("Discord connection test failed - continuing anyway")
        
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def generate_image(self, prompt: VisualPrompt) -> Optional[GeneratedImage]:
        """
        Generate an image using Midjourney via Discord.
        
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
            provider=ImageProvider.MIDJOURNEY,
            status="pending"
        )
        
        try:
            self.logger.log_event(
                "midjourney_generation_started",
                "midjourney_client",
                {
                    "prompt_id": prompt.id,
                    "story_id": prompt.story_id,
                    "prompt_text": prompt.prompt_text[:100] + "..." if len(prompt.prompt_text) > 100 else prompt.prompt_text
                },
                story_id=prompt.story_id
            )
            
            # Rate limiting
            await self._apply_rate_limit()
            
            # Send /imagine command to Discord
            message_id = await self._send_imagine_command(prompt)
            
            if not message_id:
                generated_image.mark_failed("Failed to send imagine command")
                return generated_image
            
            generated_image.provider_job_id = message_id
            generated_image.status = "generating"
            
            # Wait for Midjourney to respond with generated image
            image_urls = await self._wait_for_midjourney_response(message_id, timeout_seconds=300)
            
            if not image_urls:
                generated_image.mark_failed("Midjourney generation timed out or failed")
                return generated_image
            
            # Download the first generated image (Midjourney typically returns 4 variations)
            primary_image_url = image_urls[0] if image_urls else None
            
            if primary_image_url:
                local_path = await self._download_image(primary_image_url, prompt)
                
                if local_path:
                    generated_image.mark_completed(primary_image_url, local_path)
                    generated_image.generation_time_seconds = time.time() - start_time
                    
                    # Store all image URLs in generation parameters
                    generated_image.generation_parameters = {
                        "all_image_urls": image_urls,
                        "variations_count": len(image_urls),
                        "selected_variation": 0
                    }
                    
                    self.logger.log_event(
                        "midjourney_generation_completed",
                        "midjourney_client",
                        {
                            "prompt_id": prompt.id,
                            "story_id": prompt.story_id,
                            "generation_time_seconds": generated_image.generation_time_seconds,
                            "local_path": local_path,
                            "image_url": primary_image_url,
                            "variations_count": len(image_urls)
                        },
                        story_id=prompt.story_id
                    )
                    
                    logger.info(f"Successfully generated Midjourney image for prompt {prompt.id}")
                else:
                    generated_image.mark_failed("Failed to download generated image")
            else:
                generated_image.mark_failed("No image URL received from Midjourney")
            
        except Exception as e:
            error_msg = f"Midjourney generation failed: {str(e)}"
            generated_image.mark_failed(error_msg)
            
            self.logger.log_error(
                e,
                "midjourney_client",
                {"prompt_id": prompt.id, "story_id": prompt.story_id},
                story_id=prompt.story_id
            )
            
            logger.error(f"Error generating image with Midjourney: {str(e)}")
        
        return generated_image
    
    async def _send_imagine_command(self, prompt: VisualPrompt) -> Optional[str]:
        """Send /imagine command to Discord channel"""
        try:
            # Optimize prompt for Midjourney
            midjourney_prompt = prompt.optimize_for_provider(ImageProvider.MIDJOURNEY)
            
            # Ensure prompt doesn't exceed Midjourney limits (around 4000 characters)
            if len(midjourney_prompt) > 4000:
                midjourney_prompt = midjourney_prompt[:3900] + "..."
                logger.warning(f"Prompt truncated for Midjourney: {prompt.id}")
            
            # Send message to Discord channel
            message_data = {
                "content": f"/imagine prompt: {midjourney_prompt}"
            }
            
            async with self.session.post(
                f"{self.discord_api}/channels/{self.config.channel_id}/messages",
                json=message_data
            ) as response:
                
                if response.status == 200:
                    message = await response.json()
                    message_id = message["id"]
                    
                    # Track this job
                    self.pending_jobs[message_id] = {
                        "prompt_id": prompt.id,
                        "story_id": prompt.story_id,
                        "started_at": datetime.now(),
                        "prompt_text": midjourney_prompt
                    }
                    
                    logger.info(f"Sent Midjourney command - Message ID: {message_id}")
                    return message_id
                else:
                    error_text = await response.text()
                    logger.error(f"Failed to send Discord message: {response.status} - {error_text}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error sending imagine command: {str(e)}")
            return None
    
    async def _wait_for_midjourney_response(
        self, 
        message_id: str, 
        timeout_seconds: int = 300
    ) -> Optional[List[str]]:
        """Wait for Midjourney Bot to respond with generated images"""
        start_time = time.time()
        check_interval = 10  # Check every 10 seconds
        
        logger.info(f"Waiting for Midjourney response to message {message_id}")
        
        while (time.time() - start_time) < timeout_seconds:
            try:
                # Get recent messages from the channel
                async with self.session.get(
                    f"{self.discord_api}/channels/{self.config.channel_id}/messages",
                    params={"limit": 20}
                ) as response:
                    
                    if response.status == 200:
                        messages = await response.json()
                        
                        # Look for Midjourney Bot responses
                        for message in messages:
                            author = message.get("author", {})
                            
                            # Check if message is from Midjourney Bot
                            if author.get("id") == self.midjourney_bot_id:
                                
                                # Check if this is a response to our command
                                if self._is_response_to_command(message, message_id):
                                    
                                    # Extract image URLs from attachments
                                    image_urls = self._extract_image_urls(message)
                                    
                                    if image_urls:
                                        logger.info(f"Found {len(image_urls)} generated images from Midjourney")
                                        
                                        # Clean up pending job
                                        if message_id in self.pending_jobs:
                                            del self.pending_jobs[message_id]
                                        
                                        return image_urls
                        
                        # If no response found yet, wait and check again
                        await asyncio.sleep(check_interval)
                        
                    else:
                        logger.warning(f"Error fetching Discord messages: {response.status}")
                        await asyncio.sleep(check_interval)
                        
            except Exception as e:
                logger.error(f"Error waiting for Midjourney response: {str(e)}")
                await asyncio.sleep(check_interval)
        
        # Cleanup on timeout
        if message_id in self.pending_jobs:
            del self.pending_jobs[message_id]
        
        logger.warning(f"Timeout waiting for Midjourney response: {message_id}")
        return None
    
    def _is_response_to_command(self, message: Dict[str, Any], original_message_id: str) -> bool:
        """Check if a message is a response to our original command"""
        # Check if message references our original message
        referenced_message = message.get("referenced_message")
        if referenced_message and referenced_message.get("id") == original_message_id:
            return True
        
        # Check message content for our prompt (fallback method)
        if original_message_id in self.pending_jobs:
            job_info = self.pending_jobs[original_message_id]
            prompt_text = job_info["prompt_text"]
            
            # Look for partial prompt match in message content
            message_content = message.get("content", "")
            if prompt_text[:50] in message_content:
                return True
        
        # Check timestamp - response should be after our command
        if original_message_id in self.pending_jobs:
            job_started = self.pending_jobs[original_message_id]["started_at"]
            
            try:
                message_timestamp = datetime.fromisoformat(
                    message.get("timestamp", "").replace("Z", "+00:00")
                )
                
                if message_timestamp > job_started:
                    # Additional check: message should have attachments (images)
                    if message.get("attachments"):
                        return True
            except:
                pass
        
        return False
    
    def _extract_image_urls(self, message: Dict[str, Any]) -> List[str]:
        """Extract image URLs from Discord message attachments"""
        image_urls = []
        
        attachments = message.get("attachments", [])
        for attachment in attachments:
            content_type = attachment.get("content_type", "")
            
            if content_type.startswith("image/"):
                url = attachment.get("url")
                if url:
                    image_urls.append(url)
        
        return image_urls
    
    async def _download_image(self, image_url: str, prompt: VisualPrompt) -> Optional[str]:
        """Download generated image and save to local filesystem"""
        try:
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_prompt = "".join(c for c in prompt.prompt_text[:30] if c.isalnum() or c in (' ', '-', '_'))
            safe_prompt = safe_prompt.replace(' ', '_').strip('_')
            filename = f"midjourney_{safe_prompt}_{timestamp}_{prompt.id[:8]}.png"
            
            filepath = self.output_directory / filename
            
            logger.info(f"Downloading Midjourney image: {filename}")
            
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
            logger.error(f"Error downloading Midjourney image: {str(e)}")
            return None
    
    async def _test_discord_connection(self) -> bool:
        """Test connection to Discord API"""
        try:
            async with self.session.get(f"{self.discord_api}/users/@me") as response:
                if response.status == 200:
                    bot_info = await response.json()
                    logger.info(f"Discord connection successful - Bot: {bot_info.get('username')}")
                    return True
                else:
                    logger.error(f"Discord connection failed: HTTP {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"Discord connection test error: {str(e)}")
            return False
    
    async def _apply_rate_limit(self):
        """Apply rate limiting between requests"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.rate_limit_delay:
            wait_time = self.rate_limit_delay - time_since_last
            logger.debug(f"Rate limiting: waiting {wait_time:.2f} seconds")
            await asyncio.sleep(wait_time)
        
        self.last_request_time = time.time()
    
    def get_client_info(self) -> Dict[str, Any]:
        """Get client configuration information"""
        return {
            "provider": "Midjourney",
            "discord_api": self.discord_api,
            "server_id": self.config.server_id,
            "channel_id": self.config.channel_id,
            "bot_configured": bool(self.config.discord_token),
            "output_directory": str(self.output_directory),
            "rate_limit_delay": self.rate_limit_delay,
            "pending_jobs": len(self.pending_jobs)
        }


