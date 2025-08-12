#!/usr/bin/env python3
"""
🖼️ REVE AI IMAGE GENERATOR
============================

A professional-grade automated image generation system for Reve AI platform
using domain-driven design principles, clean architecture, and intelligent automation.

Architecture Overview:
- Domain Layer: Core business logic and entities
- Application Layer: Use cases and orchestration
- Infrastructure Layer: External integrations (Playwright, file system)
- Interface Layer: CLI and user interactions

Author: AI Assistant
Version: 2.0.0
License: MIT
"""

import asyncio
import os
import sys
import time
import re
import base64
import requests
from datetime import datetime
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum
from playwright.async_api import async_playwright, Page, Browser


# =============================================================================
# DOMAIN LAYER - Core Business Logic
# =============================================================================

class PageState(Enum):
    """Enumeration of possible page states during automation."""
    UNKNOWN = "unknown"
    NEEDS_LOGIN = "needs_login"
    LOGGING_IN = "logging_in"
    READY = "ready"
    GENERATING = "generating"
    COMPLETED = "completed"
    ERROR = "error"


@dataclass
class ImageGenerationRequest:
    """Domain entity representing an image generation request."""
    prompt: str
    email: str
    password: str
    timeout: int = 180
    headless: bool = False
    
    def __post_init__(self):
        """Validate the request after initialization."""
        if not self.prompt.strip():
            raise ValueError("Prompt cannot be empty")
        if not self.email or not self.password:
            raise ValueError("Email and password are required")


@dataclass
class GeneratedImage:
    """Domain entity representing a generated image."""
    url: str
    local_path: str
    file_size: int
    prompt: str
    timestamp: datetime = field(default_factory=datetime.now)
    image_id: str = ""
    
    @property
    def filename(self) -> str:
        """Extract filename from local path."""
        return os.path.basename(self.local_path)
    

@dataclass
class GenerationResult:
    """Domain entity representing the complete generation result."""
    success: bool
    images: List[GeneratedImage] = field(default_factory=list)
    execution_time: float = 0.0
    error_message: Optional[str] = None
    
    @property
    def total_images(self) -> int:
        """Total number of generated images."""
        return len(self.images)
    
    @property
    def total_size(self) -> int:
        """Total size of all images in bytes."""
        return sum(img.file_size for img in self.images)


# =============================================================================
# DOMAIN SERVICES - Business Logic
# =============================================================================

class PromptValidator:
    """Service for validating and sanitizing user prompts."""
    
    MIN_LENGTH = 3
    MAX_LENGTH = 1024
    
    @classmethod
    def validate(cls, prompt: str) -> bool:
        """Validate if prompt meets requirements."""
        if not prompt or len(prompt.strip()) < cls.MIN_LENGTH:
            return False
        if len(prompt) > cls.MAX_LENGTH:
            return False
        return True
    
    @classmethod
    def sanitize(cls, prompt: str) -> str:
        """Sanitize prompt for safe usage."""
        return re.sub(r'[^\w\s\-.,!?]', '', prompt.strip())


# =============================================================================
# APPLICATION LAYER - Use Cases and Orchestration
# =============================================================================

class ImageGenerationUseCase:
    """
    Main use case for automated image generation.
    Orchestrates the entire process from login to image download.
    """
    
    def __init__(self, 
                 browser_service: 'BrowserService',
                 authentication_service: 'AuthenticationService',
                 generation_service: 'GenerationService',
                 download_service: 'DownloadService'):
        self.browser_service = browser_service
        self.authentication_service = authentication_service
        self.generation_service = generation_service
        self.download_service = download_service
    
    async def execute(self, request: ImageGenerationRequest) -> GenerationResult:
        """
        Execute the complete image generation workflow.
        
        Args:
            request: The image generation request
            
        Returns:
            GenerationResult containing success status and generated images
        """
        start_time = time.time()
        session = None
        images = []
        
        try:
            # Validate request
            if not PromptValidator.validate(request.prompt):
                return GenerationResult(
                    success=False,
                    error_message="Invalid prompt: must be 3-1024 characters"
                )
            
            print(f"🖼️ REVE AI IMAGE GENERATOR - Starting generation")
            print(f"📝 Prompt: '{request.prompt}'")
            print(f"📧 Email: {request.email}")
            
            # Initialize browser session
            session = await self.browser_service.create_session(request.headless)
            
            async with session:
                page = session.page
                
                # Navigate to Reve AI
                await page.goto("https://preview.reve.art/app", 
                              wait_until='networkidle', timeout=20000)
                
                # Authenticate user
                auth_success = await self.authentication_service.authenticate(
                    page, request.email, request.password
                )
                
                if not auth_success:
                    return GenerationResult(
                        success=False,
                        error_message="Authentication failed"
                    )
                
                # Generate images
                image_urls = await self.generation_service.generate_images(
                    page, request.prompt, request.timeout
                )
                
                if not image_urls:
                    return GenerationResult(
                        success=False,
                        error_message="No images were generated"
                    )
                
                # Download images
                images = await self.download_service.download_images(
                    page, image_urls, request.prompt
                )
                
        except Exception as e:
            execution_time = time.time() - start_time
            # If we have images, still consider it a success
            if images:
                return GenerationResult(
                    success=True,
                    images=images,
                    execution_time=execution_time
                )
            else:
                return GenerationResult(
                    success=False,
                    error_message=f"Unexpected error: {str(e)}",
                    execution_time=execution_time
                )
        
        # Success case
        execution_time = time.time() - start_time
        return GenerationResult(
            success=True,
            images=images,
            execution_time=execution_time
        )


