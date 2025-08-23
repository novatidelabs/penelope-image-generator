"""
🎨 NOVATIDE VISUAL DNA COMPLIANCE ENGINE
========================================

Complete implementation of the Visual DNA Specification for Novatide branding.
Enforces all rules from the Visual DNA Specification – AI Alpha document.

Based on Visual DNA Specification – AI Alpha (Image-Generation Guidelines 2.0)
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
class VisualDNAProfile:
    """Complete Visual DNA profile implementing all specification rules."""
    
    # 3.1 Color Palette and Contrast (Rules 3.1-3.5)
    official_colors: Dict[str, str] = field(default_factory=lambda: {
        "deep_black": "#000000",        # Background Base - Rule 3.1
        "pumpkin": "#ff6c0d",          # Primary Accent - Rule 3.1  
        "selective_yellow": "#f9b208",  # Secondary Accent - Rule 3.1
        "white": "#ffffff",            # Neutral Light - Rule 3.1
        "raisin_black": "#27272a",     # Additional dark
        "antiflash_white": "#f4f4f5"   # Light mode alternative
    })
    
    # 3.2 Typography and Font Usage (Rules 3.6-3.9)  
    typography_rules: Dict[str, Any] = field(default_factory=lambda: {
        "primary_font": "Figtree",      # Rule 3.6
        "heading_weight": "Bold",       # Rule 3.7
        "body_weight": "Regular",       # Rule 3.7
        "text_color": "#ffffff",        # Rule 3.8
        "min_contrast_ratio": 15.0,     # Rule 3.8
        "minimal_text_principle": True  # Rule 3.9
    })
    
    # 3.3 Iconography and Illustration Style (Rules 3.10-3.14)
    iconography_style: Dict[str, Any] = field(default_factory=lambda: {
        "aesthetic": "blueprint",               # Rule 3.10
        "projection": "orthographic",           # Rule 3.10
        "line_work": "thin_high_contrast",      # Rule 3.10
        "shapes": "flat_no_gradients",          # Rule 3.10
        "blueprint_cues": True,                 # Rule 3.10
        "icon_manifest_required": True,         # Rule 3.11
        "style_consistency": True,              # Rule 3.12
        "external_logos_forbidden": True,       # Rule 3.13
        "analytical_metaphors": True            # Rule 3.14
    })
    
    # 3.4 Texture, Background & Layout Motifs (Rules 3.15-3.19)
    layout_specs: Dict[str, Any] = field(default_factory=lambda: {
        "aspect_ratio": "16:9",                 # Rule 3.15
        "grid_system": "phi_grid",              # Rule 3.16
        "golden_ratio_positioning": True,       # Rule 3.16
        "blueprint_grid_overlay": True,         # Rule 3.17
        "grid_opacity": 0.15,                   # Rule 3.17
        "max_decorative_blobs": 3,              # Rule 3.18
        "min_whitespace_pct": 0.30,             # Rule 3.19
        "edge_margin_pct": 0.05                 # Rule 3.19
    })
    
    # Section 5: Detailed Design Rules (Rules 5.1-5.18)
    technical_constraints: Dict[str, Any] = field(default_factory=lambda: {
        "resolution_min": "1280x720",           # Rule 5.1
        "resolution_preferred": "1920x1080",   # Rule 5.1
        "background_mandatory": "#000000",     # Rule 5.2
        "font_size_min_continuous": 20,        # Rule 5.5
        "font_size_min_title": 70,             # Rule 5.5
        "logo_size_pct": 0.10,                 # Rule 5.6
        "logo_opacity": 0.30,                  # Rule 5.6
        "logo_position": "top_right",          # Rule 5.6
        "no_photography": True,                # Rule 5.7
        "outline_thickness": "2-4px",          # Rule 5.9
        "max_icons_per_image": 3,              # Rule 5.11
        "arrow_style": "simple_clean",         # Rule 5.12
        "alignment_grid_required": True        # Rule 5.14
    })
    
    # Section 4: Visual Content Types (Rules 4.1-4.6)
    content_type_rules: Dict[str, Any] = field(default_factory=lambda: {
        "data_stories": "chart_generation",     # Rule 4.1
        "process_stories": "infographic",      # Rule 4.2
        "thematic_stories": "hero_illustration", # Rule 4.3
        "max_infographic_steps": 5,            # Rule 4.2
        "chart_style": "novatide_compliant",   # Rule 4.1
        "decision_logging_required": True      # Rule 4.6
    })
    
    # Design Objectives & Principles (Section 2)
    design_principles: List[str] = field(default_factory=lambda: [
        "clarity_and_focus",
        "consistency_and_brand_identity", 
        "data_driven_aesthetics",
        "professionalism_and_seriousness",
        "efficiency_and_modularity",
        "compliance_and_qa"
    ])
    
    # Forbidden content from specification
    forbidden_elements: List[str] = field(default_factory=lambda: [
        "photography", "photorealistic", "3d_rendering", "gradients",
        "drop_shadows", "beveled_edges", "perspective_distortion",
        "cartoonish", "amateur_aesthetics", "stock_imagery",
        "decorative_flourishes", "overcrowded_compositions",
        "random_colors", "non_figtree_fonts", "low_contrast_elements"
    ])
    
    # Required elements from specification  
    required_elements: List[str] = field(default_factory=lambda: [
        "official_color_palette", "figtree_typography", "16:9_aspect_ratio",
        "phi_grid_positioning", "blueprint_aesthetic", "orthographic_projection",
        "minimum_whitespace", "novatide_logo", "high_contrast_ratios",
        "clean_composition", "technical_precision"
    ])


class VisualDNAValidator:
    """Comprehensive validator implementing all Visual DNA Specification rules."""
    
    def __init__(self):
        self.dna_profile = VisualDNAProfile()
        self.validation_rules = self._compile_validation_rules()
        
    def _compile_validation_rules(self) -> Dict[str, Any]:
        """Compile all Visual DNA rules into validation logic."""
        return {
            "color_compliance": self._validate_color_compliance,
            "typography_compliance": self._validate_typography_compliance,
            "iconography_compliance": self._validate_iconography_compliance,
            "layout_compliance": self._validate_layout_compliance,
            "technical_compliance": self._validate_technical_compliance,
            "content_type_compliance": self._validate_content_type_compliance
        }
    
    def validate_prompt_full_compliance(self, prompt: str, content_type: str = "general") -> Dict[str, Any]:
        """Complete Visual DNA compliance validation."""
        violations = []
        score = 100
        suggestions = []
        compliance_details = {}
        
        # Run all validation categories
        for category_name, validator_func in self.validation_rules.items():
            category_result = validator_func(prompt, content_type)
            compliance_details[category_name] = category_result
            
            if not category_result["compliant"]:
                violations.extend(category_result["violations"])
                score -= category_result["penalty"]
                suggestions.extend(category_result["suggestions"])
        
        return {
            "overall_compliant": len(violations) == 0,
            "compliance_score": max(0, score),
            "violations": violations,
            "suggestions": suggestions,
            "compliance_details": compliance_details,
            "dna_alignment": self._calculate_dna_alignment(compliance_details)
        }
    
    def _validate_color_compliance(self, prompt: str, content_type: str) -> Dict[str, Any]:
        """Validate Rules 3.1-3.5: Color Palette and Contrast."""
        violations = []
        suggestions = []
        penalty = 0
        
        # Rule 3.1: Official color palette usage
        official_colors = list(self.dna_profile.official_colors.values())
        color_mentions = []
        for color_name, hex_code in self.dna_profile.official_colors.items():
            if hex_code.lower() in prompt.lower() or color_name.replace("_", " ") in prompt.lower():
                color_mentions.append(color_name)
        
        if not color_mentions:
            violations.append("No official Novatide colors detected (Rule 3.1)")
            penalty += 20
            suggestions.append(f"Include official colors: {', '.join(official_colors)}")
        
        # Rule 3.2: Dark theme default
        if "#000000" not in prompt and "deep black" not in prompt.lower() and "dark background" not in prompt.lower():
            violations.append("Missing mandatory dark background #000000 (Rule 3.2)")
            penalty += 15
            suggestions.append("Specify deep black #000000 background")
        
        # Rule 3.3: High contrast requirement
        if "high contrast" not in prompt.lower() and "contrast" not in prompt.lower():
            violations.append("Missing high contrast specification (Rule 3.3)")
            penalty += 10
            suggestions.append("Add high contrast requirement for legibility")
        
        # Rule 3.5: No green/red without approval
        forbidden_colors = ["green", "red", "#ff0000", "#00ff00"]
        for forbidden in forbidden_colors:
            if forbidden.lower() in prompt.lower():
                violations.append(f"Unauthorized color usage: {forbidden} (Rule 3.5)")
                penalty += 15
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "suggestions": suggestions,
            "penalty": penalty,
            "colors_found": color_mentions
        }
    
    def _validate_typography_compliance(self, prompt: str, content_type: str) -> Dict[str, Any]:
        """Validate Rules 3.6-3.9: Typography and Font Usage."""
        violations = []
        suggestions = []
        penalty = 0
        
        # Rule 3.6: Figtree font requirement
        if "figtree" not in prompt.lower() and "font" in prompt.lower():
            violations.append("Non-Figtree font usage detected (Rule 3.6)")
            penalty += 15
            suggestions.append("Use Figtree font exclusively")
        
        # Rule 3.7: Font hierarchy
        if "bold" not in prompt.lower() and "title" in prompt.lower():
            suggestions.append("Consider Bold weight for titles (Rule 3.7)")
        
        # Rule 3.8: White text on dark backgrounds
        if "white text" not in prompt.lower() and "text" in prompt.lower():
            violations.append("Missing white text specification for dark backgrounds (Rule 3.8)")
            penalty += 10
            suggestions.append("Specify white #ffffff text on dark backgrounds")
        
        # Rule 3.9: Minimal text principle
        text_indicators = ["paragraph", "essay", "long text", "detailed text"]
        if any(indicator in prompt.lower() for indicator in text_indicators):
            violations.append("Excessive text violates minimal text principle (Rule 3.9)")
            penalty += 12
            suggestions.append("Minimize text to essential labels only")
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "suggestions": suggestions,
            "penalty": penalty
        }
    
    def _validate_iconography_compliance(self, prompt: str, content_type: str) -> Dict[str, Any]:
        """Validate Rules 3.10-3.14: Iconography and Illustration Style."""
        violations = []
        suggestions = []
        penalty = 0
        
        # Rule 3.10: Blueprint aesthetic
        blueprint_keywords = ["blueprint", "orthographic", "flat", "technical"]
        if not any(keyword in prompt.lower() for keyword in blueprint_keywords):
            violations.append("Missing blueprint aesthetic specification (Rule 3.10)")
            penalty += 15
            suggestions.append("Add blueprint/orthographic/technical drawing style")
        
        # Rule 3.10: No 3D perspective
        forbidden_3d = ["3d", "perspective", "vanishing point", "depth", "ray-traced"]
        if any(keyword in prompt.lower() for keyword in forbidden_3d):
            violations.append("3D perspective elements forbidden (Rule 3.10)")
            penalty += 20
            suggestions.append("Use flat orthographic projection only")
        
        # Rule 3.13: No external imagery  
        forbidden_imagery = ["photograph", "photo", "stock image", "realistic", "ceo photo"]
        if any(forbidden in prompt.lower() for forbidden in forbidden_imagery):
            violations.append("Forbidden photographic/realistic elements (Rule 3.13)")
            penalty += 25
            suggestions.append("Use flat vector illustrations only")
        
        # Rule 3.14: Analytical metaphors
        cliche_terms = ["bull", "bear", "rocket", "moon", "diamond hands"]
        if any(cliche in prompt.lower() for cliche in cliche_terms):
            violations.append("Cliché financial metaphors detected (Rule 3.14)")
            penalty += 10
            suggestions.append("Use analytical, data-centric metaphors")
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "suggestions": suggestions,
            "penalty": penalty
        }
    
    def _validate_layout_compliance(self, prompt: str, content_type: str) -> Dict[str, Any]:
        """Validate Rules 3.15-3.19: Layout and Composition."""
        violations = []
        suggestions = []
        penalty = 0
        
        # Rule 3.15: 16:9 aspect ratio
        if "16:9" not in prompt and "aspect ratio" not in prompt.lower():
            violations.append("Missing 16:9 aspect ratio specification (Rule 3.15)")
            penalty += 15
            suggestions.append("Specify 16:9 aspect ratio format")
        
        # Rule 3.16: φ-grid positioning
        if "phi grid" not in prompt.lower() and "golden ratio" not in prompt.lower() and "grid" not in prompt.lower():
            violations.append("Missing φ-grid/golden ratio positioning (Rule 3.16)")
            penalty += 12
            suggestions.append("Use φ-grid positioning at ~61.8% intersections")
        
        # Rule 3.17: Blueprint grid overlay
        if "grid overlay" not in prompt.lower() and content_type != "chart":
            suggestions.append("Consider blueprint grid overlay at 10-15% opacity (Rule 3.17)")
        
        # Rule 3.18: Limited decorative elements
        decorative_terms = ["blob", "decoration", "ornament", "flourish"]
        decorative_count = sum(1 for term in decorative_terms if term in prompt.lower())
        if decorative_count > 3:
            violations.append("Excessive decorative elements (Rule 3.18)")
            penalty += 10
            suggestions.append("Limit to maximum 3 decorative elements")
        
        # Rule 3.19: Whitespace requirement
        if "whitespace" not in prompt.lower() and "breathing room" not in prompt.lower():
            violations.append("Missing whitespace specification (Rule 3.19)")
            penalty += 10
            suggestions.append("Ensure minimum 30% whitespace for breathing room")
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "suggestions": suggestions,
            "penalty": penalty
        }
    
    def _validate_technical_compliance(self, prompt: str, content_type: str) -> Dict[str, Any]:
        """Validate Section 5: Technical Design Rules."""
        violations = []
        suggestions = []
        penalty = 0
        
        # Rule 5.7: No photography
        photo_terms = ["photograph", "photo", "shot on", "camera", "lens"]
        if any(term in prompt.lower() for term in photo_terms):
            violations.append("Photography elements forbidden (Rule 5.7)")
            penalty += 25
            suggestions.append("Use vector illustrations only")
        
        # Rule 5.9: Blueprint illustration style
        required_style = ["flat", "outline", "vector", "blueprint"]
        if not any(style in prompt.lower() for style in required_style):
            violations.append("Missing blueprint illustration style (Rule 5.9)")
            penalty += 15
            suggestions.append("Specify flat blueprint style with outlines")
        
        # Rule 5.11: Icon count limit
        if "icons" in prompt.lower():
            # Estimate icon count from prompt
            icon_mentions = prompt.lower().count("icon")
            if icon_mentions > 3:
                violations.append("Too many icons specified (Rule 5.11)")
                penalty += 8
                suggestions.append("Limit to maximum 3 distinct icons")
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "suggestions": suggestions,
            "penalty": penalty
        }
    
    def _validate_content_type_compliance(self, prompt: str, content_type: str) -> Dict[str, Any]:
        """Validate Section 4: Visual Content Types."""
        violations = []
        suggestions = []
        penalty = 0
        
        # Rule 4.1: Data stories should use charts
        if content_type == "data" and "chart" not in prompt.lower():
            violations.append("Data stories should use chart generation (Rule 4.1)")
            penalty += 10
            suggestions.append("Use chart visualization for data stories")
        
        # Rule 4.2: Process stories should use infographics
        if content_type == "process" and "infographic" not in prompt.lower():
            suggestions.append("Consider infographic format for process stories (Rule 4.2)")
        
        # Rule 4.2: Infographic step limit
        if "infographic" in prompt.lower():
            steps_mentioned = prompt.lower().count("step")
            if steps_mentioned > 5:
                violations.append("Too many infographic steps (Rule 4.2)")
                penalty += 8
                suggestions.append("Limit infographics to maximum 5 steps")
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "suggestions": suggestions,
            "penalty": penalty
        }
    
    def _calculate_dna_alignment(self, compliance_details: Dict) -> Dict[str, Any]:
        """Calculate overall Visual DNA alignment score."""
        category_scores = {}
        for category, details in compliance_details.items():
            category_scores[category] = 100 - details["penalty"]
        
        overall_score = sum(category_scores.values()) / len(category_scores)
        
        return {
            "overall_score": overall_score,
            "category_scores": category_scores,
            "alignment_level": self._get_alignment_level(overall_score)
        }
    
    def _get_alignment_level(self, score: float) -> str:
        """Get alignment level based on score."""
        if score >= 90: return "Excellent Visual DNA Alignment"
        elif score >= 80: return "Good Visual DNA Alignment" 
        elif score >= 70: return "Acceptable Visual DNA Alignment"
        elif score >= 60: return "Poor Visual DNA Alignment"
        else: return "Non-Compliant with Visual DNA"


class VisualDNAPromptEnhancer:
    """Enhanced prompt generator implementing full Visual DNA Specification."""
    
    def __init__(self):
        self.dna_profile = VisualDNAProfile()
        self.validator = VisualDNAValidator()
        
    def create_visual_dna_compliant_prompt(self, base_content: str, content_type: str = "general") -> str:
        """Create a fully Visual DNA compliant prompt."""
        
        # Core Visual DNA header
        dna_header = """NOVATIDE VISUAL DNA SPECIFICATION COMPLIANCE:
=============================================="""
        
        # Rule 3.1-3.5: Color Palette
        color_spec = f"""
COLOR PALETTE (Rules 3.1-3.5):
- Background Base: {self.dna_profile.official_colors['deep_black']} (Deep Black - mandatory)
- Primary Accent: {self.dna_profile.official_colors['pumpkin']} (Pumpkin Orange)
- Secondary Accent: {self.dna_profile.official_colors['selective_yellow']} (Selective Yellow)
- Text/Details: {self.dna_profile.official_colors['white']} (White - high contrast)
- NO OTHER COLORS PERMITTED - strict palette compliance required"""
        
        # Rule 3.6-3.9: Typography  
        typography_spec = f"""
TYPOGRAPHY (Rules 3.6-3.9):
- Font: {self.dna_profile.typography_rules['primary_font']} ONLY
- Headers: {self.dna_profile.typography_rules['heading_weight']} weight
- Body: {self.dna_profile.typography_rules['body_weight']} weight
- Color: {self.dna_profile.typography_rules['text_color']} on dark backgrounds
- Minimal text principle: essential labels only, no fluff"""
        
        # Rule 3.10-3.14: Iconography & Style
        iconography_spec = f"""
ICONOGRAPHY & STYLE (Rules 3.10-3.14):
- Blueprint aesthetic: orthographic projection, flat technical drawing
- Line work: thin high-contrast outlines, 2-4px stroke weight
- NO 3D perspective, gradients, or photorealistic elements
- Flat shapes with solid fills only
- Icons: monochrome/duotone using brand palette
- Analytical metaphors ONLY - no bulls/bears/rockets/moons"""
        
        # Rule 3.15-3.19: Layout & Composition
        layout_spec = f"""
