#!/usr/bin/env python3
"""
Domain-Driven Editorial Image Generation System
==============================================

A sophisticated domain-driven design implementation for generating editorial images
with emphasis on high-quality analogies, professional execution, and enterprise-grade architecture.

Core Domains:
- Analogy Engineering: Scientific approach to metaphor creation
- Visual Storytelling: Editorial narrative construction
- Brand Compliance: Corporate identity enforcement
- Quality Assurance: Multi-layered validation system
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Protocol
from enum import Enum
import json
import datetime
from pathlib import Path


# ============================================================================
# DOMAIN VALUE OBJECTS
# ============================================================================

@dataclass(frozen=True)
class VisualDNA:
    """Value object representing Novatide's immutable visual identity"""
    
    # Brand Colors (Hex Codes)
    midnight_navy: str = "#0B1D4A"
    pumpkin_orange: str = "#FF6C0D"
    selective_yellow: str = "#F9B208"
    cadet_gray: str = "#A1A1AA"
    pure_white: str = "#FFFFFF"
    
    # Style Principles
    style_principles: tuple = (
        "saul_bass_minimalism",
        "asymmetrical_composition", 
        "high_contrast_hierarchy",
        "geometric_precision",
        "editorial_sophistication"
    )
    
    # Forbidden Elements (Quality Gates)
    forbidden_elements: tuple = (
        "3d_effects", "gradients", "drop_shadows", "glow_effects",
        "realistic_textures", "photographic_elements", "decorative_clutter",
        "crypto_cliches", "complex_machinery", "oversaturated_composition"
    )
    
    def get_color_palette(self) -> Dict[str, str]:
        """Returns the complete brand color palette"""
        return {
            "primary_background": self.midnight_navy,
            "primary_accent": self.pumpkin_orange,
            "secondary_accent": self.selective_yellow,
            "neutral_element": self.cadet_gray,
            "text_primary": self.pure_white
        }
    
    def validate_compliance(self, prompt: str) -> Dict[str, bool]:
        """Validates prompt compliance with Visual DNA standards"""
        return {
            "color_palette_present": all(color in prompt for color in [self.midnight_navy, self.pumpkin_orange]),
            "style_principles_applied": any(principle.replace("_", " ") in prompt.lower() for principle in self.style_principles),
            "forbidden_elements_absent": not any(element.replace("_", " ") in prompt.lower() for element in self.forbidden_elements),
            "saul_bass_referenced": "saul bass" in prompt.lower()
        }


@dataclass(frozen=True)
class StoryContext:
    """Value object encapsulating financial story context"""
    
    title: str
    content: str
    financial_domain: str  # e.g., "cryptocurrency", "traditional_finance", "defi"
    complexity_level: str  # "basic", "intermediate", "advanced"
    target_audience: str   # "general_public", "crypto_enthusiasts", "financial_professionals"
    key_metrics: Dict[str, Any] = field(default_factory=dict)
    
    def extract_entities(self) -> List[str]:
        """Extracts key financial entities from the story"""
        entities = []
        
        # Common crypto entities
        crypto_terms = ["bitcoin", "ethereum", "btc", "eth", "solana", "sol"]
        for term in crypto_terms:
            if term.lower() in self.content.lower():
                entities.append(term.upper())
        
        # Financial institutions
        institutions = ["blackrock", "fidelity", "grayscale", "microstrategy"]
        for inst in institutions:
            if inst.lower() in self.content.lower():
                entities.append(inst.title())
        
        return list(set(entities))
    
    def get_sentiment(self) -> str:
        """Determines story sentiment for visual tone"""
        positive_words = ["growth", "increase", "rise", "bullish", "adoption", "breakthrough"]
        negative_words = ["decline", "fall", "bearish", "crash", "risk", "concern"]
        
        content_lower = self.content.lower()
        positive_count = sum(1 for word in positive_words if word in content_lower)
        negative_count = sum(1 for word in negative_words if word in content_lower)
        
        if positive_count > negative_count:
            return "optimistic"
        elif negative_count > positive_count:
            return "cautious"
        else:
            return "neutral"


class AnalogyType(Enum):
    """Enumeration of supported analogy types for visual metaphors"""
    ARCHITECTURAL = "architectural"      # Buildings, structures, frameworks
    MECHANICAL = "mechanical"           # Machines, engines, mechanisms  
    ORGANIC = "organic"                 # Natural systems, growth, ecosystems
    GEOMETRIC = "geometric"             # Abstract shapes, mathematical forms
    INDUSTRIAL = "industrial"           # Manufacturing, processes, systems
    TRANSPORTATION = "transportation"   # Vehicles, movement, journeys