# =============================================================================
# INFRASTRUCTURE LAYER - External Service Adapters
# =============================================================================

class ConfigurationService:
    """Service for loading and managing configuration from environment files."""
    
    DEFAULT_FILES = ['config.env', '.env', 'reve.env']
    
    @classmethod
    def load_config(cls) -> Dict[str, str]:
        """Load configuration from environment files."""
        config = {}
        
        for config_file in cls.DEFAULT_FILES:
            if os.path.exists(config_file):
                print(f"📄 Loading configuration from: {config_file}")
                try:
                    with open(config_file, 'r') as f:
                        for line in f:
                            line = line.strip()
                            if line and not line.startswith('#') and '=' in line:
                                key, value = line.split('=', 1)
                                config[key.strip()] = value.strip()
                    break
                except Exception as e:
                    print(f"⚠️ Error reading {config_file}: {e}")
                    continue
        
        return config
    

class BrowserSession:
    """Context manager for browser session lifecycle."""
    
    def __init__(self, playwright, browser: Browser, page: Page):
        self.playwright = playwright
        self.browser = browser
        self.page = page
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        try:
            await self.browser.close()
        except:
            pass
        try:
            # Properly close playwright
            if hasattr(self.playwright, '_cleanup'):
                await self.playwright._cleanup()
            else:
                # Alternative cleanup method
                await self.playwright.stop()
        except:
            pass


