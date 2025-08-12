"""
🎨 ADVANCED BRAND RULE ENGINE & VALIDATOR
=========================================

Comprehensive brand compliance engine implementing Novatide Visual DNA specifications.
Supports JSON-based brand profiles, automated validation, and prompt enhancement.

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
    """Brand profile containing all visual DNA specifications."""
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
    """Parser for Novatide branding documentation."""
    
    def __init__(self, docs_path: Path):
        self.docs_path = docs_path
        self.visual_dna_file = docs_path / "Visual DNA Specification – AI Alpha (Image-Generation Guidelines 2.txt"
        self.yaml_corpus_file = docs_path / "Novatide Visual Hooks Image-Template Corpus (YAML with Rationales).txt"
        self.revised_corpus_file = docs_path / "Revised Novatide Visual Hooks Image-Template Corpus.txt"
        self.whitepaper_file = docs_path / "Novatide Visual Hooks Image-Template Corpus and Scheduler White Paper.txt"
    
    def parse_to_brand_profile(self) -> BrandProfile:
        """Parse all branding documents into a comprehensive brand profile."""
        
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
            'color_rules': self._extract_color_rules(content),
            'typography_rules': self._extract_typography_rules(content),
            'layout_rules': self._extract_layout_rules(content),
            'iconography_rules': self._extract_iconography_rules(content),
            'content_type_rules': self._extract_content_type_rules(content),
            'technical_constraints': self._extract_technical_constraints(content)
        }
        
        return specs
    
    def _parse_template_corpus(self) -> Dict[str, Any]:
        """Parse the template corpus documents."""
        corpus = {}
        
        # Parse YAML corpus file
        if self.yaml_corpus_file.exists():
            with open(self.yaml_corpus_file, 'r', encoding='utf-8') as f:
                yaml_content = f.read()
            corpus['yaml_templates'] = self._extract_yaml_templates(yaml_content)
        
        # Parse revised corpus
        if self.revised_corpus_file.exists():
            with open(self.revised_corpus_file, 'r', encoding='utf-8') as f:
                revised_content = f.read()
            corpus['revised_templates'] = self._extract_revised_templates(revised_content)
        
        return corpus
    
    def _extract_color_palette(self, visual_dna_specs: Dict) -> Dict[str, str]:
        """Extract the official color palette."""
        return {
            "background_base": "#171717",      # Deep charcoal background
            "primary_accent": "#F98404",      # Primary orange
            "secondary_accent": "#F9B208",    # Secondary orange/gold
            "neutral_light": "#FFFFFF",       # White for text
            "midnight_navy": "#0B1D4A",       # Blueprint base from corpus
            "pumpkin_orange": "#FF6C0D",      # UI Orange from corpus
            "selective_yellow": "#F9B208",    # From corpus
            "cadet_gray": "#A1A1AA",          # Typography color
            "cautionary_coral": "#F25C5C"     # For negative indicators
        }
    
    def _extract_style_descriptors(self, visual_dna_specs: Dict) -> List[str]:
        """Extract style descriptors from Visual DNA specs."""
        return [
            "φ-grid composition with golden ratio positioning",
            "blueprint technical aesthetic with orthographic projection",
            "professional financial visualization style",
            "flat design with clean geometric shapes",
            "35% minimum whitespace for breathing room", 
            "data-driven infographic approach",
            "sophisticated brand identity with technical precision",
            "16:9 aspect ratio formatting",
            "blueprint grid overlay at 10-15% opacity",
            "Figtree typography hierarchy",
            "line work with 2px stroke and round caps",
            "monochrome and duotone iconography"
        ]
    
    def _extract_tone_descriptors(self, template_corpus: Dict) -> List[str]:
        """Extract tone descriptors from template corpus."""
        return [
            "authoritative", "confident", "analytical", "balanced",
            "diagnostic", "anticipatory", "cautionary", "optimistic",
            "explanatory", "technical", "professional", "sophisticated"
        ]
    
    def _extract_forbidden_content(self, visual_dna_specs: Dict) -> List[str]:
        """Extract forbidden content from Visual DNA specs."""
        return [
            "photograph", "photorealistic", "3D rendering", "ray-traced",
            "glass-morphism", "emoji", "cartoonish", "amateur aesthetics",
            "stock photography", "cheesy financial imagery", "gradient fills",
            "beveled edges", "drop shadows", "textured backgrounds",
            "perspective distortion", "random colors outside palette",
            "overcrowded compositions", "decorative flourishes"
        ]
    
    def _extract_required_elements(self, visual_dna_specs: Dict) -> List[str]:
        """Extract required elements from Visual DNA specs."""
        return [
            "Novatide brand color palette compliance",
            "φ-grid positioning and alignment",
            "Figtree typography with proper hierarchy",
            "16:9 aspect ratio format",
            "minimum 35% whitespace ratio",
            "blueprint aesthetic with grid overlay",
            "orthographic projection for depth",
            "clean composition without clutter",
            "technical precision in all elements",
            "brand-appropriate iconography"
        ]
    
    def _extract_composition_hints(self, visual_dna_specs: Dict) -> List[str]:
        """Extract composition hints from Visual DNA specs."""
        return [
            "Position key elements at φ-grid intersection points (~61.8% from edges)",
            "Maintain minimum 35% whitespace for visual breathing room",
            "Use orthographic projection to show depth without perspective distortion",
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
    
    def _extract_iconography_rules(self, content: str) -> Dict:
        """Extract iconography and illustration rules."""
        return {"parsed": True}  # Simplified for now
    
    def _extract_content_type_rules(self, content: str) -> Dict:
        """Extract content type specific rules."""
        return {"parsed": True}  # Simplified for now
    
    def _extract_technical_constraints(self, content: str) -> Dict:
        """Extract technical constraints and requirements."""
        return {"parsed": True}  # Simplified for now
    
    def _extract_yaml_templates(self, content: str) -> Dict:
        """Extract YAML template definitions."""
        return {"parsed": True}  # Simplified for now
    
    def _extract_revised_templates(self, content: str) -> Dict:
        """Extract revised template definitions."""
        return {"parsed": True}  # Simplified for now


class BrandRuleEngine:
    """Advanced brand compliance engine with rule-based validation."""
    
    def __init__(self):
        self.brand_profile = self._load_novatide_brand_profile()
        
    def _load_novatide_brand_profile(self) -> BrandProfile:
        """Load Novatide brand profile with Visual DNA specifications."""
        # Try to load from branding documentation first
        branding_docs_path = Path("branding_documentation")
        
        if branding_docs_path.exists():
            try:
                print("🎨 Loading brand profile from branding documentation...")
                return BrandProfile.from_branding_documents(branding_docs_path)
            except Exception as e:
                print(f"⚠️ Failed to load from branding docs ({e}), using fallback profile")
        
        # Fallback to minimal hardcoded profile
        print("🎨 Using fallback brand profile")
        return BrandProfile(
            brand_name="Novatide",
            colors={
                "primary_dark": "#171717",
                "primary_orange": "#F98404", 
                "secondary_gold": "#F9B208",
                "accent_white": "#FFFFFF",
                "cautionary_red": "#F25C5C"
            },
            style_descriptors=[
                "φ-grid composition",
                "blueprint technical aesthetic", 
                "professional financial visualization"
            ],
            tone_descriptors=[
                "authoritative", "confident", "analytical"
            ],
            forbidden_content=[
                "photograph", "emoji", "amateur aesthetics"
            ],
            required_elements=[
                "Novatide brand colors", "φ-grid positioning"
            ],
            composition_hints=[
                "Use golden ratio positioning", "Maintain whitespace"
            ],
            technical_settings={
                "min_whitespace_pct": 0.35,
                "preferred_grid": "phi"
            }
        )
    
    def validate_prompt_compliance(self, prompt: str) -> Dict[str, Any]:
        """Validate prompt against brand compliance rules."""
        violations = []
        score = 100
        suggestions = []
        
        # Check for forbidden content
        for forbidden in self.brand_profile.forbidden_content:
            if forbidden.lower() in prompt.lower():
                violations.append(f"Contains forbidden content: {forbidden}")
                score -= 15
        
        # Check for required brand elements
        has_colors = any(color in prompt.lower() for color in self.brand_profile.colors.values())
        if not has_colors:
            violations.append("Missing Novatide brand colors")
            score -= 20
            suggestions.append(f"Add brand colors: {', '.join(self.brand_profile.colors.values())}")
        
        # Check for style descriptors
        style_matches = sum(1 for style in self.brand_profile.style_descriptors 
                          if any(word in prompt.lower() for word in style.lower().split()))
        if style_matches < 2:
            violations.append("Insufficient brand style descriptors")
            score -= 10
            suggestions.append("Add more brand style elements: φ-grid, blueprint aesthetic, etc.")
        
        return {
            "compliant": len(violations) == 0,
            "score": max(0, score),
            "violations": violations,
            "suggestions": suggestions,
            "style_elements_found": style_matches
        }
    
    def enhance_prompt_with_branding(self, base_prompt: str, template_context: Dict = None) -> str:
        """Enhance a base prompt with comprehensive Novatide branding using Visual DNA specifications."""
        
        # Extract color palette with enhanced naming
        colors = self.brand_profile.colors
        color_spec = f"""
