"""
Application Services - High-level business services orchestrating domain and infrastructure

This module contains:
- ImageGenerationService: Main orchestrator for complete image generation workflow
- PromptGenerationService: Manages prompt creation from stories
- ImageDownloadService: Manages image downloads from various providers
- SessionManagementService: Handles session lifecycle and reporting
"""

import asyncio
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime

from app.domain.story_processing.story_processor import StoryProcessor, StructuredPrompt
from app.domain.image_generation.image_manager import (
    GenerationSessionManager, GenerationRequest, GenerationResult, 
    GenerationStatus, ImageProvider, ImageMetadata
)
from app.infrastructure.reve_ai.reve_client import ReveAIService
from app.infrastructure.midjourney.midjourney_client import MidjourneyService
from app.infrastructure.storage.file_manager import FileManager, SessionDirectory


class ImageGenerationService:
    """Main service orchestrating the complete image generation workflow"""
    
    def __init__(self, reve_api_key: Optional[str] = None, 
                 discord_token: Optional[str] = None, discord_channel: Optional[str] = None):
        
        self.logger = logging.getLogger(__name__)
        
        # Initialize domain services
        self.story_processor = StoryProcessor()
        self.session_manager = GenerationSessionManager()
        
        # Initialize infrastructure services
        self.reve_service = ReveAIService(reve_api_key) if reve_api_key else None
        self.midjourney_service = MidjourneyService(discord_token, discord_channel) if (discord_token and discord_channel) else None
        self.file_manager = FileManager()
        
        # Track service availability
        self.services_status = {}
    
    async def initialize_services(self) -> Dict[str, Any]:
        """Initialize and check availability of all services"""
        
        self.logger.info("🚀 Initializing image generation services")
        
        # Check REVE AI availability
        if self.reve_service:
            try:
                available, info = self.reve_service.check_availability()
                self.services_status['reve_ai'] = {
                    'available': available,
                    'info': info,
                    'last_checked': datetime.now().isoformat()
                }
                
                if available:
                    self.logger.info("✅ REVE AI service available")
                    credits = info.get('credits_remaining', 'unknown')
                    self.logger.info(f"💰 Credits available: {credits}")
                else:
                    self.logger.warning(f"⚠️  REVE AI unavailable: {info.get('error', 'Unknown error')}")
                    
            except Exception as e:
                self.logger.error(f"❌ REVE AI initialization failed: {e}")
                self.services_status['reve_ai'] = {
                    'available': False,
                    'error': str(e),
                    'last_checked': datetime.now().isoformat()
                }
        else:
            self.logger.info("⏭️  REVE AI service not configured")
            self.services_status['reve_ai'] = {'available': False, 'reason': 'not_configured'}
        
        # Check Midjourney availability
        if self.midjourney_service:
            try:
                available, info = await self.midjourney_service.check_availability()
                self.services_status['midjourney'] = {
                    'available': available,
                    'info': info,
                    'last_checked': datetime.now().isoformat()
                }
                
                if available:
                    self.logger.info("✅ Midjourney Discord service available")
                    self.logger.info(f"📺 Channel: {self.midjourney_service.config.channel_id}")
                else:
                    self.logger.warning(f"⚠️  Midjourney unavailable: {info.get('error', 'Unknown error')}")
                    
            except Exception as e:
                self.logger.error(f"❌ Midjourney initialization failed: {e}")
                self.services_status['midjourney'] = {
                    'available': False,
                    'error': str(e),
                    'last_checked': datetime.now().isoformat()
                }
        else:
            self.logger.info("⏭️  Midjourney service not configured")
            self.services_status['midjourney'] = {'available': False, 'reason': 'not_configured'}
        
        return self.services_status
    
    async def generate_complete_session(self, stories_data: Dict[str, Any], 
                                      analyses_data: Optional[Dict[str, Any]] = None,
                                      session_name: str = "Complete Generation Session") -> Dict[str, Any]:
        """Execute complete image generation workflow"""
        
        self.logger.info(f"🎬 Starting complete generation session: {session_name}")
        
        # Initialize services
        await self.initialize_services()
        
        # Create session directory
        session_dir = self.file_manager.create_session_directory(session_name)
        
        # Create generation session
        session_config = {
            'services_status': self.services_status,
            'total_stories': len(stories_data),
            'session_type': 'complete_workflow'
        }
        
        session = self.session_manager.create_session(session_name, session_config)
        
        try:
            # Step 1: Generate prompts from stories
            self.logger.info("📝 Step 1: Generating structured prompts from stories")
            structured_prompts = self.story_processor.process_multiple_stories(stories_data, analyses_data)
            
            # Save prompts
            prompts_saved = await self._save_structured_prompts(structured_prompts, session_dir)
            self.logger.info(f"💾 Saved {prompts_saved} structured prompts")
            
            # Step 2: Generate images with REVE AI (if available)
            reve_results = []
            if self.reve_service and self.services_status.get('reve_ai', {}).get('available'):
                self.logger.info("🎨 Step 2: Generating images with REVE AI")
                reve_results = await self._generate_reve_images(structured_prompts, session_dir)
                self.logger.info(f"✅ REVE AI generated {len([r for r in reve_results if r.is_successful])} images")
            else:
                self.logger.info("⏭️  Skipping REVE AI generation (service unavailable)")
            
            # Step 3: Download individual Midjourney images (if available)
            midjourney_results = []
            if self.midjourney_service and self.services_status.get('midjourney', {}).get('available'):
                self.logger.info("📥 Step 3: Downloading individual Midjourney images")
                midjourney_results = await self._download_midjourney_images(session_dir)
                self.logger.info(f"✅ Downloaded {len(midjourney_results)} individual Midjourney images")
            else:
                self.logger.info("⏭️  Skipping Midjourney download (service unavailable)")
            
            # Step 4: Generate comprehensive session report
            self.logger.info("📊 Step 4: Generating session report")
            session_summary = self.session_manager.finalize_session()
            
            # Add additional information to summary
            session_summary['workflow_results'] = {
                'prompts_generated': len(structured_prompts),
                'prompts_saved': prompts_saved,
                'reve_images_generated': len([r for r in reve_results if r.is_successful]),
                'reve_credit_exhausted': len([r for r in reve_results if r.has_credit_issue]),
                'midjourney_images_downloaded': len(midjourney_results)
            }
            
            session_summary['services_used'] = {
                'reve_ai': self.services_status.get('reve_ai', {}).get('available', False),
                'midjourney': self.services_status.get('midjourney', {}).get('available', False)
            }
            
            # Save session report
            report_path = await self._save_session_report(session_summary, session_dir)
            
            self.logger.info("🎉 Complete generation session finished successfully")
            
            return {
                'session_id': session.session_id,
                'session_directory': str(session_dir.path),
                'summary': session_summary,
                'report_path': str(report_path)
            }
            
        except Exception as e:
            self.logger.error(f"❌ Session failed: {e}")
            
            # Save error report
            error_report = {
                'session_id': session.session_id,
                'error': str(e),
                'timestamp': datetime.now().isoformat(),
                'partial_results': self.session_manager.get_current_session().get_session_summary() if self.session_manager.get_current_session() else {}
            }
            
            error_path = session_dir.path / "error_report.json"
            with open(error_path, 'w', encoding='utf-8') as f:
                json.dump(error_report, f, indent=2, ensure_ascii=False)
            
            raise
    
    async def generate_prompts_only(self, stories_data: Dict[str, Any], 
                                  analyses_data: Optional[Dict[str, Any]] = None,
                                  session_name: str = "Prompts Only Session") -> Dict[str, Any]:
        """Generate only structured prompts without images"""
        
        self.logger.info(f"📝 Starting prompts-only session: {session_name}")
        
        # Create session directory
        session_dir = self.file_manager.create_session_directory(session_name)
        
        # Generate prompts
        structured_prompts = self.story_processor.process_multiple_stories(stories_data, analyses_data)
        
        # Save prompts
        prompts_saved = await self._save_structured_prompts(structured_prompts, session_dir)
        
        # Create summary
        summary = {
            'session_type': 'prompts_only',
            'prompts_generated': len(structured_prompts),
            'prompts_saved': prompts_saved,
            'stories_processed': len(stories_data),
            'session_directory': str(session_dir.path),
            'timestamp': datetime.now().isoformat()
        }
        
        # Save summary
        summary_path = session_dir.path / "prompts_session_summary.json"
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"✅ Prompts-only session complete: {prompts_saved} prompts generated")
        
        return summary
    
    async def download_midjourney_only(self, session_name: str = "Midjourney Download Session") -> Dict[str, Any]:
        """Download only individual Midjourney images"""
        
        self.logger.info(f"📥 Starting Midjourney-only session: {session_name}")
        
        if not self.midjourney_service:
            raise ValueError("Midjourney service not configured")
        
        # Check service availability
        available, info = await self.midjourney_service.check_availability()
        if not available:
            raise ValueError(f"Midjourney service unavailable: {info.get('error', 'Unknown error')}")
        
        # Create session directory
        session_dir = self.file_manager.create_session_directory(session_name)
        
        # Download images
        individual_images = await self._download_midjourney_images(session_dir)
        
        # Create summary
        summary = {
            'session_type': 'midjourney_only',
            'images_downloaded': len(individual_images),
            'session_directory': str(session_dir.path),
            'timestamp': datetime.now().isoformat(),
            'service_info': self.midjourney_service.get_service_status()
        }
        
        # Save summary
        summary_path = session_dir.path / "midjourney_session_summary.json"
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"✅ Midjourney-only session complete: {len(individual_images)} images downloaded")
        
        return summary
    
    async def _save_structured_prompts(self, prompts: List[StructuredPrompt], 
                                     session_dir: SessionDirectory) -> int:
        """Save structured prompts to files"""
        
        prompts_dir = session_dir.path / "prompts"
        prompts_dir.mkdir(exist_ok=True)
        
        saved_count = 0
        
        for i, prompt in enumerate(prompts, 1):
            try:
                # Validate prompt
                if not self.story_processor.validate_prompt(prompt):
                    self.logger.warning(f"⚠️  Prompt {i} failed validation, saving anyway")
                
                # Generate clean filename
                clean_title = self._clean_filename(prompt.story_title)
                filename = f"prompt_{i:02d}_{clean_title}.txt"
                
                # Save prompt text
                prompt_file = prompts_dir / filename
                with open(prompt_file, 'w', encoding='utf-8') as f:
                    f.write(f"STORY TITLE: {prompt.story_title}\n")
                    f.write(f"STORY ID: {prompt.story_id}\n")
                    f.write(f"THEME: {prompt.theme.value}\n")
                    f.write(f"SENTIMENT: {prompt.sentiment.value}\n")
                    f.write(f"METAPHOR: {prompt.metaphor.name}\n")
                    f.write(f"COLOR PALETTE: {prompt.color_palette.name}\n")
                    f.write("=" * 80 + "\n\n")
                    f.write("STRUCTURED PROMPT FOR IMAGE GENERATION:\n")
                    f.write("-" * 50 + "\n")
                    f.write(prompt.final_prompt)
                
                # Save metadata
                metadata_file = prompts_dir / f"prompt_{i:02d}_{clean_title}_metadata.json"
                with open(metadata_file, 'w', encoding='utf-8') as f:
                    json.dump({
                        'prompt_id': f"prompt_{i:02d}",
                        'story_id': prompt.story_id,
                        'story_title': prompt.story_title,
                        'theme': prompt.theme.value,
                        'sentiment': prompt.sentiment.value,
                        'metaphor': {
                            'name': prompt.metaphor.name,
                            'concept': prompt.metaphor.concept,
                            'elements': prompt.metaphor.elements
                        },
                        'color_palette': {
                            'name': prompt.color_palette.name,
                            'colors': {
                                'background': prompt.color_palette.background,
                                'primary': prompt.color_palette.primary,
                                'accent': prompt.color_palette.accent,
                                'secondary': prompt.color_palette.secondary
                            },
                            'mood': prompt.color_palette.mood
                        },
                        'metadata': prompt.metadata,
                        'generation_timestamp': prompt.generation_timestamp
                    }, f, indent=2, ensure_ascii=False)
                
                saved_count += 1
                self.logger.debug(f"💾 Saved prompt {i}: {filename}")
                
            except Exception as e:
                self.logger.error(f"❌ Failed to save prompt {i}: {e}")
        
        return saved_count
    
    async def _generate_reve_images(self, prompts: List[StructuredPrompt], 
                                  session_dir: SessionDirectory) -> List[GenerationResult]:
        """Generate images using REVE AI"""
        
        if not self.reve_service:
            return []
        
        # Create REVE AI output directory
        reve_dir = session_dir.path / "reve_images"
        reve_dir.mkdir(exist_ok=True)
        
        # Create generation requests
        requests = []
        for prompt in prompts:
            request = self.session_manager.add_generation_request(
                story_id=prompt.story_id,
                story_title=prompt.story_title,
                prompt_text=prompt.final_prompt,
                provider=ImageProvider.REVE_AI,
                parameters={"aspect_ratio": "9:16", "version": "latest"}
            )
            requests.append(request)
        
        # Generate images
        results = self.reve_service.generate_images_batch(requests, reve_dir)
        
        # Record results and create metadata
        for result in results:
            if result.is_successful:
                # Get file info
                file_path = Path(result.image_path)
                file_size = file_path.stat().st_size if file_path.exists() else 0
                
                # Create additional metadata
                additional_metadata = {
                    'story_id': next((r.story_id for r in requests if r.request_id == result.request_id), ''),
                    'story_title': next((r.story_title for r in requests if r.request_id == result.request_id), ''),
                    'provider': ImageProvider.REVE_AI,
                    'prompt_text': next((r.prompt_text for r in requests if r.request_id == result.request_id), ''),
                    'file_size_bytes': file_size,
                    'dimensions': {'width': 1080, 'height': 1920},  # Standard Instagram Stories
                    'aspect_ratio': '9:16',
                    'format': 'png'
                }
                
                # Record result with metadata
                self.session_manager.record_generation_result(result, additional_metadata)
        
        return results
    
    async def _download_midjourney_images(self, session_dir: SessionDirectory) -> List[Any]:
        """Download individual Midjourney images"""
        
        if not self.midjourney_service:
            return []
        
        # Create Midjourney output directory
        midjourney_dir = session_dir.path / "midjourney_images"
        midjourney_dir.mkdir(exist_ok=True)
        
        # Download recent individual images
        individual_images = await self.midjourney_service.download_recent_individual_images(midjourney_dir)
        
        return individual_images
    
    async def _save_session_report(self, session_summary: Dict[str, Any], 
                                 session_dir: SessionDirectory) -> Path:
        """Save comprehensive session report"""
        
        reports_dir = session_dir.path / "reports"
        reports_dir.mkdir(exist_ok=True)
        
        # Save JSON report
        json_report_path = reports_dir / "session_report.json"
        with open(json_report_path, 'w', encoding='utf-8') as f:
            json.dump(session_summary, f, indent=2, ensure_ascii=False)
        
        # Save Markdown report
        md_report_path = reports_dir / "session_report.md"
        with open(md_report_path, 'w', encoding='utf-8') as f:
            f.write(self._generate_markdown_report(session_summary))
        
        self.logger.info(f"📄 Session report saved: {json_report_path.name}")
        
        return json_report_path
    
    def _generate_markdown_report(self, session_summary: Dict[str, Any]) -> str:
        """Generate human-readable Markdown report"""
        
        session_info = session_summary.get('session_info', {})
        statistics = session_summary.get('statistics', {})
        workflow_results = session_summary.get('workflow_results', {})
        services_used = session_summary.get('services_used', {})
        
        report = f"""# Image Generation Session Report

**Session ID:** {session_info.get('session_id', 'Unknown')}
**Session Name:** {session_info.get('session_name', 'Unknown')}
**Created:** {session_info.get('created_at', 'Unknown')}
**Duration:** {session_info.get('duration', 'Unknown')}

## Workflow Results

### Story Processing
- **Stories Processed:** {workflow_results.get('prompts_generated', 0)}
- **Prompts Generated:** {workflow_results.get('prompts_generated', 0)}
- **Prompts Saved:** {workflow_results.get('prompts_saved', 0)}

### REVE AI Generation
- **Service Available:** {'✅ Yes' if services_used.get('reve_ai') else '❌ No'}
- **Images Generated:** {workflow_results.get('reve_images_generated', 0)}
- **Credit Exhausted:** {workflow_results.get('reve_credit_exhausted', 0)}

### Midjourney Download
- **Service Available:** {'✅ Yes' if services_used.get('midjourney') else '❌ No'}
- **Individual Images Downloaded:** {workflow_results.get('midjourney_images_downloaded', 0)}

## Generation Statistics
- **Total Requests:** {statistics.get('total_requests', 0)}
- **Successful Generations:** {statistics.get('successful_generations', 0)}
- **Failed Generations:** {statistics.get('failed_generations', 0)}
- **Success Rate:** {statistics.get('success_rate_percent', 0)}%
- **Total Credits Used:** {statistics.get('total_credits_used', 0)}

## Generated Images
"""
        
        # Add generated images list
        generated_images = session_summary.get('generated_images', [])
        if generated_images:
            for img in generated_images:
                report += f"- **{img.get('filename', 'Unknown')}** ({img.get('provider', 'Unknown')})\n"
                report += f"  - Story: {img.get('story_title', 'Unknown')}\n"
                report += f"  - Size: {img.get('file_size_mb', 0)}MB\n"
                report += f"  - Dimensions: {img.get('dimensions', {}).get('width', '?')}x{img.get('dimensions', {}).get('height', '?')}\n\n"
        else:
            report += "No images generated in this session.\n\n"
        
        # Add quality analysis if available
        quality_analysis = session_summary.get('quality_analysis', {})
        if quality_analysis:
            report += f"""## Quality Analysis
- **Average Quality Score:** {quality_analysis.get('average_quality_score', 0)}/100
- **Average Compliance Score:** {quality_analysis.get('average_compliance_score', 0)}/100
- **Validation Errors:** {quality_analysis.get('total_validation_errors', 0)}
- **Warnings:** {quality_analysis.get('total_warnings', 0)}
- **Images Analyzed:** {quality_analysis.get('images_analyzed', 0)}

"""
        
        report += """## Next Steps
1. Review generated prompts in `prompts/` directory
2. Check generated images in `reve_images/` and `midjourney_images/` directories
3. Review metadata files for detailed information
4. Use prompts for additional image generation as needed

---
*Generated by Automated Image Generation System*
"""
        
        return report
    
    def _clean_filename(self, text: str) -> str:
        """Clean text for use in filename"""
        if not text:
            return "untitled"
        
        # Remove/replace invalid characters
        clean_text = "".join(c for c in text if c.isalnum() or c in (' ', '-', '_'))
        clean_text = clean_text.replace(' ', '_')
        
        # Limit length
        if len(clean_text) > 40:
            clean_text = clean_text[:40]
        
        return clean_text or "untitled"
    
    def get_services_status(self) -> Dict[str, Any]:
        """Get current status of all services"""
        return self.services_status.copy()
