"""
Visual Analogies Engine
=======================

Specialized engine for creating visual analogies and metaphors from news content.
Focuses on transforming complex financial/crypto concepts into compelling
visual narratives using sophisticated analogical reasoning.
"""

import json
import logging
from typing import Dict, Any, Optional, List
from openai import AsyncOpenAI
from datetime import datetime
import random

from ..infrastructure.config import OpenAIConfig
from ..infrastructure.observability import ObservabilityLogger


logger = logging.getLogger(__name__)


class VisualAnalogiesEngine:
    """
    Visual analogies engine for creative prompt generation.
    
    Specializes in:
    1. Creating intelligent metaphors that avoid crypto clichés
    2. Transforming abstract concepts into visual narratives
    3. Building dramatic visual tension through analogical relationships
    4. Generating Saul Bass-inspired editorial compositions
    """
    
    def __init__(self, openai_config: OpenAIConfig, observability_logger: ObservabilityLogger):
        self.openai_config = openai_config
        self.logger = observability_logger
        
        # Configure OpenAI client
        self.client = AsyncOpenAI(api_key=openai_config.api_key)
        
        # Analogy domains for sophisticated metaphors
        self.analogy_domains = {
            "natural": [
                "Ocean currents and tidal forces",
                "Geological formations and erosion",
                "Ecosystem dynamics and food chains",
                "Weather systems and atmospheric pressure",
                "Celestial mechanics and gravitational fields"
            ],
            "architectural": [
                "Bridge engineering and structural tension",
                "Urban planning and infrastructure flow",
                "Foundation systems and load distribution",
                "Architectural harmony and spatial relationships",
                "Industrial design and functional aesthetics"
            ],
            "mechanical": [
                "Precision clockwork and timing mechanisms",
                "Hydraulic systems and pressure dynamics",
                "Magnetic fields and electromagnetic forces",
                "Pendulum physics and equilibrium",
                "Gear systems and mechanical advantage"
            ],
            "artistic": [
                "Musical composition and harmonic tension",
                "Sculptural balance and negative space",
                "Color theory and visual weight",
                "Typography and information hierarchy",
                "Dance choreography and movement flow"
            ]
        }
        
        # Visual composition principles
        self.composition_principles = {
            "asymmetrical_balance": "Dynamic equilibrium through unequal visual weights",
            "dramatic_tension": "Opposing forces creating visual conflict",
            "hierarchical_flow": "Guided eye movement through scale and placement",
            "negative_space": "Strategic use of emptiness for emphasis",
            "geometric_relationships": "Mathematical harmony in form relationships"
        }
        
        logger.info("Visual Analogies Engine initialized")
    
    async def generate_prompt(self, story_title: str, story_content: str) -> Optional[Dict[str, Any]]:
        """
        Generate a visual analogy-based prompt for the given story.
        
        Args:
            story_title: The title of the news story
            story_content: The full content of the story
            
        Returns:
            Dictionary containing the generated prompt and analogy metadata
        """
        start_time = datetime.now()
        
        try:
            self.logger.log_event(
                "visual_analogies_generation_started",
                "visual_analogies_engine",
                {"title": story_title, "content_length": len(story_content)}
            )
            
            # Step 1: Create conceptual analogy
            analogy = await self._create_conceptual_analogy(story_title, story_content)
            
            if not analogy:
                logger.error("Failed to create conceptual analogy")
                return None
            
            # Step 2: Develop visual narrative
            narrative = await self._develop_visual_narrative(analogy)
            
            if not narrative:
                logger.error("Failed to develop visual narrative")
                return None
            
            # Step 3: Create final editorial prompt
            final_prompt = await self._create_editorial_prompt(narrative, analogy)
            
            if not final_prompt:
                logger.error("Failed to create editorial prompt")
                return None
            
            # Step 4: Add composition and technical details
            composition_details = self._generate_composition_details()
            technical_params = self._generate_technical_parameters()
            
            result = {
                "final_prompt": final_prompt["prompt_text"],
                "style_instructions": final_prompt["style_instructions"],
                "technical_parameters": technical_params,
                "metaphor_domain": analogy.get("domain"),
                "visual_concept": narrative.get("central_concept"),
                "analogy_structure": analogy,
                "visual_narrative": narrative,
                "composition_details": composition_details,
                "generation_method": "visual_analogies_engine",
                "created_at": datetime.now().isoformat()
            }
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            self.logger.log_event(
                "visual_analogies_generation_completed",
                "visual_analogies_engine",
                {
                    "title": story_title,
                    "execution_time_seconds": execution_time,
                    "analogy_domain": result["metaphor_domain"],
                    "visual_concept": result["visual_concept"]
                }
            )
            
            logger.info(f"Generated visual analogy prompt for '{story_title}' in {execution_time:.2f}s")
            return result
            
        except Exception as e:
            self.logger.log_error(
                e,
                "visual_analogies_engine",
                {"title": story_title, "content_length": len(story_content)}
            )
            logger.error(f"Error generating visual analogies prompt: {str(e)}")
            return None
    
    async def _create_conceptual_analogy(self, title: str, content: str) -> Optional[Dict[str, Any]]:
        """Create a sophisticated conceptual analogy for the story"""
        # Select a random analogy domain for variety
        domain_name = random.choice(list(self.analogy_domains.keys()))
        domain_examples = self.analogy_domains[domain_name]
        
        analogy_prompt = f"""
        Create a sophisticated conceptual analogy for this financial/crypto news story.
        
        Story Title: {title}
        Story Content: {content[:1500]}
        
        Analogy Domain: {domain_name.title()}
        Domain Examples: {', '.join(domain_examples)}
        
        Requirements:
        1. Avoid all crypto clichés (no coins, charts, rockets, moons)
        2. Create an intelligent metaphor using the {domain_name} domain
        3. Focus on the underlying dynamics and relationships in the story
        4. Make it visually compelling and dramatically tense
        5. Ensure it works for editorial illustration
        
        Provide JSON response:
        {{
            "domain": "{domain_name}",
            "core_metaphor": "The central metaphor connecting story to visual domain",
            "story_elements": {{
                "primary_force": "Main story element and its analogy",
                "opposing_force": "Conflicting element and its analogy",
                "environment": "Context/setting and its analogy"
            }},
            "dramatic_tension": "Description of the visual/conceptual tension",
            "visual_potential": "Why this works as a compelling image"
        }}
        """
        
        try:
            response = await self._call_openai(analogy_prompt, max_tokens=700)
            
            if response:
                analogy_text = response.strip()
                if analogy_text.startswith("```json"):
                    analogy_text = analogy_text.replace("```json", "").replace("```", "").strip()
                
                analogy = json.loads(analogy_text)
                logger.debug(f"Conceptual analogy created: {analogy.get('core_metaphor')}")
                return analogy
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse conceptual analogy JSON: {str(e)}")
        except Exception as e:
            logger.error(f"Error creating conceptual analogy: {str(e)}")
        
        return None
    
    async def _develop_visual_narrative(self, analogy: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Develop the visual narrative from the conceptual analogy"""
        narrative_prompt = f"""
        Develop a visual narrative for editorial illustration based on this conceptual analogy:
        
        Analogy: {json.dumps(analogy, indent=2)}
        
        Create a cohesive visual scene that:
        1. Translates the metaphor into specific visual elements
        2. Establishes clear spatial relationships between elements
        3. Creates dramatic composition with asymmetrical balance
        4. Uses Saul Bass-inspired geometric abstraction
        5. Maintains editorial sophistication
        
        Provide JSON response:
        {{
            "central_concept": "The main visual concept/scene",
            "primary_elements": ["List of 3-4 main visual elements"],
            "spatial_relationships": "How elements relate to each other in space",
            "dramatic_moment": "The specific moment of tension being captured",
            "visual_metaphors": {{
                "element1": "What it represents from the story",
                "element2": "What it represents from the story"
            }},
            "composition_approach": "Overall compositional strategy"
        }}
        """
        
        try:
            response = await self._call_openai(narrative_prompt, max_tokens=600)
            
            if response:
                narrative_text = response.strip()
                if narrative_text.startswith("```json"):
                    narrative_text = narrative_text.replace("```json", "").replace("```", "").strip()
                
                narrative = json.loads(narrative_text)
                logger.debug(f"Visual narrative developed: {narrative.get('central_concept')}")
                return narrative
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse visual narrative JSON: {str(e)}")
        except Exception as e:
            logger.error(f"Error developing visual narrative: {str(e)}")
        
        return None
    
    async def _create_editorial_prompt(
        self, 
        narrative: Dict[str, Any], 
        analogy: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Create the final editorial prompt for image generation"""
        prompt_creation_prompt = f"""
        Create a sophisticated editorial illustration prompt based on this visual narrative and analogy:
        
        Visual Narrative: {json.dumps(narrative, indent=2)}
        Conceptual Analogy: {json.dumps(analogy, indent=2)}
        
        Style Requirements:
        - Saul Bass inspired geometric abstraction
        - Editorial magazine quality (The Economist, Wired level)
        - High contrast with dark backgrounds and warm accents
        - Asymmetrical composition with dramatic tension
        - No 3D elements, no gradients, no cartoon style
        - Vector-like abstract editorial style
        
        Create a concise but detailed prompt (max 120 words) that will generate a compelling editorial illustration.
        
        Provide JSON response:
        {{
            "prompt_text": "The main image generation prompt",
            "style_instructions": "Additional style and technical specifications",
            "mood_descriptors": ["3-4 mood/atmosphere keywords"]
        }}
        """
        
        try:
            response = await self._call_openai(prompt_creation_prompt, max_tokens=400)
            
            if response:
                prompt_text = response.strip()
                if prompt_text.startswith("```json"):
                    prompt_text = prompt_text.replace("```json", "").replace("```", "").strip()
                
                prompt_data = json.loads(prompt_text)
                logger.debug("Editorial prompt created successfully")
                return prompt_data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse editorial prompt JSON: {str(e)}")
        except Exception as e:
            logger.error(f"Error creating editorial prompt: {str(e)}")
        
        return None
    
    def _generate_composition_details(self) -> Dict[str, Any]:
        """Generate specific composition details"""
        composition_type = random.choice(list(self.composition_principles.keys()))
        
        return {
            "primary_principle": composition_type,
            "principle_description": self.composition_principles[composition_type],
            "visual_weight_distribution": "Asymmetrical with strategic emphasis points",
            "eye_flow_pattern": "Z-pattern or triangular composition",
            "focal_hierarchy": "Primary, secondary, and tertiary focal points",
            "negative_space_usage": "Strategic emptiness for dramatic impact"
        }
    
    def _generate_technical_parameters(self) -> Dict[str, Any]:
        """Generate technical parameters optimized for editorial illustration"""
        return {
            "aspect_ratio": "16:9",
            "quality": "editorial",
            "style": "abstract_editorial",
            "width": 1024,
            "height": 576,
            "steps": 35,
            "guidance_scale": 8.0,
            "negative_prompt": "3d render, cartoon, anime, gradients, realistic photo, blurry, low quality, text, watermark, crypto symbols, coins, charts"
        }
    
    async def _call_openai(self, prompt: str, max_tokens: int = 500) -> Optional[str]:
        """Make a call to OpenAI API with error handling"""
        try:
            response = await self.client.chat.completions.create(
                model=self.openai_config.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a master of visual metaphors and editorial design, specializing in creating sophisticated analogies that transform complex concepts into compelling visual narratives. You excel at avoiding clichés and creating intelligent, dramatic visual concepts. Always respond with valid JSON when requested."
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.8  # Higher temperature for more creative analogies
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            return None
    
    def get_engine_info(self) -> Dict[str, Any]:
        """Get engine configuration information"""
        return {
            "engine_name": "Visual Analogies Engine",
            "version": "2.0",
            "model": self.openai_config.model,
            "analogy_domains": list(self.analogy_domains.keys()),
            "composition_principles": list(self.composition_principles.keys()),
            "capabilities": [
                "Conceptual analogy creation",
                "Visual narrative development",
                "Editorial prompt optimization",
                "Sophisticated metaphor generation",
                "Anti-cliché enforcement"
            ]
        }
