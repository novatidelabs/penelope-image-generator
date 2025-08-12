#!/usr/bin/env python3
"""
🎨 ENHANCED SIMPLIFIED TOP STORY VISUAL GENERATION PIPELINE v2.0
================================================================

Advanced production-ready pipeline for generating high-impact 2D branded visuals 
from top news stories with enhanced brand enforcement and quality controls.

NEW FEATURES v2.0:
1. 🎨 Brand Palette Enforcer - Auto-injects hex colors and enforces 2D
2. 🚫 Enhanced Banned Words Filter - AI Alpha Glossary 2.0 compliance
3. 🎯 Smart Prompt Enhancement - Relevance + Brand + Simplicity checks
4. 📊 Advanced Quality Validation - Multi-tier compliance scoring
5. ⚡ Optimized Generation Flow - Faster, cleaner, more reliable

Author: AI Assistant for Novatide Labs
Version: 2.0.0 - Enhanced Brand Enforcement
License: MIT
"""

import asyncio
import os
import sys
import time
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import json
import glob

# Import our simplified system
from creative_image_pipeline import CreativeImagePipeline
from reve_ai_generator import ReveAIImageGenerator
from domains.validation.banned_words_filter import filter_banned_words, check_prompt_compliance
from domains.validation.branding_validator_optimized import BrandRuleEngine

# Import utilities
from utils.config_loader import load_configuration
from utils.output_formatter import PipelineOutputFormatter, get_consistent_story_path, ensure_story_exists