class BrowserService:
    """Service for managing browser automation with anti-detection capabilities."""
    
    ANTI_DETECTION_ARGS = [
        '--disable-blink-features=AutomationControlled',
        '--disable-web-security',
        '--no-first-run',
        '--disable-extensions',
        '--start-maximized'
    ]
    
    USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
    
    async def create_session(self, headless: bool = False) -> BrowserSession:
        """
        Create a new browser session with anti-detection configuration.
        
        Args:
            headless: Whether to run in headless mode
            
        Returns:
            BrowserSession context manager
        """
        playwright = await async_playwright().__aenter__()
        
        browser = await playwright.chromium.launch(
            headless=headless,
            args=self.ANTI_DETECTION_ARGS
        )
        
        context = await browser.new_context(
            viewport={"width": 1400, "height": 900},
            user_agent=self.USER_AGENT
        )
        
        page = await context.new_page()
        
        # Inject anti-detection scripts
        await page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
            delete window.__playwright;
            window.chrome = { runtime: {} };
        """)
        
        return BrowserSession(playwright, browser, page)


class PageStateAnalyzer:
    """Service for analyzing and determining current page state."""
    
    async def analyze_state(self, page: Page) -> PageState:
        """
        Analyze current page state based on visible elements and URL.
        
        Args:
            page: The Playwright page instance
            
        Returns:
            Current PageState
        """
        try:
            current_url = page.url
            
            # Check for login elements
            login_elements = await page.query_selector_all(
                'input[type="email"], input[type="password"]'
            )
            visible_login = [elem for elem in login_elements if await elem.is_visible()]
            
            # Check for main interface elements
            main_elements = await page.query_selector_all(
                'rv-tagarea, rv-gradient-button, .generate'
            )
            visible_main = [elem for elem in main_elements if await elem.is_visible()]
            
            print(f"🔍 Page analysis - URL: {current_url}")
            print(f"   Login elements: {len(visible_login)}")
            print(f"   Main elements: {len(visible_main)}")
            
            # Determine state based on analysis
            if len(visible_login) > 0:
                return PageState.NEEDS_LOGIN
            elif "/app" in current_url and len(visible_main) > 0:
                return PageState.READY
            elif "login" in current_url.lower():
                return PageState.NEEDS_LOGIN
            else:
                return PageState.UNKNOWN
                
        except Exception as e:
            print(f"❌ Error analyzing page state: {e}")
            return PageState.ERROR


class AuthenticationService:
    """Service for handling user authentication on Reve AI platform."""
    
    def __init__(self, state_analyzer: PageStateAnalyzer):
        self.state_analyzer = state_analyzer
    
    async def authenticate(self, page: Page, email: str, password: str) -> bool:
        """
        Authenticate user with email and password.
        
        Args:
            page: The Playwright page instance
            email: User email
            password: User password
            
        Returns:
            True if authentication successful, False otherwise
        """
        try:
            print("🔐 Starting authentication process...")
            
            # Check if already authenticated
            current_state = await self.state_analyzer.analyze_state(page)
            if current_state == PageState.READY:
                print("✅ Already authenticated")
                return True
            
            if current_state != PageState.NEEDS_LOGIN:
                print(f"❌ Unexpected state for login: {current_state}")
                return False
            
            # Fill email field
            email_field = await page.wait_for_selector('input[name="email"]', timeout=5000)
            await email_field.fill(email)
            print(f"📧 Email entered: {email}")
            
            # Fill password field
            password_field = await page.wait_for_selector('input[name="password"]', timeout=5000)
            await password_field.fill(password)
            print("🔑 Password entered")
            
            # Submit login form
            login_button = await page.wait_for_selector('button[type="submit"]', timeout=5000)
            
            # Wait for navigation after login
            async with page.expect_navigation(timeout=10000):
                await login_button.click()
            print("🚀 Login form submitted")
            
            # Additional wait for page to stabilize
            await asyncio.sleep(2)
            
            # Wait for authentication completion
            return await self._wait_for_login_completion(page)
            
        except Exception as e:
            print(f"❌ Authentication error: {e}")
            return False
    
    async def _wait_for_login_completion(self, page: Page, max_attempts: int = 30) -> bool:
        """Wait for login process to complete."""
        print("⏳ Waiting for login completion...")
        
        for attempt in range(max_attempts):
            await asyncio.sleep(1)
            
            try:
                # Check URL change as primary indicator
                current_url = page.url
                if "/app" in current_url and "login" not in current_url:
                    print("✅ Authentication completed (URL changed)")
                    
                    # Additional verification with state analysis
                    await asyncio.sleep(1)  # Let page stabilize
                    current_state = await self.state_analyzer.analyze_state(page)
                    
                    if current_state == PageState.READY:
                        print("✅ Authentication completed successfully")
                        return True
                    elif current_state != PageState.ERROR:
                        # URL changed but not fully ready yet, continue waiting
                                    continue
                            
                # Try state analysis if URL hasn't changed yet
                current_state = await self.state_analyzer.analyze_state(page)
                
                if current_state == PageState.READY:
                    print("✅ Authentication completed successfully")
                    return True
                elif current_state == PageState.ERROR:
                    print("❌ Authentication failed")
                    return False
                    
            except Exception as e:
                # Ignore context errors during navigation
                if "context was destroyed" in str(e).lower():
                    print(f"⏳ Page still navigating... (attempt {attempt+1})")
                    continue
                else:
                    print(f"❌ Unexpected error during login wait: {e}")
                    return False
        
        print("❌ Authentication timeout")
        return False


class GenerationService:
    """Service for managing image generation process on Reve AI."""
    
    PROMPT_SELECTORS = [
        'rv-tagarea#prompt-content',
        'rv-tagarea',
        'textarea[placeholder*="prompt" i]',
        'div[contenteditable="true"]'
    ]
    
    BUTTON_SELECTORS = [
        'rv-gradient-button.generate',
        'rv-gradient-button',
        'sl-button',
        'button[type="submit"]'
    ]
    
    async def generate_images(self, page: Page, prompt: str, timeout: int) -> List[str]:
        """
        Generate images using the provided prompt.
        
        Args:
            page: The Playwright page instance
            prompt: The text prompt for image generation
            timeout: Maximum time to wait for generation
            
        Returns:
            List of image URLs
        """
        try:
            print("🎨 Starting image generation...")
            
            # CRITICAL FIX: Clear page to ensure only NEW images are downloaded
            print("🧹 Clearing page to remove old images...")
            await page.goto("https://preview.reve.art/app", wait_until="networkidle")
            await page.wait_for_timeout(2000)
            print("✅ Page cleared - only new images will be captured")
            
            # Find and fill prompt field
            prompt_field = await self._find_prompt_field(page)
            if not prompt_field:
                print("❌ Prompt field not found")
                return []
            
            success = await self._insert_prompt(page, prompt_field, prompt)
            if not success:
                print("❌ Failed to insert prompt")
                return []
            
            print(f"✅ Prompt inserted: '{prompt}'")
            
            # Find and click generate button
            generate_button = await self._find_generate_button(page)
            if not generate_button:
                print("❌ Generate button not found")
                return []
        
            # Setup URL capture
            captured_urls = []
            
            def capture_image_urls(response):
                url = response.url
                if '/image/' in url and 'reve.art' in url and '/url/filename/' in url:
                    # Improve image quality by modifying URL parameters
                    high_quality_url = self._enhance_image_url_quality(url)
                    captured_urls.append(high_quality_url)
                    print(f"📸 Image URL captured: {high_quality_url}")
            
            page.on('response', capture_image_urls)
            
            # Start generation
            print("🚀 Starting image generation...")
            await generate_button.click()
            
            # Wait for generation completion
            return await self._wait_for_generation(captured_urls, timeout)
            
        except Exception as e:
            print(f"❌ Generation error: {e}")
            return []
    
    def _enhance_image_url_quality(self, url: str) -> str:
        """Enhance image URL for higher quality download."""
        try:
            # Remove or modify quality parameters for higher resolution
            import re
            from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
            
            # Parse the URL
            parsed = urlparse(url)
            query_params = parse_qs(parsed.query)
            
            # Enhance quality parameters
            enhanced_params = {}
            for key, values in query_params.items():
                if key == 'height':
                    # Increase height for better quality
                    enhanced_params[key] = ['1024']  # Much higher resolution
                elif key == 'width':
                    # Increase width for better quality
                    enhanced_params[key] = ['1024']  # Much higher resolution
                elif key == 'fit':
                    # Use 'max' instead of 'contain' for better quality
                    enhanced_params[key] = ['max']
                else:
                    enhanced_params[key] = values
            
            # If no height was specified, add high-quality parameters
            if 'height' not in enhanced_params:
                enhanced_params['height'] = ['1024']
                enhanced_params['width'] = ['1024']
                enhanced_params['fit'] = ['max']
                enhanced_params['quality'] = ['95']  # High JPEG quality
            
            # Rebuild URL with enhanced parameters
            new_query = urlencode(enhanced_params, doseq=True)
            enhanced_url = urlunparse((
                parsed.scheme,
                parsed.netloc,
                parsed.path,
                parsed.params,
                new_query,
                parsed.fragment
            ))
            
            print(f"🎨 Enhanced URL quality: {enhanced_url}")
            return enhanced_url
            
        except Exception as e:
            print(f"⚠️  URL enhancement failed, using original: {e}")
            return url
    
    async def _find_prompt_field(self, page: Page):
        """Find the prompt input field using multiple strategies."""
        for selector in self.PROMPT_SELECTORS:
            try:
                element = await page.wait_for_selector(selector, timeout=3000)
                if element and await element.is_visible():
                    print(f"✅ Prompt field found: {selector}")
                    return element
            except:
                continue
        return None
    
    async def _find_generate_button(self, page: Page):
        """Find the generate button using multiple strategies."""
        for selector in self.BUTTON_SELECTORS:
            try:
                element = await page.wait_for_selector(selector, timeout=3000)
                if element and await element.is_visible():
                    # Check if button is enabled
                    is_disabled = await element.get_attribute('disabled')
                    if is_disabled is None:
                        print(f"✅ Generate button found and enabled: {selector}")
                        return element
                    else:
                        # Wait for button to be enabled
                        for _ in range(10):
                            await asyncio.sleep(1)
                            is_disabled = await element.get_attribute('disabled')
                            if is_disabled is None:
                                print(f"✅ Generate button enabled: {selector}")
                                return element
            except:
                continue
        return None
    
    async def _insert_prompt(self, page: Page, field, prompt: str) -> bool:
        """Insert prompt into the field using multiple strategies."""
        try:
            await field.click()
            await asyncio.sleep(0.3)
            
            # Strategy 1: Find internal input element
            try:
                internal_input = await field.query_selector('input, textarea, [contenteditable]')
                if internal_input:
                    await internal_input.click()
                    await internal_input.fill(prompt)
                    
                    # Verify insertion
                    value = await internal_input.evaluate('el => el.value || el.textContent')
                    if prompt.lower() in value.lower():
                        return True
            except:
                pass
            
            # Strategy 2: Direct field manipulation
            try:
                await field.evaluate(f'''
                    el => {{
                        el.value = "{prompt}";
                        el.textContent = "{prompt}";
                        el.innerText = "{prompt}";
                        
                        el.dispatchEvent(new Event("input", {{bubbles: true}}));
                        el.dispatchEvent(new Event("change", {{bubbles: true}}));
                    }}
                ''')
                
                # Verify insertion
                value = await field.evaluate('el => el.value || el.textContent || el.innerText')
                if prompt.lower() in value.lower():
                    return True
            except:
                pass
            
            # Strategy 3: Keyboard simulation
            try:
                await field.click()
                await page.keyboard.press('Control+A')
                await page.keyboard.type(prompt)
                
                # Verify insertion
                value = await field.evaluate('el => el.value || el.textContent || el.innerText')
                if prompt.lower() in value.lower():
                    return True
            except:
                pass
            
            return False
                        
        except Exception as e:
            print(f"❌ Error inserting prompt: {e}")
            return False
    
    async def _wait_for_generation(self, captured_urls: List[str], timeout: int) -> List[str]:
        """Wait for image generation to complete."""
        print(f"⏳ Waiting for image generation (max {timeout}s)...")
        
        for attempt in range(timeout):
            await asyncio.sleep(1)
            
            if len(captured_urls) > 0 and attempt > 30:
                print(f"✅ Generation completed: {len(captured_urls)} images captured")
                return captured_urls.copy()
            
            if attempt % 20 == 0 and attempt > 0:
                print(f"⏳ Still generating... {attempt}s ({len(captured_urls)} images)")
        
        print(f"⏳ Generation timeout, returning {len(captured_urls)} captured images")
        return captured_urls.copy()


class DownloadService:
    """Service for downloading generated images."""
    
    def __init__(self, download_folder: str = "downloaded-images"):
        self.download_folder = download_folder
        os.makedirs(download_folder, exist_ok=True)
    
    async def download_images(self, page: Page, urls: List[str], prompt: str) -> List[GeneratedImage]:
        """
        Download all images from the provided URLs.
        
        Args:
            page: The Playwright page instance (for authenticated requests)
            urls: List of image URLs to download
            prompt: The original prompt (for filename generation)
            
        Returns:
            List of GeneratedImage objects
        """
        print(f"📥 Downloading {len(urls)} images...")
        downloaded_images = []
        
        for i, url in enumerate(urls):
            try:
                print(f"📥 Downloading image {i+1}/{len(urls)}...")
                
                # Use Playwright's authenticated session to download
                response = await page.request.get(url)
                
                if response.status == 200:
                    content = await response.body()
                    
                    if len(content) > 3000:  # Verify it's a real image
                        image = await self._save_image(content, url, prompt, i)
                        if image:
                            downloaded_images.append(image)
                            print(f"✅ Downloaded: {image.filename} ({image.file_size:,} bytes)")
                    else:
                        print(f"⚠️ File too small: {len(content)} bytes")
                else:
                    print(f"❌ HTTP error {response.status}")
                    
            except Exception as e:
                print(f"❌ Error downloading {url}: {e}")
                continue
        
        print(f"🎉 Download completed: {len(downloaded_images)}/{len(urls)} images")
        return downloaded_images
    
    async def _save_image(self, content: bytes, url: str, prompt: str, index: int) -> Optional[GeneratedImage]:
        """Save image content to file and return GeneratedImage object."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Extract image ID from URL
            image_id = ""
            if '/image/' in url:
                parts = url.split('/image/')
                if len(parts) > 1:
                    image_id = parts[1].split('/')[0][:8]
            
            # Create safe filename
            safe_prompt = re.sub(r'[^\w\s-]', '', prompt.replace(' ', '_'))[:25]
            filename = f"reve_ai_{safe_prompt}_{image_id}_{index+1}_{timestamp}.png"
            filepath = os.path.join(self.download_folder, filename)
            
            # Write file
            with open(filepath, 'wb') as f:
                f.write(content)
            
            return GeneratedImage(
                url=url,
                local_path=filepath,
                file_size=len(content),
                prompt=prompt,
                image_id=image_id
            )
            
        except Exception as e:
            print(f"⚠️ Error saving image: {e}")
            return None


