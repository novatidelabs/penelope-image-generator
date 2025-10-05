"""
Advanced Midjourney Discord Client
=================================

Sophisticated Discord client for Midjourney integration with structured prompt support.
Handles complex editorial illustration prompts with proper formatting and tracking.
"""

import asyncio
import aiohttp
import json
import logging
import re
from datetime import datetime
from typing import Optional, Dict, Any, List
from pathlib import Path

from ..infrastructure.config import MidjourneyConfig
from ..infrastructure.observability import ObservabilityLogger
from ..domain.entities.visual_concept import VisualConcept


logger = logging.getLogger(__name__)


class MidjourneyDiscordClient:
    """
    Advanced Discord client specifically designed for Midjourney integration
    with support for sophisticated editorial illustration prompts.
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
        self.base_url = "https://discord.com/api/v10"
        self.headers = {
            "Authorization": f"Bot {config.discord_token}",
            "Content-Type": "application/json",
            "User-Agent": "Novatide-Midjourney-Client/3.0"
        }
        
        self.session = None
        
        # Midjourney-specific settings
        self.midjourney_bot_id = "936929561302675456"  # Official Midjourney bot ID
        self.max_prompt_length = 4000  # Midjourney prompt limit
        
        logger.info("Advanced Midjourney Discord client initialized")
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            headers=self.headers,
            timeout=aiohttp.ClientTimeout(total=60)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def test_connection(self) -> bool:
        """Test Discord connection and bot permissions"""
        try:
            async with self.session.get(f"{self.base_url}/users/@me") as response:
                if response.status == 200:
                    bot_info = await response.json()
                    logger.info(f"Discord connection successful - Bot: {bot_info.get('username')}")
                    
                    # Test channel access
                    channel_access = await self._test_channel_access()
                    
                    self.logger.log_event(
                        "midjourney_discord_connection_test",
                        "midjourney_discord_client",
                        {
                            "status": "success",
                            "bot_name": bot_info.get('username'),
                            "bot_id": bot_info.get('id'),
                            "channel_access": channel_access
                        }
                    )
                    
                    return channel_access
                else:
                    logger.error(f"Discord connection failed: HTTP {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"Discord connection test error: {str(e)}")
            self.logger.log_error(e, "midjourney_discord_client", {"operation": "connection_test"})
            return False
    
    async def _test_channel_access(self) -> bool:
        """Test access to the configured Discord channel"""
        try:
            async with self.session.get(f"{self.base_url}/channels/{self.config.channel_id}") as response:
                if response.status == 200:
                    channel_info = await response.json()
                    logger.info(f"Channel access confirmed: #{channel_info.get('name')}")
                    return True
                else:
                    logger.error(f"Channel access failed: {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error testing channel access: {str(e)}")
            return False
    
    async def send_structured_prompt(self, visual_concept: VisualConcept) -> Optional[Dict[str, Any]]:
        """
        Send a structured visual concept as a Midjourney prompt.
        
        Args:
            visual_concept: The VisualConcept entity with structured prompt data
            
        Returns:
            Message data if successful, None if failed
        """
        
        self.logger.log_event(
            "midjourney_structured_prompt_started",
            "midjourney_discord_client",
            {
                "concept_id": visual_concept.id,
                "concept_title": visual_concept.title,
                "metaphor": visual_concept.conceptual_metaphor.value,
                "style": visual_concept.visual_style.value
            }
        )
        
        try:
            # Generate optimized Midjourney prompt
            midjourney_prompt = self._optimize_prompt_for_midjourney(visual_concept)
            
            # Send the prompt
            result = await self._send_imagine_command(midjourney_prompt, visual_concept.id)
            
            if result:
                self.logger.log_event(
                    "midjourney_structured_prompt_sent",
                    "midjourney_discord_client",
                    {
                        "concept_id": visual_concept.id,
                        "message_id": result.get("id"),
                        "prompt_length": len(midjourney_prompt),
                        "channel_id": self.config.channel_id
                    }
                )
                
                logger.info(f"Structured prompt sent for concept: {visual_concept.title}")
                
                return result
            else:
                logger.error(f"Failed to send structured prompt for: {visual_concept.title}")
                return None
                
        except Exception as e:
            self.logger.log_error(
                e,
                "midjourney_discord_client",
                {
                    "concept_id": visual_concept.id,
                    "operation": "send_structured_prompt"
                }
            )
            logger.error(f"Error sending structured prompt: {str(e)}")
            return None
    
    def _optimize_prompt_for_midjourney(self, visual_concept: VisualConcept) -> str:
        """
        Optimize a VisualConcept for Midjourney's specific requirements.
        
        Args:
            visual_concept: The VisualConcept to optimize
            
        Returns:
            Optimized Midjourney prompt string
        """
        
        # Get the structured prompt data
        structured_data = visual_concept.generate_structured_prompt()
        
        # Build Midjourney-optimized prompt
        prompt_parts = []
        
        # Start with the core concept
        prompt_parts.append(structured_data["final_prompt"])
        
        # Add Midjourney-specific parameters
        midjourney_params = []
        
        # Aspect ratio
        if visual_concept.composition.aspect_ratio == "4:5":
            midjourney_params.append("--ar 4:5")
        elif visual_concept.composition.aspect_ratio == "2:3":
            midjourney_params.append("--ar 2:3")
        else:
            midjourney_params.append("--ar 4:5")  # Default
        
        # Style parameters
        if visual_concept.visual_style.value == "saul_bass":
            midjourney_params.extend(["--style raw", "--stylize 250"])
        elif visual_concept.visual_style.value == "economist_cover":
            midjourney_params.extend(["--style raw", "--stylize 150"])
        else:
            midjourney_params.extend(["--style raw", "--stylize 200"])
        
        # Quality and version
        midjourney_params.extend(["--q 2", "--v 6.1"])
        
        # Combine prompt and parameters
        full_prompt = " ".join(prompt_parts + midjourney_params)
        
        # Ensure prompt doesn't exceed Midjourney's limit
        if len(full_prompt) > self.max_prompt_length:
            # Truncate the main prompt but keep parameters
            params_text = " ".join(midjourney_params)
            max_main_length = self.max_prompt_length - len(params_text) - 10
            
            truncated_main = prompt_parts[0][:max_main_length].rsplit(' ', 1)[0]
            full_prompt = f"{truncated_main} {params_text}"
            
            logger.warning(f"Prompt truncated to {len(full_prompt)} characters for Midjourney limits")
        
        return full_prompt
    
    async def _send_imagine_command(self, prompt: str, concept_id: str) -> Optional[Dict[str, Any]]:
        """Send /imagine command to Midjourney via Discord"""
        
        # Format as Midjourney command
        command_text = f"/imagine prompt: {prompt}"
        
        message_data = {
            "content": command_text,
            "tts": False,
            "embeds": [],
            "allowed_mentions": {"parse": []}
        }
        
        try:
            async with self.session.post(
                f"{self.base_url}/channels/{self.config.channel_id}/messages",
                json=message_data
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    
                    logger.info(f"Midjourney command sent successfully")
                    
                    return result
                else:
                    error_text = await response.text()
                    logger.error(f"Failed to send Midjourney command: {response.status} - {error_text}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error sending Midjourney command: {str(e)}")
            return None
    
    async def get_recent_messages(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent messages from the Discord channel"""
        try:
            async with self.session.get(
                f"{self.base_url}/channels/{self.config.channel_id}/messages",
                params={"limit": limit}
            ) as response:
                
                if response.status == 200:
                    messages = await response.json()
                    
                    # Filter for Midjourney bot messages
                    midjourney_messages = [
                        msg for msg in messages 
                        if msg.get("author", {}).get("id") == self.midjourney_bot_id
                    ]
                    
                    logger.debug(f"Retrieved {len(midjourney_messages)} Midjourney messages")
                    
                    return midjourney_messages
                else:
                    logger.error(f"Failed to get messages: {response.status}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error getting Discord messages: {str(e)}")
            return []
    
    async def wait_for_generation(self, initial_message_id: str, timeout: int = 300) -> Optional[Dict[str, Any]]:
        """
        Wait for Midjourney to complete image generation.
        
        Args:
            initial_message_id: The ID of the initial command message
            timeout: Maximum time to wait in seconds
            
        Returns:
            Message data with generated images, or None if timeout/error
        """
        
        start_time = datetime.now()
        
        while (datetime.now() - start_time).total_seconds() < timeout:
            try:
                # Get recent messages
                messages = await self.get_recent_messages(50)
                
                # Look for Midjourney responses
                for message in messages:
                    # Check if this is a generation result
                    if self._is_generation_complete(message):
                        logger.info("Midjourney generation completed")
                        
                        self.logger.log_event(
                            "midjourney_generation_completed",
                            "midjourney_discord_client",
                            {
                                "message_id": message.get("id"),
                                "generation_time": (datetime.now() - start_time).total_seconds(),
                                "has_attachments": len(message.get("attachments", [])) > 0
                            }
                        )
                        
                        return message
                
                # Wait before checking again
                await asyncio.sleep(10)
                
            except Exception as e:
                logger.error(f"Error waiting for generation: {str(e)}")
                await asyncio.sleep(5)
        
        logger.warning(f"Midjourney generation timeout after {timeout} seconds")
        return None
    
    def _is_generation_complete(self, message: Dict[str, Any]) -> bool:
        """Check if a Discord message contains completed Midjourney generation"""
        
        # Check if message is from Midjourney bot
        if message.get("author", {}).get("id") != self.midjourney_bot_id:
            return False
        
        # Check for attachments (generated images)
        attachments = message.get("attachments", [])
        if not attachments:
            return False
        
        # Check message content for completion indicators
        content = message.get("content", "").lower()
        
        # Look for completion patterns
        completion_patterns = [
            r"job complete",
            r"image #\d+ complete",
            r"generation complete",
            r"\*\*.*\*\* - <@\d+>",  # Standard Midjourney completion format
        ]
        
        for pattern in completion_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                return True
        
        # Check if attachments are images
        for attachment in attachments:
            if attachment.get("content_type", "").startswith("image/"):
                return True
        
        return False
    
    async def download_generated_images(self, message: Dict[str, Any], concept_id: str) -> List[str]:
        """
        Download generated images from a Midjourney message.
        
        Args:
            message: Discord message containing generated images
            concept_id: ID of the visual concept for file naming
            
        Returns:
            List of local file paths for downloaded images
        """
        
        downloaded_files = []
        attachments = message.get("attachments", [])
        
        for i, attachment in enumerate(attachments):
            if attachment.get("content_type", "").startswith("image/"):
                try:
                    # Generate filename
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"midjourney_{concept_id}_{i+1}_{timestamp}.png"
                    filepath = self.output_directory / filename
                    
                    # Download image
                    async with self.session.get(attachment["url"]) as response:
                        if response.status == 200:
                            filepath.parent.mkdir(parents=True, exist_ok=True)
                            
                            with open(filepath, 'wb') as f:
                                async for chunk in response.content.iter_chunked(8192):
                                    f.write(chunk)
                            
                            downloaded_files.append(str(filepath))
                            
                            logger.info(f"Downloaded Midjourney image: {filename}")
                            
                        else:
                            logger.error(f"Failed to download image: {response.status}")
                            
                except Exception as e:
                    logger.error(f"Error downloading image {i+1}: {str(e)}")
        
        self.logger.log_event(
            "midjourney_images_downloaded",
            "midjourney_discord_client",
            {
                "concept_id": concept_id,
                "images_downloaded": len(downloaded_files),
                "file_paths": downloaded_files
            }
        )
        
        return downloaded_files
    
    def get_client_info(self) -> Dict[str, Any]:
        """Get client configuration information"""
        return {
            "provider": "Midjourney via Discord",
            "base_url": self.base_url,
            "server_id": self.config.server_id,
            "channel_id": self.config.channel_id,
            "bot_configured": bool(self.config.discord_token),
            "max_prompt_length": self.max_prompt_length,
            "midjourney_bot_id": self.midjourney_bot_id
        }