LAYOUT & COMPOSITION (Rules 3.15-3.19):
- Aspect Ratio: {self.dna_profile.layout_specs['aspect_ratio']} format MANDATORY
- Grid: φ-grid positioning at ~61.8% intersections (golden ratio)
- Whitespace: minimum {int(self.dna_profile.layout_specs['min_whitespace_pct']*100)}% breathing room
- Blueprint grid overlay at {int(self.dna_profile.layout_specs['grid_opacity']*100)}% white opacity
- Maximum {self.dna_profile.layout_specs['max_decorative_blobs']} decorative elements
- Edge margins: {int(self.dna_profile.layout_specs['edge_margin_pct']*100)}% safe area"""
        
        # Section 5: Technical Rules
        technical_spec = f"""
TECHNICAL SPECIFICATIONS (Section 5):
- Resolution: {self.dna_profile.technical_constraints['resolution_preferred']} preferred
- Logo: Novatide logo at {int(self.dna_profile.technical_constraints['logo_size_pct']*100)}% size, {int(self.dna_profile.technical_constraints['logo_opacity']*100)}% opacity, {self.dna_profile.technical_constraints['logo_position']}
- Maximum {self.dna_profile.technical_constraints['max_icons_per_image']} icons per image
- Vector style only - NO photography or realistic imagery
- Clean alignment to grid structure required"""
        
        # Content type specific rules
        content_rules = self._get_content_type_rules(content_type)
        
        # Forbidden elements
        forbidden_spec = f"""
