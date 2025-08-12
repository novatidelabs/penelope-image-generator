"""
🎯 TWO-SHOT PROMPTING METHOD
============================

Implements the Two-Shot Prompting Method for GPT-Image generation:
- Shot 1: Creative Generation (exploratory, high creativity)
- Shot 2: Brand Refinement (focused, brand compliance)

Author: AI Assistant for Novatide Labs
"""

import time
import json
import openai
from typing import Dict, List, Any, Optional
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent


class TwoShotPromptingAgent:
    """Agent implementing Two-Shot Prompting Method for enhanced prompt generation."""
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        self.config = config
        self.logger = logger
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        print("🎯 Two-Shot Prompting Agent initialized")
    
    async def generate_two_shot_prompts(self, 
                                      story_analysis: Dict[str, Any], 
                                      insertion_points: List[Dict[str, Any]],
                                      template_context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate prompts using Two-Shot methodology."""
        
        start_time = time.time()
        story_name = story_analysis.get("story_name", "unknown")
        
        try:
            enhanced_prompts = []
            
            for i, insertion_point in enumerate(insertion_points):
                print(f"🎯 Generating two-shot prompt {i+1}/{len(insertion_points)}...")
                
                # SHOT 1: Creative Generation
                creative_prompt = await self._shot_1_creative_generation(
                    story_analysis, insertion_point, story_name
                )
                
                # SHOT 2: Brand Refinement  
                refined_prompt = await self._shot_2_brand_refinement(
                    creative_prompt, story_analysis, insertion_point, template_context, story_name
                )
                
                enhanced_prompts.append({
                    "prompt": refined_prompt,
                    "creative_prompt": creative_prompt,
                    "insertion_point": insertion_point,
                    "two_shot_applied": True,
                    "methodology": "Two-Shot Prompting Method"
                })
            
            execution_time = time.time() - start_time
            
            result = {
                "success": True,
                "data": {
                    "story_name": story_name,
                    "generated_prompts": enhanced_prompts,
                    "prompt_count": len(enhanced_prompts),
                    "design_time": execution_time,
                    "methodology": "Two-Shot Prompting"
                }
            }
            
            # Log results
            self.logger.log_agent_interaction(
                "TwoShotPrompting",
                "generate_two_shot_prompts",
                {"insertion_points": len(insertion_points)},
                result["data"],
                execution_time,
                story_name
            )
            
            print(f"✅ Two-shot prompting completed: {len(enhanced_prompts)} prompts generated")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Two-shot prompting failed: {str(e)}"
            
            self.logger.log_error("TwoShotPrompting", error_msg, "", story_name)
            
            return {
                "success": False,
                "error": error_msg,
                "execution_time": execution_time
            }
    
    async def _shot_1_creative_generation(self, 
                                        story_analysis: Dict[str, Any], 
                                        insertion_point: Dict[str, Any],
                                        story_name: str) -> str:
        """Shot 1: Creative Generation - Energetic, specific visual prompt creation."""
        
        content_analysis = story_analysis.get("content_analysis", {})
        
        # Extract key news elements for explosive visual energy
        main_topic = content_analysis.get("Main Topic and Key Themes", "")
        financial_data = content_analysis.get("Financial Data Points Mentioned", {})
        market_sentiment = content_analysis.get("Market Sentiment", "")
        key_themes = content_analysis.get("Key Financial Themes", [])
        
        # Extract and energize specific data points
        data_points = []
        if isinstance(financial_data, dict):
            for key, value in financial_data.items():
                if value and value != "N/A":
                    data_points.append(f"{key}: {value}")
        
        # Create energetic story context
        story_context = f'Top Story: "{story_name.replace("_", " ")}"'
        key_facts = f"Key Facts: {main_topic} Market sentiment shows {market_sentiment.lower()} trends."
        if data_points:
            key_facts += f" Critical financial data: {', '.join(data_points[:3])}."
        
        prompt = f"""
        🚀 ENERGETIC VISUAL GENERATION CHALLENGE
        =======================================
        
        Financial Story Context: 
        {story_context}
        {key_facts}
        
        YOUR MISSION: Generate an EXPLOSIVE, ENERGETIC visual prompt following this EXACT structure:
        
        1. **Visual Generation Prompt:**
        Create a dynamic, energetic description that PULSES with financial energy. Use words like "dynamic", "pulsing", "blazing", "electric", "explosive", "turbo-charged". The image should feel like a high-tech financial command center managing global economic forces!
        
        2. **Palette Logic:**
        Describe colors that IGNITE and GLOW! Use phrases like "blast electric", "pulse with energy", "neon-bright", "sparkle and flow", "blazing accents". Make the colors feel ALIVE and energetic!
        
        3. **Geometric Narrative:**
        Create hyper-dynamic elements that MOVE and INTERACT! Use "spinning squares", "pulsing circles", "rotating hexagons", "spiraling energy fields", "cascading waterfalls", "explosive starburst patterns". Make geometry feel DYNAMIC!
        
        4. **Metaphor Mandate:**
        Create ONE explosive metaphor that captures this specific financial story with maximum energy! Think "turbo-charged spaceship", "financial command center", "cosmic control panel", "energy-charged reactor core"!
        
        5. **Tone & Syntax:**
        MAXIMUM ENERGY! Use exclamation points, dynamic verbs, and explosive descriptions. Make every word buzz with financial excitement!
        
        STORY-SPECIFIC REQUIREMENTS:
        - Focus on: {insertion_point.get('Data or Concept to Visualize', 'financial dynamics')}
        - Visual type: {insertion_point.get('Type of Visual', 'energetic infographic')}
        - Energy level: MAXIMUM
        - Make it specifically about THIS financial story, not generic!
        
        Generate a COMPLETE energetic visual prompt that makes this financial story feel like commanding a financial spaceship through economic hyperspace!
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system", 
                        "content": "You are an ENERGETIC financial visualization wizard who creates EXPLOSIVE, DYNAMIC prompts that make financial news feel like commanding a high-tech spaceship! Your prompts must PULSE with energy, use dynamic action words, and make every financial concept feel ELECTRIFYING! Think maximum energy, cosmic command centers, and financial data that BLAZES across the screen!"
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=700,
                temperature=0.9  # Maximum creativity and energy
            )
            
            creative_result = response.choices[0].message.content.strip()
            
            # Log Shot 1
            self.logger.log_openai_interaction(
                "TwoShotPrompting_Shot1", prompt, creative_result, "gpt-4", story_name=story_name
            )
            
            return creative_result
            
        except Exception as e:
            print(f"⚠️ Shot 1 creative generation failed: {e}")
            return f"Dynamic, energetic financial visualization command center for: {story_name}"
    
    async def _shot_2_brand_refinement(self, 
                                     creative_prompt: str,
                                     story_analysis: Dict[str, Any], 
                                     insertion_point: Dict[str, Any],
                                     template_context: Dict[str, Any],
                                     story_name: str) -> str:
        """Shot 2: Brand Refinement - Inject ENERGETIC Novatide branding into creative prompt."""
        
        novatide_energy_dna = """
        🔥 NOVATIDE ENERGETIC BRAND DNA:
        
        EXPLOSIVE COLOR ENERGY:
        - BLAST electric navy (#171717) as the pulsing background that commands attention!
        - IGNITE blazing orange (#F98404) for explosive highlights and energy flows!
        - SPARKLE with electric gold (#F9B208) accents that flash and highlight key data!
        - GLOW with crisp white (#FFFFFF) text that cuts through the energy field!
        
        DYNAMIC COMPOSITION POWER:
        - φ-grid composition that PULSES with golden ratio energy!
        - Blueprint-tech aesthetic with ENERGIZED orthographic projection!
        - Minimum 35% whitespace that BREATHES with professional power!
        - Typography that COMMANDS with technical precision!
        
        ENERGY MANDATES:
        - Make colors PULSE and GLOW like a high-tech command center!
        - Create FLOWING energy lines that connect all elements!
        - Use DYNAMIC geometric shapes that seem to move with financial energy!
        - Flat + Blueprint DNA with MOTION-FILLED crisp 2-D planes!
        
        FORBIDDEN ENERGY KILLERS:
        - NO photographs, bevels, emojis, glass-morphism (they kill the energy!)
        - NO amateur aesthetics (this is cosmic command center level!)
        - NO static, boring imagery (everything must PULSE with life!)
        """
        
        energy_template_guidance = ""
        if template_context:
            energy_template_guidance = f"""
        ENERGY AMPLIFICATION:
        - Tone: EXPLOSIVE {template_context.get('template_tone', 'professional')}
        - Mood: HIGH-VOLTAGE {template_context.get('template_mood', 'diagnostic')}
        - Energy Level: {template_context.get('complexity_target', 5)}/6 MAXIMUM POWER!
        """
        
        prompt = f"""
        ⚡ NOVATIDE BRAND ENERGY INJECTION
        ==================================
        
        EXPLOSIVE CREATIVE PROMPT FROM SHOT 1:
        {creative_prompt}
        
        {novatide_energy_dna}
        
        {energy_template_guidance}
        
        🎯 YOUR MISSION: Take the energetic concept from Shot 1 and SUPERCHARGE it with Novatide's 
        brand DNA! Make every color PULSE, every line FLOW with energy, every element COMMAND attention!
        
        ENERGETIC BRAND INTEGRATION REQUIREMENTS:
        1. PRESERVE the explosive energy and specific metaphors from Shot 1
        2. INJECT Novatide colors that PULSE and GLOW with financial power
        3. AMPLIFY the φ-grid composition with DYNAMIC energy flows
        4. ADD specific technical details that make it feel like a cosmic command center
        5. INCLUDE energy-charged negative prompts to avoid static elements
        6. OPTIMIZE for maximum visual impact that makes financial data feel ELECTRIFYING
        
        FINAL OUTPUT STRUCTURE:
        Create a complete, energetic prompt that follows this format:
        - Visual Generation Prompt: [Your energetic description with Novatide colors]
        - Palette Logic: [How Novatide colors PULSE and GLOW in this specific story]
        - Geometric Narrative: [Dynamic φ-grid elements that MOVE with financial energy]
        - Metaphor Mandate: [The explosive metaphor with Novatide branding integration]
        - Tone & Syntax: [Maximum energy with Novatide professional command center aesthetic]
        
        Make this financial visualization feel like commanding the Novatide financial spaceship 
        through economic hyperspace with BLAZING orange energy trails and ELECTRIC navy power cores!
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are the ENERGETIC Novatide brand wizard who injects EXPLOSIVE visual energy into financial prompts! Your mission is to make Novatide's navy and orange colors PULSE with life, create FLOWING energy connections, and turn every financial visualization into a high-tech command center that COMMANDS attention! Preserve the creative energy while making everything feel like piloting a financial spaceship!"
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.6  # Balanced creativity with brand precision
            )
            
            refined_result = response.choices[0].message.content.strip()
            
            # Log Shot 2
            self.logger.log_openai_interaction(
                "TwoShotPrompting_Shot2", prompt, refined_result, "gpt-4", story_name=story_name
            )
            
            return refined_result
            
        except Exception as e:
            print(f"⚠️ Shot 2 brand refinement failed: {e}")
            
            # Energetic fallback with Novatide branding
            fallback_prompt = f"""
            🚀 NOVATIDE FINANCIAL COMMAND CENTER VISUALIZATION
            
            ENERGETIC CONCEPT: {creative_prompt}
            
            NOVATIDE BRAND ENERGY INJECTION:
            
            Visual Generation Prompt:
            Create a dynamic, energetic financial visualization that PULSES with Novatide's brand power, 
            featuring BLAZING orange (#F98404) energy flows against an ELECTRIC navy (#171717) command center 
            background, with SPARKLING gold (#F9B208) data highlights that seem to move with financial energy!
            
            Palette Logic:
            IGNITE the story's visual energy with electric navy (#171717) that pulses like a financial command center! 
            BLAST with blazing orange (#F98404) energy flows that highlight key financial data! 
            SPARKLE with electric gold (#F9B208) accents that flash across the φ-grid composition! 
            GLOW with crisp white (#FFFFFF) text that commands attention!
            
            Geometric Narrative:
            Create hyper-dynamic φ-grid modular plates that PULSE with Novatide energy! Show flowing orange 
            energy lines connecting all elements, with navy command panels that seem to breathe with financial power!
            
            Metaphor Mandate:
            Transform this into the Novatide financial spaceship command center where blazing orange energy 
            streams flow through electric navy control panels, managing trillion-dollar financial flows 
            across the economic universe!
            
            Tone & Syntax:
            Maximum Novatide energy! Professional command center aesthetic where financial data BLAZES 
            with orange energy trails across navy-powered φ-grid compositions!
            """
            
            return fallback_prompt.strip()