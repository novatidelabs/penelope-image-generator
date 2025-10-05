"""
Discord Client Adapter
======================

Adapter for Discord API integration to send messages and commands.
Used for Midjourney integration and general Discord communication.
"""

import asyncio
import aiohttp
import json
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List

from ..infrastructure.config import MidjourneyConfig
from ..infrastructure.observability import ObservabilityLogger


logger = logging.getLogger(__name__)


class DiscordClient:
    """
    Discord API client for sending messages and commands.
    
    Handles Discord bot communication, message sending,
    and basic Discord API operations.
    """
    
    def __init__(
        self, 
        config: MidjourneyConfig,
        observability_logger: ObservabilityLogger
    ):
        self.config = config
        self.logger = observability_logger
        
        # Discord API configuration
        self.base_url = "https://discord.com/api/v10"
        self.headers = {
            "Authorization": f"Bot {config.discord_token}",
            "Content-Type": "application/json",
            "User-Agent": "Novatide-Discord-Client/2.0"
        }
        
        self.session = None
        
        logger.info("Discord client initialized")
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            headers=self.headers,
            timeout=aiohttp.ClientTimeout(total=30)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def test_connection(self) -> bool:
        """Test connection to Discord API"""
        try:
            async with self.session.get(f"{self.base_url}/users/@me") as response:
                if response.status == 200:
                    bot_info = await response.json()
                    logger.info(f"Discord connection successful - Bot: {bot_info.get('username')}")
                    
                    self.logger.log_event(
                        "discord_connection_test",
                        "discord_client",
                        {
                            "status": "success",
                            "bot_name": bot_info.get('username'),
                            "bot_id": bot_info.get('id')
                        }
                    )
                    return True
                else:
                    logger.error(f"Discord connection failed: HTTP {response.status}")
                    error_text = await response.text()
                    
                    self.logger.log_event(
                        "discord_connection_test",
                        "discord_client",
                        {
                            "status": "failed",
                            "http_status": response.status,
                            "error": error_text
                        },
                        level="ERROR"
                    )
                    return False
                    
        except Exception as e:
            logger.error(f"Discord connection test error: {str(e)}")
            
            self.logger.log_error(
                e,
                "discord_client",
                {"operation": "connection_test"}
            )
            return False
    
    async def send_message(self, content: str, channel_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Send a message to Discord channel.
        
        Args:
            content: Message content to send
            channel_id: Optional channel ID, uses default if not provided
            
        Returns:
            Message data if successful, None if failed
        """
        target_channel = channel_id or self.config.channel_id
        
        try:
            message_data = {"content": content}
            
            async with self.session.post(
                f"{self.base_url}/channels/{target_channel}/messages",
                json=message_data
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    
                    logger.info(f"Message sent successfully to channel {target_channel}")
                    
                    self.logger.log_event(
                        "discord_message_sent",
                        "discord_client",
                        {
                            "channel_id": target_channel,
                            "message_id": result.get("id"),
                            "content_length": len(content)
                        }
                    )
                    
                    return result
                else:
                    error_text = await response.text()
                    logger.error(f"Failed to send Discord message: {response.status} - {error_text}")
                    
                    self.logger.log_event(
                        "discord_message_failed",
                        "discord_client",
                        {
                            "channel_id": target_channel,
                            "http_status": response.status,
                            "error": error_text
                        },
                        level="ERROR"
                    )
                    return None
                    
        except Exception as e:
            logger.error(f"Error sending Discord message: {str(e)}")
            
            self.logger.log_error(
                e,
                "discord_client",
                {"channel_id": target_channel, "content_length": len(content)}
            )
            return None
    
    async def send_midjourney_command(self, prompt: str) -> Optional[Dict[str, Any]]:
        """
        Send a Midjourney /imagine command to Discord.
        
        Args:
            prompt: The image generation prompt
            
        Returns:
            Message data if successful, None if failed
        """
        # Format as Midjourney command
        command = f"/imagine prompt: {prompt}"
        
        # Ensure prompt doesn't exceed Midjourney limits
        if len(command) > 4000:
            command = command[:3900] + "..."
            logger.warning("Prompt truncated for Midjourney length limits")
        
        logger.info(f"Sending Midjourney command: {prompt[:50]}...")
        
        result = await self.send_message(command)
        
        if result:
            self.logger.log_event(
                "midjourney_command_sent",
                "discord_client",
                {
                    "message_id": result.get("id"),
                    "prompt_preview": prompt[:100],
                    "command_length": len(command)
                }
            )
        
        return result
    
    async def get_recent_messages(self, limit: int = 20, channel_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get recent messages from a Discord channel.
        
        Args:
            limit: Number of messages to retrieve
            channel_id: Optional channel ID, uses default if not provided
            
        Returns:
            List of message data
        """
        target_channel = channel_id or self.config.channel_id
        
        try:
            async with self.session.get(
                f"{self.base_url}/channels/{target_channel}/messages",
                params={"limit": limit}
            ) as response:
                
                if response.status == 200:
                    messages = await response.json()
                    
                    logger.debug(f"Retrieved {len(messages)} messages from channel {target_channel}")
                    
                    return messages
                else:
                    error_text = await response.text()
                    logger.error(f"Failed to get messages: {response.status} - {error_text}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error getting Discord messages: {str(e)}")
            return []
    
    async def check_server_access(self) -> bool:
        """Check if bot has access to the configured server"""
        try:
            async with self.session.get(f"{self.base_url}/guilds/{self.config.server_id}") as response:
                if response.status == 200:
                    guild_info = await response.json()
                    logger.info(f"Server access confirmed: {guild_info.get('name')}")
                    return True
                else:
                    logger.error(f"Server access failed: {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error checking server access: {str(e)}")
            return False
    
    async def check_channel_access(self) -> bool:
        """Check if bot has access to the configured channel"""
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
            logger.error(f"Error checking channel access: {str(e)}")
            return False
    
    async def full_connection_test(self) -> Dict[str, bool]:
        """Run comprehensive connection tests"""
        results = {
            "bot_identity": False,
            "server_access": False,
            "channel_access": False,
            "message_sending": False
        }
        
        logger.info("Running full Discord connection test...")
        
        # Test bot identity
        results["bot_identity"] = await self.test_connection()
        
        if results["bot_identity"]:
            # Test server access
            results["server_access"] = await self.check_server_access()
            
            if results["server_access"]:
                # Test channel access
                results["channel_access"] = await self.check_channel_access()
                
                if results["channel_access"]:
                    # Test message sending
                    test_message = f"🧪 Discord Connection Test - {datetime.now().strftime('%H:%M:%S')}"
                    message_result = await self.send_message(test_message)
                    results["message_sending"] = message_result is not None
        
        # Log comprehensive results
        self.logger.log_event(
            "discord_full_test_completed",
            "discord_client",
            {
                "results": results,
                "all_passed": all(results.values())
            }
        )
        
        return results
    
    def get_client_info(self) -> Dict[str, Any]:
        """Get client configuration information"""
        return {
            "provider": "Discord",
            "base_url": self.base_url,
            "server_id": self.config.server_id,
            "channel_id": self.config.channel_id,
            "bot_configured": bool(self.config.discord_token)
        }