@dataclass(frozen=True)
class VisualAnalogy:
    """Domain entity representing a sophisticated visual metaphor with detailed descriptions"""
    
    analogy_type: AnalogyType
    universal_concept: str              # High-level concept anyone can understand
    specific_elements: List[str]        # Concrete visual components
    story_mapping: Dict[str, str]       # Maps story elements to visual elements
    emotional_tone: str                 # Visual mood alignment
    complexity_score: float             # 0.0 (simple) to 1.0 (complex)
    universality_score: float          # 0.0 (niche) to 1.0 (universal)
    detailed_description: str = ""      # Detailed explanation of the analogy
    visual_narrative: str = ""          # Story that the visual tells
    
    def __post_init__(self):
        """Validates analogy quality metrics"""
        if not 0.0 <= self.complexity_score <= 1.0:
            raise ValueError("Complexity score must be between 0.0 and 1.0")
        if not 0.0 <= self.universality_score <= 1.0:
            raise ValueError("Universality score must be between 0.0 and 1.0")
    
    def get_quality_score(self) -> float:
        """Calculates overall analogy quality (higher universality, lower complexity is better)"""
        return (self.universality_score * 0.7) + ((1.0 - self.complexity_score) * 0.3)
    
    def describe_mapping(self) -> str:
        """Provides human-readable description of story-to-visual mapping"""
        mappings = []
        for story_element, visual_element in self.story_mapping.items():
            mappings.append(f"{story_element} → {visual_element}")
        return " | ".join(mappings)


# ============================================================================
# DOMAIN SERVICES
# ============================================================================

