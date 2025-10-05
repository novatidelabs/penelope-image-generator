"""
Command Line Interface for the Automated Image Generation System

This module provides:
- CLI commands for different generation modes
- Configuration management
- Progress reporting and logging
- Error handling and user feedback
"""

import argparse
import asyncio
import json
import logging
import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional

from dotenv import load_dotenv

from app.application.services.image_generation_service import ImageGenerationService
from app.infrastructure.storage.file_manager import FileManager


class CLILogger:
    """Enhanced logging for CLI with progress indicators"""
    
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.setup_logging()
    
    def setup_logging(self):
        """Setup logging configuration"""
        
        # Configure root logger
        level = logging.DEBUG if self.verbose else logging.INFO
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        
        # Configure loggers
        loggers = [
            'app.application.services.image_generation_service',
            'app.domain.story_processing.story_processor',
            'app.infrastructure.reve_ai.reve_client',
            'app.infrastructure.midjourney.midjourney_client',
            'app.infrastructure.storage.file_manager'
        ]
        
        for logger_name in loggers:
            logger = logging.getLogger(logger_name)
            logger.setLevel(level)
            logger.addHandler(console_handler)
            logger.propagate = False


class ConfigManager:
    """Manages configuration loading and validation"""
    
    def __init__(self, config_file: str = "config.env"):
        self.config_file = config_file
        self.config = {}
        self.load_config()
    
    def load_config(self):
        """Load configuration from environment file"""
        
        # Load from .env file
        if Path(self.config_file).exists():
            load_dotenv(self.config_file)
            print(f"✅ Loaded configuration from {self.config_file}")
        else:
            print(f"⚠️  Configuration file {self.config_file} not found")
        
        # Load environment variables
        self.config = {
            'reve_api_key': os.getenv('REVE_AI_API_KEY'),
            'discord_token': os.getenv('DISCORD_USER_TOKEN'),
            'discord_channel': os.getenv('DISCORD_CHANNEL_ID'),
            'openai_api_key': os.getenv('OPENAI_API_KEY')
        }
    
    def validate_config(self, required_services: list = None) -> Dict[str, Any]:
        """Validate configuration for required services"""
        
        validation_result = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'available_services': []
        }
        
        # Check REVE AI
        if self.config['reve_api_key']:
            validation_result['available_services'].append('reve_ai')
        else:
            if required_services and 'reve_ai' in required_services:
                validation_result['errors'].append("REVE_AI_API_KEY not configured")
                validation_result['is_valid'] = False
            else:
                validation_result['warnings'].append("REVE AI not configured - image generation unavailable")
        
        # Check Midjourney
        if self.config['discord_token'] and self.config['discord_channel']:
            validation_result['available_services'].append('midjourney')
        else:
            if required_services and 'midjourney' in required_services:
                validation_result['errors'].append("Discord credentials not configured")
                validation_result['is_valid'] = False
            else:
                validation_result['warnings'].append("Midjourney not configured - Discord download unavailable")
        
        return validation_result
    
    def get_config(self) -> Dict[str, Any]:
        """Get current configuration"""
        return self.config.copy()