class BrandPaletteEnforcer:
    """
    🎨 Brand Palette Enforcer - Ensures visual consistency and brand compliance.
    
    Auto-fixes prompts to enforce:
    - 2D only design
    - Official brand colors
    - Flat blueprint style
    - Proper typography when needed
    """
    
    # Official Novatide brand colors
    BRAND_COLORS = {
        "navy": "#0B1D4A",
        "orange": "#FF6C0D", 
        "yellow": "#F9B208"
    }
    
    # 3D/Photo terms to replace with 2D equivalents
    DIMENSION_REPLACEMENTS = {
        r'\b3D\b': 'flat design',
        r'\bthree-dimensional\b': 'flat design',
        r'\bphotographic\b': 'flat blueprint',
        r'\bphotorealistic\b': 'flat blueprint',
        r'\brealistic\b': 'flat illustration',
        r'\bcamera\b': 'flat perspective',
        r'\bdepth of field\b': 'flat composition',
        r'\blighting effects\b': 'flat lighting',
        r'\bshadows\b': 'flat shadows',
        r'\bgradients\b': 'flat colors',
        r'\btextured\b': 'flat',
        r'\brendered\b': 'illustrated',
        r'\bcinematic\b': 'flat design'
    }
    
    def __init__(self):
        """Initialize the brand palette enforcer."""
        self.stats = {
            "prompts_processed": 0,
            "2d_fixes_applied": 0,
            "color_injections": 0,
            "blueprint_tags_added": 0,
            "font_applications": 0
        }
    
    def enforce_brand_compliance(self, prompt: str, story_context: str = "") -> Dict[str, Any]:
        """
        Enforce complete brand compliance on a prompt.
        
        Args:
            prompt: Original prompt text
            story_context: Context from the news story for relevance
            
        Returns:
            Dict with enhanced prompt and enforcement metrics
        """
        self.stats["prompts_processed"] += 1
        
        # Start with original prompt
        enhanced_prompt = prompt.strip()
        fixes_applied = []
        
        # STEP 1: Enforce 2D Design
        enhanced_prompt, dimension_fixes = self._enforce_2d_design(enhanced_prompt)
        fixes_applied.extend(dimension_fixes)
        
        # STEP 2: Inject Brand Colors
        enhanced_prompt, color_fixes = self._inject_brand_colors(enhanced_prompt)
        fixes_applied.extend(color_fixes)
        
        # STEP 3: Add Flat Blueprint Tag
        enhanced_prompt, blueprint_fixes = self._add_blueprint_tag(enhanced_prompt)
        fixes_applied.extend(blueprint_fixes)
        
        # STEP 4: Apply Typography Rules
        enhanced_prompt, font_fixes = self._apply_typography_rules(enhanced_prompt)
        fixes_applied.extend(font_fixes)
        
        # STEP 5: Ensure Story Relevance
        enhanced_prompt = self._ensure_story_relevance(enhanced_prompt, story_context)
        
        # STEP 6: Final Quality Check
        quality_score = self._calculate_quality_score(enhanced_prompt)
        
        return {
            "original_prompt": prompt,
            "enhanced_prompt": enhanced_prompt,
            "fixes_applied": fixes_applied,
            "quality_score": quality_score,
            "brand_compliant": quality_score >= 80,
            "stats": self.stats.copy()
        }
    
    def _enforce_2d_design(self, prompt: str) -> Tuple[str, List[str]]:
        """Convert 3D/photo terms to 2D equivalents."""
        enhanced = prompt
        fixes_applied = []
        
        for pattern, replacement in self.DIMENSION_REPLACEMENTS.items():
            if re.search(pattern, enhanced, re.IGNORECASE):
                enhanced = re.sub(pattern, replacement, enhanced, flags=re.IGNORECASE)
                fixes_applied.append(f"Replaced {pattern} with {replacement}")
                self.stats["2d_fixes_applied"] += 1
        
        # Add 2D emphasis if missing
        if not re.search(r'\b(flat|2D|blueprint)\b', enhanced, re.IGNORECASE):
            enhanced = f"Flat design {enhanced}"
            fixes_applied.append("Added flat design emphasis")
            self.stats["2d_fixes_applied"] += 1
        
        return enhanced, fixes_applied
    
    def _inject_brand_colors(self, prompt: str) -> Tuple[str, List[str]]:
        """Inject official brand colors if missing."""
        enhanced = prompt
        fixes_applied = []
        
        # Check if any brand colors are already present
        has_colors = any(color in enhanced.lower() for color in ['#0B1D4A', '#FF6C0D', '#F9B208', 'navy', 'orange'])
        
        if not has_colors:
            # Inject primary brand colors
            color_injection = f"using Novatide brand colors navy {self.BRAND_COLORS['navy']}, orange {self.BRAND_COLORS['orange']}, and yellow {self.BRAND_COLORS['yellow']}"
            enhanced = f"{enhanced}, {color_injection}"
            fixes_applied.append("Injected brand color palette")
            self.stats["color_injections"] += 1
        
        return enhanced, fixes_applied
    
    def _add_blueprint_tag(self, prompt: str) -> Tuple[str, List[str]]:
        """Add flat blueprint tag if missing."""
        enhanced = prompt
        fixes_applied = []
        
        if 'blueprint' not in enhanced.lower():
            enhanced = f"{enhanced}, flat blueprint style"
            fixes_applied.append("Added flat blueprint tag")
            self.stats["blueprint_tags_added"] += 1
        
        return enhanced, fixes_applied
    
    def _apply_typography_rules(self, prompt: str) -> Tuple[str, List[str]]:
        """Apply Figtree typography when text is detected."""
        enhanced = prompt
        fixes_applied = []
        
        # Check if text/typography is needed
        text_indicators = ['text', 'title', 'headline', 'label', 'caption', 'typography']
        needs_text = any(indicator in enhanced.lower() for indicator in text_indicators)
        
        if needs_text and 'figtree' not in enhanced.lower():
            enhanced = f"{enhanced}, --font Figtree heavy caps"
            fixes_applied.append("Applied Figtree typography")
            self.stats["font_applications"] += 1
        
        return enhanced, fixes_applied
    
    def _ensure_story_relevance(self, prompt: str, story_context: str) -> str:
        """Ensure prompt stays relevant to the news story."""
        if not story_context:
            return prompt
        
        # Extract key themes from story context
        story_lower = story_context.lower()
        crypto_terms = ['bitcoin', 'ethereum', 'crypto', 'blockchain', 'defi']
        finance_terms = ['market', 'price', 'trading', 'investment', 'fund']
        
        relevant_terms = []
        if any(term in story_lower for term in crypto_terms):
            relevant_terms.append('cryptocurrency theme')
        if any(term in story_lower for term in finance_terms):
            relevant_terms.append('financial market theme')
        
        if relevant_terms and not any(term.replace(' theme', '') in prompt.lower() for term in relevant_terms):
            theme_addition = ', '.join(relevant_terms)
            prompt = f"{prompt}, {theme_addition}"
        
        return prompt
    
    def _calculate_quality_score(self, prompt: str) -> int:
        """Calculate overall quality score for the enhanced prompt."""
        score = 0
        
        # 2D compliance (25 points)
        if any(term in prompt.lower() for term in ['flat', '2d', 'blueprint']):
            score += 25
        
        # Brand colors (25 points)
        if any(color in prompt for color in self.BRAND_COLORS.values()):
            score += 25
        
        # Style consistency (20 points)
        if 'blueprint' in prompt.lower():
            score += 20
        
        # Typography (15 points)
        if 'figtree' in prompt.lower() or 'text' not in prompt.lower():
            score += 15
        
        # Clarity and length (15 points)
        if 50 <= len(prompt) <= 300:
            score += 15
        
        return min(score, 100)