class AnalogyEngineeringService:
    """Domain service for scientific analogy creation and optimization"""
    
    def __init__(self, visual_dna: VisualDNA):
        self.visual_dna = visual_dna
        self.analogy_templates = self._initialize_analogy_templates()
    
    def _initialize_analogy_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initializes detailed, specific analogy templates with clear visual mappings"""
        return {
            "institutional_collection": {
                "type": AnalogyType.ARCHITECTURAL,
                "concept": "Corporate Treasure Chest System",
                "detailed_description": "a large wooden treasure chest positioned in the center with golden Bitcoin coins flowing into it from labeled corporate storage boxes",
                "specific_elements": {
                    "Bitcoin": "Large flat golden circular discs featuring bold ₿ cryptocurrency symbol, arranged in organized floating rows as completely flat 2D shapes",
                    "Companies": "Three flat rectangular boxes clearly labeled 'TESLA', 'MICROSTRATEGY', 'BLOCK' positioned on the left side of composition as flat geometric rectangles",
                    "Storage": "Large flat wooden treasure chest with open hinged lid positioned on the right side, showing flat coin discs accumulated inside as flat geometric shape",
                    "Flow": "Curved flat directional arrow path clearly showing flat coin discs flowing from flat corporate boxes toward the central flat treasure chest"
                },
                "visual_narrative": "Corporate Bitcoin treasury accumulation visualized through treasure collection metaphor system",
                "universality": 0.95,
                "complexity": 0.2
            },
            "price_momentum": {
                "type": AnalogyType.TRANSPORTATION,
                "concept": "Bitcoin Rocket Launch to Moon Target",
                "detailed_description": "an orange rocket ship featuring Bitcoin cryptocurrency symbol launching upward toward a moon displaying the price target destination",
                "specific_elements": {
                    "Bitcoin": "Large flat orange rocket shape with bold ₿ cryptocurrency symbol prominently displayed on the side, positioned diagonally upward at 45-degree angle as completely flat 2D geometric shape",
                    "Target": "Large flat circular moon positioned in upper right corner with '$120K' price target text clearly visible and readable as flat disc shape",
                    "Path": "Dotted flat curved trajectory line connecting the flat rocket to the flat moon destination, showing upward price movement as simple flat line",
                    "Launch": "Small flat rectangular launch platform positioned at bottom left with stylized flat flames and flat exhaust trail shapes"
                },
                "visual_narrative": "Bitcoin price momentum and target achievement visualized through rocket launch metaphor system",
                "universality": 0.9,
                "complexity": 0.2
            },
            "strategic_exchange": {
                "type": AnalogyType.MECHANICAL,
                "concept": "Simple Balance Scale",
                "detailed_description": "Classic balance scale with cryptocurrency symbols on each side showing market comparison",
                "specific_elements": {
                    "Bitcoin": "Stack of orange circular coins with ₿ symbols on left scale platform",
                    "Ethereum": "Stack of blue diamond shapes with Ξ symbols on right scale platform",
                    "Scale": "Black balance scale with central fulcrum positioned in middle",
                    "Indicator": "Arrow pointing to heavier side with weight advantage"
                },
                "visual_narrative": "Cryptocurrency market comparison visualized through balance scale metaphor",
                "universality": 0.9,
                "complexity": 0.1
            },
            "network_capacity": {
                "type": AnalogyType.INDUSTRIAL,
                "concept": "Highway Traffic Flow",
                "detailed_description": "Multi-lane highway with geometric cars representing transaction flow and network capacity",
                "specific_elements": {
                    "Transactions": "Small geometric car shapes moving along highway lanes in organized rows",
                    "Network": "Three-lane highway with clear lane dividers stretching horizontally across image",
                    "Speed": "Rectangular speed limit signs showing '1000 TPS' positioned above highway",
                    "Capacity": "Traffic density meter on right side showing network load percentage"
                },
                "visual_narrative": "Blockchain network capacity visualized as highway traffic management system",
                "universality": 0.95,
                "complexity": 0.1
            }
        }
    
    def engineer_analogy(self, story_context: StoryContext) -> VisualAnalogy:
        """Engineers optimal analogy based on story context using scientific methodology"""
        
        # Step 1: Analyze story characteristics
        entities = story_context.extract_entities()
        sentiment = story_context.get_sentiment()
        
        # Step 2: Select optimal analogy template
        template_key = self._select_optimal_template(story_context, entities)
        template = self.analogy_templates[template_key]
        
        # Step 3: Customize analogy for specific story
        customized_analogy = self._customize_analogy(template, story_context, entities, sentiment)
        
        # Step 4: Validate and optimize
        optimized_analogy = self._optimize_analogy(customized_analogy, story_context)
        
        return optimized_analogy
    
    def _select_optimal_template(self, story_context: StoryContext, entities: List[str]) -> str:
        """Selects the most appropriate analogy template based on story analysis"""
        
        content_lower = story_context.content.lower()
        
        # ETF/Institutional collection patterns
        if any(term in content_lower for term in ["etf", "institutional", "collection", "supply", "vault"]):
            return "institutional_collection"
        
        # Price momentum patterns  
        elif any(term in content_lower for term in ["momentum", "target", "price", "120", "rocket", "fuel"]):
            return "price_momentum"
        
        # Strategic exchange patterns
        elif any(term in content_lower for term in ["swap", "exchange", "strategy", "balance", "conversion"]):
            return "strategic_exchange"
        
        # Network/capacity patterns
        elif any(term in content_lower for term in ["network", "capacity", "throughput", "processing", "speed"]):
            return "network_capacity"
        
        # Default to most universal option
        else:
            return "price_momentum"
    
    def _customize_analogy(self, template: Dict[str, Any], story_context: StoryContext, 
                          entities: List[str], sentiment: str) -> VisualAnalogy:
        """Customizes analogy template for specific story context"""
        
        # Create story-to-visual mappings
        story_mapping = self._create_story_mappings(template, story_context, entities)
        
        # Determine specific visual elements
        specific_elements = self._determine_visual_elements(template, entities, sentiment)
        
        return VisualAnalogy(
            analogy_type=template["type"],
            universal_concept=template["concept"],
            specific_elements=specific_elements,
            story_mapping=story_mapping,
            emotional_tone=sentiment,
            complexity_score=template["complexity"],
            universality_score=template["universality"],
            detailed_description=template.get("detailed_description", ""),
            visual_narrative=template.get("visual_narrative", "")
        )
    
    def _create_story_mappings(self, template: Dict[str, Any], story_context: StoryContext, 
                             entities: List[str]) -> Dict[str, str]:
        """Creates explicit mappings between story elements and visual elements"""
        
        mappings = {}
        
        # Use detailed specific elements from template if available
        if "specific_elements" in template:
            for key, description in template["specific_elements"].items():
                clean_key = key.replace("_", " ").title()
                mappings[clean_key] = description
        else:
            # Fallback mappings based on concept name
            if "Corporate Bitcoin Treasury Collection System" in template["concept"]:
                mappings = {
                    "Bitcoin Assets": "Orange geometric coins with ₿ symbols, each coin clearly defined with sharp edges",
                    "Corporate Collectors": "Large collection funnels labeled with real company names (MicroStrategy, Tesla, Block)",
                    "Storage Vault": "Transparent glass vault with organized compartments showing coin stacks",
                    "Collection Process": "Automated conveyor systems moving coins from funnels to vault",
                    "Market Impact": "Digital displays showing accumulation percentages and treasury sizes"
                }
            elif "Bitcoin Price Rocket Launch System" in template["concept"]:
                mappings = {
                    "Bitcoin Rocket": "Golden rocket ship with ₿ symbol on the side, pointing upward",
                    "Price Levels": "Launch platform levels marked with price targets ($100K, $120K)",
                    "Fuel System": "Institutional investment fuel tanks feeding the rocket",
                    "Launch Trajectory": "Clear upward path with milestone markers",
                    "Market Forces": "Control tower monitoring systems showing market conditions"
                }
            elif "Cryptocurrency Exchange Balance System" in template["concept"]:
                mappings = {
                    "Bitcoin Side": "Orange coins with ₿ symbols on left scale platform",
                    "Ethereum Side": "Blue diamond-shaped tokens with Ξ symbols on right platform",
                    "Balance Mechanism": "Precision scale with clear fulcrum and measurement indicators",
                    "Exchange Process": "Arrows showing conversion flow between platforms",
                    "Value Indicators": "Digital displays showing exchange rates and quantities"
                }
            elif "Blockchain Network Processing Factory" in template["concept"]:
                mappings = {
                    "Transaction Input": "Conveyor belt bringing in transaction packages",
                    "Processing Units": "Industrial machines processing transactions with speed indicators",
                    "Network Nodes": "Connected processing stations with data flow indicators",
                    "Output Stream": "Completed transaction blocks exiting the facility",
                    "Capacity Meters": "Gauges showing throughput, speed, and network health"
                }
            else:
                # Legacy fallback
                mappings = {
                    "Financial Assets": "Orange coins with crypto symbols",
                    "Institutional Collectors": "Geometric collection funnels with institution names",
                    "Storage System": "Transparent vault with organized storage",
                    "Market Impact": "Percentage counters and depletion indicators"
                }
        
        return mappings
    
    def _determine_visual_elements(self, template: Dict[str, Any], entities: List[str], 
                                  sentiment: str) -> List[str]:
        """Determines specific visual elements based on template and context"""
        
        # Extract elements from specific_elements if available, otherwise use fallback
        if "specific_elements" in template:
            base_elements = list(template["specific_elements"].keys())
        else:
            # Fallback to basic elements if base_elements exists
            base_elements = template.get("base_elements", ["central_element", "supporting_elements"]).copy()
        
        # Add entity-specific elements
        for entity in entities:
            if entity in ["BTC", "BITCOIN"]:
                base_elements.append("orange_bitcoin_symbols")
            elif entity in ["ETH", "ETHEREUM"]:
                base_elements.append("orange_ethereum_symbols")
            elif entity in ["SOL", "SOLANA"]:
                base_elements.append("purple_solana_symbols")
        
        # Add sentiment-specific elements
        if sentiment == "optimistic":
            base_elements.extend(["upward_arrows", "positive_indicators", "growth_patterns"])
        elif sentiment == "cautious":
            base_elements.extend(["warning_indicators", "risk_gauges", "stability_measures"])
        else:
            base_elements.extend(["neutral_indicators", "balanced_composition"])
        
        # Add Saul Bass style elements
        base_elements.extend([
            "geometric_shapes", "angular_forms", "high_contrast_elements",
            "minimal_composition", "dramatic_positioning"
        ])
        
        return base_elements
    
    def _optimize_analogy(self, analogy: VisualAnalogy, story_context: StoryContext) -> VisualAnalogy:
        """Optimizes analogy for maximum effectiveness and clarity"""
        
        # Quality optimization would go here
        # For now, return the analogy as-is
        return analogy


class TwoShotPromptingService:
    """Domain service implementing sophisticated two-shot prompting methodology"""
    
    def __init__(self, visual_dna: VisualDNA):
        self.visual_dna = visual_dna
    
    def generate_editorial_prompt(self, story_context: StoryContext, analogy: VisualAnalogy) -> Dict[str, str]:
        """Generates editorial-quality two-shot prompts with separate Shot 1 and Shot 2"""
        
        # Shot 1: Creative Foundation - Establishes the core visual concept
        shot_1 = self._create_shot_1_creative_foundation(story_context, analogy)
        
        # Shot 2: Professional Refinement - Applies brand compliance and editorial standards
        shot_2 = self._create_shot_2_professional_refinement(analogy)
        
        return {
            "shot_1_creative": shot_1,
            "shot_2_refinement": shot_2,
            "combined_prompt": f"{shot_1} {shot_2}"
        }
    
    def _create_shot_1_creative_foundation(self, story_context: StoryContext, analogy: VisualAnalogy) -> str:
        """Shot 1: Creates detailed creative foundation with specific visual elements"""
        
        # Detailed 2D visual concept in English
        base_description = f"Create a professional flat 2D minimalist editorial illustration showing {analogy.detailed_description}."
        
        # Add detailed visual elements with specific positioning
        key_elements = list(analogy.story_mapping.items())[:3]  # Limit to 3 elements
        visual_elements = []
        for element_name, element_description in key_elements:
            visual_elements.append(f"{element_description} with precise positioning and clear visual hierarchy")
        
        # Detailed elements with spatial relationships
        elements_text = ". ".join(visual_elements)
        
        # Specific Saul Bass FLAT 2D style instructions in English
        saul_bass_style = "Style requirements: Apply strict Saul Bass minimalist aesthetic with completely flat geometric shapes, thick black outlines, dramatic asymmetrical layout, bold angular forms, high contrast colors. CRITICAL: Every single element must be completely flat 2D with no depth, no 3D effects, no dimensional volume, no perspective, no shading that suggests depth. All shapes must appear as flat cutouts on a single plane."
        
        shot_1 = f"{base_description} Visual elements: {elements_text}. {saul_bass_style}"
        
        return shot_1
    
    def _create_shot_2_professional_refinement(self, analogy: VisualAnalogy) -> str:
        """Shot 2: Applies professional editorial standards and brand compliance"""
        
        shot_2_parts = [
            "Apply exact color specifications:",
            "- Background: solid deep black #000000",
            "- Primary shapes: bright orange #FF6C0D", 
            "- Secondary accents: golden yellow #F9B208",
            "- Text and contrast elements: pure white #FFFFFF",
            "Typography: Use Figtree font family for all text elements (Bold for titles, Regular for body text).",
            "ABSOLUTE FLAT 2D requirements: completely flat design with zero dimensional depth, no 3D effects whatsoever, no gradients, no shadows, no depth illusion, no perspective, no photorealistic elements, no volumetric shapes, no rounded edges that suggest dimension.",
            "Technical specifications: thick black outlines maximum 2px width creating flat cutout appearance, dramatic asymmetrical composition, bold geometric shapes that are completely flat, high contrast ratio minimum 15:1, clean vector illustration style, 16:9 aspect ratio.",
            "Layout requirements: φ-grid positioning, minimum 30% whitespace, orthographic projection only, blueprint aesthetic with grid overlay.",
            "MANDATORY FLAT ELEMENT SPECIFICATIONS: All coins must be flat circular discs, all boxes must be flat rectangles, all arrows must be flat lines, all text must be flat typography, treasure chest must appear as flat geometric shape with no dimensional depth.",
            "Final result: professional editorial-quality minimalist poster with maximum visual impact where every element appears as a flat cutout."
        ]
        
        return " ".join(shot_2_parts)
    
    def _apply_professional_refinement(self, foundation: Dict[str, str], analogy: VisualAnalogy) -> Dict[str, str]:
        """Shot 2: Applies professional editorial standards and brand compliance"""
        
        refinement = foundation.copy()
        
        # Apply Visual DNA constraints
        refinement["color_specification"] = self._specify_brand_colors()
        refinement["style_enforcement"] = self._enforce_editorial_style()
        refinement["quality_standards"] = self._apply_quality_standards()
        refinement["technical_specifications"] = self._add_technical_specifications()
        
        return refinement
    
    def _assemble_final_prompt(self, refinement: Dict[str, str], analogy: VisualAnalogy) -> str:
        """Assembles final editorial-quality prompt"""
        
        prompt_sections = [
            refinement["base_style"],
            "features",
            refinement["central_element"],
            refinement["supporting_elements"],
            refinement["composition_approach"],
            refinement["color_specification"],
            refinement["style_enforcement"],
            refinement["quality_standards"],
            refinement["technical_specifications"]
        ]
        
        # Join sections with appropriate connectors
        final_prompt = " ".join(section for section in prompt_sections if section)
        
        # Add analogy-specific optimizations
        final_prompt = self._optimize_for_analogy_type(final_prompt, analogy)
        
        return final_prompt
    
    def _determine_central_element(self, analogy: VisualAnalogy) -> str:
        """Determines the dominant visual element based on analogy type"""
        
        if analogy.analogy_type == AnalogyType.ARCHITECTURAL:
            return "a large transparent glass vault in the center with thick black outlines and orange bands"
        elif analogy.analogy_type == AnalogyType.TRANSPORTATION:
            return "a large orange rocket ship in the center pointing upward with thick black outlines"
        elif analogy.analogy_type == AnalogyType.MECHANICAL:
            return "a large geometric balance scale in the center with thick black outlines"
        elif analogy.analogy_type == AnalogyType.INDUSTRIAL:
            return "a large industrial processing system in the center with geometric components"
        else:
            return "a large geometric central element with thick black outlines"
    
    def _describe_supporting_elements(self, analogy: VisualAnalogy) -> str:
        """Describes supporting visual elements based on analogy mapping"""
        
        elements_description = []
        
        for story_element, visual_element in analogy.story_mapping.items():
            elements_description.append(f"{visual_element.lower()}")
        
        return ". ".join(elements_description) + "."
    
    def _define_composition_approach(self, analogy: VisualAnalogy) -> str:
        """Defines compositional approach based on analogy characteristics"""
        
        if analogy.complexity_score < 0.4:
            return "The composition maintains strict minimalism with clear spatial hierarchy."
        elif analogy.complexity_score < 0.7:
            return "The composition balances multiple elements with geometric precision."
        else:
            return "The composition manages complex relationships through systematic organization."
    
    def _establish_narrative_connection(self, story_context: StoryContext, analogy: VisualAnalogy) -> str:
        """Establishes clear narrative connection between story and visual"""
        
        return f"The visual metaphor clearly represents {story_context.financial_domain} through {analogy.universal_concept.lower()}."
    
    def _specify_brand_colors(self) -> str:
        """Specifies exact Novatide brand colors"""
        
        color_palette = self.visual_dna.get_color_palette()
        return (f"The composition uses Novatide's color palette: "
                f"deep navy blue {color_palette['primary_background']} background, "
                f"bright orange {color_palette['primary_accent']} for primary elements, "
                f"yellow {color_palette['secondary_accent']} for highlights, "
                f"gray {color_palette['neutral_element']} for secondary elements, "
                f"and white {color_palette['text_primary']} for text.")
    
    def _enforce_editorial_style(self) -> str:
        """Enforces editorial style standards"""
        
        return ("Vintage-inspired editorial illustration with stark geometric shapes "
                "and bold black outlines in the style of 1960s editorial posters.")
    
    def _apply_quality_standards(self) -> str:
        """Applies quality and compliance standards"""
        
        return ("The design maintains professional editorial standards with "
                "high contrast, clear readability, and sophisticated visual hierarchy.")
    
    def _add_technical_specifications(self) -> str:
        """Adds technical specifications for optimal generation"""
        
        return ("16:9 aspect ratio, vector-style precision, flat 2D design, "
                "maximum contrast optimization, editorial-grade composition.")
    
    def _optimize_for_analogy_type(self, prompt: str, analogy: VisualAnalogy) -> str:
        """Optimizes prompt based on specific analogy type characteristics"""
        
        # Add analogy-specific optimizations
        if analogy.analogy_type == AnalogyType.ARCHITECTURAL:
            prompt += " Architectural precision with structural clarity."
        elif analogy.analogy_type == AnalogyType.TRANSPORTATION:
            prompt += " Dynamic movement with directional clarity."
        elif analogy.analogy_type == AnalogyType.MECHANICAL:
            prompt += " Mechanical precision with functional clarity."
        elif analogy.analogy_type == AnalogyType.INDUSTRIAL:
            prompt += " Industrial efficiency with systematic clarity."
        
        return prompt


# ============================================================================
# DOMAIN AGGREGATES AND REPOSITORIES
# ============================================================================

@dataclass
class EditorialImage:
    """Aggregate root for editorial image generation process with two-shot prompts"""
    
    id: str
    story_context: StoryContext
    visual_analogy: VisualAnalogy
    generated_prompt: str
    shot_1_creative: str
    shot_2_refinement: str
    brand_compliance_score: float
    quality_metrics: Dict[str, float]
    generation_timestamp: datetime.datetime
    
    def is_publication_ready(self) -> bool:
        """Determines if image meets publication standards"""
        return (
            self.brand_compliance_score >= 0.9 and
            self.quality_metrics.get('analogy_quality', 0) >= 0.8 and
            self.quality_metrics.get('prompt_clarity', 0) >= 0.85
        )
    
    def get_optimization_recommendations(self) -> List[str]:
        """Provides recommendations for improving image quality"""
        recommendations = []
        
        if self.brand_compliance_score < 0.9:
            recommendations.append("Improve brand compliance by adjusting color palette")
        
        if self.quality_metrics.get('analogy_quality', 0) < 0.8:
            recommendations.append("Enhance analogy clarity and universality")
        
        if self.quality_metrics.get('prompt_clarity', 0) < 0.85:
            recommendations.append("Refine prompt structure and specificity")
        
        return recommendations


class EditorialImageRepository(ABC):
    """Abstract repository for editorial image persistence"""
    
    @abstractmethod
    def save(self, editorial_image: EditorialImage) -> None:
        """Saves editorial image aggregate"""
        pass
    
    @abstractmethod
    def find_by_id(self, image_id: str) -> Optional[EditorialImage]:
        """Finds editorial image by ID"""
        pass
    
    @abstractmethod
    def find_by_story_context(self, story_context: StoryContext) -> List[EditorialImage]:
        """Finds editorial images by story context"""
        pass


class JSONEditorialImageRepository(EditorialImageRepository):
    """JSON-based implementation of editorial image repository"""
    
    def __init__(self, storage_path: Path = Path("editorial_images.json")):
        self.storage_path = storage_path
        self._ensure_storage_exists()
    
    def _ensure_storage_exists(self):
        """Ensures storage file exists"""
        if not self.storage_path.exists():
            self.storage_path.write_text("{}")
    
    def save(self, editorial_image: EditorialImage) -> None:
        """Saves editorial image to JSON storage"""
        data = self._load_data()
        data[editorial_image.id] = self._serialize_image(editorial_image)
        self._save_data(data)
    
    def find_by_id(self, image_id: str) -> Optional[EditorialImage]:
        """Finds editorial image by ID"""
        data = self._load_data()
        image_data = data.get(image_id)
        return self._deserialize_image(image_data) if image_data else None
    
    def find_by_story_context(self, story_context: StoryContext) -> List[EditorialImage]:
        """Finds editorial images by story context"""
        data = self._load_data()
        matching_images = []
        
        for image_data in data.values():
            if image_data.get('story_title') == story_context.title:
                image = self._deserialize_image(image_data)
                if image:
                    matching_images.append(image)
        
        return matching_images
    
    def _load_data(self) -> Dict[str, Any]:
        """Loads data from JSON storage"""
        try:
            return json.loads(self.storage_path.read_text())
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
    
    def _save_data(self, data: Dict[str, Any]) -> None:
        """Saves data to JSON storage"""
        self.storage_path.write_text(json.dumps(data, indent=2, default=str))
    
    def _serialize_image(self, editorial_image: EditorialImage) -> Dict[str, Any]:
        """Serializes editorial image to dictionary"""
        return {
            "id": editorial_image.id,
            "story_title": editorial_image.story_context.title,
            "story_content": editorial_image.story_context.content,
            "financial_domain": editorial_image.story_context.financial_domain,
            "analogy_type": editorial_image.visual_analogy.analogy_type.value,
            "universal_concept": editorial_image.visual_analogy.universal_concept,
            "generated_prompt": editorial_image.generated_prompt,
            "brand_compliance_score": editorial_image.brand_compliance_score,
            "quality_metrics": editorial_image.quality_metrics,
            "generation_timestamp": editorial_image.generation_timestamp.isoformat()
        }
    
    def _deserialize_image(self, data: Dict[str, Any]) -> Optional[EditorialImage]:
        """Deserializes dictionary to editorial image"""
        try:
            # This would need full deserialization logic
            # Simplified for brevity
            return None
        except (KeyError, ValueError):
            return None


# ============================================================================
# APPLICATION SERVICES
# ============================================================================

class EditorialImageGenerationService:
    """Application service orchestrating editorial image generation"""
    
    def __init__(self, 
                 visual_dna: VisualDNA,
                 analogy_service: AnalogyEngineeringService,
                 prompting_service: TwoShotPromptingService,
                 repository: EditorialImageRepository):
        self.visual_dna = visual_dna
        self.analogy_service = analogy_service
        self.prompting_service = prompting_service
        self.repository = repository
    
    def generate_editorial_image(self, story_context: StoryContext) -> EditorialImage:
        """Orchestrates complete editorial image generation process"""
        
        # Step 1: Engineer optimal analogy
        visual_analogy = self.analogy_service.engineer_analogy(story_context)
        
        # Step 2: Generate editorial prompt using two-shot methodology
        two_shot_prompts = self.prompting_service.generate_editorial_prompt(story_context, visual_analogy)
        
        # Step 3: Validate brand compliance
        compliance_validation = self.visual_dna.validate_compliance(two_shot_prompts["combined_prompt"])
        brand_compliance_score = sum(compliance_validation.values()) / len(compliance_validation)
        
        # Step 4: Calculate quality metrics
        quality_metrics = {
            "analogy_quality": visual_analogy.get_quality_score(),
            "prompt_clarity": self._calculate_prompt_clarity(two_shot_prompts["combined_prompt"]),
            "universality_score": visual_analogy.universality_score,
            "complexity_optimization": 1.0 - visual_analogy.complexity_score
        }
        
        # Step 5: Create editorial image aggregate
        editorial_image = EditorialImage(
            id=f"editorial_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}",
            story_context=story_context,
            visual_analogy=visual_analogy,
            generated_prompt=two_shot_prompts["combined_prompt"],
            shot_1_creative=two_shot_prompts["shot_1_creative"],
            shot_2_refinement=two_shot_prompts["shot_2_refinement"],
            brand_compliance_score=brand_compliance_score,
            quality_metrics=quality_metrics,
            generation_timestamp=datetime.datetime.now()
        )
        
        # Step 6: Persist to repository
        self.repository.save(editorial_image)
        
        return editorial_image
    
    def _calculate_prompt_clarity(self, prompt: str) -> float:
        """Calculates prompt clarity score based on structure and specificity"""
        
        clarity_indicators = [
            "specific color codes" in prompt.lower() or "#" in prompt,
            "geometric" in prompt.lower() or "shapes" in prompt.lower(),
            "saul bass" in prompt.lower(),
            "editorial" in prompt.lower(),
            len(prompt.split()) >= 50  # Sufficient detail
        ]
        
        return sum(clarity_indicators) / len(clarity_indicators)


# ============================================================================
# DEMONSTRATION AND EXECUTION
# ============================================================================

def main():
    """Main entry point for the Domain-Driven Editorial Image Generation System"""
    
    print("🎨 DOMAIN-DRIVEN EDITORIAL IMAGE GENERATION SYSTEM")
    print("=" * 70)
    print("🏗️  Architecture: Domain-Driven Design")
    print("🔬 Analogy Engine: Scientific metaphor engineering")
    print("🎯 Two-Shot Prompting: Professional editorial methodology")
    print("🏢 Brand Compliance: Enterprise-grade quality assurance")
    print("=" * 70)
    
    # Initialize domain components
    visual_dna = VisualDNA()
    analogy_service = AnalogyEngineeringService(visual_dna)
    prompting_service = TwoShotPromptingService(visual_dna)
    repository = JSONEditorialImageRepository()
    
    # Initialize application service
    generation_service = EditorialImageGenerationService(
        visual_dna, analogy_service, prompting_service, repository
    )
    
    # Example story contexts
    story_contexts = [
        StoryContext(
            title="Bitcoin Momentum Toward $120K",
            content="Bitcoin price momentum building toward $120K through institutional adoption, regulatory clarity, technical breakouts, and Crypto Week events creating combined upward pressure.",
            financial_domain="cryptocurrency",
            complexity_level="intermediate", 
            target_audience="general_public",
            key_metrics={"current_price": 95000, "target_price": 120000}
        ),
        StoryContext(
            title="Ethereum ETF Collection Impact",
            content="Ethereum spot ETFs have collected 6.8% of total ETH supply into institutional vaults, permanently removing it from public trading and creating supply shortage.",
            financial_domain="cryptocurrency",
            complexity_level="intermediate",
            target_audience="general_public", 
            key_metrics={"supply_collected": 0.068, "total_value": 5000000000}
        )
    ]
    
    # Generate editorial images
    results = []
    for story_context in story_contexts:
        print(f"\n📖 Processing: {story_context.title}")
        
        editorial_image = generation_service.generate_editorial_image(story_context)
        results.append(editorial_image)
        
        print(f"   🎨 Analogy: {editorial_image.visual_analogy.universal_concept}")
        print(f"   📊 Quality Score: {editorial_image.visual_analogy.get_quality_score():.2f}")
        print(f"   🏢 Brand Compliance: {editorial_image.brand_compliance_score:.2f}")
        print(f"   ✅ Publication Ready: {editorial_image.is_publication_ready()}")
    
    # Save results to JSON files
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Detailed results file
    results_file = f"editorial_results_ddd_{timestamp}.json"
    detailed_results = {
        "generation_timestamp": timestamp,
        "system_architecture": "domain_driven_design",
        "methodology": "scientific_analogy_engineering",
        "total_images_generated": len(results),
        "images": []
    }
    
    for editorial_image in results:
        detailed_results["images"].append({
            "id": editorial_image.id,
            "story_title": editorial_image.story_context.title,
            "analogy_concept": editorial_image.visual_analogy.universal_concept,
            "analogy_type": editorial_image.visual_analogy.analogy_type.value,
            "story_mappings": editorial_image.visual_analogy.story_mapping,
            "quality_metrics": editorial_image.quality_metrics,
            "brand_compliance": editorial_image.brand_compliance_score,
            "publication_ready": editorial_image.is_publication_ready(),
            "shot_1_creative": editorial_image.shot_1_creative,
            "shot_2_refinement": editorial_image.shot_2_refinement,
            "combined_prompt": editorial_image.generated_prompt,
            "shot_1_length": len(editorial_image.shot_1_creative),
            "shot_2_length": len(editorial_image.shot_2_refinement),
            "total_prompt_length": len(editorial_image.generated_prompt),
            "recommendations": editorial_image.get_optimization_recommendations()
        })
    
    # Final prompts file
    prompts_file = f"editorial_prompts_ddd_{timestamp}.json"
    prompts_data = {
        "generation_timestamp": timestamp,
        "prompt_methodology": "two_shot_editorial_system",
        "quality_assurance": "domain_driven_validation",
        "prompts": []
    }
    
    for editorial_image in results:
        prompts_data["prompts"].append({
            "story_title": editorial_image.story_context.title,
            "analogy_engineered": editorial_image.visual_analogy.universal_concept,
            "detailed_description": editorial_image.visual_analogy.detailed_description,
            "visual_narrative": editorial_image.visual_analogy.visual_narrative,
            "shot_1_creative": editorial_image.shot_1_creative,
            "shot_2_refinement": editorial_image.shot_2_refinement,
            "combined_prompt": editorial_image.generated_prompt,
            "shot_1_character_count": len(editorial_image.shot_1_creative),
            "shot_2_character_count": len(editorial_image.shot_2_refinement),
            "total_character_count": len(editorial_image.generated_prompt),
            "quality_score": editorial_image.visual_analogy.get_quality_score(),
            "brand_compliance": editorial_image.brand_compliance_score
        })
    
    # Save files
    Path(results_file).write_text(json.dumps(detailed_results, indent=2))
    Path(prompts_file).write_text(json.dumps(prompts_data, indent=2))
    
    print(f"\n💾 DOMAIN-DRIVEN RESULTS SAVED:")
    print(f"   📊 Detailed analysis: {results_file}")
    print(f"   🎨 Editorial prompts: {prompts_file}")
    
    print(f"\n🎉 DOMAIN-DRIVEN SYSTEM EXECUTION COMPLETE")
    print(f"   🏗️  Architecture: Enterprise-grade DDD implementation")
    print(f"   🔬 Analogy Quality: Scientific engineering methodology")
    print(f"   📈 Average Quality Score: {sum(img.visual_analogy.get_quality_score() for img in results) / len(results):.2f}")
    print(f"   🏢 Average Brand Compliance: {sum(img.brand_compliance_score for img in results) / len(results):.2f}")
    
    return results_file, prompts_file


if __name__ == "__main__":
    main()
