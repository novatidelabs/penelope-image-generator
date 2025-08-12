"""
🎨 BRAND RULE ENGINE
===================

Advanced brand compliance engine implementing Novatide Visual DNA specifications.
Supports JSON-based brand profiles, automated validation, and prompt enhancement.

Author: AI Assistant for Novatide Labs
"""

import json
import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from pathlib import Path
import colorsys
from PIL import Image, ImageStat
import numpy as np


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
    
    @classmethod
    def from_json(cls, json_path: Path) -> 'BrandProfile':
        """Load brand profile from JSON file."""
        with open(json_path, 'r') as f:
            data = json.load(f)
        return cls(**data)


class ColorValidator:
    """Validates color compliance against brand palette."""
    
    @staticmethod
    def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB tuple."""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    @staticmethod
    def delta_e_cie76(color1: Tuple[int, int, int], color2: Tuple[int, int, int]) -> float:
        """Calculate Delta E (CIE76) color difference."""
        # Convert RGB to LAB color space (simplified approximation)
        def rgb_to_lab(rgb):
            r, g, b = [x/255.0 for x in rgb]
            # Simplified conversion (full conversion would require XYZ intermediate)
            l = 0.299*r + 0.587*g + 0.114*b
            a = (r - g) * 127
            b_val = (g - b) * 127
            return (l*100, a, b_val)
        
        lab1 = rgb_to_lab(color1)
        lab2 = rgb_to_lab(color2)
        
        delta_l = lab1[0] - lab2[0]
        delta_a = lab1[1] - lab2[1]
        delta_b = lab1[2] - lab2[2]
        
        return np.sqrt(delta_l**2 + delta_a**2 + delta_b**2)
    
    def validate_color_compliance(self, colors_used: List[str], brand_palette: List[str], tolerance: float = 3.0) -> Dict[str, Any]:
        """Validate color compliance with Delta E tolerance."""
        compliance_results = {
            "compliant": True,
            "violations": [],
            "compliance_score": 1.0
        }
        
        brand_rgb = [self.hex_to_rgb(color) for color in brand_palette]
        violations = 0
        
        for color in colors_used:
            if color.startswith('#'):
                color_rgb = self.hex_to_rgb(color)
                min_delta_e = min(self.delta_e_cie76(color_rgb, brand_color) for brand_color in brand_rgb)
                
                if min_delta_e > tolerance:
                    compliance_results["violations"].append({
                        "color": color,
                        "min_delta_e": min_delta_e,
                        "issue": f"Color {color} not within ΔE<{tolerance} of brand palette"
                    })
                    violations += 1
        
        if violations > 0:
            compliance_results["compliant"] = False
            compliance_results["compliance_score"] = max(0.0, 1.0 - (violations / len(colors_used)))
        
        return compliance_results


class BrandRuleEngine:
    """Main brand rule engine for prompt enhancement and validation."""
    
    def __init__(self, brand_profile: BrandProfile):
        """Initialize with brand profile."""
        self.brand_profile = brand_profile
        self.color_validator = ColorValidator()
    
    def apply_brand_profile(self, base_prompt: str) -> str:
        """Apply brand profile to enhance a base prompt."""
        branded_prompt = base_prompt
        
        # Add color palette enforcement
        if self.brand_profile.colors:
            primary = self.brand_profile.colors.get("primary", "")
            secondary = self.brand_profile.colors.get("secondary", [])
            if isinstance(secondary, list) and secondary:
                secondary = secondary[0]
            
            color_directive = f", using {self.brand_profile.brand_name} brand colors"
            if primary:
                color_directive += f" with primary {primary}"
            if secondary:
                color_directive += f" and secondary {secondary}"
            
            branded_prompt += color_directive
        
        # Add style descriptors
        if self.brand_profile.style_descriptors:
            styles = ", ".join(self.brand_profile.style_descriptors)
            branded_prompt += f", in a style characterized by {styles}"
        
        # Add tone descriptors
        if self.brand_profile.tone_descriptors:
            tones = ", ".join(self.brand_profile.tone_descriptors)
            branded_prompt += f", with a {tones} tone and mood"
        
        # Add composition hints
        if self.brand_profile.composition_hints:
            comp = ", ".join(self.brand_profile.composition_hints)
            branded_prompt += f", composed to {comp}"
        
        return branded_prompt.strip()
    
    def validate_prompt_against_profile(self, prompt: str) -> List[str]:
        """Validate prompt against brand profile rules."""
        issues = []
        
        # Check forbidden content
        for forbidden in self.brand_profile.forbidden_content:
            pattern = rf'\b{re.escape(forbidden)}\b'
            if re.search(pattern, prompt, re.IGNORECASE):
                issues.append(f"Prompt contains forbidden term: '{forbidden}'")
        
        # Check required elements
        for required in self.brand_profile.required_elements:
            if required.lower() not in prompt.lower():
                issues.append(f"Missing required element: '{required}'")
        
        # Check if primary color is mentioned (if applicable)
        primary_color = self.brand_profile.colors.get("primary")
        if primary_color and primary_color.replace('#', '').lower() not in prompt.lower():
            issues.append("Primary brand color not mentioned in prompt")
        
        return issues
    
    def generate_qa_checklist(self) -> Dict[str, Any]:
        """Generate QA checklist based on brand profile."""
        return {
            "color_compliance": {
                "expected_palette": list(self.brand_profile.colors.values()),
                "tolerance": 3.0,
                "check": "All colors within ΔE<3 of brand palette"
            },
            "style_compliance": {
                "required_descriptors": self.brand_profile.style_descriptors,
                "check": "Visual style matches brand descriptors"
            },
            "forbidden_content": {
                "forbidden_list": self.brand_profile.forbidden_content,
                "check": "No forbidden elements present"
            },
            "required_elements": {
                "required_list": self.brand_profile.required_elements,
                "check": "All required elements present"
            },
            "composition": {
                "hints": self.brand_profile.composition_hints,
                "check": "Composition follows brand guidelines"
            }
        }


# Novatide Brand Profile Factory
def create_novatide_brand_profile() -> BrandProfile:
    """Create the official Novatide brand profile."""
    return BrandProfile(
        brand_name="Novatide",
        colors={
            "primary": "#F98404",  # Pumpkin UI Orange
            "secondary": ["#F9B208", "#171717"],  # Selective Yellow, Midnight Navy
            "base": "#171717",     # Dark background
            "accent": "#FFFFFF",   # White text
            "warning": "#F25C5C"   # Coral red for warnings
        },
        style_descriptors=[
            "high-impact visual metaphors",
            "blueprint technical aesthetic", 
            "φ-grid composition",
            "flat orthographic projection",
            "clean line work with 2px strokes",
            "professional financial visualization"
        ],
        tone_descriptors=[
            "analytical",
            "authoritative", 
            "trustworthy",
            "sophisticated"
        ],
        forbidden_content=[
            "excessive clutter",
            "realistic violence", 
            "off-brand colors",
            "cartoonish elements",
            "emoji",
            "photograph",
            "glass-morphism",
            "bevel effects"
        ],
        required_elements=[
            "brand color accent",
            "consistent iconography",
            "φ-grid alignment",
            "35% minimum whitespace"
        ],
        composition_hints=[
            "center focal point",
            "ample negative space",
            "golden ratio positioning",
            "balanced visual weight"
        ],
        technical_settings={
            "aspect_ratio": "16:9",
            "min_resolution": "1280x720",
            "preferred_resolution": "1920x1080",
            "whitespace_minimum": 0.35,
            "complexity_range": [3, 8],
            "font_family": "Figtree",
            "font_size_data": 14
        }
    )