# =============================================================================
# INTERFACE LAYER - CLI and Application Entry Point
# =============================================================================

class ReveAIImageGenerator:
    """
    Main application class that coordinates all services for image generation.
    
    This class follows the dependency injection pattern and acts as the
    composition root for the entire application.
    """
    
    def __init__(self):
        """Initialize the image generator with all required services."""
        self.config = ConfigurationService.load_config()
        
        # Validate configuration
        self._validate_configuration()
        
        # Initialize services
        self.browser_service = BrowserService()
        self.state_analyzer = PageStateAnalyzer()
        self.authentication_service = AuthenticationService(self.state_analyzer)
        self.generation_service = GenerationService()
        self.download_service = DownloadService()
        
        # Initialize use case
        self.generation_use_case = ImageGenerationUseCase(
            self.browser_service,
            self.authentication_service,
            self.generation_service,
            self.download_service
        )
    
    def _validate_configuration(self):
        """Validate that required configuration is present."""
        required_keys = ['REVE_EMAIL', 'REVE_PASSWORD']
        
        for key in required_keys:
            if not self.config.get(key) or self.config.get(key) == 'YOUR_PASSWORD_HERE':
                raise ValueError(f"Missing or invalid configuration: {key}")
    
    async def generate_image(self, prompt: str) -> GenerationResult:
        """
        Generate an image with the given prompt.
        
        Args:
            prompt: The text description for image generation
            
        Returns:
            GenerationResult containing the outcome of the generation
        """
        # Create request object
        request = ImageGenerationRequest(
            prompt=prompt,
            email=self.config['REVE_EMAIL'],
            password=self.config['REVE_PASSWORD'],
            timeout=int(self.config.get('REVE_TIMEOUT', '180')),
            headless=self.config.get('REVE_HEADLESS', 'false').lower() == 'true'
        )
        
        # Execute generation
        return await self.generation_use_case.execute(request)
    
    def print_result(self, result: GenerationResult):
        """Print formatted generation result."""
        print("-" * 60)
        
        if result.success:
            print(f"🏆 GENERATION SUCCESSFUL!")
            print(f"⚡ Execution time: {result.execution_time:.1f}s")
            print(f"📁 {result.total_images} images generated:")
            
            for i, image in enumerate(result.images, 1):
                print(f"   {i}. {image.filename} ({image.file_size:,} bytes)")
            
            print(f"📊 Total size: {result.total_size:,} bytes")
            print(f"✅ All images saved to: downloaded-images/")
        else:
            print(f"❌ GENERATION FAILED!")
            print(f"⚡ Execution time: {result.execution_time:.1f}s")
            print(f"💬 Error: {result.error_message}")


