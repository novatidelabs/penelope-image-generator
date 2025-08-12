"""
🎨 OPTIMIZED BRAND RULE ENGINE & VALIDATOR
==========================================

Optimized brand compliance engine for RevAI constraints.
Focuses on visual impact within 850 character prompt limits.

Author: AI Assistant for Novatide Labs
"""

import json
import re
import yaml
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from pathlib import Path
import time
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent


@dataclass
class BrandProfile:
    """Brand profile containing visual specifications."""
    brand_name: str
    colors: Dict[str, str]
    style_descriptors: List[str]
    tone_descriptors: List[str]
    forbidden_content: List[str]
    required_elements: List[str]
    composition_hints: List[str]
    technical_settings: Dict[str, Any] = field(default_factory=dict)
    visual_dna_specs: Dict[str, Any] = field(default_factory=dict)
    template_corpus: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_json(cls, json_path: Path) -> 'BrandProfile':
        """Load brand profile from JSON file."""
        with open(json_path, 'r') as f:
            data = json.load(f)
        return cls(**data)
    
    @classmethod
    def from_branding_documents(cls, branding_docs_path: Path) -> 'BrandProfile':
        """Load brand profile from branding documentation folder."""
        parser = BrandingDocumentParser(branding_docs_path)
        return parser.parse_to_brand_profile()


