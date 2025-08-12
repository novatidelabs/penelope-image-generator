"""
⚙️ CONFIGURATION LOADER
=======================

Handles loading configuration from various sources including .env files and YAML.
Provides centralized configuration management for the entire pipeline.

Author: AI Assistant for Novatide Labs
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class PipelineConfig:
    """Configuration data class for the pipeline."""
    
    # API Keys
    openai_api_key: str
    reve_email: str
    reve_password: str
    
    # Directories
    stories_dir: str = "top_stories"
    outputs_dir: str = "data/outputs" 
    logs_dir: str = "data/logs"
    
    # Branding
    primary_color: str = "#171717"
    accent_color: str = "#F98404"
    secondary_accent: str = "#F9B208"
    text_color: str = "#FFFFFF"
    alert_color: str = "#F25C5C"
    
    # Generation settings
    max_concurrent_stories: int = 3
    image_quality: str = "ultra_high"
    prompt_complexity: str = "detailed"
    
    # Timeouts
    story_analysis_timeout: int = 120
    image_generation_timeout: int = 300
    
    # Validation
    strict_branding: bool = True
    validate_image_quality: bool = True


def load_configuration(config_path: str = "config.env") -> PipelineConfig:
    """
    Load configuration from .env file or YAML file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        PipelineConfig object with loaded settings
    """
    config_file = Path(config_path)
    
    if not config_file.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    if config_path.endswith(('.yml', '.yaml')):
        return _load_yaml_config(config_file)
    else:
        return _load_env_config(config_file)


def _load_env_config(config_file: Path) -> PipelineConfig:
    """Load configuration from .env file."""
    config_data = {}
    
    # Read .env file
    with open(config_file, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                config_data[key.strip()] = value.strip().strip('"\'')
    
    # Required environment variables
    required_keys = ['OPENAI_API_KEY', 'REVE_EMAIL', 'REVE_PASSWORD']
    for key in required_keys:
        if key not in config_data:
            # Try to get from actual environment
            env_value = os.getenv(key)
            if not env_value:
                raise ValueError(f"Required configuration key missing: {key}")
            config_data[key] = env_value
    
    # Create config object
    return PipelineConfig(
        openai_api_key=config_data['OPENAI_API_KEY'],
        reve_email=config_data['REVE_EMAIL'],
        reve_password=config_data['REVE_PASSWORD'],
        
        # Optional settings with defaults
        stories_dir=config_data.get('STORIES_DIRECTORY', 'data/top_stories'),
        outputs_dir=config_data.get('OUTPUT_DIRECTORY', 'data/outputs'),
        logs_dir=config_data.get('LOGS_DIRECTORY', 'data/logs'),
        
        # Branding (with defaults)
        primary_color=config_data.get('PRIMARY_COLOR', '#171717'),
        accent_color=config_data.get('ACCENT_COLOR', '#F98404'),
        secondary_accent=config_data.get('SECONDARY_ACCENT', '#F9B208'),
        text_color=config_data.get('TEXT_COLOR', '#FFFFFF'),
        alert_color=config_data.get('ALERT_COLOR', '#F25C5C'),
        
        # Generation settings
        max_concurrent_stories=int(config_data.get('MAX_CONCURRENT_STORIES', '3')),
        image_quality=config_data.get('IMAGE_QUALITY', 'ultra_high'),
        prompt_complexity=config_data.get('PROMPT_COMPLEXITY', 'detailed'),
        
        # Timeouts
        story_analysis_timeout=int(config_data.get('STORY_ANALYSIS_TIMEOUT', '120')),
        image_generation_timeout=int(config_data.get('IMAGE_GENERATION_TIMEOUT', '300')),
        
        # Validation
        strict_branding=config_data.get('STRICT_BRANDING', 'true').lower() == 'true',
        validate_image_quality=config_data.get('VALIDATE_IMAGE_QUALITY', 'true').lower() == 'true'
    )


def _load_yaml_config(config_file: Path) -> PipelineConfig:
    """Load configuration from YAML file."""
    with open(config_file, 'r') as f:
        config_data = yaml.safe_load(f)
    
    # Validate required keys
    required_sections = ['api_keys']
    for section in required_sections:
        if section not in config_data:
            raise ValueError(f"Required configuration section missing: {section}")
    
    api_keys = config_data['api_keys']
    if 'openai' not in api_keys or 'reve_email' not in api_keys or 'reve_password' not in api_keys:
        raise ValueError("Required API keys missing in configuration")
    
    # Extract settings with defaults
    directories = config_data.get('directories', {})
    branding = config_data.get('branding', {})
    generation = config_data.get('generation', {})
    timeouts = config_data.get('timeouts', {})
    validation = config_data.get('validation', {})
    
    return PipelineConfig(
        # API Keys
        openai_api_key=api_keys['openai'],
        reve_email=api_keys['reve_email'],
        reve_password=api_keys['reve_password'],
        
        # Directories
        stories_dir=directories.get('stories', 'data/top_stories'),
        outputs_dir=directories.get('outputs', 'data/outputs'),
        logs_dir=directories.get('logs', 'data/logs'),
        
        # Branding
        primary_color=branding.get('primary_color', '#171717'),
        accent_color=branding.get('accent_color', '#F98404'),
        secondary_accent=branding.get('secondary_accent', '#F9B208'),
        text_color=branding.get('text_color', '#FFFFFF'),
        alert_color=branding.get('alert_color', '#F25C5C'),
        
        # Generation
        max_concurrent_stories=generation.get('max_concurrent_stories', 3),
        image_quality=generation.get('image_quality', 'ultra_high'),
        prompt_complexity=generation.get('prompt_complexity', 'detailed'),
        
        # Timeouts
        story_analysis_timeout=timeouts.get('story_analysis', 120),
        image_generation_timeout=timeouts.get('image_generation', 300),
        
        # Validation
        strict_branding=validation.get('strict_branding', True),
        validate_image_quality=validation.get('validate_image_quality', True)
    )


def save_config_template(output_path: str = "env_config.yaml"):
    """Save a template configuration file."""
    template = {
        'api_keys': {
            'openai': 'your-openai-api-key-here',
            'reve_email': 'your-reve-email@example.com',
            'reve_password': 'your-reve-password'
        },
        'directories': {
            'stories': 'data/top_stories',
            'outputs': 'data/outputs',
            'logs': 'data/logs'
        },
        'branding': {
            'primary_color': '#171717',
            'accent_color': '#F98404',
            'secondary_accent': '#F9B208',
            'text_color': '#FFFFFF',
            'alert_color': '#F25C5C'
        },
        'generation': {
            'max_concurrent_stories': 3,
            'image_quality': 'ultra_high',
            'prompt_complexity': 'detailed'
        },
        'timeouts': {
            'story_analysis': 120,
            'image_generation': 300
        },
        'validation': {
            'strict_branding': True,
            'validate_image_quality': True
        }
    }
    
    with open(output_path, 'w') as f:
        yaml.dump(template, f, default_flow_style=False, indent=2)
    
    print(f"✅ Configuration template saved to: {output_path}")


if __name__ == "__main__":
    # Generate template when run directly
    save_config_template() 