# =============================================================================
# APPLICATION ENTRY POINT
# =============================================================================

async def main():
    """Main application entry point."""
    if len(sys.argv) < 2:
        print("🖼️ REVE AI IMAGE GENERATOR")
        print("=" * 50)
        print("🚀 USAGE: python3 reve_ai_generator.py 'your prompt here'")
        print("\n✨ FEATURES:")
        print("   🤖 Intelligent automation with domain-driven design")
        print("   🔐 Automatic authentication from config.env")
        print("   📝 Smart prompt insertion and validation")
        print("   🖼️ Real image download (not screenshots)")
        print("   🛡️ Anti-detection browser configuration")
        print("   📊 Comprehensive error handling and reporting")
        print("\n🔧 CONFIGURATION:")
        print("   Edit config.env with your credentials:")
        print("   REVE_EMAIL=your_email@example.com")
        print("   REVE_PASSWORD=your_password")
        print("\n🎯 EXAMPLE:")
        print('   python3 reve_ai_generator.py "dragon flying over castle"')
        return
    
    prompt = " ".join(sys.argv[1:])
    
    try:
        generator = ReveAIImageGenerator()
        
        print(f"🖼️ REVE AI IMAGE GENERATOR")
        print(f"📝 Prompt: '{prompt}'")
        print("-" * 60)
        
        result = await generator.generate_image(prompt)
        generator.print_result(result)
        
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("💡 Please check your config.env file")
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")


if __name__ == "__main__":
    asyncio.run(main()) 