class EnhancedBannedWordsFilter:
    """
    🚫 Enhanced Banned Words Filter - Advanced filtering using AI Alpha Glossary 2.0.
    
    Implements multi-tier filtering with contextual awareness and smart replacements.
    """
    
    def __init__(self):
        """Initialize the enhanced banned words filter."""
        self.tier_a_patterns = self._load_tier_a_patterns()
        self.tier_b_patterns = self._load_tier_b_patterns()
        self.tier_c_patterns = self._load_tier_c_patterns()
        
        self.stats = {
            "prompts_filtered": 0,
            "tier_a_violations": 0,
            "tier_b_violations": 0,
            "tier_c_violations": 0,
            "total_replacements": 0
        }
    
    def _load_tier_a_patterns(self) -> Dict[str, str]:
        """Load Tier A critical patterns (self-reference, meta-content)."""
        return {
            r'\bas an AI\b': '',
            r'\bI cannot\b': '',
            r'\bI\'m sorry\b': '',
            r'\bsee image above\b': '',
            r'\bin the table below\b': '',
            r'\bINPUT SYNTHETIC DATA\b': '',
            r'\bas an AI language model\b': ''
        }
    
    def _load_tier_b_patterns(self) -> Dict[str, str]:
        """Load Tier B hype and hyperbole patterns."""
        return {
            r'\brevolutionary\b': 'promising',
            r'\bgame-changing\b': 'notable',
            r'\bgroundbreaking\b': 'pioneering',
            r'\bparadigm shift\b': 'significant change',
            r'\bdisruptive\b': 'transformative',
            r'\bunprecedented\b': 'notable',
            r'\bskyrocket(?:ed|ing)?\b': 'rose sharply',
            r'\bplummet(?:ed|ing)?\b': 'fell sharply',
            r'\bbloodbath\b': 'heavy sell-off',
            r'\bcrash(?:ed|ing)?\b': 'declined sharply',
            r'\bmind-blowing\b': 'remarkable',
            r'\bexplosive\b': 'rapid'
        }
    
    def _load_tier_c_patterns(self) -> Dict[str, str]:
        """Load Tier C filler and slang patterns."""
        return {
            r'\bbasically\b': '',
            r'\bessentially\b': '',
            r'\bvery\b': '',
            r'\breally\b': '',
            r'\bkinda\b': 'somewhat',
            r'\bsorta\b': 'somewhat',
            r'\bgonna\b': 'going to',
            r'\bgotta\b': 'have to',
            r'\bwanna\b': 'want to',
            r'\bain\'t\b': 'is not',
            r'\bHODL\b': 'hold',
            r'\bdiamond hands\b': 'long-term holders',
            r'\bto the moon\b': 'rising significantly'
        }
    
    def filter_prompt(self, prompt: str) -> Dict[str, Any]:
        """
        Apply comprehensive banned words filtering.
        
        Args:
            prompt: Original prompt text
            
        Returns:
            Dict with filtered prompt and violation details
        """
        self.stats["prompts_filtered"] += 1
        
        filtered_prompt = prompt
        violations = {
            "tier_a": [],
            "tier_b": [],
            "tier_c": []
        }
        
        # Apply Tier A filtering (critical)
        filtered_prompt, tier_a_violations = self._apply_tier_filtering(
            filtered_prompt, self.tier_a_patterns, "A"
        )
        violations["tier_a"] = tier_a_violations
        self.stats["tier_a_violations"] += len(tier_a_violations)
        
        # Apply Tier B filtering (hype/hyperbole)
        filtered_prompt, tier_b_violations = self._apply_tier_filtering(
            filtered_prompt, self.tier_b_patterns, "B"
        )
        violations["tier_b"] = tier_b_violations
        self.stats["tier_b_violations"] += len(tier_b_violations)
        
        # Apply Tier C filtering (filler/slang)
        filtered_prompt, tier_c_violations = self._apply_tier_filtering(
            filtered_prompt, self.tier_c_patterns, "C"
        )
        violations["tier_c"] = tier_c_violations
        self.stats["tier_c_violations"] += len(tier_c_violations)
        
        # Clean up extra spaces
        filtered_prompt = re.sub(r'\s+', ' ', filtered_prompt).strip()
        
        total_violations = len(tier_a_violations) + len(tier_b_violations) + len(tier_c_violations)
        
        return {
            "original_prompt": prompt,
            "filtered_prompt": filtered_prompt,
            "violations": violations,
            "total_violations": total_violations,
            "compliance_score": max(0, 100 - (total_violations * 10)),
            "stats": self.stats.copy()
        }
    
    def _apply_tier_filtering(self, text: str, patterns: Dict[str, str], tier: str) -> Tuple[str, List[str]]:
        """Apply filtering for a specific tier."""
        filtered_text = text
        violations = []
        
        for pattern, replacement in patterns.items():
            matches = re.findall(pattern, filtered_text, re.IGNORECASE)
            if matches:
                violations.extend([f"Tier {tier}: {match}" for match in matches])
                filtered_text = re.sub(pattern, replacement, filtered_text, flags=re.IGNORECASE)
                self.stats["total_replacements"] += len(matches)
        
        return filtered_text, violations


