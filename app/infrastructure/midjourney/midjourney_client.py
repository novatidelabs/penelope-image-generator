"""
Midjourney Infrastructure - Integration with Discord for downloading individual Midjourney images

This module handles:
- Discord API communication and authentication
- Monitoring Discord channels for new Midjourney images
- Downloading individual images (Image #1, #2, #3, #4)
- Extracting metadata and organizing downloads
"""

import asyncio
import aiohttp
import json
import re
import time
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from pathlib import Path
import logging

from app.domain.image_generation.image_manager import ImageProvider


class MidjourneyConfig:
    """Configuration for Midjourney Discord integration"""
    
    def __init__(self, discord_token: str, channel_id: str):
        self.discord_token = discord_token
        self.channel_id = channel_id
        self.base_url = "https://discord.com/api/v9"
        self.timeout = 30  # seconds
        self.check_interval = 30  # seconds between checks
        self.max_messages_per_check = 50
        
        # Individual image patterns to detect
        self.individual_patterns = [
            r"Image #1",
            r"Image #2", 
            r"Image #3",
            r"Image #4"
        ]
        
        # Supported image formats
        self.supported_formats = ['.png', '.jpg', '.jpeg', '.webp']
        
        # Midjourney bot identification
        self.midjourney_bot_username = "Midjourney Bot"
        self.midjourney_bot_id = "936929561302675456"
    
    def get_headers(self) -> Dict[str, str]:
        """Get Discord API headers"""
        return {
            'Authorization': self.discord_token,
            'Content-Type': 'application/json',
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }


class MidjourneyError(Exception):
    """Base exception for Midjourney related errors"""
    pass


class MidjourneyAuthError(MidjourneyError):
    """Exception for authentication related errors"""
    pass


class MidjourneyConnectionError(MidjourneyError):
    """Exception for connection related errors"""
    pass


class IndividualImage:
    """Represents an individual Midjourney image"""
    
    def __init__(self, image_number: int, url: str, filename: str, 
                 message_data: Dict[str, Any]):
        self.image_number = image_number
        self.url = url
        self.filename = filename
        self.message_data = message_data
        self.downloaded_path: Optional[Path] = None
        self.download_timestamp: Optional[str] = None
        self.file_size: Optional[int] = None
        self.extracted_prompt: Optional[str] = None
    
    @property
    def is_downloaded(self) -> bool:
        """Check if image has been downloaded"""
        return self.downloaded_path is not None and self.downloaded_path.exists()
    
    def get_metadata(self) -> Dict[str, Any]:
        """Get comprehensive metadata for this image"""
        return {
            'image_number': self.image_number,
            'original_url': self.url,
            'original_filename': self.filename,
            'downloaded_path': str(self.downloaded_path) if self.downloaded_path else None,
            'download_timestamp': self.download_timestamp,
            'file_size_bytes': self.file_size,
            'extracted_prompt': self.extracted_prompt,
            'message_metadata': {
                'message_id': self.message_data.get('id'),
                'message_timestamp': self.message_data.get('timestamp'),
                'message_content': self.message_data.get('content'),
                'author_username': self.message_data.get('author', {}).get('username'),
                'author_id': self.message_data.get('author', {}).get('id')
            },
            'provider': ImageProvider.MIDJOURNEY.value
        }