class ImageGenerationCLI:
    """Main CLI class for image generation system"""
    
    def __init__(self):
        self.config_manager = ConfigManager()
        self.file_manager = FileManager()
        self.logger_setup = None
        self.service = None
    
    def setup_service(self, verbose: bool = False):
        """Setup logging and service"""
        
        # Setup logging
        self.logger_setup = CLILogger(verbose)
        
        # Get configuration
        config = self.config_manager.get_config()
        
        # Initialize service
        self.service = ImageGenerationService(
            reve_api_key=config['reve_api_key'],
            discord_token=config['discord_token'],
            discord_channel=config['discord_channel']
        )
    
    def load_stories_data(self) -> tuple[Dict[str, Any], Optional[Dict[str, Any]]]:
        """Load stories and analyses data"""
        
        # Load stories
        stories_path = Path("data/stories/stories.json")
        if not stories_path.exists():
            print(f"❌ Stories file not found: {stories_path}")
            sys.exit(1)
        
        with open(stories_path, 'r', encoding='utf-8') as f:
            stories_data = json.load(f)
        
        print(f"📚 Loaded {len(stories_data)} stories")
        
        # Load analyses (optional)
        analyses_data = None
        analyses_path = Path("data/analyses/story_analyses.json")
        if analyses_path.exists():
            with open(analyses_path, 'r', encoding='utf-8') as f:
                analyses_data = json.load(f)
            print(f"🔍 Loaded {len(analyses_data)} story analyses")
        else:
            print("⚠️  No story analyses found, using basic analysis")
        
        return stories_data, analyses_data
    
    async def run_complete_workflow(self, verbose: bool = False):
        """Run complete image generation workflow"""
        
        print("🚀 AUTOMATED IMAGE GENERATION SYSTEM")
        print("=" * 50)
        print("🎯 Mode: Complete Workflow (Stories → Prompts → Images)")
        print()
        
        # Setup
        self.setup_service(verbose)
        
        # Validate configuration
        validation = self.config_manager.validate_config()
        if not validation['is_valid']:
            print("❌ Configuration validation failed:")
            for error in validation['errors']:
                print(f"  - {error}")
            sys.exit(1)
        
        # Show warnings
        for warning in validation['warnings']:
            print(f"⚠️  {warning}")
        
        print(f"✅ Available services: {', '.join(validation['available_services'])}")
        print()
        
        # Load data
        stories_data, analyses_data = self.load_stories_data()
        
        # Run complete workflow
        try:
            result = await self.service.generate_complete_session(
                stories_data=stories_data,
                analyses_data=analyses_data,
                session_name="Complete Generation Workflow"
            )
            
            print("\n🎉 WORKFLOW COMPLETED SUCCESSFULLY!")
            print("=" * 40)
            print(f"📁 Session Directory: {result['session_directory']}")
            print(f"📄 Report: {result['report_path']}")
            
            # Show summary
            summary = result['summary']
            workflow_results = summary.get('workflow_results', {})
            
            print(f"\n📊 RESULTS SUMMARY:")
            print(f"  🔤 Prompts Generated: {workflow_results.get('prompts_generated', 0)}")
            print(f"  🎨 REVE AI Images: {workflow_results.get('reve_images_generated', 0)}")
            print(f"  📥 Midjourney Images: {workflow_results.get('midjourney_images_downloaded', 0)}")
            
            if workflow_results.get('reve_credit_exhausted', 0) > 0:
                print(f"  💸 Credit Exhausted: {workflow_results.get('reve_credit_exhausted', 0)}")
            
        except Exception as e:
            print(f"\n❌ WORKFLOW FAILED: {e}")
            sys.exit(1)
    
    async def run_prompts_only(self, verbose: bool = False):
        """Run prompts-only generation"""
        
        print("🚀 AUTOMATED IMAGE GENERATION SYSTEM")
        print("=" * 50)
        print("📝 Mode: Prompts Only (Stories → Prompts)")
        print()
        
        # Setup
        self.setup_service(verbose)
        
        # Load data
        stories_data, analyses_data = self.load_stories_data()
        
        # Run prompts generation
        try:
            result = await self.service.generate_prompts_only(
                stories_data=stories_data,
                analyses_data=analyses_data,
                session_name="Prompts Only Generation"
            )
            
            print("\n🎉 PROMPTS GENERATION COMPLETED!")
            print("=" * 35)
            print(f"📁 Session Directory: {result['session_directory']}")
            print(f"📝 Prompts Generated: {result['prompts_generated']}")
            print(f"💾 Prompts Saved: {result['prompts_saved']}")
            
        except Exception as e:
            print(f"\n❌ PROMPTS GENERATION FAILED: {e}")
            sys.exit(1)
    
    async def run_midjourney_only(self, verbose: bool = False):
        """Run Midjourney-only download"""
        
        print("🚀 AUTOMATED IMAGE GENERATION SYSTEM")
        print("=" * 50)
        print("📥 Mode: Midjourney Only (Discord → Individual Images)")
        print()
        
        # Setup
        self.setup_service(verbose)
        
        # Validate Midjourney configuration
        validation = self.config_manager.validate_config(['midjourney'])
        if not validation['is_valid']:
            print("❌ Midjourney configuration validation failed:")
            for error in validation['errors']:
                print(f"  - {error}")
            sys.exit(1)
        
        # Run Midjourney download
        try:
            result = await self.service.download_midjourney_only(
                session_name="Midjourney Individual Images Download"
            )
            
            print("\n🎉 MIDJOURNEY DOWNLOAD COMPLETED!")
            print("=" * 35)
            print(f"📁 Session Directory: {result['session_directory']}")
            print(f"📥 Images Downloaded: {result['images_downloaded']}")
            
        except Exception as e:
            print(f"\n❌ MIDJOURNEY DOWNLOAD FAILED: {e}")
            sys.exit(1)
    
    async def run_reve_only(self, verbose: bool = False):
        """Run REVE AI-only generation using existing prompts"""
        
        print("🚀 AUTOMATED IMAGE GENERATION SYSTEM")
        print("=" * 50)
        print("🎨 Mode: REVE AI Only (Existing Prompts → Images)")
        print()
        
        # Setup
        self.setup_service(verbose)
        
        # Validate REVE AI configuration
        validation = self.config_manager.validate_config(['reve_ai'])
        if not validation['is_valid']:
            print("❌ REVE AI configuration validation failed:")
            for error in validation['errors']:
                print(f"  - {error}")
            sys.exit(1)
        
        # Load data (needed for prompt generation)
        stories_data, analyses_data = self.load_stories_data()
        
        # Run REVE AI generation
        try:
            result = await self.service.generate_complete_session(
                stories_data=stories_data,
                analyses_data=analyses_data,
                session_name="REVE AI Only Generation"
            )
            
            print("\n🎉 REVE AI GENERATION COMPLETED!")
            print("=" * 35)
            print(f"📁 Session Directory: {result['session_directory']}")
            
            # Show REVE AI specific results
            summary = result['summary']
            workflow_results = summary.get('workflow_results', {})
            
            print(f"🎨 Images Generated: {workflow_results.get('reve_images_generated', 0)}")
            if workflow_results.get('reve_credit_exhausted', 0) > 0:
                print(f"💸 Credit Exhausted: {workflow_results.get('reve_credit_exhausted', 0)}")
            
        except Exception as e:
            print(f"\n❌ REVE AI GENERATION FAILED: {e}")
            sys.exit(1)
    
    def list_sessions(self):
        """List existing sessions"""
        
        print("📁 EXISTING SESSIONS")
        print("=" * 25)
        
        sessions = self.file_manager.list_sessions()
        
        if not sessions:
            print("No sessions found.")
            return
        
        for i, session in enumerate(sessions, 1):
            print(f"{i}. {session['session_name']}")
            print(f"   ID: {session['session_id']}")
            print(f"   Created: {session['created_at']}")
            print(f"   Path: {session['path']}")
            print()
    
    def show_storage_stats(self):
        """Show storage statistics"""
        
        print("💾 STORAGE STATISTICS")
        print("=" * 25)
        
        stats = self.file_manager.get_storage_stats()
        
        if 'error' in stats:
            print(f"❌ Error getting stats: {stats['error']}")
            return
        
        print(f"📁 Base Directory: {stats['base_directory']}")
        print(f"📊 Total Size: {stats['total_size_mb']} MB")
        print(f"📂 Total Sessions: {stats['total_sessions']}")
        print(f"📄 Total Files: {stats['total_files']}")
        print()
        print("File Breakdown:")
        for file_type, count in stats['file_counts'].items():
            print(f"  {file_type.title()}: {count}")
    
    def cleanup_old_sessions(self, days: int = 30):
        """Clean up old sessions"""
        
        print(f"🧹 CLEANING UP SESSIONS OLDER THAN {days} DAYS")
        print("=" * 40)
        
        result = self.file_manager.cleanup_old_sessions(days)
        
        print(f"Sessions Cleaned: {result['sessions_cleaned']}")
        print(f"Space Freed: {result['total_size_cleaned_mb']} MB")
        
        if result['cleaned_sessions']:
            print("\nCleaned Sessions:")
            for session in result['cleaned_sessions']:
                print(f"  - {session['session_name']} ({session['size_mb']} MB)")


