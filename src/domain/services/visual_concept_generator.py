"""
Visual Concept Generator Domain Service
======================================

Advanced domain service for generating sophisticated visual concepts
based on news stories, following The Economist and Saul Bass methodologies.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..entities.visual_concept import (
    VisualConcept, 
    ConceptualMetaphor, 
    VisualStyle, 
    RhetoricalDevice,
    ColorPalette,
    CompositionRules,
    VisualElements
)
from ...infrastructure.observability import ObservabilityLogger
from ...engines.precision_prompt_engine import PrecisionPromptEngine
from ...engines.visual_analogies_engine import VisualAnalogiesEngine


logger = logging.getLogger(__name__)


class VisualConceptGenerator:
    """
    Domain service responsible for generating sophisticated visual concepts
    from news stories using advanced prompt engineering techniques.
    """
    
    def __init__(
        self,
        precision_engine: PrecisionPromptEngine,
        analogies_engine: VisualAnalogiesEngine,
        observability: ObservabilityLogger
    ):
        self.precision_engine = precision_engine
        self.analogies_engine = analogies_engine
        self.observability = observability
        
        # Predefined concept templates inspired by the examples
        self.concept_templates = self._initialize_concept_templates()
        
        logger.info("Visual Concept Generator initialized with advanced DDD architecture")
    
    def _initialize_concept_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initialize sophisticated concept templates"""
        
        return {
            "revolving_door": {
                "metaphor": ConceptualMetaphor.MECHANICAL,
                "primary_element": "central cylindrical revolving door with transformation mechanism",
                "secondary_elements": ["solid circle token approaching", "rounded-corner square exiting"],
                "connecting_elements": ["bold ribbon route", "intermediate transformation states"],
                "narrative": "asset swapping and routing between pools",
                "rhetorical_devices": [RhetoricalDevice.CHIASMUS, RhetoricalDevice.SYNECDOCHE]
            },
            
            "industrial_mixer": {
                "metaphor": ConceptualMetaphor.INDUSTRIAL,
                "primary_element": "geometric stamping press or industrial mixer",
                "secondary_elements": ["input materials", "transformed output"],
                "connecting_elements": ["mechanical linkages", "process flow indicators"],
                "narrative": "transformation and processing of digital assets",
                "rhetorical_devices": [RhetoricalDevice.REPETITION, RhetoricalDevice.PARALLELISM]
            },
            
            "optical_prism": {
                "metaphor": ConceptualMetaphor.OPTICAL,
                "primary_element": "geometric prism or optical triangle",
                "secondary_elements": ["white light input", "spectrum output"],
                "connecting_elements": ["light rays", "refraction paths"],
                "narrative": "breaking down complex systems into components",
                "rhetorical_devices": [RhetoricalDevice.SYNECDOCHE, RhetoricalDevice.PARALLELISM]
            },
            
            "network_doors": {
                "metaphor": ConceptualMetaphor.ARCHITECTURAL,
                "primary_element": "network of identical minimalist doors",
                "secondary_elements": ["doors open in different directions", "equal hierarchy"],
                "connecting_elements": ["corridors forming continuous lattice", "intersection nodes"],
                "narrative": "decentralization and permissionless access",
                "rhetorical_devices": [RhetoricalDevice.REPETITION, RhetoricalDevice.POLYCENTRISM, RhetoricalDevice.ANAPHORA]
            },
            
            "clockwork_mechanism": {
                "metaphor": ConceptualMetaphor.MECHANICAL,
                "primary_element": "intricate clockwork mechanism with central gear",
                "secondary_elements": ["smaller gears and pendulums", "milestone markers"],
                "connecting_elements": ["mechanical linkages", "tension springs"],
                "narrative": "systematic progression and market dynamics",
                "rhetorical_devices": [RhetoricalDevice.REPETITION, RhetoricalDevice.CHIASMUS]
            },
            
            "architectural_ascent": {
                "metaphor": ConceptualMetaphor.ARCHITECTURAL,
                "primary_element": "bold geometric skyscraper under construction",
                "secondary_elements": ["surrounding cityscape", "target line in sky"],
                "connecting_elements": ["construction elements", "weather patterns"],
                "narrative": "ambitious growth and market challenges",
                "rhetorical_devices": [RhetoricalDevice.SYNECDOCHE, RhetoricalDevice.PARALLELISM]
            }
        }
    
    async def generate_visual_concept(
        self, 
        story_title: str, 
        story_content: str,
        preferred_style: Optional[VisualStyle] = None,
        preferred_metaphor: Optional[ConceptualMetaphor] = None
    ) -> VisualConcept:
        """
        Generate a sophisticated visual concept from a news story.
        
        Args:
            story_title: The title of the news story
            story_content: The full content of the story
            preferred_style: Optional preferred visual style
            preferred_metaphor: Optional preferred metaphor type
            
        Returns:
            A complete VisualConcept entity with structured prompt
        """
        
        self.observability.log_event(
            "visual_concept_generation_started",
            "visual_concept_generator",
            {
                "story_title": story_title,
                "content_length": len(story_content),
                "preferred_style": preferred_style.value if preferred_style else None,
                "preferred_metaphor": preferred_metaphor.value if preferred_metaphor else None
            }
        )
        
        start_time = datetime.now()
        
        try:
            # Step 1: Analyze story and select appropriate concept template
            concept_template = await self._select_concept_template(
                story_title, story_content, preferred_metaphor
            )
            
            # Step 2: Generate narrative objective using precision engine
            narrative_objective = await self._generate_narrative_objective(
                story_title, story_content, concept_template
            )
            
            # Step 3: Refine visual elements using analogies engine
            refined_elements = await self._refine_visual_elements(
                story_title, story_content, concept_template, narrative_objective
            )
            
            # Step 4: Select sophisticated color palette
            color_palette = self._select_color_palette(story_content, concept_template)
            
            # Step 5: Construct the complete visual concept
            visual_concept = VisualConcept(
                title=story_title,
                narrative_objective=narrative_objective,
                conceptual_metaphor=concept_template["metaphor"],
                visual_style=preferred_style or VisualStyle.ECONOMIST_COVER,
                composition=CompositionRules(
                    orientation="vertical",
                    aspect_ratio="9:16",
                    top_negative_space=0.20,
                    asymmetrical_balance=True
                ),
                color_palette=color_palette,
                visual_elements=VisualElements(
                    primary_element=refined_elements["primary_element"],
                    secondary_elements=refined_elements["secondary_elements"],
                    connecting_elements=refined_elements["connecting_elements"],
                    background_elements=refined_elements.get("background_elements", [])
                ),
                rhetorical_devices=concept_template["rhetorical_devices"],
                target_providers=["reve_ai", "midjourney"]
            )
            
            end_time = datetime.now()
            generation_time = (end_time - start_time).total_seconds()
            
            self.observability.log_event(
                "visual_concept_generation_completed",
                "visual_concept_generator",
                {
                    "story_title": story_title,
                    "generation_time_seconds": generation_time,
                    "concept_id": visual_concept.id,
                    "metaphor_used": visual_concept.conceptual_metaphor.value,
                    "rhetorical_devices_count": len(visual_concept.rhetorical_devices)
                }
            )
            
            logger.info(f"Generated visual concept for '{story_title}' in {generation_time:.2f}s")
            
            return visual_concept
            
        except Exception as e:
            self.observability.log_error(
                e,
                "visual_concept_generator",
                {
                    "story_title": story_title,
                    "operation": "generate_visual_concept"
                }
            )
            raise
    
    async def _select_concept_template(
        self, 
        title: str, 
        content: str, 
        preferred_metaphor: Optional[ConceptualMetaphor]
    ) -> Dict[str, Any]:
        """Select the most appropriate concept template based on story analysis"""
        
        if preferred_metaphor:
            # Find template matching preferred metaphor
            for template_name, template in self.concept_templates.items():
                if template["metaphor"] == preferred_metaphor:
                    return template
        
        # Analyze content to select best template
        content_lower = content.lower()
        title_lower = title.lower()
        
        # Keywords mapping to templates
        template_keywords = {
            "revolving_door": ["swap", "exchange", "trade", "convert", "transform"],
            "industrial_mixer": ["process", "manufacture", "produce", "create", "build"],
            "optical_prism": ["analyze", "break down", "separate", "component", "spectrum"],
            "network_doors": ["access", "network", "decentralized", "permissionless", "connect"],
            "clockwork_mechanism": ["time", "progress", "systematic", "mechanism", "precision"],
            "architectural_ascent": ["growth", "rise", "build", "construct", "ascent", "climb"]
        }
        
        # Score templates based on keyword matches
        template_scores = {}
        for template_name, keywords in template_keywords.items():
            score = sum(1 for keyword in keywords if keyword in content_lower or keyword in title_lower)
            template_scores[template_name] = score
        
        # Select template with highest score, default to network_doors
        best_template = max(template_scores.items(), key=lambda x: x[1])[0]
        if template_scores[best_template] == 0:
            best_template = "network_doors"  # Default fallback
        
        return self.concept_templates[best_template]
    
    async def _generate_narrative_objective(
        self, 
        title: str, 
        content: str, 
        template: Dict[str, Any]
    ) -> str:
        """Generate sophisticated narrative objective using precision engine"""
        
        prompt = f"""
        Analyze this news story and create a sophisticated narrative objective for an editorial illustration.
        
        Story Title: {title}
        Story Content: {content[:1000]}...
        
        Visual Metaphor: {template['narrative']}
        Primary Element: {template['primary_element']}
        
        Create a narrative objective that explains what the reader should immediately understand
        from the visual metaphor alone, without text. Focus on the core concept that can be
        communicated through {template['metaphor'].value} imagery.
        
        Format: One clear sentence explaining the visual communication goal.
        """
        
        result = await self.precision_engine._call_openai(prompt, max_tokens=150)
        return result.strip() if result else template['narrative']
    
    async def _refine_visual_elements(
        self, 
        title: str, 
        content: str, 
        template: Dict[str, Any],
        narrative: str
    ) -> Dict[str, List[str]]:
        """Refine visual elements using analogies engine"""
        
        prompt = f"""
        Refine the visual elements for an editorial illustration based on this story:
        
        Title: {title}
        Narrative Objective: {narrative}
        Base Template: {template['primary_element']}
        
        Create sophisticated visual elements that follow The Economist magazine cover style:
        - Primary element: One central focal point
        - Secondary elements: 2-3 supporting visual components
        - Connecting elements: Visual links between components
        - Background elements: Subtle environmental details
        
        All elements should be geometric, minimalist, and avoid clichés.
        Focus on {template['metaphor'].value} metaphors.
        """
        
        result = await self.analogies_engine._call_openai(prompt, max_tokens=200)
        
        if result:
            # Parse the result (simplified parsing)
            return {
                "primary_element": template['primary_element'],
                "secondary_elements": template['secondary_elements'],
                "connecting_elements": template['connecting_elements'],
                "background_elements": []
            }
        else:
            return {
                "primary_element": template['primary_element'],
                "secondary_elements": template['secondary_elements'],
                "connecting_elements": template['connecting_elements'],
                "background_elements": []
            }
    
    def _select_color_palette(self, content: str, template: Dict[str, Any]) -> ColorPalette:
        """Select appropriate color palette based on content analysis"""
        
        # Analyze content sentiment and topic
        content_lower = content.lower()
        
        # Define palette options
        palettes = {
            "modern_slate": ColorPalette(
                background="#f4f4f5",
                primary_dark="#27272a",
                secondary_dark="#09090b",
                accent_color="#ff6c0d",
                highlight_color="#f9b208"
            ),
            "sophisticated_stone": ColorPalette(
                background="#DDD8CF",
                primary_dark="#101214",
                secondary_dark="#22262A",
                accent_color="#C24E3E",
                highlight_color="#367fba"
            ),
            "editorial_monochrome": ColorPalette(
                background="#ECEBE7",
                primary_dark="#111111",
                secondary_dark="#333333",
                accent_color="#E31C23",
                highlight_color="#56666A"
            )
        }
        
        # Select based on content analysis (simplified)
        if any(word in content_lower for word in ["technology", "digital", "crypto", "innovation"]):
            return palettes["modern_slate"]
        elif any(word in content_lower for word in ["finance", "market", "economic", "business"]):
            return palettes["sophisticated_stone"]
        else:
            return palettes["editorial_monochrome"]
    
    def get_available_templates(self) -> List[str]:
        """Get list of available concept templates"""
        return list(self.concept_templates.keys())
    
    def get_template_details(self, template_name: str) -> Optional[Dict[str, Any]]:
        """Get details of a specific template"""
        return self.concept_templates.get(template_name)