class MidjourneyClient:
    """Client for interacting with Discord to download Midjourney images"""
    
    def __init__(self, config: MidjourneyConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.last_check_time = datetime.now() - timedelta(minutes=30)  # Check last 30 minutes initially
    
    async def test_connection(self) -> Tuple[bool, Dict[str, Any]]:
        """Test Discord connection and permissions"""
        
        try:
            url = f"{self.config.base_url}/channels/{self.config.channel_id}/messages"
            params = {'limit': 1}
            
            timeout = aiohttp.ClientTimeout(total=10)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url, headers=self.config.get_headers(), params=params) as response:
                    
                    if response.status == 200:
                        messages = await response.json()
                        return True, {
                            'status': 'connected',
                            'channel_accessible': True,
                            'recent_messages': len(messages),
                            'permissions': 'read_messages'
                        }
                    
                    elif response.status == 401:
                        return False, {
                            'status': 'authentication_failed',
                            'error': 'Invalid Discord token'
                        }
                    
                    elif response.status == 403:
                        return False, {
                            'status': 'access_forbidden',
                            'error': 'No permission to access channel'
                        }
                    
                    elif response.status == 404:
                        return False, {
                            'status': 'channel_not_found',
                            'error': 'Channel not found or not accessible'
                        }
                    
                    else:
                        return False, {
                            'status': 'connection_failed',
                            'error': f'HTTP {response.status}',
                            'status_code': response.status
                        }
                        
        except asyncio.TimeoutError:
            return False, {
                'status': 'timeout',
                'error': 'Connection timeout'
            }
        except Exception as e:
            return False, {
                'status': 'connection_error',
                'error': str(e)
            }
    
    async def fetch_recent_messages(self) -> List[Dict[str, Any]]:
        """Fetch recent messages from Discord channel"""
        
        try:
            url = f"{self.config.base_url}/channels/{self.config.channel_id}/messages"
            
            # Calculate timestamp for filtering
            after_timestamp = int(self.last_check_time.timestamp() * 1000)
            
            params = {
                'limit': self.config.max_messages_per_check,
                'after': after_timestamp
            }
            
            timeout = aiohttp.ClientTimeout(total=self.config.timeout)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url, headers=self.config.get_headers(), params=params) as response:
                    
                    if response.status == 200:
                        messages = await response.json()
                        self.logger.debug(f"Fetched {len(messages)} recent messages")
                        return messages
                    
                    elif response.status == 401:
                        raise MidjourneyAuthError("Discord authentication failed - check user token")
                    
                    elif response.status == 403:
                        raise MidjourneyAuthError("Discord access forbidden - check channel permissions")
                    
                    elif response.status == 429:
                        # Rate limited
                        retry_after = response.headers.get('Retry-After', '60')
                        raise MidjourneyConnectionError(f"Rate limited - retry after {retry_after} seconds")
                    
                    else:
                        raise MidjourneyConnectionError(f"Discord API error: HTTP {response.status}")
                        
        except asyncio.TimeoutError:
            raise MidjourneyConnectionError("Request timeout")
        except (MidjourneyAuthError, MidjourneyConnectionError):
            raise
        except Exception as e:
            raise MidjourneyConnectionError(f"Error fetching messages: {str(e)}")
    
    def is_midjourney_message(self, message: Dict[str, Any]) -> bool:
        """Check if message is from Midjourney bot"""
        
        author = message.get('author', {})
        
        # Check by username
        if author.get('username') == self.config.midjourney_bot_username:
            return True
        
        # Check by bot ID
        if author.get('id') == self.config.midjourney_bot_id:
            return True
        
        return False
    
    def extract_individual_images(self, message: Dict[str, Any]) -> List[IndividualImage]:
        """Extract individual images from Midjourney message"""
        
        if not self.is_midjourney_message(message):
            return []
        
        attachments = message.get('attachments', [])
        if not attachments:
            return []
        
        individual_images = []
        content = message.get('content', '')
        
        # Extract prompt from message content
        extracted_prompt = self._extract_prompt_from_content(content)
        
        for attachment in attachments:
            filename = attachment.get('filename', '')
            
            # Check if it's an image file
            if not any(filename.lower().endswith(fmt) for fmt in self.config.supported_formats):
                continue
            
            # Look for individual image patterns in the message content or attachment URL
            image_numbers = self._find_individual_image_numbers(content, attachment.get('url', ''))
            
            if image_numbers:
                for image_number in image_numbers:
                    individual_image = IndividualImage(
                        image_number=image_number,
                        url=attachment['url'],
                        filename=filename,
                        message_data=message
                    )
                    individual_image.extracted_prompt = extracted_prompt
                    individual_images.append(individual_image)
            else:
                # If no specific number found, treat as general Midjourney image
                # and try to determine number from filename or URL patterns
                inferred_number = self._infer_image_number(filename, attachment.get('url', ''))
                if inferred_number:
                    individual_image = IndividualImage(
                        image_number=inferred_number,
                        url=attachment['url'],
                        filename=filename,
                        message_data=message
                    )
                    individual_image.extracted_prompt = extracted_prompt
                    individual_images.append(individual_image)
        
        return individual_images
    
    def _extract_prompt_from_content(self, content: str) -> Optional[str]:
        """Extract prompt from Midjourney message content"""
        
        if not content:
            return None
        
        # Midjourney messages often contain the prompt between "**" markers
        if "**" in content:
            parts = content.split("**")
            if len(parts) >= 2:
                prompt = parts[1].strip()
                # Remove common Midjourney parameters
                prompt = re.sub(r'--\w+\s+\S+', '', prompt).strip()
                return prompt
        
        # Alternative: extract everything before " --" (parameters)
        if " --" in content:
            prompt = content.split(" --")[0].strip()
            return prompt
        
        # Fallback: return cleaned content
        cleaned_content = content.strip()
        if len(cleaned_content) > 10:  # Reasonable prompt length
            return cleaned_content
        
        return None
    
    def _find_individual_image_numbers(self, content: str, url: str) -> List[int]:
        """Find individual image numbers in content or URL"""
        
        numbers = []
        search_text = f"{content} {url}".lower()
        
        for pattern in self.config.individual_patterns:
            if re.search(pattern.lower(), search_text):
                # Extract number from pattern
                match = re.search(r'image #(\d+)', pattern.lower())
                if match:
                    numbers.append(int(match.group(1)))
        
        return list(set(numbers))  # Remove duplicates
    
    def _infer_image_number(self, filename: str, url: str) -> Optional[int]:
        """Infer image number from filename or URL patterns"""
        
        # Look for patterns like "image_1", "img1", "1_of_4", etc.
        patterns = [
            r'image[_-]?(\d+)',
            r'img(\d+)',
            r'(\d+)_of_\d+',
            r'_(\d+)\.',
            r'-(\d+)\.'
        ]
        
        search_text = f"{filename} {url}".lower()
        
        for pattern in patterns:
            match = re.search(pattern, search_text)
            if match:
                number = int(match.group(1))
                if 1 <= number <= 4:  # Valid Midjourney image numbers
                    return number
        
        return None
    
    async def download_individual_image(self, individual_image: IndividualImage, 
                                      output_directory: Path) -> bool:
        """Download individual image to specified directory"""
        
        try:
            # Ensure output directory exists
            output_directory.mkdir(parents=True, exist_ok=True)
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            clean_prompt = self._clean_filename(individual_image.extracted_prompt or "unknown")
            
            filename = f"midjourney_individual_{timestamp}_#{individual_image.image_number}_{clean_prompt}.png"
            file_path = output_directory / filename
            
            # Download image
            timeout = aiohttp.ClientTimeout(total=60)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(individual_image.url) as response:
                    
                    if response.status == 200:
                        image_data = await response.read()
                        
                        # Save image
                        with open(file_path, 'wb') as f:
                            f.write(image_data)
                        
                        # Update individual image info
                        individual_image.downloaded_path = file_path
                        individual_image.download_timestamp = datetime.now().isoformat()
                        individual_image.file_size = len(image_data)
                        
                        self.logger.info(f"Downloaded individual image #{individual_image.image_number}: {filename}")
                        return True
                    
                    else:
                        self.logger.error(f"Failed to download image: HTTP {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"Error downloading individual image: {e}")
            return False
    
    def _clean_filename(self, text: str) -> str:
        """Clean text for use in filename"""
        if not text:
            return "untitled"
        
        # Remove/replace invalid characters
        clean_text = "".join(c for c in text if c.isalnum() or c in (' ', '-', '_'))
        clean_text = clean_text.replace(' ', '_')
        
        # Limit length
        if len(clean_text) > 30:
            clean_text = clean_text[:30]
        
        return clean_text or "untitled"
    
    async def monitor_for_individual_images(self, output_directory: Path, 
                                          duration_seconds: Optional[int] = None) -> List[IndividualImage]:
        """Monitor Discord channel for new individual Midjourney images"""
        
        self.logger.info(f"Starting Midjourney monitoring for individual images")
        self.logger.info(f"Channel: {self.config.channel_id}")
        self.logger.info(f"Check interval: {self.config.check_interval} seconds")
        
        if duration_seconds:
            self.logger.info(f"Duration: {duration_seconds} seconds")
        
        downloaded_images = []
        start_time = time.time()
        check_count = 0
        
        try:
            while True:
                check_count += 1
                current_time = datetime.now().strftime("%H:%M:%S")
                
                self.logger.info(f"🔍 Check #{check_count} - {current_time}")
                
                try:
                    # Fetch recent messages
                    messages = await self.fetch_recent_messages()
                    
                    if not messages:
                        self.logger.info("⏳ No new messages found")
                    else:
                        self.logger.info(f"📨 Found {len(messages)} new messages")
                        
                        # Process messages for individual images
                        for message in messages:
                            individual_images = self.extract_individual_images(message)
                            
                            for individual_image in individual_images:
                                self.logger.info(
                                    f"🎨 Found individual image #{individual_image.image_number}: "
                                    f"{individual_image.extracted_prompt[:50] if individual_image.extracted_prompt else 'No prompt'}..."
                                )
                                
                                # Download image
                                success = await self.download_individual_image(individual_image, output_directory)
                                
                                if success:
                                    downloaded_images.append(individual_image)
                                    self.logger.info(f"✅ Downloaded: {individual_image.downloaded_path.name}")
                                else:
                                    self.logger.error(f"❌ Failed to download image #{individual_image.image_number}")
                    
                    # Update last check time
                    self.last_check_time = datetime.now()
                    
                except (MidjourneyAuthError, MidjourneyConnectionError) as e:
                    self.logger.error(f"❌ Monitoring error: {e}")
                    break
                
                # Check duration limit
                if duration_seconds:
                    elapsed = time.time() - start_time
                    if elapsed >= duration_seconds:
                        self.logger.info(f"⏰ Duration limit reached ({duration_seconds}s)")
                        break
                
                # Wait before next check
                self.logger.info(f"⏳ Waiting {self.config.check_interval} seconds...")
                await asyncio.sleep(self.config.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info("🛑 Monitoring stopped by user")
        except Exception as e:
            self.logger.error(f"❌ Unexpected error during monitoring: {e}")
        
        self.logger.info(f"📊 Monitoring complete: {len(downloaded_images)} individual images downloaded")
        return downloaded_images
    
    async def single_check_for_images(self, output_directory: Path) -> List[IndividualImage]:
        """Perform single check for new individual images"""
        
        self.logger.info("🔍 Performing single check for individual Midjourney images")
        
        try:
            # Fetch recent messages
            messages = await self.fetch_recent_messages()
            downloaded_images = []
            
            if not messages:
                self.logger.info("⏳ No new messages found")
                return downloaded_images
            
            self.logger.info(f"📨 Processing {len(messages)} messages")
            
            # Process messages for individual images
            for message in messages:
                individual_images = self.extract_individual_images(message)
                
                for individual_image in individual_images:
                    self.logger.info(
                        f"🎨 Found individual image #{individual_image.image_number}"
                    )
                    
                    # Download image
                    success = await self.download_individual_image(individual_image, output_directory)
                    
                    if success:
                        downloaded_images.append(individual_image)
                        self.logger.info(f"✅ Downloaded successfully")
                    else:
                        self.logger.error(f"❌ Download failed")
            
            # Update last check time
            self.last_check_time = datetime.now()
            
            return downloaded_images
            
        except (MidjourneyAuthError, MidjourneyConnectionError) as e:
            self.logger.error(f"❌ Check failed: {e}")
            raise
        except Exception as e:
            self.logger.error(f"❌ Unexpected error: {e}")
            raise MidjourneyError(f"Single check failed: {str(e)}")


class MidjourneyService:
    """High-level service for Midjourney operations"""
    
    def __init__(self, discord_token: str, channel_id: str):
        self.config = MidjourneyConfig(discord_token, channel_id)
        self.client = MidjourneyClient(self.config)
        self.logger = logging.getLogger(__name__)
    
    async def check_availability(self) -> Tuple[bool, Dict[str, Any]]:
        """Check if Midjourney service is available"""
        return await self.client.test_connection()
    
    async def download_recent_individual_images(self, output_directory: Path) -> List[IndividualImage]:
        """Download recent individual images from Discord channel"""
        
        self.logger.info("🎨 Starting download of recent individual Midjourney images")
        
        try:
            images = await self.client.single_check_for_images(output_directory)
            
            if images:
                self.logger.info(f"✅ Downloaded {len(images)} individual images")
                
                # Save metadata
                await self._save_download_metadata(images, output_directory)
            else:
                self.logger.info("⏳ No new individual images found")
            
            return images
            
        except Exception as e:
            self.logger.error(f"❌ Download failed: {e}")
            raise
    
    async def start_continuous_monitoring(self, output_directory: Path, 
                                        duration_seconds: Optional[int] = None) -> List[IndividualImage]:
        """Start continuous monitoring for individual images"""
        
        return await self.client.monitor_for_individual_images(output_directory, duration_seconds)
    
    async def _save_download_metadata(self, images: List[IndividualImage], 
                                    output_directory: Path):
        """Save metadata for downloaded images"""
        
        metadata = {
            'download_session': {
                'timestamp': datetime.now().isoformat(),
                'total_images': len(images),
                'output_directory': str(output_directory)
            },
            'individual_images': [img.get_metadata() for img in images],
            'service_info': {
                'provider': 'Midjourney',
                'channel_id': self.config.channel_id,
                'patterns_detected': self.config.individual_patterns
            }
        }
        
        metadata_file = output_directory / "midjourney_download_metadata.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"💾 Saved metadata: {metadata_file.name}")
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get service status information"""
        
        return {
            'service_name': 'Midjourney Discord Integration',
            'provider': ImageProvider.MIDJOURNEY.value,
            'configuration': {
                'channel_id': self.config.channel_id,
                'check_interval': self.config.check_interval,
                'supported_formats': self.config.supported_formats,
                'individual_patterns': self.config.individual_patterns
            },
            'last_checked': datetime.now().isoformat()
        }