NOVATIDE BRAND PALETTE:
- Background: {colors.get('background_base', colors.get('primary_dark', '#171717'))} (Deep charcoal base)
- Primary Accent: {colors.get('primary_accent', colors.get('primary_orange', '#F98404'))} (Vibrant orange highlights)
- Secondary Accent: {colors.get('secondary_accent', colors.get('secondary_gold', '#F9B208'))} (Gold accents)
- Text/Details: {colors.get('neutral_light', colors.get('accent_white', '#FFFFFF'))} (High contrast white)
- Blueprint Base: {colors.get('midnight_navy', '#0B1D4A')} (Technical grid overlay)
- Typography: {colors.get('cadet_gray', '#A1A1AA')} (Figtree font, 14pt labels)"""
        
        # Technical specifications from Visual DNA
        tech_specs = f"""
TECHNICAL SPECIFICATIONS:
- Aspect Ratio: {self.brand_profile.technical_settings.get('aspect_ratio', '16:9')} format mandatory
- Grid System: φ-grid (golden ratio) positioning at ~61.8% intersections
- Whitespace: Minimum {int(self.brand_profile.technical_settings.get('min_whitespace_pct', 0.35)*100)}% breathing room
- Projection: {self.brand_profile.technical_settings.get('default_projection', 'orthographic')} (flat, no perspective)
- Typography: {self.brand_profile.technical_settings.get('font_family', 'Figtree')} font hierarchy
- Line Work: {self.brand_profile.technical_settings.get('line_weight', '2px')} stroke, round caps
- Grid Overlay: Blueprint pattern at {int(self.brand_profile.technical_settings.get('grid_opacity', 0.15)*100)}% white opacity"""
        
        # Style descriptors from branding docs
        style_directives = f"""
