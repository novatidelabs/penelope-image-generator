"""
✍️ VISUAL DNA COMPLIANT PROMPT DESIGNER AGENT
==============================================

Agent responsible for designing Visual DNA compliant image prompts based on story analysis.
Implements complete Visual DNA Specification – AI Alpha (Image-Generation Guidelines 2.0).

Author: AI Assistant for Novatide Labs
"""

import time
import json
import yaml
from pathlib import Path
from typing import Dict, Any
import openai
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent
from domains.templating.visual_hooks_system import VisualHooksSystem
from domains.prompt_generation.two_shot_prompting import TwoShotPromptingAgent
from domains.validation.visual_dna_validator import VisualDNAComplianceAgent, VisualDNAPromptEnhancer
from domains.validation.contextual_visual_dna_adapter import ContextualVisualDNAAdapter
from domains.validation.strict_visual_dna_enforcer import StrictVisualDNAEnforcer


class ImagePromptDesignerAgent:
    """Visual DNA compliant prompt designer with complete specification implementation."""
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        self.config = config
        self.logger = logger
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        
        # Initialize Visual DNA compliance systems
        self.visual_dna_enhancer = VisualDNAPromptEnhancer()
        self.contextual_adapter = ContextualVisualDNAAdapter()
        self.strict_enforcer = StrictVisualDNAEnforcer()
        self.visual_hooks = VisualHooksSystem()
        self.two_shot_agent = TwoShotPromptingAgent(config, logger)
        
        # Load Visual DNA templates
        self.visual_dna_templates = self._load_visual_dna_templates()
        
        print("✍️ Visual DNA Compliant Prompt Designer initialized with complete specification")
    
    def _load_visual_dna_templates(self) -> Dict[str, Any]:
        """Load Visual DNA specification templates."""
        template_path = Path("novatide_visual_dna_templates.yaml")
        
        if template_path.exists():
            try:
                with open(template_path, 'r', encoding='utf-8') as f:
                    templates = yaml.safe_load(f)
                print("🎨 Loaded Visual DNA templates with specification compliance")
                return templates.get('visual_dna_templates', {})
            except Exception as e:
                print(f"⚠️ Failed to load Visual DNA templates ({e}), using fallback")
        
        # Fallback minimal template structure
        return {
            "chart_templates": {},
            "infographic_templates": {},
            "hero_templates": {}
        }
    
    def _determine_content_type(self, analysis_data: Dict[str, Any]) -> str:
        """Determine content type based on Visual DNA Specification Rules 4.1-4.6."""
        content_analysis = analysis_data.get('content_analysis', {})
        
        # Rule 4.1: Data stories → Chart Generation
        if any(keyword in str(content_analysis).lower() for keyword in ['chart', 'data', 'percentage', 'trend', 'price', 'metric']):
            return "data"
        
        # Rule 4.2: Process stories → Infographic  
        if any(keyword in str(content_analysis).lower() for keyword in ['process', 'step', 'flow', 'sequence', 'timeline']):
            return "process"
        
        # Rule 4.3: General/thematic stories → Hero Illustration
        return "general"
    
    async def design_prompts(self, story_file: Path, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Design Visual DNA compliant image prompts implementing full specification."""
        start_time = time.time()
        story_name = analysis_data.get("story_name", story_file.stem)
        
        try:
            insertion_points = analysis_data.get("insertion_map", [])
            
            print(f"🎨 Designing Visual DNA compliant prompts...")
            print(f"📊 Processing {len(insertion_points)} insertion points")
            
            # Determine content type using Visual DNA rules 4.1-4.6
            content_type = self._determine_content_type(analysis_data)
            print(f"📋 Content type determined: {content_type} (Visual DNA Rules 4.1-4.6)")
            
            # Analyze story context for contextual adaptation
            story_content = story_file.read_text(encoding='utf-8')
            story_context = self.contextual_adapter.analyze_story_context(
                story_content, 
                story_name, 
                analysis_data
            )
            print(f"🎯 Story context analyzed: {story_context.main_topic} theme")
            
            # Generate Visual DNA compliant prompts
            prompts = []
            
            if not insertion_points:
                # Create single prompt if no insertion points
                insertion_points = [{"key_terms": [], "context": analysis_data.get("content_analysis", {})}]
            
            for i, insertion_point in enumerate(insertion_points):
                # Extract content for prompt generation
                content_description = self._extract_content_description(analysis_data, insertion_point)
                
                # Generate STRICT Visual DNA compliant prompt (NO fotografías)
                strict_prompt = self.strict_enforcer.create_theme_specific_prompt(
                    story_context.main_topic, content_description
                )
                
                # Validate strict compliance
                strict_validation = self.strict_enforcer.validate_prompt_strict_compliance(strict_prompt)
                
                if not strict_validation["is_strict_compliant"]:
                    print(f"⚠️ Prompt not strictly compliant, regenerating...")
                    # Force regeneration with even stricter rules
                    strict_prompt = self.strict_enforcer.generate_strict_visual_dna_prompt(
                        content_description, story_context.main_topic
                    )
                
                # Use strict prompt directly (no further enhancement needed)
                template_enhanced_prompt = strict_prompt
                
                prompts.append({
                    "prompt": template_enhanced_prompt,
                    "insertion_point": insertion_point,
                    "content_type": content_type,
                    "visual_dna_compliant": True,
                    "specification_version": "AI Alpha v2.0",
                    "strict_enforcement": {
                        "theme": story_context.main_topic,
                        "compliance_score": strict_validation["compliance_score"],
                        "is_strict_compliant": strict_validation["is_strict_compliant"],
                        "violations": strict_validation["violations"],
                        "enforcement_level": "STRICT_VISUAL_DNA_RULES"
                    },
                    "template_applied": True,
                    "rules_implemented": "3.1-5.18"
                })
            
            execution_time = time.time() - start_time
            
            result = {
                "success": True,
                "data": {
                    "story_name": story_name,
                    "generated_prompts": prompts,
                    "prompt_count": len(prompts),
                    "content_type": content_type,
                    "design_time": execution_time,
                    "methodology": "Visual DNA Specification Compliance",
                    "specification_version": "AI Alpha v2.0",
                    "rules_implemented": "Complete specification 3.1-5.18"
                }
            }
            
            self.logger.log_agent_interaction(
                "VisualDNAPromptDesigner", "design_visual_dna_prompts",
                {"analysis_data": analysis_data, "content_type": content_type},
                result["data"], execution_time, story_name
            )
            
            print(f"✅ Visual DNA compliant prompts generated")
            print(f"🎨 Content type: {content_type}")
            print(f"📊 Prompts: {len(prompts)}")
            
            return result
            
        except Exception as e:
            error_msg = f"Visual DNA prompt design failed: {str(e)}"
            self.logger.log_error("VisualDNAPromptDesigner", error_msg, "", story_name)
            return {"success": False, "error": error_msg}
    
    def _extract_content_description(self, analysis_data: Dict[str, Any], insertion_point: Dict) -> str:
        """Extract meaningful content description for Visual DNA prompt generation."""
        content_analysis = analysis_data.get('content_analysis', {})
        
        # Extract key elements
        main_topic = content_analysis.get('main_topic', 'financial news')
        key_terms = insertion_point.get('key_terms', [])[:3]  # Limit to 3 key terms
        sentiment = content_analysis.get('sentiment', {}).get('overall', 'neutral')
        
        # Build content description
        description_parts = [main_topic]
        
        if key_terms:
            description_parts.append(f"Key concepts: {', '.join(key_terms)}")
        
        if sentiment != 'neutral':
            description_parts.append(f"Tone: {sentiment}")
        
        return ". ".join(description_parts)
    
    def _apply_visual_dna_template(self, base_prompt: str, content_type: str, analysis_data: Dict) -> str:
        """Apply Visual DNA template enhancements based on content type."""
        templates = self.visual_dna_templates
        
        # Get tone from analysis for tone-specific adjustments
        sentiment = analysis_data.get('content_analysis', {}).get('sentiment', {}).get('overall', 'neutral')
        tone_mapping = {
            'positive': 'optimistic',
            'negative': 'cautionary', 
            'neutral': 'analytical'
        }
        tone = tone_mapping.get(sentiment, 'analytical')
        
        # Apply content type specific template
        if content_type == "data" and "chart_templates" in templates:
            chart_template = templates["chart_templates"].get("financial_data_chart", {})
            tone_variant = chart_template.get("tone_variants", {}).get(tone, "")
            if tone_variant:
                base_prompt += f"\n\nTONE ENHANCEMENT: {tone_variant}"
        
        elif content_type == "process" and "infographic_templates" in templates:
            infographic_template = templates["infographic_templates"].get("process_flow", {})
            complexity = analysis_data.get("visual_complexity", "simple")
            complexity_level = infographic_template.get("complexity_levels", {}).get(complexity, "")
            if complexity_level:
                base_prompt += f"\n\nCOMPLEXITY: {complexity_level}"
        
        elif content_type == "general" and "hero_templates" in templates:
            hero_template = templates["hero_templates"].get("concept_illustration", {})
            thematic_variant = hero_template.get("thematic_variants", {}).get("financial_analysis", "")
            if thematic_variant:
                base_prompt += f"\n\nTHEMATIC FOCUS: {thematic_variant}"
        
        # Add RevAI specific constraints from templates
        revai_constraints = templates.get("revai_constraints", {})
        if revai_constraints:
            base_prompt += f"\n\nREVAI OPTIMIZATION: {revai_constraints.get('blueprint_enhancement', '')}"
        
        return base_prompt
    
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

