"""
✍️ ENHANCED IMAGE PROMPT DESIGNER AGENT
========================================

Agent responsible for designing branded image prompts based on story analysis.
Integrates Visual Hooks Templates and Two-Shot Prompting Method.

Author: AI Assistant for Novatide Labs
"""

import time
import json
from pathlib import Path
from typing import Dict, Any
import openai
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent
from domains.templating.visual_hooks_system import VisualHooksSystem
from domains.prompt_generation.two_shot_prompting import TwoShotPromptingAgent


class ImagePromptDesignerAgent:
    """Enhanced agent for designing branded image prompts with advanced methodologies."""
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        self.config = config
        self.logger = logger
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        
        # Initialize advanced prompt generation systems
        self.visual_hooks = VisualHooksSystem()
        self.two_shot_agent = TwoShotPromptingAgent(config, logger)
        
        print("✍️ Enhanced Image Prompt Designer Agent initialized with Visual Hooks & Two-Shot Prompting")
    
    async def design_prompts(self, story_file: Path, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Design branded image prompts using enhanced methodologies."""
        start_time = time.time()
        story_name = analysis_data.get("story_name", story_file.stem)
        
        try:
            insertion_points = analysis_data.get("insertion_map", [])
            
            print(f"🎨 Designing prompts using enhanced methodology...")
            print(f"📊 Processing {len(insertion_points)} insertion points")
            
            # Method selection based on complexity and requirements
            use_two_shot = len(insertion_points) > 0 and analysis_data.get("visual_complexity", "moderate") in ["moderate", "complex"]
            
            if use_two_shot:
                print("🎯 Using Two-Shot Prompting Method for enhanced creativity")
                
                # Get template context from Visual Hooks system
                template_context = None
                if insertion_points:
                    hook_result = self.visual_hooks.generate_enhanced_prompt(analysis_data, insertion_points[0])
                    if hook_result.get("success"):
                        template_context = {
                            "template_tone": hook_result.get("template_tone"),
                            "template_mood": hook_result.get("template_mood"),
                            "complexity_target": hook_result.get("complexity_target", 5)
                        }
                
                # Use Two-Shot Prompting Method
                result = await self.two_shot_agent.generate_two_shot_prompts(
                    analysis_data, insertion_points, template_context
                )
                
                if result.get("success"):
                    return result
                else:
                    print("⚠️ Two-shot prompting failed, falling back to Visual Hooks")
            
            # Fallback to Visual Hooks system
            print("🎯 Using Visual Hooks Template System")
            prompts = []
            
            for i, insertion_point in enumerate(insertion_points):
                # Generate using Visual Hooks
                hook_result = self.visual_hooks.generate_enhanced_prompt(analysis_data, insertion_point)
                
                if hook_result.get("success"):
                    prompts.append({
                        "prompt": hook_result["enhanced_prompt"],
                        "insertion_point": insertion_point,
                        "template_used": hook_result.get("template_used"),
                        "template_tone": hook_result.get("template_tone"),
                        "visual_hooks_applied": True
                    })
                else:
                    # Final fallback to basic branded prompt
                    basic_prompt = await self._generate_basic_branded_prompt(analysis_data, insertion_point, story_name)
                    prompts.append(basic_prompt)
            
            execution_time = time.time() - start_time
            
            result = {
                "success": True,
                "data": {
                    "story_name": story_name,
                    "generated_prompts": prompts,
                    "prompt_count": len(prompts),
                    "design_time": execution_time,
                    "methodology": "Visual Hooks Templates" if not use_two_shot else "Visual Hooks (fallback)"
                }
            }
            
            self.logger.log_agent_interaction(
                "ImagePromptDesigner", "design_prompts",
                {"analysis_data": analysis_data, "methodology": result["data"]["methodology"]},
                result["data"], execution_time, story_name
            )
            
            print(f"✅ Enhanced prompt design completed using {result['data']['methodology']}")
            
            return result
            
        except Exception as e:
            error_msg = f"Enhanced prompt design failed: {str(e)}"
            self.logger.log_error("ImagePromptDesigner", error_msg, "", story_name)
            return {"success": False, "error": error_msg}
    
    async def _generate_basic_branded_prompt(self, analysis: Dict, insertion_point: Dict, story_name: str) -> Dict[str, Any]:
        """Generate a simple 2D branded prompt focused on news content."""
        
        # Extract key story elements for focus
        content_analysis = analysis.get('content_analysis', {})
        main_topic = content_analysis.get('main_topic', 'financial news')
        key_terms = insertion_point.get('key_terms', [])
        
        prompt_template = f"""
        SIMPLE 2D NEWS ILLUSTRATION PROMPT (ENGLISH ONLY)
        ================================================
        
        Create a simple, clean 2D image prompt (max 850 chars) for this news story:
        
        Story Topic: {main_topic}
        Key Elements: {', '.join(key_terms[:3]) if key_terms else 'news content'}
        
        SIMPLE 2D DESIGN REQUIREMENTS:
        - MUST be 2D flat design (NO 3D effects, shadows, or depth)
        - Dark navy background (#171717)
        - Bright orange accents (#F98404)
        - Simple flat illustration style
        - Clean editorial news graphic
        - Focus directly on the news story content
        - Avoid complex futuristic or corporate imagery
        - News-appropriate and story-specific
        
        Generate a simple, clean 2D prompt under 850 characters for RevAI.
        Focus on the specific news story, not generic concepts.
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert prompt engineer for simple 2D news illustrations. You specialize in clean, flat design graphics that focus on news content and avoid complex effects."},
                    {"role": "user", "content": prompt_template}
                ],
                max_tokens=300,
                temperature=0.6
            )
            
            generated_prompt = response.choices[0].message.content.strip()
            
            # Filter banned words
            from domains.validation.banned_words_filter import filter_banned_words
            filtered_prompt, violations = filter_banned_words(generated_prompt)
            if violations:
                print(f"🚫 Filtered banned words from prompt: {violations}")
            
            self.logger.log_openai_interaction(
                "ImagePromptDesigner", prompt_template, filtered_prompt, "gpt-4", story_name=story_name
            )
            
            return {
                "prompt": filtered_prompt,
                "insertion_point": insertion_point,
                "branding_applied": True,
                "banned_words_filtered": len(violations) > 0,
                "violations_found": violations
            }
            
        except Exception as e:
            return {
                "prompt": f"Simple 2D flat design news illustration. Navy background #171717, orange accents #F98404. Focus: {', '.join(insertion_point.get('key_terms', ['financial news'])[:2])}. Clean editorial style.",
                "insertion_point": insertion_point,
                "branding_applied": False,
                "error": str(e)
            }