def create_parser() -> argparse.ArgumentParser:
    """Create command line argument parser"""
    
    parser = argparse.ArgumentParser(
        description="Automated Image Generation System - Create editorial images from stories",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --mode complete                 # Full workflow
  python main.py --mode prompts-only            # Generate prompts only
  python main.py --mode midjourney-only         # Download Midjourney images
  python main.py --mode reve-only               # Generate with REVE AI only
  python main.py --list-sessions                # List existing sessions
  python main.py --storage-stats                # Show storage statistics
  python main.py --cleanup-days 30              # Clean up old sessions
        """
    )
    
    # Main operation modes
    parser.add_argument(
        '--mode',
        choices=['complete', 'prompts-only', 'midjourney-only', 'reve-only'],
        help='Generation mode to run'
    )
    
    # Utility operations
    parser.add_argument(
        '--list-sessions',
        action='store_true',
        help='List existing sessions'
    )
    
    parser.add_argument(
        '--storage-stats',
        action='store_true',
        help='Show storage statistics'
    )
    
    parser.add_argument(
        '--cleanup-days',
        type=int,
        metavar='DAYS',
        help='Clean up sessions older than specified days'
    )
    
    # Configuration options
    parser.add_argument(
        '--config',
        default='config.env',
        help='Configuration file path (default: config.env)'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    return parser


async def main():
    """Main entry point"""
    
    parser = create_parser()
    args = parser.parse_args()
    
    # Create CLI instance
    cli = ImageGenerationCLI()
    cli.config_manager = ConfigManager(args.config)
    
    try:
        # Handle utility operations
        if args.list_sessions:
            cli.list_sessions()
            return
        
        if args.storage_stats:
            cli.show_storage_stats()
            return
        
        if args.cleanup_days is not None:
            cli.cleanup_old_sessions(args.cleanup_days)
            return
        
        # Handle generation modes
        if args.mode == 'complete':
            await cli.run_complete_workflow(args.verbose)
        elif args.mode == 'prompts-only':
            await cli.run_prompts_only(args.verbose)
        elif args.mode == 'midjourney-only':
            await cli.run_midjourney_only(args.verbose)
        elif args.mode == 'reve-only':
            await cli.run_reve_only(args.verbose)
        else:
            # No mode specified, show help
            parser.print_help()
            print("\n💡 Tip: Start with --mode complete for full workflow")
            print("💡 Or use --mode prompts-only to generate prompts without API costs")
    
    except KeyboardInterrupt:
        print("\n\n🛑 Operation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
