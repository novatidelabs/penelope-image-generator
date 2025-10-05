"""
Configuration Management
========================

Centralized configuration management for the application.
Handles environment variables, API keys, and application settings.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv


@dataclass
class ReveAIConfig:
    """REVE AI API configuration"""
    email: str
    password: str
    api_key: str
    base_url: str = "https://api.reve.com"


@dataclass
class MidjourneyConfig:
    """Midjourney configuration via Discord"""
    discord_token: str
    server_id: str
    channel_id: str


@dataclass
class OpenAIConfig:
    """OpenAI API configuration"""
    api_key: str
    model: str = "gpt-4"
    max_tokens: int = 2000


@dataclass
class ApplicationConfig:
    """Main application configuration"""
    # Directories
    stories_directory: Path
    output_directory: Path
    logs_directory: Path
    
    # Default settings
    default_prompt: str
    
    # API configurations
    reve_ai: Optional[ReveAIConfig] = None
    midjourney: Optional[MidjourneyConfig] = None
    openai: Optional[OpenAIConfig] = None
    
    # Processing settings
    max_concurrent_generations: int = 3
    generation_timeout_seconds: int = 300
    retry_attempts: int = 3


class ConfigurationManager:
    """
    Manages application configuration loading and validation.
    
    Loads configuration from environment variables and provides
    a centralized way to access all application settings.
    """
    
    def __init__(self, env_file: Optional[Path] = None):
        """Initialize configuration manager"""
        if env_file:
            load_dotenv(env_file)
        else:
            # Try to load from default locations
            for env_path in [Path("config.env"), Path(".env")]:
                if env_path.exists():
                    load_dotenv(env_path)
                    break
    
    def load_configuration(self) -> ApplicationConfig:
        """Load and validate complete application configuration"""
        # Base directories
        base_dir = Path.cwd()
        stories_dir = base_dir / "top_stories"
        output_dir = base_dir / "downloaded-images" 
        logs_dir = base_dir / "logs"
        
        # Ensure directories exist
        output_dir.mkdir(exist_ok=True)
        logs_dir.mkdir(exist_ok=True)
        
        config = ApplicationConfig(
            stories_directory=stories_dir,
            output_directory=output_dir,
            logs_directory=logs_dir,
            default_prompt=os.getenv("DEFAULT_PROMPT", "professional editorial illustration"),
            max_concurrent_generations=int(os.getenv("MAX_CONCURRENT_GENERATIONS", "3")),
            generation_timeout_seconds=int(os.getenv("GENERATION_TIMEOUT", "300")),
            retry_attempts=int(os.getenv("RETRY_ATTEMPTS", "3"))
        )
        
        # Load REVE AI configuration
        reve_email = os.getenv("REVE_EMAIL")
        reve_password = os.getenv("REVE_PASSWORD")
        reve_api_key = os.getenv("REVE_AI_API_KEY")
        
        if reve_email and reve_password and reve_api_key:
            config.reve_ai = ReveAIConfig(
                email=reve_email,
                password=reve_password,
                api_key=reve_api_key,
                base_url=os.getenv("REVE_BASE_URL", "https://api.reve.ai/v1")
            )
        
        # Load Midjourney configuration
        discord_token = os.getenv("DISCORD_TOKEN_BOT")
        server_id = os.getenv("SERVER_ID")
        channel_id = os.getenv("CHANNEL_ID")
        
        if discord_token and server_id and channel_id:
            config.midjourney = MidjourneyConfig(
                discord_token=discord_token,
                server_id=server_id,
                channel_id=channel_id
            )
        
        # Load OpenAI configuration
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key:
            config.openai = OpenAIConfig(
                api_key=openai_key,
                model=os.getenv("OPENAI_MODEL", "gpt-4"),
                max_tokens=int(os.getenv("OPENAI_MAX_TOKENS", "2000"))
            )
        
        return config
    
    def validate_configuration(self, config: ApplicationConfig) -> bool:
        """Validate that required configuration is present"""
        errors = []
        
        # Check required directories
        if not config.stories_directory.exists():
            errors.append(f"Stories directory not found: {config.stories_directory}")
        
        # Check that at least one image generation provider is configured
        if not config.reve_ai and not config.midjourney:
            errors.append("No image generation providers configured (REVE AI or Midjourney)")
        
        # Check OpenAI for prompt generation
        if not config.openai:
            errors.append("OpenAI configuration required for prompt generation")
        
        if errors:
            for error in errors:
                print(f"Configuration Error: {error}")
            return False
        
        return True
    
    def get_available_providers(self, config: ApplicationConfig) -> list:
        """Get list of available image generation providers"""
        providers = []
        
        if config.reve_ai:
            providers.append("reve_ai")
        
        if config.midjourney:
            providers.append("midjourney")
        
        return providers


# Global configuration instance
config_manager = ConfigurationManager()
app_config = config_manager.load_configuration()
