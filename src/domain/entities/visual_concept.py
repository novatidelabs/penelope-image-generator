"""
Visual Concept Domain Entity
===========================

Core domain entity representing a sophisticated visual concept for image generation.
Inspired by The Economist magazine covers and Saul Bass aesthetic principles.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum
import uuid
from datetime import datetime


class VisualStyle(Enum):
    """Visual style categories for image generation"""
    ECONOMIST_COVER = "economist_cover"
    SAUL_BASS = "saul_bass"
    EDITORIAL_ILLUSTRATION = "editorial_illustration"
    GEOMETRIC_ABSTRACTION = "geometric_abstraction"


class ConceptualMetaphor(Enum):
    """Types of conceptual metaphors for visual storytelling"""
    ARCHITECTURAL = "architectural"
    MECHANICAL = "mechanical"
    ORGANIC = "organic"
    GEOMETRIC = "geometric"
    INDUSTRIAL = "industrial"
    OPTICAL = "optical"


class RhetoricalDevice(Enum):
    """Visual rhetorical devices for enhanced communication"""
    REPETITION = "repetition"
    PARALLELISM = "parallelism"
    CHIASMUS = "chiasmus"
    ANAPHORA = "anaphora"
    SYNECDOCHE = "synecdoche"
    POLYCENTRISM = "polycentrism"


@dataclass
class ColorPalette:
    """Sophisticated color palette for editorial illustrations"""
    background: str
    primary_dark: str
    secondary_dark: str
    accent_color: str
    highlight_color: Optional[str] = None
    
    def to_dict(self) -> Dict[str, str]:
        return {
            "background": self.background,
            "primary_dark": self.primary_dark,
            "secondary_dark": self.secondary_dark,
            "accent_color": self.accent_color,
            "highlight_color": self.highlight_color or ""
        }


@dataclass
class CompositionRules:
    """Composition rules for magazine-style layouts"""
    orientation: str = "vertical"
    aspect_ratio: str = "9:16"
    top_negative_space: float = 0.25  # 25% for masthead
    side_margins: float = 0.15  # 15% breathing room
    focal_point_position: str = "lower_third"
    asymmetrical_balance: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "orientation": self.orientation,
            "aspect_ratio": self.aspect_ratio,
            "top_negative_space": self.top_negative_space,
            "side_margins": self.side_margins,
            "focal_point_position": self.focal_point_position,
            "asymmetrical_balance": self.asymmetrical_balance
        }


@dataclass
class VisualElements:
    """Core visual elements in the composition"""
    primary_element: str
    secondary_elements: List[str] = field(default_factory=list)
    connecting_elements: List[str] = field(default_factory=list)
    background_elements: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "primary_element": self.primary_element,
            "secondary_elements": self.secondary_elements,
            "connecting_elements": self.connecting_elements,
            "background_elements": self.background_elements
        }


@dataclass
class VisualConcept:
    """
    Sophisticated visual concept entity for editorial illustration generation.
    
    This entity encapsulates all the domain knowledge required to generate
    high-quality editorial illustrations in the style of The Economist covers
    with Saul Bass aesthetic principles.
    """
    
    # Identity
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
    
    # Core Concept
    title: str = ""
    narrative_objective: str = ""
    conceptual_metaphor: ConceptualMetaphor = ConceptualMetaphor.GEOMETRIC
    visual_style: VisualStyle = VisualStyle.ECONOMIST_COVER
    
    # Visual Structure
    composition: CompositionRules = field(default_factory=CompositionRules)
    color_palette: ColorPalette = field(default_factory=lambda: ColorPalette(
        background="#f4f4f5",
        primary_dark="#27272a",
        secondary_dark="#09090b",
        accent_color="#ff6c0d",
        highlight_color="#f9b208"
    ))
    visual_elements: VisualElements = field(default_factory=VisualElements)
    
    # Rhetorical Devices
    rhetorical_devices: List[RhetoricalDevice] = field(default_factory=list)
    
    # Technical Specifications
    exclusions: List[str] = field(default_factory=lambda: [
        "text", "logos", "crypto symbols", "numbers", "labels",
        "arrows", "motion lines", "people", "hands",
        "gradients", "3D effects", "realistic shadows",
        "angular paper-cut look", "jagged edges"
    ])
    
    # Generation Parameters
    target_providers: List[str] = field(default_factory=lambda: ["reve_ai", "midjourney"])
    
    def generate_structured_prompt(self) -> Dict[str, Any]:
        """Generate a structured prompt following The Economist/Saul Bass methodology"""
        
        return {
            "general_brief": self._generate_general_brief(),
            "narrative_objective": self._generate_narrative_objective(),
            "editorial_format": self._generate_editorial_format(),
            "composition_details": self._generate_composition_details(),
            "visual_rhetorical_devices": self._generate_rhetorical_devices(),
            "visual_style_guide": self._generate_style_guide(),
            "color_palette": self.color_palette.to_dict(),
            "technical_specifications": self._generate_technical_specs(),
            "exclusions": self.exclusions,
            "final_prompt": self._generate_final_prompt()
        }
    
    def _generate_general_brief(self) -> str:
        """Generate the general brief section"""
        return f"""Design a vertical Instagram Story format illustration (9:16 aspect ratio) in pure Saul Bass style that synthesizes {self.narrative_objective}. 
        The composition must use {self.conceptual_metaphor.value} metaphors with bold geometric forms, flat vector shapes, and dramatic asymmetrical balance. 
        Maintain clean negative space at the top (20%) for text overlay, with the main visual impact in the center and lower portions."""
    
    def _generate_narrative_objective(self) -> str:
        """Generate what the reader should feel"""
        return f"The reader should immediately understand {self.narrative_objective} through visual metaphor alone, without requiring text or explanation."
    
    def _generate_editorial_format(self) -> Dict[str, Any]:
        """Generate editorial format specifications"""
        return {
            "format": "Instagram Story (9:16 aspect ratio)",
            "orientation": "vertical portrait",
            "proportion": self.composition.aspect_ratio,
            "top_space": f"Reserve {int(self.composition.top_negative_space * 100)}% of height for text overlay area",
            "visual_hierarchy": "Main visual impact in center and lower 80% of frame",
            "saul_bass_requirements": "Bold geometric shapes, flat colors, dramatic asymmetrical composition",
            "export": "High resolution vertical image, solid background, no gradients"
        }
    
    def _generate_composition_details(self) -> Dict[str, Any]:
        """Generate detailed composition instructions"""
        return {
            "primary_element": self.visual_elements.primary_element,
            "secondary_elements": self.visual_elements.secondary_elements,
            "connecting_elements": self.visual_elements.connecting_elements,
            "focal_point": self.composition.focal_point_position,
            "balance": "asymmetrical" if self.composition.asymmetrical_balance else "symmetrical"
        }
    
    def _generate_rhetorical_devices(self) -> List[str]:
        """Generate visual rhetorical devices descriptions"""
        device_descriptions = {
            RhetoricalDevice.REPETITION: "Modular echo: repeated elements create rhythm and unity",
            RhetoricalDevice.PARALLELISM: "Same form, different orientations create visual variety",
            RhetoricalDevice.CHIASMUS: "Crossed arrangements suggest balance and equivalence",
            RhetoricalDevice.ANAPHORA: "Rhythmic repetition builds confidence and predictability",
            RhetoricalDevice.SYNECDOCHE: "Parts represent the whole system",
            RhetoricalDevice.POLYCENTRISM: "Multiple focal points prevent hierarchical dominance"
        }
        
        return [device_descriptions[device] for device in self.rhetorical_devices]
    
    def _generate_style_guide(self) -> Dict[str, str]:
        """Generate visual style guidelines"""
        return {
            "saul_bass_principles": "Flat forms, strong silhouettes, clean curves, sober contrast",
            "economist_approach": "Dominant negative space at top, restraint, stand-back clarity",
            "texture": "Optional very fine, uniform editorial grain (barely perceptible)",
            "outlines": "Optional constant thickness ≈ 1.5–2.5% of short side",
            "depth": "Flat graphic language with simple overlaps, no complex shadows"
        }
    
    def _generate_technical_specs(self) -> Dict[str, Any]:
        """Generate technical specifications"""
        return {
            "geometric_fidelity": "high",
            "noise_chaos": "low",
            "stylization": "medium-low",
            "disable": "photographic/3D styles",
            "prioritize": "vector/flat/graphic poster",
            "texture": "very subtle paper grain (optional)",
            "shadow": "single soft elliptical shadow maximum"
        }
    
    def _generate_final_prompt(self) -> str:
        """Generate the final consolidated prompt for image generation"""
        
        # Build the comprehensive prompt for Instagram Story format with Saul Bass style
        prompt_parts = [
            f"Instagram Story format illustration (9:16 vertical aspect ratio)",
            f"Pure Saul Bass style: bold geometric shapes, flat vector design, dramatic asymmetrical composition",
            f"Clean top {int(self.composition.top_negative_space * 100)}% reserved for text overlay",
            f"Main visual impact in center and lower 80% of frame",
            f"{self.conceptual_metaphor.value.title()} metaphor concept: {self.visual_elements.primary_element}",
        ]
        
        # Add visual elements with Saul Bass emphasis
        if self.visual_elements.secondary_elements:
            prompt_parts.append(f"Supporting geometric elements: {', '.join(self.visual_elements.secondary_elements)}")
        
        if self.visual_elements.connecting_elements:
            prompt_parts.append(f"Visual connections: {', '.join(self.visual_elements.connecting_elements)}")
        
        # Add Saul Bass color palette
        prompt_parts.extend([
            f"Saul Bass color scheme: background {self.color_palette.background}",
            f"bold shapes in {self.color_palette.primary_dark} and {self.color_palette.secondary_dark}",
            f"dramatic accent in {self.color_palette.accent_color}",
        ])
        
        if self.color_palette.highlight_color:
            prompt_parts.append(f"highlight detail in {self.color_palette.highlight_color}")
        
        # Add strict Saul Bass style constraints
        prompt_parts.extend([
            "Pure flat design: no gradients, no 3D effects, no textures, no shadows",
            "Sharp geometric forms with clean edges and bold contrasts",
            "Asymmetrical balance with dramatic visual hierarchy",
            "Minimalist composition with maximum visual impact",
            f"Exclude: {', '.join(self.exclusions[:6])}"  # First 6 exclusions
        ])
        
        return "; ".join(prompt_parts) + "."
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "title": self.title,
            "narrative_objective": self.narrative_objective,
            "conceptual_metaphor": self.conceptual_metaphor.value,
            "visual_style": self.visual_style.value,
            "composition": self.composition.to_dict(),
            "color_palette": self.color_palette.to_dict(),
            "visual_elements": self.visual_elements.to_dict(),
            "rhetorical_devices": [device.value for device in self.rhetorical_devices],
            "exclusions": self.exclusions,
            "target_providers": self.target_providers
        }