class EnhancedVisualPipeline:
    """
    🚀 Enhanced Simplified Pipeline with Brand Enforcement and Quality Controls.
    
    This class orchestrates the enhanced workflow with:
    1. Brand Palette Enforcer
    2. Enhanced Banned Words Filter  
    3. Smart Quality Validation
    4. Advanced Metrics and Reporting
    """
    
    def __init__(self, config_path: str = "config.env"):
        """Initialize the enhanced pipeline."""
        print("🚀 Initializing Enhanced Visual Generation Pipeline v2.0")
        print("🎨 Features: Brand Enforcement + Quality Controls")
        
        # Load configuration
        self.config = load_configuration(config_path)
        
        # Initialize enhanced components
        self.creative_pipeline = CreativeImagePipeline(config_path)
        self.reve_generator = ReveAIImageGenerator()
        self.brand_validator = BrandRuleEngine()
        
        # Initialize new enhanced components
        self.brand_enforcer = BrandPaletteEnforcer()
        self.banned_words_filter = EnhancedBannedWordsFilter()
        
        # Initialize output formatter
        self.output_formatter = PipelineOutputFormatter("main_good_results")
        
        # Pipeline state
        self.processed_stories_file = Path("processed_top_stories.txt")
        self.session_start_time = datetime.now()
        self.session_id = f"enhanced_v2_{int(time.time())}"
        
        # Enhanced results tracking
        self.session_results = {
            "session_id": self.session_id,
            "start_time": self.session_start_time.isoformat(),
            "pipeline_version": "2.0.0",
            "stories_processed": [],
            "total_images_generated": 0,
            "brand_enforcement_stats": {},
            "banned_words_stats": {},
            "quality_metrics": {
                "avg_compliance_score": 0,
                "avg_brand_score": 0,
                "high_quality_prompts": 0
            }
        }
        
        print("✅ Enhanced Pipeline v2.0 initialization complete")
    
    async def run_full_pipeline(self) -> Dict[str, Any]:
        """
        Execute the complete enhanced visual generation pipeline.
        
        Returns:
            Dict containing enhanced pipeline execution results and metrics
        """
        pipeline_start = time.time()
        
        try:
            print("\n🔧 STEP 1: Enhanced System Initialization")
            await self._initialize_enhanced_system()
            
            print("\n📁 STEP 2: Story Discovery & Filtering")
            stories_to_process = await self._discover_and_filter_stories()
            
            if not stories_to_process:
                print("ℹ️  No stories found to process")
                return self._generate_enhanced_completion_report(0, 0, 0)
            
            print(f"📚 Found {len(stories_to_process)} high-quality stories to process")
            
            print(f"\n🎯 STEP 3: Enhanced Story Processing")
            processed_count = 0
            failed_count = 0
            
            for story_file in stories_to_process:
                try:
                    success = await self._process_story_enhanced(story_file)
                    if success:
                        processed_count += 1
                        self._mark_story_as_processed(story_file)
                    else:
                        failed_count += 1
                        
                except Exception as e:
                    print(f"❌ Story {story_file.name} failed: {e}")
                    failed_count += 1
            
            print("\n📊 STEP 4: Enhanced Completion & Analytics")
            total_time = time.time() - pipeline_start
            
            return self._generate_enhanced_completion_report(
                processed_count, failed_count, total_time
            )
            
        except Exception as e:
            print(f"💥 Enhanced pipeline execution failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def _initialize_enhanced_system(self):
        """Initialize enhanced system with additional directories and validation."""
        print("⚙️ Setting up enhanced pipeline environment...")
        
        # Create enhanced output directories
        output_dirs = [
            "data/outputs_enhanced_v2",
            "data/logs_enhanced_v2", 
            "generated_visuals_enhanced_v2",
            "data/quality_reports"
        ]
        
        for directory in output_dirs:
            Path(directory).mkdir(parents=True, exist_ok=True)
        
        print("✅ Enhanced environment setup complete")
    
    async def _discover_and_filter_stories(self) -> List[Path]:
        """Use consistent story for comparison across all pipelines."""
        if not ensure_story_exists():
            print("❌ Consistent story not found!")
            return []
        
        # Always use the same consistent story
        consistent_story = get_consistent_story_path()
        
        print(f"📄 Using consistent story: {consistent_story.name}")
        print(f"🎯 Focus: Bitcoin Treasury analysis for good results pipeline comparison")
        
        return [consistent_story]
    
    def _contains_low_quality_indicators(self, content: str) -> bool:
        """Check if content contains low-quality indicators."""
        low_quality_patterns = [
            r'\b(lorem ipsum|placeholder|test content)\b',
            r'\b(coming soon|under construction)\b',
            r'\[PLACEHOLDER\]',  # Only specific placeholder brackets
        ]
        
        content_lower = content.lower()
        return any(re.search(pattern, content_lower) for pattern in low_quality_patterns)
    
    async def _process_story_enhanced(self, story_file: Path) -> bool:
        """
        Process a single story through the enhanced pipeline with brand enforcement.
        
        Args:
            story_file: Path to the story file
            
        Returns:
            bool: True if processing was successful
        """
        story_name = story_file.stem
        print(f"\n📖 Processing: {story_name}")
        
        story_start_time = time.time()
        story_result = {
            "story_name": story_name,
            "file_path": str(story_file),
            "start_time": datetime.now().isoformat(),
            "success": False,
            "error": None,
            "enhancement_metrics": {}
        }
        
        try:
            # Read story content for context
            with open(story_file, 'r', encoding='utf-8') as f:
                story_content = f.read()
            
            # STEP 1: Creative Pipeline Processing
            print(f"🎨 Running enhanced creative pipeline...")
            creative_result = await self.creative_pipeline.process_story(story_file)
            original_prompt = creative_result["final_prompt"]
            
            print(f"✅ Creative pipeline complete")
            print(f"📝 Original prompt: {original_prompt[:80]}...")
            
            # STEP 2: Enhanced Banned Words Filtering
            print(f"🚫 Applying enhanced banned words filter...")
            banned_words_result = self.banned_words_filter.filter_prompt(original_prompt)
            
            filtered_prompt = banned_words_result["filtered_prompt"]
            story_result["banned_words_filtering"] = banned_words_result
            
            if banned_words_result["total_violations"] > 0:
                print(f"⚠️ Filtered {banned_words_result['total_violations']} banned words violations")
            else:
                print(f"✅ No banned words violations found")
            
            # STEP 3: Brand Palette Enforcement
            print(f"🎨 Applying brand palette enforcement...")
            brand_enforcement_result = self.brand_enforcer.enforce_brand_compliance(
                filtered_prompt, story_content
            )
            
            final_prompt = brand_enforcement_result["enhanced_prompt"]
            story_result["brand_enforcement"] = brand_enforcement_result
            
            print(f"🎯 Brand quality score: {brand_enforcement_result['quality_score']}/100")
            print(f"🛠️ Applied {len(brand_enforcement_result['fixes_applied'])} enhancements")
            
            # STEP 4: Final Compliance Validation
            print(f"🔍 Running final compliance validation...")
            
            # Legacy brand compliance check
            legacy_brand_check = self.brand_validator.validate_prompt_compliance(final_prompt)
            story_result["legacy_brand_compliance"] = legacy_brand_check
            
            combined_compliance_score = (
                brand_enforcement_result["quality_score"] * 0.6 +
                banned_words_result["compliance_score"] * 0.2 +
                legacy_brand_check["score"] * 0.2
            )
            
            print(f"📊 Combined Compliance Score: {combined_compliance_score:.1f}/100")
            print(f"✅ Enhanced 2D Compliant: {brand_enforcement_result['brand_compliant']}")
            
            # STEP 5: Image Generation (only if high quality)
            if combined_compliance_score >= 75:
                print(f"🖼️ Generating high-quality images via RevAI...")
                print(f"📝 Final enhanced prompt: {final_prompt[:100]}...")
                
                # Generate images
                generation_result = await self.reve_generator.generate_image(final_prompt)
                
                if generation_result and generation_result.success and generation_result.images:
                    print(f"✅ Image generation successful - {len(generation_result.images)} images generated")
                    story_result["images_generated"] = True
                    story_result["generated_image_count"] = len(generation_result.images)
                    story_result["generated_image_paths"] = [img.local_path for img in generation_result.images]
                    self.session_results["total_images_generated"] += len(generation_result.images)
                    
                    if combined_compliance_score >= 90:
                        self.session_results["quality_metrics"]["high_quality_prompts"] += 1
                else:
                    error_msg = generation_result.error_message if generation_result else "Unknown error"
                    print(f"❌ Image generation failed: {error_msg}")
                    story_result["images_generated"] = False
                    story_result["generation_error"] = error_msg
            else:
                print(f"⚠️ Skipping image generation - compliance score too low ({combined_compliance_score:.1f}/100)")
                story_result["images_generated"] = False
                story_result["generation_skipped"] = "Low compliance score"
            
            # STEP 6: Save Enhanced Results
            story_processing_time = time.time() - story_start_time
            story_result["processing_time"] = story_processing_time
            story_result["success"] = True
            story_result["enhancement_metrics"] = {
                "original_prompt_length": len(original_prompt),
                "final_prompt_length": len(final_prompt),
                "banned_words_violations": banned_words_result["total_violations"],
                "brand_fixes_applied": len(brand_enforcement_result["fixes_applied"]),
                "combined_compliance_score": combined_compliance_score,
                "processing_time": story_processing_time
            }
            
            # Save detailed enhanced results
            await self._save_enhanced_story_results(story_result, {
                "creative_result": creative_result,
                "banned_words_result": banned_words_result,
                "brand_enforcement_result": brand_enforcement_result,
                "final_prompt": final_prompt
            })
            
            # Update session metrics
            self._update_session_metrics(story_result)
            
            print(f"✅ {story_name} enhanced processing completed in {story_processing_time:.2f}s")
            return True
            
        except Exception as e:
            story_result["error"] = str(e)
            story_result["success"] = False
            print(f"❌ Enhanced story processing failed: {e}")
            return False
        
        finally:
            self.session_results["stories_processed"].append(story_result)
    
    async def _save_enhanced_story_results(self, story_result: Dict, enhancement_data: Dict):
        """Save detailed enhanced results for a processed story."""
        story_name = story_result["story_name"]
        
        # Create story-specific enhanced output directory
        output_dir = Path(f"data/outputs_enhanced_v2/{story_name}_{self.session_id}")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save story processing results
        story_file = output_dir / "enhanced_story_results.json"
        with open(story_file, 'w', encoding='utf-8') as f:
            json.dump(story_result, f, indent=2, ensure_ascii=False)
        
        # Save all enhancement data
        enhancement_file = output_dir / "enhancement_pipeline_results.json"
        with open(enhancement_file, 'w', encoding='utf-8') as f:
            json.dump(enhancement_data, f, indent=2, ensure_ascii=False)
        
        # Save final enhanced prompt separately
        prompt_file = output_dir / "final_enhanced_prompt.txt"
        with open(prompt_file, 'w', encoding='utf-8') as f:
            f.write(enhancement_data["final_prompt"])
        
        # Save prompt evolution comparison
        evolution_file = output_dir / "prompt_evolution.txt"
        with open(evolution_file, 'w', encoding='utf-8') as f:
            f.write("=== PROMPT EVOLUTION ===\n\n")
            f.write("1. ORIGINAL PROMPT:\n")
            f.write(enhancement_data["creative_result"]["final_prompt"])
            f.write("\n\n2. AFTER BANNED WORDS FILTERING:\n")
            f.write(enhancement_data["banned_words_result"]["filtered_prompt"])
            f.write("\n\n3. FINAL ENHANCED PROMPT:\n")
            f.write(enhancement_data["final_prompt"])
            f.write("\n\n=== ENHANCEMENTS APPLIED ===\n")
            for fix in enhancement_data["brand_enforcement_result"]["fixes_applied"]:
                f.write(f"• {fix}\n")
        
        # Generate standardized agent responses JSON
        agent_responses_json = self.output_formatter.generate_agent_responses_json(
            story_title=story_name,
            agent_responses={
                "creative_pipeline": enhancement_data.get("creative_result", {}),
                "brand_enforcer": enhancement_data.get("brand_enforcement_result", {}),
                "banned_words_filter": enhancement_data.get("banned_words_result", {}),
                "enhancement_stats": {
                    "brand_enforcer_stats": self.brand_enforcer.stats,
                    "banned_words_stats": self.banned_words_filter.stats
                }
            },
            image_paths=story_result.get("generated_image_paths", []),
            additional_data={
                "enhanced_story_processing": story_result,
                "enhancement_data": enhancement_data,
                "quality_metrics": {
                    "brand_compliance_score": story_result.get("brand_compliance_score", 0),
                    "banned_words_compliance": story_result.get("banned_words_compliance", 0),
                    "overall_quality_score": story_result.get("overall_quality_score", 0),
                    "enhancements_applied": len(enhancement_data.get("brand_enforcement_result", {}).get("fixes_applied", []))
                }
            }
        )
        
        # Save agent responses JSON with standardized naming
        agent_responses_path = self.output_formatter.save_json_output(
            agent_responses_json, 
            output_dir="."
        )
        
        print(f"💾 Enhanced results saved to: {output_dir}")
        print(f"📊 Agent responses JSON: {agent_responses_path}")
        
        # ALSO save with standardized naming for main_good_results.py
        standardized_json = {
            "pipeline_name": "main_good_results",
            "execution_timestamp": time.time(),
            "story_title": story_name,
            "agent_responses": {
                "creative_pipeline": enhancement_data.get("creative_result", {}),
                "brand_enforcer": enhancement_data.get("brand_enforcement_result", {}),
                "banned_words_filter": enhancement_data.get("banned_words_result", {})
            },
            "final_prompt": enhancement_data.get("final_prompt", ""),
            "images_generated": story_result.get("images_generated", False),
            "generated_image_count": story_result.get("generated_image_count", 0),
            "generated_image_paths": story_result.get("generated_image_paths", []),
            "generated_image_links": story_result.get("generated_image_paths", []),
            "generation_time": story_result.get("processing_time", 0),
            "pipeline_version": "2.0.0",
            "enhancement_metrics": story_result.get("enhancement_metrics", {}),
            "quality_scores": {
                "brand_enforcement": enhancement_data.get("brand_enforcement_result", {}).get("quality_score", 0),
                "banned_words_compliance": enhancement_data.get("banned_words_result", {}).get("compliance_score", 0),
                "combined_compliance": story_result.get("enhancement_metrics", {}).get("combined_compliance_score", 0)
            }
        }
        
        agent_responses_filename = "agent_responses_main_good_results.json"
        with open(agent_responses_filename, 'w', encoding='utf-8') as f:
            json.dump(standardized_json, f, indent=2, ensure_ascii=False)
        print(f"📊 Standardized agent responses JSON: {agent_responses_filename}")
    
    def _update_session_metrics(self, story_result: Dict):
        """Update session-level metrics with story results."""
        # Update brand enforcement stats
        if "brand_enforcement" in story_result:
            brand_stats = story_result["brand_enforcement"]["stats"]
            if not self.session_results["brand_enforcement_stats"]:
                self.session_results["brand_enforcement_stats"] = brand_stats.copy()
            else:
                for key, value in brand_stats.items():
                    self.session_results["brand_enforcement_stats"][key] += value
        
        # Update banned words stats
        if "banned_words_filtering" in story_result:
            banned_stats = story_result["banned_words_filtering"]["stats"]
            if not self.session_results["banned_words_stats"]:
                self.session_results["banned_words_stats"] = banned_stats.copy()
            else:
                for key, value in banned_stats.items():
                    self.session_results["banned_words_stats"][key] += value
        
        # Update quality metrics
        if "enhancement_metrics" in story_result:
            metrics = story_result["enhancement_metrics"]
            current_avg_compliance = self.session_results["quality_metrics"]["avg_compliance_score"]
            current_avg_brand = self.session_results["quality_metrics"]["avg_brand_score"]
            stories_count = len(self.session_results["stories_processed"])
            
            # Update running averages
            self.session_results["quality_metrics"]["avg_compliance_score"] = (
                (current_avg_compliance * (stories_count - 1) + metrics["combined_compliance_score"]) / stories_count
            )
    
    def _get_processed_stories(self) -> set:
        """Get list of already processed stories."""
        if self.processed_stories_file.exists():
            with open(self.processed_stories_file, 'r') as f:
                return set(line.strip() for line in f if line.strip())
        return set()
    
    def _mark_story_as_processed(self, story_file: Path):
        """Mark a story as processed."""
        with open(self.processed_stories_file, 'a') as f:
            f.write(f"{story_file.name}\n")
    
    def _generate_enhanced_completion_report(self, processed: int, failed: int, total_time: float) -> Dict[str, Any]:
        """Generate enhanced pipeline completion report with detailed metrics."""
        total_stories = processed + failed
        success_rate = (processed / total_stories * 100) if total_stories > 0 else 0
        
        # Calculate enhanced metrics
        avg_compliance = self.session_results["quality_metrics"]["avg_compliance_score"]
        high_quality_count = self.session_results["quality_metrics"]["high_quality_prompts"]
        
        report = {
            "success": True,
            "session_id": self.session_id,
            "pipeline_version": "2.0.0",
            "execution_time": total_time,
            "stories": {
                "total_processed": processed,
                "total_failed": failed,
                "success_rate_pct": round(success_rate, 2),
                "high_quality_stories": high_quality_count
            },
            "images": {
                "total_generated": self.session_results["total_images_generated"],
                "images_per_story": round(self.session_results["total_images_generated"] / processed, 2) if processed > 0 else 0
            },
            "brand_enforcement": self.session_results["brand_enforcement_stats"],
            "banned_words_filtering": self.session_results["banned_words_stats"],
            "quality_metrics": {
                "average_compliance_score": round(avg_compliance, 2),
                "high_quality_prompts": high_quality_count,
                "quality_rate_pct": round((high_quality_count / processed * 100), 2) if processed > 0 else 0
            },
            "performance": {
                "avg_story_time": round(total_time / total_stories, 2) if total_stories > 0 else 0,
                "images_per_minute": round(self.session_results["total_images_generated"] / (total_time / 60), 2) if total_time > 0 else 0
            }
        }
        
        # Save enhanced session report
        session_file = Path(f"data/logs_enhanced_v2/session_enhanced_v2_{self.session_id}.json")
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump({
                "report": report,
                "detailed_results": self.session_results
            }, f, indent=2, ensure_ascii=False)
        
        # Print enhanced summary
        print("\n" + "="*70)
        print("📊 ENHANCED PIPELINE EXECUTION SUMMARY v2.0")
        print("="*70)
        print(f"✅ Stories Processed: {processed}")
        print(f"❌ Stories Failed: {failed}")
        print(f"🎯 Success Rate: {success_rate:.1f}%")
        print(f"⭐ High-Quality Stories: {high_quality_count}")
        print(f"🖼️ Images Generated: {self.session_results['total_images_generated']}")
        print(f"📈 Avg Compliance Score: {avg_compliance:.1f}/100")
        
        if self.session_results["brand_enforcement_stats"]:
            brand_stats = self.session_results["brand_enforcement_stats"]
            print(f"🎨 Brand Fixes Applied: {brand_stats.get('2d_fixes_applied', 0) + brand_stats.get('color_injections', 0)}")
        
        if self.session_results["banned_words_stats"]:
            banned_stats = self.session_results["banned_words_stats"]
            print(f"🚫 Banned Words Filtered: {banned_stats.get('total_replacements', 0)}")
        
        print(f"⏱️ Total Time: {total_time:.2f}s")
        print(f"💾 Session Data: data/logs_enhanced_v2/session_enhanced_v2_{self.session_id}.json")
        print("="*70)
        
        return report


async def main():
    """Main entry point for the enhanced visual generation pipeline."""
    print("🎨 ENHANCED TOP STORY VISUAL GENERATION PIPELINE v2.0")
    print("="*70)
    print("🎯 High-Impact 2D News Illustrations")
    print("🎨 Brand Palette Enforcer - Auto-inject hex colors & 2D compliance") 
    print("🚫 Enhanced Banned Words Filter - AI Alpha Glossary 2.0")
    print("📊 Smart Quality Validation - Multi-tier compliance scoring")
    print("🖼️ Optimized RevAI Generation - Only high-quality prompts")
    print("="*70)
    
    try:
        # Initialize and run enhanced pipeline
        pipeline = EnhancedVisualPipeline()
        results = await pipeline.run_full_pipeline()
        
        if results["success"]:
            print("\n🎉 Enhanced pipeline v2.0 execution completed successfully!")
            quality_rate = results.get("quality_metrics", {}).get("quality_rate_pct", 0)
            print(f"⭐ Quality Achievement: {quality_rate:.1f}% high-quality prompts generated")
            return 0
        else:
            print(f"\n💥 Enhanced pipeline execution failed: {results.get('error')}")
            return 1
            
    except KeyboardInterrupt:
        print("\n⏹️ Enhanced pipeline execution interrupted by user")
        return 130
    except Exception as e:
        print(f"\n💥 Unexpected enhanced pipeline error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))