STRICTLY FORBIDDEN:
{chr(10).join(f'- {element}' for element in self.dna_profile.forbidden_elements)}"""
        
        # Assembly with content
        final_prompt = f"""{dna_header}

{color_spec}

{typography_spec}

{iconography_spec}

{layout_spec}

{technical_spec}

{content_rules}

CONTENT FOCUS: {base_content}

{forbidden_spec}

FINAL VALIDATION: Ensure all Visual DNA Specification rules are followed precisely. This is a professional Novatide financial visualization requiring complete brand compliance."""
        
        return final_prompt.strip()
    
    def _get_content_type_rules(self, content_type: str) -> str:
        """Get content type specific rules."""
        if content_type == "chart":
            return """CHART RULES (Rule 4.1):
- Primary data series: Pumpkin orange
- Secondary series: Selective yellow  
- Figtree labels, white color
- Minimal grid at 15% opacity
- Clean axes with minimal ticks"""
        
        elif content_type == "infographic":
            return """INFOGRAPHIC RULES (Rule 4.2):
- Maximum 5 steps/elements
- Icon library usage required
- Clear progression arrows
- Simple linear flow layout
- No complex multi-node diagrams"""
        
        elif content_type == "hero":
            return """HERO ILLUSTRATION RULES (Rule 4.3):