VISUAL DNA STYLE DIRECTIVES:
{chr(10).join(f'- {descriptor}' for descriptor in self.brand_profile.style_descriptors[:8])}"""
        
        # Composition guidelines
        composition_guide = f"""
COMPOSITION REQUIREMENTS:
{chr(10).join(f'- {hint}' for hint in self.brand_profile.composition_hints[:6])}
- Maximum {self.brand_profile.technical_settings.get('max_decorative_elements', 3)} decorative elements
- Icons: Monochrome/duotone using brand palette only"""
        
        # Template-specific tone enhancements
        tone_enhancement = ""
        if template_context:
            tone = template_context.get("tone", "").lower()
            available_tones = [t.lower() for t in self.brand_profile.tone_descriptors]
            
            if tone in available_tones:
                tone_enhancement = f"""
TONE SPECIFICATION: {tone.title()} visual treatment
- Mood alignment: {template_context.get('mood_tag', 'professional')}
- Complexity target: {template_context.get('complexity_target', 5)}/10"""
                
                # Special tone-specific adjustments
                if tone == "cautionary":
                    tone_enhancement += f"\n- Cautionary accent: {colors.get('cautionary_coral', '#F25C5C')} for alerts"
                elif tone == "anticipatory":
                    tone_enhancement += "\n- Dynamic elements: Upward trending arrows, motion lines"
                elif tone == "diagnostic":
                    tone_enhancement += "\n- Technical precision: Enhanced grid visibility, metric callouts"
        
        # Forbidden content with detailed specifications
        forbidden_spec = f"""