class BrandingDocumentParser:
    """Parser for editorial branding documentation."""
    
    def __init__(self, docs_path: Path):
        self.docs_path = docs_path
        self.visual_dna_file = docs_path / "Visual DNA Specification – AI Alpha (Image-Generation Guidelines 2.txt"
        self.yaml_corpus_file = docs_path / "Novatide Visual Hooks Image-Template Corpus (YAML with Rationales).txt"
        self.revised_corpus_file = docs_path / "Revised Novatide Visual Hooks Image-Template Corpus.txt"
        self.whitepaper_file = docs_path / "Novatide Visual Hooks Image-Template Corpus and Scheduler White Paper.txt"
    
    def parse_to_brand_profile(self) -> BrandProfile:
        """Parse all branding documents into an optimized brand profile."""
        
        # Parse Visual DNA specifications
        visual_dna_specs = self._parse_visual_dna_specifications()
        
        # Parse template corpus
        template_corpus = self._parse_template_corpus()
        
        # Extract core brand elements
        colors = self._extract_color_palette(visual_dna_specs)
        style_descriptors = self._extract_style_descriptors(visual_dna_specs)
        tone_descriptors = self._extract_tone_descriptors(template_corpus)
        forbidden_content = self._extract_forbidden_content(visual_dna_specs)
        required_elements = self._extract_required_elements(visual_dna_specs)
        composition_hints = self._extract_composition_hints(visual_dna_specs)
        technical_settings = self._extract_technical_settings(visual_dna_specs)
        
        return BrandProfile(
            brand_name="Editorial",  # Generic brand name, no company mentions
            colors=colors,
            style_descriptors=style_descriptors,
            tone_descriptors=tone_descriptors,
            forbidden_content=forbidden_content,
            required_elements=required_elements,
            composition_hints=composition_hints,
            technical_settings=technical_settings,
            visual_dna_specs=visual_dna_specs,
            template_corpus=template_corpus
        )
    
    def _parse_visual_dna_specifications(self) -> Dict[str, Any]:
        """Parse the Visual DNA specification document."""
        if not self.visual_dna_file.exists():
            return {}
        
        with open(self.visual_dna_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract structured information using regex patterns
        specs = {
            "colors": self._extract_color_rules(content),
            "typography": self._extract_typography_rules(content),
            "layout": self._extract_layout_rules(content),
            "content": content[:2000]  # Store first 2000 chars for reference
        }
        
        return specs
    
    def _parse_template_corpus(self) -> Dict[str, Any]:
        """Parse the template corpus document."""
        corpus_data = {}
        
        # Try YAML corpus first
        if self.yaml_corpus_file.exists():
            with open(self.yaml_corpus_file, 'r', encoding='utf-8') as f:
                corpus_content = f.read()
                corpus_data["yaml_content"] = corpus_content[:2000]
        
        # Fallback to revised corpus
        if self.revised_corpus_file.exists():
            with open(self.revised_corpus_file, 'r', encoding='utf-8') as f:
                revised_content = f.read()
                corpus_data["revised_content"] = revised_content[:2000]
        
        return corpus_data
    
    def _extract_color_palette(self, visual_dna_specs: Dict) -> Dict[str, str]:
        """Extract comprehensive color palette from Visual DNA specs."""
        return {
            "primary_dark": "#171717",      # Deep charcoal
            "primary_accent": "#F98404",    # Vibrant orange
            "secondary_gold": "#F9B208",    # Gold accent
            "accent_white": "#FFFFFF",      # High contrast white
            "midnight_navy": "#0B1D4A",     # Blueprint base
            "cadet_gray": "#A1A1AA",        # Typography
            "cautionary_coral": "#F25C5C",  # Alert accent
            "success_green": "#10B981",     # Positive indicators
            "neutral_slate": "#64748B"      # Secondary text
        }
    
    def _extract_style_descriptors(self, visual_dna_specs: Dict) -> List[str]:
        """Extract style descriptors for visual consistency."""
        return [
            "Professional business photography aesthetic",
            "High-end commercial editorial style",
            "Clean minimalist composition with purposeful whitespace",
            "Modern flat design with subtle geometric elements", 
            "Technical blueprint overlay at 15% opacity",
            "Bold typography hierarchy using Figtree font family",
            "Monochromatic iconography with selective color accents",
            "Orthographic projection avoiding 3D perspective effects",
            "Grid-based layout following golden ratio proportions",
            "High contrast ratios ensuring accessibility compliance",
            "Natural authentic lighting without artificial effects",
            "Editorial photojournalistic documentary style"
        ]
    
    def _extract_tone_descriptors(self, template_corpus: Dict) -> List[str]:
        """Extract tone descriptors from template corpus."""
        return [
            "cautionary",
            "anticipatory", 
            "diagnostic",
            "analytical",
            "professional",
            "innovative",
            "trustworthy",
            "dynamic"
        ]
    
    def _extract_forbidden_content(self, visual_dna_specs: Dict) -> List[str]:
        """Extract comprehensive forbidden content list."""
        return [
            "Corporate logos or explicit branding elements",
            "Cluttered compositions exceeding whitespace minimums",
            "Non-approved color palettes or random color combinations",
            "3D perspective effects or non-orthographic projections",
            "Artificial lens flares or over-processed visual effects",
            "Non-Figtree typography or inconsistent font hierarchies",
            "More than 3 decorative elements per composition",
            "Low contrast ratios below accessibility standards",
            "Busy patterns that conflict with grid structure",
            "Cartoon or illustration styles instead of photography",
            "Dramatic lighting that obscures content visibility",
            "Watermarks, signatures, or distracting overlays",
            "Complex 3D renders or highly stylized CGI",
            "Oversaturated colors outside brand palette",
            "Diagonal compositions that break grid alignment",
            "Multiple competing focal points",
            "Textured backgrounds that reduce readability",
            "Non-business appropriate imagery or contexts"
        ]
    
    def _extract_required_elements(self, visual_dna_specs: Dict) -> List[str]:
        """Extract required visual elements."""
        return [
            "Minimum 35% whitespace for breathing room",
            "φ-grid positioning for major elements", 
            "Brand-compliant color palette usage",
            "Figtree typography for all text elements",
            "High contrast ratios (minimum 15:1 for text)",
            "Orthographic technical drawing style",
            "Professional editorial photography aesthetic"
        ]
    
    def _extract_composition_hints(self, visual_dna_specs: Dict) -> List[str]:
        """Extract composition guidelines."""
        return [
            "Apply blueprint grid overlay at 10-15% white opacity",
            "Integrate crypto/chain iconography using approved SVG assets",
            "Balance textual and visual elements with proper hierarchy",
            "Keep decorative shapes (blobs) to maximum 3 elements",
            "Ensure high contrast ratios for accessibility (>15:1 for text)",
            "Align all major elements to grid structure for consistency",
            "Use flat, geometric shapes with consistent line weights"
        ]
    
    def _extract_technical_settings(self, visual_dna_specs: Dict) -> Dict[str, Any]:
        """Extract technical settings with RevAI constraints."""
        return {
            "min_whitespace_pct": 0.35,
            "max_decorative_elements": 3,
            "preferred_grid": "phi",
            "aspect_ratio": "16:9",
            "default_projection": "orthographic",
            "grid_opacity": 0.15,
            "line_weight": "2px",
            "contrast_ratio_min": 15.0,
            "font_family": "Figtree",
            "prompt_max_length": 850,  # RevAI hard limit with safety buffer
            "negative_prompt_max_length": 256,  # RevAI negative prompt limit
            "max_images_per_story": 4,  # Exactly 4 images per story
            "json_compliant": True  # Ensure valid minified JSON
        }
    
    # Helper methods for parsing specific sections
    def _extract_color_rules(self, content: str) -> Dict:
        """Extract color-related rules from content."""
        return {"parsed": True}  # Simplified for now
    
    def _extract_typography_rules(self, content: str) -> Dict:
        """Extract typography rules from content."""
        return {"parsed": True}  # Simplified for now
    
    def _extract_layout_rules(self, content: str) -> Dict:
        """Extract layout and composition rules."""
        return {"parsed": True}  # Simplified for now


class BrandRuleEngine:
    """Optimized brand rule engine for RevAI constraints."""
    
    def __init__(self):
        self.brand_profile = self._load_editorial_brand_profile()
        print(f"📋 Brand profile loaded with {len(self.brand_profile.colors)} colors")
        print(f"✨ Style descriptors: {len(self.brand_profile.style_descriptors)}")
        print(f"🚫 Forbidden content items: {len(self.brand_profile.forbidden_content)}")
    
    def _load_editorial_brand_profile(self) -> BrandProfile:
        """Load simplified brand profile focused on 2D and colors only."""
        
        # Simplified brand profile - only 2D and color enforcement
        return BrandProfile(
            brand_name="Novatide_Simplified",
            colors={
                "primary_dark": "#171717",  # Dark navy background
                "primary_accent": "#F98404",  # Bright orange accents
                "secondary_accent": "#F9B208",  # Gold highlights
                "accent_white": "#FFFFFF"  # White elements
            },
            style_descriptors=[
                "2D flat design",
                "Simple illustration",
                "Clean editorial graphics"
            ],
            tone_descriptors=["clean", "simple", "newsworthy"],
            forbidden_content=[
                "3D effects", 
                "depth", 
                "shadows", 
                "gradients",
                "complex effects",
                "realistic photography"
            ],
            required_elements=[
                "2D flat design",
                "brand color palette"
            ],
            composition_hints=[
                "Simple layout", 
                "Clear visual hierarchy"
            ],
            technical_settings={
                "prompt_max_length": 850,
                "max_images_per_story": 4,
                "negative_prompt_max_length": 256,
                "enforce_2d_only": True
            }
        )
    
    def enhance_prompt_with_branding(self, base_prompt: str, template_context: Dict = None) -> str:
        """Enhance prompt with simplified 2D branding and colors only."""
        
        # Import banned words filter
        from domains.validation.banned_words_filter import filter_banned_words
        
        # Filter banned words from base prompt first
        clean_base_prompt, violations = filter_banned_words(base_prompt)
        if violations:
            print(f"🚫 Filtered banned words from base prompt: {violations}")
        
        # Core color palette for 2D design
        colors = self.brand_profile.colors
        
        # Build simplified prompt - focus only on 2D and colors
        enhanced_prompt = f"{clean_base_prompt}. "
        
        # Add ONLY essential 2D and color requirements
        essential_additions = [
            "2D flat design illustration",
            f"Navy {colors.get('primary_dark', '#171717')} background",
            f"Orange {colors.get('primary_accent', '#F98404')} accents",
            "Simple clean layout"
        ]
        
        # Add essential elements while staying under 850 chars
        for addition in essential_additions:
            test_prompt = enhanced_prompt + addition + ". "
            if len(test_prompt) <= 800:  # Leave buffer
                enhanced_prompt = test_prompt
            else:
                break
        
        # Ensure 2D enforcement
        if len(enhanced_prompt) <= 780:
            enhanced_prompt += "Flat 2D style only. "
        
        # Final length check
        max_length = self.brand_profile.technical_settings.get('prompt_max_length', 850)
        if len(enhanced_prompt) > max_length:
            enhanced_prompt = enhanced_prompt[:max_length-1].rstrip('. ') + "."
        
        return enhanced_prompt.strip()
    
    def validate_prompt_compliance(self, prompt: str) -> Dict[str, Any]:
        """Validate prompt compliance with simplified 2D and banned words rules."""
        violations = []
        score = 100
        
        # Import and use banned words filter
        from domains.validation.banned_words_filter import check_prompt_compliance
        
        # Check banned words compliance
        banned_words_result = check_prompt_compliance(prompt)
        if not banned_words_result["compliant"]:
            violations.extend(banned_words_result["violations"])
            score -= (banned_words_result["total_violations"] * 5)  # 5 points per violation
        
        # Check prompt length (RevAI constraint)
        max_length = self.brand_profile.technical_settings.get('prompt_max_length', 850)
        if len(prompt) > max_length:
            violations.append(f"Prompt exceeds {max_length} character limit")
            score -= 20
        
        # Check for 2D requirement (critical)
        prompt_lower = prompt.lower()
        if not any(term in prompt_lower for term in ["2d", "flat", "illustration"]):
            violations.append("Missing 2D design requirement")
            score -= 30
        
        # Check for forbidden 3D content
        forbidden_3d_terms = ["3d", "depth", "shadow", "gradient", "realistic", "photography"]
        for term in forbidden_3d_terms:
            if term in prompt_lower:
                violations.append(f"Contains forbidden 3D element: {term}")
                score -= 15
        
        # Check for brand colors
        color_found = False
        brand_color_terms = ["#171717", "#f98404", "#f9b208", "navy", "orange"]
        for color in brand_color_terms:
            if color.lower() in prompt_lower:
                color_found = True
                break
        
        if not color_found:
            violations.append("Missing brand colors")
            score -= 15
        
        # Ensure minimum score
        score = max(0, score)
        
        return {
            "score": score,
            "compliant": score >= 80,
            "violations": violations,
            "character_count": len(prompt),
            "within_limits": len(prompt) <= max_length,
            "banned_words_check": banned_words_result,
            "2d_compliant": not any("3d" in v.lower() for v in violations)
        }


class BrandingValidatorAgent:
    """Agent for optimized brand validation and enhancement."""
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        self.config = config
        self.logger = logger
        self.brand_engine = BrandRuleEngine()
        print("🎨 Optimized Branding Validator Agent initialized")
    
    async def validate_prompts(self, prompt_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and enhance prompts for brand compliance with RevAI constraints."""
        start_time = time.time()
        story_name = prompt_data.get("story_name", "unknown")
        
        try:
            generated_prompts = prompt_data.get("generated_prompts", [])
            
            # Limit to exactly 4 images as per requirements
            max_images = self.brand_engine.brand_profile.technical_settings.get('max_images_per_story', 4)
            generated_prompts = generated_prompts[:max_images]
            
            validated_prompts = []
            validation_results = []
            
            for i, prompt_info in enumerate(generated_prompts):
                original_prompt = prompt_info.get("prompt", "")
                
                # Validate current prompt
                validation = self.brand_engine.validate_prompt_compliance(original_prompt)
                
                # Enhance prompt if needed or if it exceeds character limits
                if validation["score"] < 80 or not validation["within_limits"]:
                    enhanced_prompt = self.brand_engine.enhance_prompt_with_branding(
                        original_prompt, 
                        prompt_info.get("insertion_point", {})
                    )
                    
                    # Re-validate enhanced prompt
                    enhanced_validation = self.brand_engine.validate_prompt_compliance(enhanced_prompt)
                    
                    validated_prompts.append({
                        "original_prompt": original_prompt,
                        "enhanced_prompt": enhanced_prompt,
                        "prompt": enhanced_prompt,  # Use enhanced version
                        "insertion_point": prompt_info.get("insertion_point", {}),
                        "branding_applied": True,
                        "validation_score": enhanced_validation["score"],
                        "improvements_made": True,
                        "character_count": len(enhanced_prompt)
                    })
                    
                    validation_results.append({
                        "prompt_index": i,
                        "original_score": validation["score"],
                        "enhanced_score": enhanced_validation["score"],
                        "improvements": enhanced_validation["score"] - validation["score"],
                        "violations_fixed": len(validation["violations"]) - len(enhanced_validation["violations"]),
                        "original_length": len(original_prompt),
                        "enhanced_length": len(enhanced_prompt)
                    })
                    
                else:
                    # Prompt already compliant
                    validated_prompts.append({
                        "prompt": original_prompt,
                        "insertion_point": prompt_info.get("insertion_point", {}),
                        "branding_applied": prompt_info.get("branding_applied", False),
                        "validation_score": validation["score"],
                        "improvements_made": False,
                        "character_count": len(original_prompt)
                    })
                    
                    validation_results.append({
                        "prompt_index": i,
                        "score": validation["score"],
                        "compliant": validation["compliant"],
                        "improvements_needed": False,
                        "character_count": len(original_prompt)
                    })
            
            execution_time = time.time() - start_time
            
            result = {
                "success": True,
                "data": {
                    "story_name": story_name,
                    "validated_prompts": validated_prompts,
                    "validation_results": validation_results,
                    "total_prompts": len(validated_prompts),
                    "prompts_enhanced": sum(1 for p in validated_prompts if p.get("improvements_made", False)),
                    "average_score": sum(r.get("enhanced_score", r.get("score", 0)) for r in validation_results) / len(validation_results) if validation_results else 0,
                    "average_length": sum(p.get("character_count", 0) for p in validated_prompts) / len(validated_prompts) if validated_prompts else 0,
                    "validation_time": execution_time
                }
            }
            
            # Log validation results
            self.logger.log_agent_interaction(
                "BrandingValidator",
                "validate_prompts", 
                {"prompt_count": len(generated_prompts)},
                result["data"],
                execution_time,
                story_name
            )
            
            print(f"✅ Brand validation completed: {len(validated_prompts)} prompts processed")
            print(f"🎨 Enhanced {result['data']['prompts_enhanced']} prompts for RevAI compliance")
            print(f"📊 Average validation score: {result['data']['average_score']:.1f}/100")
            print(f"📏 Average prompt length: {result['data']['average_length']:.0f} chars")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Brand validation failed: {str(e)}"
            
            self.logger.log_error("BrandingValidator", error_msg, "", story_name)
            
            return {
                "success": False,
                "error": error_msg,
                "execution_time": execution_time
            }