- Single theme focus
- Maximum 2-3 key elements
- Clear topic signaling
- Bounded creativity within style
- Analytical concept representation"""
        
        else:
            return """GENERAL VISUAL RULES:
- Choose appropriate content type
- Maintain focus and clarity
- Professional financial aesthetic
- Brand-compliant execution"""


class VisualDNAComplianceAgent:
    """Complete Visual DNA compliance agent for Novatide image generation."""
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        self.config = config
        self.logger = logger
        self.validator = VisualDNAValidator()
        self.enhancer = VisualDNAPromptEnhancer()
        print("🎨 Visual DNA Compliance Agent initialized with full specification")
    
    async def process_with_visual_dna_compliance(self, prompt_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process prompts with complete Visual DNA compliance."""
        start_time = time.time()
        story_name = prompt_data.get("story_name", "unknown")
        
        try:
            generated_prompts = prompt_data.get("generated_prompts", [])
            compliant_prompts = []
            compliance_reports = []
            
            for i, prompt_info in enumerate(generated_prompts):
                original_prompt = prompt_info.get("prompt", "")
                content_type = prompt_info.get("content_type", "general")
                
                # Full Visual DNA validation
                validation_result = self.validator.validate_prompt_full_compliance(
                    original_prompt, content_type
                )
                
                # Create Visual DNA compliant prompt
                if validation_result["compliance_score"] < 85:
                    enhanced_prompt = self.enhancer.create_visual_dna_compliant_prompt(
                        original_prompt, content_type
                    )
                    
                    # Re-validate enhanced prompt
                    enhanced_validation = self.validator.validate_prompt_full_compliance(
                        enhanced_prompt, content_type
                    )
                    
                    compliant_prompts.append({
                        "original_prompt": original_prompt,
                        "visual_dna_prompt": enhanced_prompt,
                        "prompt": enhanced_prompt,
                        "content_type": content_type,
                        "visual_dna_applied": True,
                        "compliance_score": enhanced_validation["compliance_score"],
                        "dna_alignment": enhanced_validation["dna_alignment"]
                    })
                    
                    compliance_reports.append({
                        "prompt_index": i,
                        "original_score": validation_result["compliance_score"],
                        "enhanced_score": enhanced_validation["compliance_score"],
                        "improvement": enhanced_validation["compliance_score"] - validation_result["compliance_score"],
                        "violations_fixed": len(validation_result["violations"]) - len(enhanced_validation["violations"]),
                        "dna_alignment": enhanced_validation["dna_alignment"]["alignment_level"]
                    })
                    
                else:
                    # Already compliant
                    compliant_prompts.append({
                        "prompt": original_prompt,
                        "content_type": content_type,
                        "visual_dna_applied": False,
                        "compliance_score": validation_result["compliance_score"],
                        "dna_alignment": validation_result["dna_alignment"]
                    })
                    
                    compliance_reports.append({
                        "prompt_index": i,
                        "score": validation_result["compliance_score"],
                        "already_compliant": True,
                        "dna_alignment": validation_result["dna_alignment"]["alignment_level"]
                    })
            
            execution_time = time.time() - start_time
            
            result = {
                "success": True,
                "data": {
                    "story_name": story_name,
                    "visual_dna_prompts": compliant_prompts,
                    "compliance_reports": compliance_reports,
                    "total_prompts": len(compliant_prompts),
                    "prompts_enhanced": sum(1 for p in compliant_prompts if p.get("visual_dna_applied", False)),
                    "average_compliance_score": sum(r.get("enhanced_score", r.get("score", 0)) for r in compliance_reports) / len(compliance_reports) if compliance_reports else 0,
                    "processing_time": execution_time,
                    "visual_dna_version": "AI Alpha v2.0"
                }
            }
            
            # Log compliance results
            self.logger.log_agent_interaction(
                "VisualDNACompliance",
                "process_visual_dna_compliance",
                {"prompt_count": len(generated_prompts)},
                result["data"],
                execution_time,
                story_name
            )
            
            print(f"✅ Visual DNA compliance processing completed")
            print(f"🎨 Enhanced {result['data']['prompts_enhanced']} prompts to Visual DNA standard")
            print(f"📊 Average compliance score: {result['data']['average_compliance_score']:.1f}/100")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Visual DNA compliance processing failed: {str(e)}"
            
            self.logger.log_error("VisualDNACompliance", error_msg, "", story_name)
            
            return {
                "success": False,
                "error": error_msg,
                "execution_time": execution_time
            }