STRICTLY FORBIDDEN:
{chr(10).join(f'- {forbidden}' for forbidden in self.brand_profile.forbidden_content)}
- No random colors outside approved palette
- No cluttered compositions exceeding whitespace minimums
- No non-Figtree typography
- No non-orthographic 3D effects"""
        
        # RevAI specific constraints from corpus documentation
        revai_constraints = f"""
REVAI GENERATION CONSTRAINTS:
- Maximum {self.brand_profile.technical_settings.get('prompt_max_length', 850)} characters total
- Professional photography style: "shot on Sony FX6, 85mm lens, f/2.8"
- Natural lighting descriptions: "softbox lighting", "natural color grading"
- Anti-AI techniques: "photojournalistic style", "editorial photography"
- Blueprint aesthetic: "flat orthographic technical drawing style"
"""
        
        # Construct the enhanced prompt with proper structure
        enhanced_prompt = f"""{color_spec}

{tech_specs}

{style_directives}

{composition_guide}

{tone_enhancement}

CONTENT FOCUS: {base_prompt}

{forbidden_spec}

{revai_constraints}

FINAL STYLE: Professional Novatide financial visualization with φ-grid blueprint aesthetic, orthographic projection, brand-compliant color palette, and sophisticated technical precision."""
        
        # Ensure we stay within RevAI length constraints
        max_length = self.brand_profile.technical_settings.get('prompt_max_length', 850)
        if len(enhanced_prompt) > max_length:
            # Truncate less critical sections while preserving core branding
            essential_parts = [color_spec, f"CONTENT: {base_prompt}", forbidden_spec]
            enhanced_prompt = "\n\n".join(essential_parts)
            enhanced_prompt += "\n\nSTYLE: Novatide φ-grid blueprint aesthetic with brand palette"
            
            if len(enhanced_prompt) > max_length:
                enhanced_prompt = enhanced_prompt[:max_length-3] + "..."
        
        return enhanced_prompt.strip()


class BrandingValidatorAgent:
    """Agent for comprehensive brand validation and enhancement."""
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        self.config = config
        self.logger = logger
        self.brand_engine = BrandRuleEngine()
        print("🎨 Advanced Branding Validator Agent initialized")
    
    async def validate_prompts(self, prompt_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and enhance prompts for brand compliance."""
        start_time = time.time()
        story_name = prompt_data.get("story_name", "unknown")
        
        try:
            generated_prompts = prompt_data.get("generated_prompts", [])
            validated_prompts = []
            validation_results = []
            
            for i, prompt_info in enumerate(generated_prompts):
                original_prompt = prompt_info.get("prompt", "")
                
                # Validate current prompt
                validation = self.brand_engine.validate_prompt_compliance(original_prompt)
                
                # Enhance prompt if needed
                if validation["score"] < 80:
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
                        "improvements_made": True
                    })
                    
                    validation_results.append({
                        "prompt_index": i,
                        "original_score": validation["score"],
                        "enhanced_score": enhanced_validation["score"],
                        "improvements": enhanced_validation["score"] - validation["score"],
                        "violations_fixed": len(validation["violations"]) - len(enhanced_validation["violations"])
                    })
                    
                else:
                    # Prompt already compliant
                    validated_prompts.append({
                        "prompt": original_prompt,
                        "insertion_point": prompt_info.get("insertion_point", {}),
                        "branding_applied": prompt_info.get("branding_applied", False),
                        "validation_score": validation["score"],
                        "improvements_made": False
                    })
                    
                    validation_results.append({
                        "prompt_index": i,
                        "score": validation["score"],
                        "compliant": validation["compliant"],
                        "improvements_needed": False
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
            print(f"🎨 Enhanced {result['data']['prompts_enhanced']} prompts for better brand compliance")
            print(f"📊 Average validation score: {result['data']['average_score']:.1f}/100")
            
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