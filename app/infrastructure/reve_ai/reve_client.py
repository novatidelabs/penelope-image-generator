"""
REVE AI Infrastructure - Integration with REVE AI image generation API

This module handles:
- REVE AI API communication and authentication
- Image generation requests and response handling
- Credit management and error handling
- Image download and storage
"""

import requests
import base64
import json
import time
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from pathlib import Path
import logging

from app.domain.image_generation.image_manager import (
    GenerationRequest, GenerationResult, GenerationStatus, ImageProvider
)


class ReveAIConfig:
    """Configuration for REVE AI API"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.reve.com"):
        self.api_key = api_key
        self.base_url = base_url
        self.generation_endpoint = f"{base_url}/v1/image/create"
        self.timeout = 120  # seconds
        self.max_retries = 3
        self.retry_delay = 5  # seconds
        
        # Default generation parameters
        self.default_parameters = {
            "aspect_ratio": "9:16",
            "version": "latest",
            "quality": "high"
        }
    
    def get_headers(self) -> Dict[str, str]:
        """Get API headers for requests"""
        return {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'User-Agent': 'ImageGenerator/1.0'
        }


class ReveAIError(Exception):
    """Base exception for REVE AI related errors"""
    pass


class ReveAICreditError(ReveAIError):
    """Exception for credit-related errors"""
    def __init__(self, message: str, credits_available: int = 0, credits_needed: int = 0):
        super().__init__(message)
        self.credits_available = credits_available
        self.credits_needed = credits_needed


class ReveAIConnectionError(ReveAIError):
    """Exception for connection-related errors"""
    pass


class ReveAIValidationError(ReveAIError):
    """Exception for validation-related errors"""
    pass


class ReveAIClient:
    """Client for interacting with REVE AI API"""
    
    def __init__(self, config: ReveAIConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self._last_request_time = 0
        self._rate_limit_delay = 1.0  # seconds between requests
    
    def test_connection(self) -> Tuple[bool, Dict[str, Any]]:
        """
        Test connection to REVE AI API and get account information
        
        Returns:
            Tuple of (success, info_dict)
        """
        try:
            # Simple test request with minimal parameters
            test_payload = {
                "prompt": "simple geometric circle on white background",
                "aspect_ratio": "1:1",
                "version": "latest"
            }
            
            response = requests.post(
                self.config.generation_endpoint,
                headers=self.config.get_headers(),
                json=test_payload,
                timeout=10  # Short timeout for connection test
            )
            
            if response.status_code == 200:
                result = response.json()
                return True, {
                    'status': 'connected',
                    'credits_remaining': result.get('credits_remaining', 'unknown'),
                    'credits_used': result.get('credits_used', 'unknown'),
                    'api_version': result.get('version', 'unknown')
                }
            
            elif response.status_code == 402:
                # Budget exhausted
                error_data = response.json()
                return False, {
                    'status': 'credit_exhausted',
                    'error': error_data.get('message', 'Credits exhausted'),
                    'credits_available': error_data.get('params', {}).get('available_amount', 0),
                    'credits_needed': error_data.get('params', {}).get('requested_amount', 0)
                }
            
            elif response.status_code == 401:
                return False, {
                    'status': 'authentication_failed',
                    'error': 'Invalid API key'
                }
            
            else:
                return False, {
                    'status': 'connection_failed',
                    'error': f'HTTP {response.status_code}: {response.text}',
                    'status_code': response.status_code
                }
                
        except requests.exceptions.Timeout:
            return False, {
                'status': 'timeout',
                'error': 'Connection timeout'
            }
        except requests.exceptions.ConnectionError:
            return False, {
                'status': 'connection_error',
                'error': 'Cannot connect to REVE AI API'
            }
        except Exception as e:
            return False, {
                'status': 'unknown_error',
                'error': str(e)
            }
    
    def validate_prompt(self, prompt: str) -> Tuple[bool, List[str]]:
        """
        Validate prompt before sending to API
        
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        # Check prompt length
        if len(prompt) < 10:
            errors.append("Prompt too short (minimum 10 characters)")
        
        if len(prompt) > 2000:
            errors.append("Prompt too long (maximum 2000 characters)")
        
        # Check for required elements (Saul Bass style)
        required_elements = ["saul bass", "geometric", "editorial"]
        missing_elements = []
        
        prompt_lower = prompt.lower()
        for element in required_elements:
            if element not in prompt_lower:
                missing_elements.append(element)
        
        if missing_elements:
            errors.append(f"Missing required style elements: {', '.join(missing_elements)}")
        
        # Check for prohibited elements
        prohibited_elements = ["nude", "violence", "explicit", "gore"]
        found_prohibited = []
        
        for element in prohibited_elements:
            if element in prompt_lower:
                found_prohibited.append(element)
        
        if found_prohibited:
            errors.append(f"Contains prohibited content: {', '.join(found_prohibited)}")
        
        return len(errors) == 0, errors
    
    def _apply_rate_limiting(self):
        """Apply rate limiting between requests"""
        current_time = time.time()
        time_since_last = current_time - self._last_request_time
        
        if time_since_last < self._rate_limit_delay:
            sleep_time = self._rate_limit_delay - time_since_last
            time.sleep(sleep_time)
        
        self._last_request_time = time.time()
    
    def generate_image(self, request: GenerationRequest, 
                      output_directory: Path) -> GenerationResult:
        """
        Generate image using REVE AI API
        
        Args:
            request: Generation request with prompt and parameters
            output_directory: Directory to save generated image
            
        Returns:
            GenerationResult with status and image path
        """
        start_time = time.time()
        
        try:
            # Validate prompt
            is_valid, validation_errors = self.validate_prompt(request.prompt_text)
            if not is_valid:
                return GenerationResult(
                    request_id=request.request_id,
                    status=GenerationStatus.FAILED,
                    error_message=f"Prompt validation failed: {'; '.join(validation_errors)}"
                )
            
            # Apply rate limiting
            self._apply_rate_limiting()
            
            # Prepare request payload
            payload = self._prepare_payload(request)
            
            self.logger.info(f"Generating image for request {request.request_id}")
            self.logger.debug(f"Payload: {json.dumps(payload, indent=2)}")
            
            # Make API request with retries
            response = self._make_request_with_retries(payload)
            
            # Process response
            result = self._process_response(
                response, request, output_directory, start_time
            )
            
            return result
            
        except ReveAICreditError as e:
            self.logger.warning(f"Credit exhausted for request {request.request_id}: {e}")
            return GenerationResult(
                request_id=request.request_id,
                status=GenerationStatus.CREDIT_EXHAUSTED,
                error_message=str(e),
                generation_time_seconds=time.time() - start_time
            )
            
        except ReveAIError as e:
            self.logger.error(f"REVE AI error for request {request.request_id}: {e}")
            return GenerationResult(
                request_id=request.request_id,
                status=GenerationStatus.FAILED,
                error_message=str(e),
                generation_time_seconds=time.time() - start_time
            )
            
        except Exception as e:
            self.logger.error(f"Unexpected error for request {request.request_id}: {e}")
            return GenerationResult(
                request_id=request.request_id,
                status=GenerationStatus.FAILED,
                error_message=f"Unexpected error: {str(e)}",
                generation_time_seconds=time.time() - start_time
            )
    
    def _prepare_payload(self, request: GenerationRequest) -> Dict[str, Any]:
        """Prepare API request payload"""
        
        # Start with default parameters
        payload = self.config.default_parameters.copy()
        
        # Add prompt
        payload["prompt"] = request.prompt_text
        
        # Override with request-specific parameters
        if request.parameters:
            payload.update(request.parameters)
        
        # Ensure required parameters are set
        if "aspect_ratio" not in payload:
            payload["aspect_ratio"] = "9:16"
        
        if "version" not in payload:
            payload["version"] = "latest"
        
        return payload
    
    def _make_request_with_retries(self, payload: Dict[str, Any]) -> requests.Response:
        """Make API request with retry logic"""
        
        last_exception = None
        
        for attempt in range(self.config.max_retries):
            try:
                response = requests.post(
                    self.config.generation_endpoint,
                    headers=self.config.get_headers(),
                    json=payload,
                    timeout=self.config.timeout
                )
                
                # Handle different response codes
                if response.status_code == 200:
                    return response
                
                elif response.status_code == 402:
                    # Credit exhausted - don't retry
                    error_data = response.json()
                    raise ReveAICreditError(
                        error_data.get('message', 'Credits exhausted'),
                        credits_available=error_data.get('params', {}).get('available_amount', 0),
                        credits_needed=error_data.get('params', {}).get('requested_amount', 0)
                    )
                
                elif response.status_code == 401:
                    # Authentication failed - don't retry
                    raise ReveAIError("Authentication failed - invalid API key")
                
                elif response.status_code == 400:
                    # Bad request - don't retry
                    error_data = response.json()
                    raise ReveAIValidationError(
                        f"Bad request: {error_data.get('message', 'Invalid parameters')}"
                    )
                
                elif response.status_code >= 500:
                    # Server error - retry
                    if attempt < self.config.max_retries - 1:
                        self.logger.warning(
                            f"Server error {response.status_code}, retrying in {self.config.retry_delay}s"
                        )
                        time.sleep(self.config.retry_delay)
                        continue
                    else:
                        raise ReveAIError(f"Server error {response.status_code}: {response.text}")
                
                else:
                    # Other error - retry
                    if attempt < self.config.max_retries - 1:
                        self.logger.warning(
                            f"HTTP {response.status_code}, retrying in {self.config.retry_delay}s"
                        )
                        time.sleep(self.config.retry_delay)
                        continue
                    else:
                        raise ReveAIError(f"HTTP {response.status_code}: {response.text}")
                        
            except requests.exceptions.Timeout as e:
                last_exception = e
                if attempt < self.config.max_retries - 1:
                    self.logger.warning(f"Request timeout, retrying in {self.config.retry_delay}s")
                    time.sleep(self.config.retry_delay)
                    continue
                else:
                    raise ReveAIConnectionError("Request timeout after retries")
            
            except requests.exceptions.ConnectionError as e:
                last_exception = e
                if attempt < self.config.max_retries - 1:
                    self.logger.warning(f"Connection error, retrying in {self.config.retry_delay}s")
                    time.sleep(self.config.retry_delay)
                    continue
                else:
                    raise ReveAIConnectionError("Connection error after retries")
        
        # If we get here, all retries failed
        if last_exception:
            raise ReveAIConnectionError(f"Request failed after {self.config.max_retries} retries: {last_exception}")
        else:
            raise ReveAIError(f"Request failed after {self.config.max_retries} retries")
    
    def _process_response(self, response: requests.Response, 
                         request: GenerationRequest, output_directory: Path,
                         start_time: float) -> GenerationResult:
        """Process successful API response"""
        
        try:
            response_data = response.json()
            
            # Check for content violation
            if response_data.get('content_violation'):
                return GenerationResult(
                    request_id=request.request_id,
                    status=GenerationStatus.FAILED,
                    error_message="Content policy violation detected",
                    provider_response=response_data,
                    generation_time_seconds=time.time() - start_time
                )
            
            # Extract image data
            if 'image' not in response_data:
                return GenerationResult(
                    request_id=request.request_id,
                    status=GenerationStatus.FAILED,
                    error_message="No image data in response",
                    provider_response=response_data,
                    generation_time_seconds=time.time() - start_time
                )
            
            # Decode and save image
            image_path, filename = self._save_image(
                response_data['image'], request, output_directory
            )
            
            return GenerationResult(
                request_id=request.request_id,
                status=GenerationStatus.COMPLETED,
                image_path=str(image_path),
                image_filename=filename,
                provider_response=response_data,
                credits_used=response_data.get('credits_used'),
                credits_remaining=response_data.get('credits_remaining'),
                generation_time_seconds=time.time() - start_time,
                completed_at=datetime.now().isoformat()
            )
            
        except json.JSONDecodeError:
            return GenerationResult(
                request_id=request.request_id,
                status=GenerationStatus.FAILED,
                error_message="Invalid JSON response from API",
                generation_time_seconds=time.time() - start_time
            )
        except Exception as e:
            return GenerationResult(
                request_id=request.request_id,
                status=GenerationStatus.FAILED,
                error_message=f"Error processing response: {str(e)}",
                generation_time_seconds=time.time() - start_time
            )
    
    def _save_image(self, image_base64: str, request: GenerationRequest, 
                   output_directory: Path) -> Tuple[Path, str]:
        """Save base64 image to file"""
        
        try:
            # Decode base64 image
            image_data = base64.b64decode(image_base64)
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            clean_title = self._clean_filename(request.story_title)
            filename = f"reve_{timestamp}_{request.request_id[:8]}_{clean_title}.png"
            
            # Ensure output directory exists
            output_directory.mkdir(parents=True, exist_ok=True)
            
            # Save image
            image_path = output_directory / filename
            with open(image_path, 'wb') as f:
                f.write(image_data)
            
            self.logger.info(f"Saved image: {filename} ({len(image_data)} bytes)")
            
            return image_path, filename
            
        except Exception as e:
            raise ReveAIError(f"Failed to save image: {str(e)}")
    
    def _clean_filename(self, title: str) -> str:
        """Clean story title for use in filename"""
        # Remove/replace invalid characters
        clean_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_'))
        clean_title = clean_title.replace(' ', '_')
        
        # Limit length
        if len(clean_title) > 50:
            clean_title = clean_title[:50]
        
        return clean_title or "untitled"
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information including credit balance"""
        
        success, info = self.test_connection()
        
        if success:
            return {
                'status': 'active',
                'credits_remaining': info.get('credits_remaining', 'unknown'),
                'api_version': info.get('api_version', 'unknown'),
                'last_checked': datetime.now().isoformat()
            }
        else:
            return {
                'status': 'error',
                'error': info.get('error', 'Unknown error'),
                'last_checked': datetime.now().isoformat()
            }


class ReveAIService:
    """High-level service for REVE AI operations"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.reve.com"):
        self.config = ReveAIConfig(api_key, base_url)
        self.client = ReveAIClient(self.config)
        self.logger = logging.getLogger(__name__)
    
    def check_availability(self) -> Tuple[bool, Dict[str, Any]]:
        """Check if REVE AI service is available and ready"""
        return self.client.test_connection()
    
    def generate_images_batch(self, requests: List[GenerationRequest], 
                             output_directory: Path) -> List[GenerationResult]:
        """Generate multiple images in batch"""
        
        results = []
        
        self.logger.info(f"Starting batch generation of {len(requests)} images")
        
        for i, request in enumerate(requests, 1):
            self.logger.info(f"Processing request {i}/{len(requests)}: {request.story_title}")
            
            result = self.client.generate_image(request, output_directory)
            results.append(result)
            
            # Log result
            if result.is_successful:
                self.logger.info(f"✅ Generated: {result.image_filename}")
                if result.credits_used:
                    self.logger.info(f"💳 Credits used: {result.credits_used}")
                if result.credits_remaining:
                    self.logger.info(f"💰 Credits remaining: {result.credits_remaining}")
            elif result.has_credit_issue:
                self.logger.warning(f"💸 Credit exhausted: {result.error_message}")
                # Continue processing to save all prompts even if credits run out
            else:
                self.logger.error(f"❌ Failed: {result.error_message}")
            
            # Small delay between requests to be respectful
            if i < len(requests):
                time.sleep(2)
        
        # Summary
        successful = len([r for r in results if r.is_successful])
        failed = len([r for r in results if not r.is_successful and not r.has_credit_issue])
        credit_exhausted = len([r for r in results if r.has_credit_issue])
        
        self.logger.info(f"Batch complete: {successful} successful, {failed} failed, {credit_exhausted} credit exhausted")
        
        return results
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get comprehensive service status"""
        
        success, info = self.check_availability()
        
        status = {
            'service_name': 'REVE AI',
            'is_available': success,
            'last_checked': datetime.now().isoformat(),
            'configuration': {
                'base_url': self.config.base_url,
                'timeout': self.config.timeout,
                'max_retries': self.config.max_retries,
                'default_aspect_ratio': self.config.default_parameters.get('aspect_ratio')
            }
        }
        
        if success:
            status['account_info'] = info
        else:
            status['error_info'] = info
        
        return status
