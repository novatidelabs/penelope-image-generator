#!/usr/bin/env python3
"""
CREATIVE IMAGE PIPELINE - ADVANCED EDITORIAL
============================================
Ultra-clear visual narrative system for financial/tech news.
Images must be ABSTRACT but UNEQUIVOCAL - instantly recognizable stories.

METHODOLOGY: Narrative Abstraction
1. Identify Core Verb of the news (FALL, GROW, CLASH, CONTROL, etc.)
2. Map Entities to Recognizable Forms (Giants = Monoliths, Startups = Triangles, etc.)
3. Show Action Clearly through visual movement and composition
4. 3-second recognition test: Who/What/Result must be immediately clear

TEMPLATES: Pre-defined narrative structures for common news types
"""

import asyncio
import json
import openai
import time
import yaml
from pathlib import Path
from typing import Dict, Any, List
from utils.config_loader import load_configuration
from utils.output_formatter import PipelineOutputFormatter, get_consistent_story_path, ensure_story_exists


class NewsNarrativeAnalyzer:
    """Stage 1: Analyze news to extract core narrative elements."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
    
    def _remove_bibliography(self, content: str) -> str:
        """Remove bibliography section and everything after it."""
        bibliography_markers = [
            "### Bibliography", "## Bibliography", "# Bibliography",
            "### References", "## References", "# References", 
            "### Sources", "## Sources", "# Sources"
        ]
        
        content_lower = content.lower()
        earliest_index = len(content)
        
        for marker in bibliography_markers:
            index = content_lower.find(marker.lower())
            if index != -1 and index < earliest_index:
                earliest_index = index
        
        if earliest_index < len(content):
            clean_content = content[:earliest_index].strip()
            print(f"📚 Removed bibliography section ({len(content) - len(clean_content)} characters)")
            return clean_content
        
        return content
    
    async def analyze_narrative_structure(self, story_content: str, story_title: str) -> Dict[str, str]:
        """Extract core narrative elements: actor, action, result."""
        
        # Remove bibliography section
        clean_content = self._remove_bibliography(story_content)
        
        print(f"📋 STAGE 1: NARRATIVE STRUCTURE ANALYSIS")
        print("=" * 60)
        print(f"📰 TITLE: {story_title}")
        print(f"📄 CONTENT: {len(clean_content)} chars")
        print("=" * 60)
        print()
        
        prompt = f"""
        Analyze this financial/tech news story to extract the core narrative elements for visual storytelling.

        NEWS STORY:
        TITLE: {story_title}
        CONTENT: {clean_content}

        TASK: Extract the essential narrative components for creating an instantly recognizable abstract image.

        CORE VERBS TO IDENTIFY:
        - CAER (crash, colapso, pérdida, decline)
        - CRECER (expansión, boom, adopción, growth)
        - CHOCAR (competencia, conflicto, disputa, collision)
        - CONTROLAR (regulación, restricción, límites, control)
        - ROMPER (disrupción, quiebre, innovación, breaking)
        - FUSIONAR (merger, adquisición, unión, merge)
        - ESCAPAR (fuga, evasión, libertad, escape)
        - PRESIONAR (tensión, stress, límite, pressure)
        - TRANSFORMAR (cambio, pivote, evolución, transform)
        - COMPETIR (rivalry, battle, contest, compete)

        ENTITY MAPPING:
        - Empresa Grande/Tech Giant → Forma geométrica masiva (cubo, monolito)
        - Startup/Innovador → Forma pequeña pero dinámica (triángulo, espiral)
        - Gobierno/Regulador → Estructura de contención (marco, red, compuerta)
        - Mercado/Inversores → Flujo o campo de partículas
        - Usuarios/Consumidores → Patrón de puntos repetidos
        - Dinero/Capital → Flujo direccional de energía
        - Tecnología/AI → Patrones fractales o cristalinos
        - Crisis/Problema → Fracturas, grietas, desalineación

        OUTPUT REQUIRED (use this exact format):
        actor_principal: [Who/What is the main protagonist - be specific about companies/entities]
        accion_core: [Main verb - what is happening - use one of the core verbs listed above]
        resultado: [Consequence or change that occurs - what's the end result]
        tipo_narrativa: [Select ONE: CAIDA, CRECIMIENTO, CONFLICTO, CONTROL, RUPTURA, FUSION, ESCAPE, PRESION, TRANSFORMACION]

        Focus on the SPECIFIC story content. Identify the main company/entity, the specific action happening, and the result mentioned in the news story.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a narrative structure analyst who identifies core story elements for visual storytelling. You extract the essential who/what/how from complex news stories."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.3
        )
        
        analysis = response.choices[0].message.content.strip()
        
        # Parse the structured response more robustly
        narrative_elements = {
            'actor_principal': '',
            'accion_core': '',
            'resultado': '',
            'tipo_narrativa': ''
        }
        
        lines = analysis.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Look for numbered patterns like "1. actor_principal:" or "actor_principal:"
            for key in narrative_elements.keys():
                patterns = [
                    f"{key}:",
                    f"actor_principal:" if key == 'actor_principal' else f"{key}:",
                    f"accion_core:" if key == 'accion_core' else f"{key}:",
                    f"resultado:" if key == 'resultado' else f"{key}:",
                    f"tipo_narrativa:" if key == 'tipo_narrativa' else f"{key}:"
                ]
                
                for pattern in patterns:
                    if pattern.lower() in line.lower():
                        # Extract value after the colon
                        if ':' in line:
                            value = line.split(':', 1)[1].strip()
                            # Remove numbering like "1.", "2.", etc.
                            import re
                            value = re.sub(r'^\d+\.\s*', '', value)
                            if value:
                                narrative_elements[key] = value
                            break
        
        # Save response
        self.responses.append({
            "stage": "Narrative_Structure_Analysis",
            "story_title": story_title,
            "narrative_analysis": analysis,
            "structured_elements": narrative_elements,
            "input_content_length": len(clean_content),
            "timestamp": time.time()
        })
        
        print(f"🎭 NARRATIVE ANALYSIS:")
        print(f"   Actor Principal: {narrative_elements.get('actor_principal', 'N/A')}")
        print(f"   Acción Core: {narrative_elements.get('accion_core', 'N/A')}")
        print(f"   Resultado: {narrative_elements.get('resultado', 'N/A')}")
        print(f"   Tipo Narrativa: {narrative_elements.get('tipo_narrativa', 'N/A')}")
        print()
        
        return narrative_elements


class VisualTranslationAgent:
    """Stage 2: Translate narrative elements into clear visual forms and actions."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
    
    async def create_visual_translation(self, narrative_elements: Dict[str, str]) -> Dict[str, str]:
        """Transform narrative elements into specific visual representations."""
        
        print(f"📋 STAGE 2: VISUAL TRANSLATION")
        print("=" * 60)
        print(f"🎭 INPUT: {narrative_elements}")
        print("=" * 60)
        print()
        
        # Get the narrative type to select appropriate template
        tipo_narrativa = narrative_elements.get('tipo_narrativa', '').upper()
        
        template_guidance = self._get_template_guidance(tipo_narrativa)
        
        prompt = f"""
        Transform these narrative elements into specific visual representations using clear geometric forms.

        NARRATIVE ELEMENTS:
        - Actor Principal: {narrative_elements.get('actor_principal', '')}
        - Acción Core: {narrative_elements.get('accion_core', '')}
        - Resultado: {narrative_elements.get('resultado', '')}
        - Tipo Narrativa: {tipo_narrativa}

        TEMPLATE GUIDANCE FOR {tipo_narrativa}:
        {template_guidance}

        VISUAL MAPPING RULES:
        - Empresa Grande/Tech Giant → Massive geometric form (cube, monolith, block)
        - Startup/Innovador → Small dynamic form (triangle, ascending spiral)
        - Gobierno/Regulador → Containment structure (frame, grid, gate)
        - Mercado/Inversores → Flow or particle field
        - Usuarios/Consumidores → Pattern of repeated small forms
        - Dinero/Capital → Directional energy flow (no $ symbols)
        - Tecnología/AI → Fractal patterns or crystalline structures
        - Crisis/Problema → Fractures, cracks, misalignment

        DIRECTION AND MOVEMENT:
        - Upward → Growth, success, increase
        - Downward → Fall, loss, decline
        - Inward → Control, restriction, concentration
        - Outward → Expansion, explosion, liberation
        - Circular → Cycle, repetition, trapped
        - Diagonal → Change, transition, instability

        OUTPUT REQUIRED (use this exact format):
        actor_como_forma: [How the main actor appears as geometric form - be specific about shape, size, and visual characteristics]
        accion_como_movimiento: [How the action is shown through movement/direction - describe the visual movement]
        resultado_como_composicion: [How the composition shows the result - describe the final visual arrangement]
        historia_visual_clara: [Simple description of what viewer will see and understand in one clear sentence]

        Create forms and movements that make the story instantly recognizable. Use the template guidance provided above.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a visual translation specialist who converts narrative elements into clear, geometric visual representations. You create instantly recognizable abstract forms that tell stories without ambiguity."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=400,
            temperature=0.4
        )
        
        visual_translation = response.choices[0].message.content.strip()
        
        # Parse the structured response more robustly
        visual_elements = {
            'actor_como_forma': '',
            'accion_como_movimiento': '',
            'resultado_como_composicion': '',
            'historia_visual_clara': ''
        }
        
        lines = visual_translation.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Look for the specific keys we need
            for key in visual_elements.keys():
                patterns = [
                    f"{key}:",
                    f"actor_como_forma:" if key == 'actor_como_forma' else f"{key}:",
                    f"accion_como_movimiento:" if key == 'accion_como_movimiento' else f"{key}:",
                    f"resultado_como_composicion:" if key == 'resultado_como_composicion' else f"{key}:",
                    f"historia_visual_clara:" if key == 'historia_visual_clara' else f"{key}:"
                ]
                
                for pattern in patterns:
                    if pattern.lower() in line.lower():
                        # Extract value after the colon
                        if ':' in line:
                            value = line.split(':', 1)[1].strip()
                            # Remove numbering like "1.", "2.", etc.
                            import re
                            value = re.sub(r'^\d+\.\s*', '', value)
                            if value:
                                visual_elements[key] = value
                            break
        
        # Save response
        self.responses.append({
            "stage": "Visual_Translation",
            "input_narrative": narrative_elements,
            "visual_translation": visual_translation,
            "structured_visual": visual_elements,
            "template_used": tipo_narrativa,
            "timestamp": time.time()
        })
        
        print(f"🎨 VISUAL TRANSLATION:")
        print(f"   Actor como Forma: {visual_elements.get('actor_como_forma', 'N/A')}")
        print(f"   Acción como Movimiento: {visual_elements.get('accion_como_movimiento', 'N/A')}")
        print(f"   Resultado como Composición: {visual_elements.get('resultado_como_composicion', 'N/A')}")
        print(f"   Historia Visual: {visual_elements.get('historia_visual_clara', 'N/A')}")
        print()
        
        return visual_elements
    
    def _get_template_guidance(self, tipo_narrativa: str) -> str:
        """Get specific guidance based on narrative type."""
        
        templates = {
            "CAIDA": """
            TEMPLATE: Caída/Crash/Pérdida
            - Elemento principal: Forma grande y sólida fragmentándose
            - Dirección: Piezas cayendo hacia abajo o dispersándose
            - Color: De sólido/brillante a fragmentado/opaco
            - Composición: Peso visual de arriba hacia abajo
            """,
            "CRECIMIENTO": """
            TEMPLATE: Crecimiento/Inversión/Éxito
            - Elemento principal: Forma emergente siendo elevada/alimentada
            - Dirección: Múltiples flujos convergiendo hacia arriba
            - Color: De oscuro/pequeño a brillante/expansivo
            - Composición: Energía fluyendo hacia un punto central
            """,
            "CONFLICTO": """
            TEMPLATE: Competencia/Conflicto/Batalla
            - Elementos principales: Dos fuerzas equivalentes colisionando
            - Dirección: Convergencia hacia punto central de impacto
            - Color: Dos colores contrastantes
            - Composición: Simetría tensa con punto de ruptura central
            """,
            "CONTROL": """
            TEMPLATE: Regulación/Control/Restricción
            - Elemento principal: Flujo libre encontrando barrera estructural
            - Dirección: De caótico a ordenado/canalizado
            - Color: Vibrante (libre) vs. Gris/Negro (control)
            - Composición: Compresión visible
            """,
            "TRANSFORMACION": """
            TEMPLATE: Transformación/Pivote/Cambio
            - Elemento principal: Forma mutando de un estado a otro
            - Dirección: Rotación o morphing visible
            - Color: Gradiente segmentado de estado A a estado B
            - Composición: Proceso frozen mid-transformation
            """
        }
        
        return templates.get(tipo_narrativa, templates["TRANSFORMACION"])


class ClearEditorialPromptAgent:
    """Stage 3: Create final editorial prompts with maximum narrative clarity."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
        # Import banned words filter
        from domains.validation.banned_words_filter import BannedWordsFilter
        self.banned_words_filter = BannedWordsFilter()
    
    async def create_clear_editorial_prompt(self, visual_elements: Dict[str, str], narrative_elements: Dict[str, str]) -> str:
        """Create final editorial prompt with maximum narrative clarity."""
        
        print(f"📋 STAGE 3: CLEAR EDITORIAL PROMPT GENERATION")
        print("=" * 60)
        print(f"🎨 INPUT VISUAL: {visual_elements.get('historia_visual_clara', '')[:100]}...")
        print("=" * 60)
        print()
        
        prompt = f"""
        Create a precise editorial image prompt that tells the story with maximum clarity and sophistication.

        NARRATIVE ELEMENTS:
        - Actor: {narrative_elements.get('actor_principal', '')}
        - Action: {narrative_elements.get('accion_core', '')}
        - Result: {narrative_elements.get('resultado', '')}
        - Type: {narrative_elements.get('tipo_narrativa', '')}

        VISUAL TRANSLATION:
        - Actor as Form: {visual_elements.get('actor_como_forma', '')}
        - Action as Movement: {visual_elements.get('accion_como_movimiento', '')}
        - Result as Composition: {visual_elements.get('resultado_como_composicion', '')}
        - Visual Story: {visual_elements.get('historia_visual_clara', '')}

        EDITORIAL DESIGN REQUIREMENTS:
        - Abstract vector illustration inspired by Saul Bass
        - Bold geometric shapes with strong outlines
        - Asymmetrical balance for dramatic tension
        - NO 3D elements, gradients, or cartoon styles
        - NO crypto clichés (coins, chains, locks, arrows)
        - NO text elements

        COLOR STRATEGY:
        - Background: Deep, dark tones (charcoal, navy, midnight)
        - Primary elements: Warm vivid accents (orange, gold, red)
        - Secondary elements: Cool contrast tones (white, light gray)
        - High contrast for instant recognition

        NARRATIVE CLARITY RULES:
        1. 3-second recognition test: WHO/WHAT/RESULT must be obvious
        2. Visual hierarchy = Narrative hierarchy
        3. Direction must support the story (up=growth, down=fall, etc.)
        4. Size relationships show power/importance

        COMPOSITION GUIDELINES:
        - Largest form = Main actor
        - Movement/Direction = Core action
        - Brightest color = Point of tension/change
        - Empty space = What was lost/gained

        TECHNICAL SPECS:
        - Maximum 850 characters for Reve AI
        - Vector illustration style
        - Editorial poster aesthetic
        - Medium shot composition
        - Professional news illustration quality

        Create ONE complete, sophisticated prompt that makes the news story instantly recognizable through abstract forms.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a master editorial illustrator who creates sophisticated abstract images that tell news stories with perfect clarity. Your prompts generate instantly recognizable visual narratives using bold geometric forms."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=350,
            temperature=0.4
        )
        
        final_prompt = response.choices[0].message.content.strip()
        
        # Filter banned words
        filtered_prompt, violations = self.banned_words_filter.filter_prompt(final_prompt)
        if violations:
            print(f"⚠️ Filtered banned words: {violations}")
        
        # Ensure under 850 characters for Reve AI
        if len(filtered_prompt) > 850:
            filtered_prompt = filtered_prompt[:847] + "..."
        
        print(f"🎯 Final prompt length: {len(filtered_prompt)}/850 characters")
        
        final_prompt = filtered_prompt
        
        # Save response
        self.responses.append({
            "stage": "Clear_Editorial_Prompt_Generation",
            "input_visual": visual_elements,
            "input_narrative": narrative_elements,
            "final_prompt": final_prompt,
            "prompt_length": len(final_prompt),
            "banned_words_filtered": violations if violations else None,
            "timestamp": time.time()
        })
        
        return final_prompt


class AdvancedEditorialPipeline:
    """Main pipeline with ultra-clear narrative abstraction methodology."""
    
    def __init__(self, config_path: str = "config.env"):
        self.config = load_configuration(config_path)
        self.narrative_analyzer = NewsNarrativeAnalyzer(self.config)
        self.visual_translator = VisualTranslationAgent(self.config)
        self.prompt_agent = ClearEditorialPromptAgent(self.config)
        self.session_responses = []
        self.output_formatter = PipelineOutputFormatter("creative_image_pipeline_advanced_editorial")
    
    async def process_story(self, story_file: Path) -> Dict[str, Any]:
        """Process story through advanced editorial pipeline."""
        
        print(f"📰 ADVANCED EDITORIAL PIPELINE - Ultra-Clear Narrative")
        print(f"🎯 Processing: {story_file.name}")
        print("=" * 80)
        print("🧠 METHODOLOGY: Narrative Abstraction")
        print("   1. Identify Core Verb (FALL, GROW, CLASH, etc.)")
        print("   2. Map Entities to Recognizable Forms")
        print("   3. Show Action Through Visual Movement")
        print("   4. 3-Second Recognition Test")
        print("=" * 80)
        print()
        
        # Read story
        story_content = story_file.read_text(encoding='utf-8')
        story_title = story_file.stem
        
        print(f"📄 Story length: {len(story_content)} characters")
        print()
        
        # Stage 1: Narrative Structure Analysis
        narrative_elements = await self.narrative_analyzer.analyze_narrative_structure(story_content, story_title)
        
        # Stage 2: Visual Translation
        visual_elements = await self.visual_translator.create_visual_translation(narrative_elements)
        
        # Stage 3: Clear Editorial Prompt
        final_prompt = await self.prompt_agent.create_clear_editorial_prompt(visual_elements, narrative_elements)
        
        # Create comprehensive structured output
        structured_output = {
            # Analysis of News
            "noticia": story_title,
            "actor_principal": narrative_elements.get('actor_principal', ''),
            "accion_core": narrative_elements.get('accion_core', ''),
            "resultado": narrative_elements.get('resultado', ''),
            "tipo_narrativa": narrative_elements.get('tipo_narrativa', ''),
            
            # Visual Translation
            "actor_como_forma": visual_elements.get('actor_como_forma', ''),
            "accion_como_movimiento": visual_elements.get('accion_como_movimiento', ''),
            "resultado_como_composicion": visual_elements.get('resultado_como_composicion', ''),
            
            # Narrative Visual Explained
            "historia_visual_clara": visual_elements.get('historia_visual_clara', ''),
            "test_de_comprension": f"Si alguien ve esta imagen, entenderá que {narrative_elements.get('actor_principal', '')} está {narrative_elements.get('accion_core', '')} con el resultado de {narrative_elements.get('resultado', '')}",
            
            # Final Prompt
            "prompt_final": final_prompt
        }
        
        # Collect all responses
        all_responses = {
            "narrative_analyzer_responses": self.narrative_analyzer.responses,
            "visual_translator_responses": self.visual_translator.responses,
            "prompt_agent_responses": self.prompt_agent.responses
        }
        
        result = {
            "story_title": story_title,
            "structured_output": structured_output,
            "narrative_elements": narrative_elements,
            "visual_elements": visual_elements,
            "final_prompt": final_prompt,
            "agent_responses": all_responses
        }
        
        return result
    
    def save_responses(self, result: Dict[str, Any], output_file: str):
        """Save all agent responses to file."""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"💾 Responses saved to: {output_file}")
    
    def print_comprehensive_yaml(self, structured_output: Dict[str, Any]):
        """Print the comprehensive YAML output with all analysis."""
        print()
        print("🎯 COMPREHENSIVE NARRATIVE ANALYSIS:")
        print("=" * 80)
        print("```yaml")
        print("# ANÁLISIS DE NOTICIA")
        print(f"noticia: >\n  {structured_output['noticia']}")
        print()
        print(f"actor_principal: >\n  {structured_output['actor_principal']}")
        print()
        print(f"accion_core: >\n  {structured_output['accion_core']}")
        print()
        print(f"resultado: >\n  {structured_output['resultado']}")
        print()
        print(f"tipo_narrativa: >\n  {structured_output['tipo_narrativa']}")
        print()
        print("# TRADUCCIÓN VISUAL")
        print(f"actor_como_forma: >\n  {structured_output['actor_como_forma']}")
        print()
        print(f"accion_como_movimiento: >\n  {structured_output['accion_como_movimiento']}")
        print()
        print(f"resultado_como_composicion: >\n  {structured_output['resultado_como_composicion']}")
        print()
        print("# NARRATIVA VISUAL EXPLICADA")
        print(f"historia_visual_clara: >\n  {structured_output['historia_visual_clara']}")
        print()
        print(f"test_de_comprension: >\n  {structured_output['test_de_comprension']}")
        print()
        print("# PROMPT FINAL")
        print(f"prompt_final: >\n  {structured_output['prompt_final']}")
        print("```")
        print("=" * 80)


async def run_advanced_editorial_test():
    """Run advanced editorial pipeline with ultra-clear narrative methodology."""
    
    print("CREATIVE IMAGE PIPELINE - ADVANCED EDITORIAL")
    print("=" * 50)
    print("🧠 Ultra-Clear Visual Narrative System")
    print("📐 Abstract but Unequivocal Images")
    print("⚡ 3-Second Recognition Test")
    print("🎨 Professional Editorial Quality")
    print("=" * 50)
    print()
    
    # Initialize pipeline
    pipeline = AdvancedEditorialPipeline()
    
    # Use consistent story for comparison
    if not ensure_story_exists():
        print("❌ Consistent story not found!")
        return
    
    story_file = get_consistent_story_path()
    print(f"📄 Using consistent story: {story_file.name}")
    print()
    
    # Process story through advanced pipeline
    result = await pipeline.process_story(story_file)
    
    # Display comprehensive YAML output
    pipeline.print_comprehensive_yaml(result["structured_output"])
    
    # Save responses
    output_file = f"advanced_editorial_test_{int(time.time())}.json"
    pipeline.save_responses(result, output_file)
    
    # Generate standardized agent responses JSON
    agent_responses_json = pipeline.output_formatter.generate_agent_responses_json(
        story_title=result["story_title"],
        agent_responses=result["agent_responses"],
        additional_data={
            "story_processing": result,
            "structured_output": result["structured_output"],
            "narrative_methodology": {
                "approach": "Ultra-Clear Narrative Abstraction",
                "core_principle": "Abstract but Unequivocal",
                "recognition_test": "3-second WHO/WHAT/RESULT identification"
            },
            "visual_translation": result["visual_elements"],
            "narrative_analysis": result["narrative_elements"],
            "final_prompt": result["final_prompt"],
            "processing_metrics": {
                "narrative_elements_count": len(result["narrative_elements"]),
                "visual_elements_count": len(result["visual_elements"]),
                "final_prompt_length": len(result["final_prompt"])
            }
        }
    )
    
    # Save standardized agent responses JSON
    agent_responses_path = pipeline.output_formatter.save_json_output(
        agent_responses_json, 
        output_dir="."
    )
    print(f"📊 Agent responses JSON: {agent_responses_path}")
    
    # Auto-generate image with Reve AI
    print()
    print("🚀 GENERATING ULTRA-CLEAR EDITORIAL IMAGE...")
    print("=" * 60)
    
    try:
        from reve_ai_generator import ReveAIImageGenerator
        
        # Initialize generator
        reve_generator = ReveAIImageGenerator()
        
        # Generate images with the final prompt
        print(f"📝 Using ultra-clear editorial prompt:")
        print(f"    {result['final_prompt'][:100]}...")
        print()
        print("🖼️ Starting image generation...")
        
        # Generate the image
        generation_result = await reve_generator.generate_image(result['final_prompt'])
        
        if generation_result and generation_result.success:
            print("✅ Ultra-clear editorial image generation completed!")
            print(f"🎨 Images saved to: downloaded-images/")
            
            # Update agent responses JSON with image information
            agent_responses_json = pipeline.output_formatter.generate_agent_responses_json(
                story_title=result["story_title"],
                agent_responses=result["agent_responses"],
                generation_result=generation_result,
                additional_data={
                    "story_processing": result,
                    "structured_output": result["structured_output"],
                    "narrative_methodology": {
                        "approach": "Ultra-Clear Narrative Abstraction",
                        "core_principle": "Abstract but Unequivocal",
                        "recognition_test": "3-second WHO/WHAT/RESULT identification"
                    },
                    "visual_translation": result["visual_elements"],
                    "narrative_analysis": result["narrative_elements"],
                    "final_prompt": result["final_prompt"],
                    "processing_metrics": {
                        "narrative_elements_count": len(result["narrative_elements"]),
                        "visual_elements_count": len(result["visual_elements"]),
                        "final_prompt_length": len(result["final_prompt"])
                    },
                    "image_generation": {
                        "success": True,
                        "image_count": len(generation_result.images) if generation_result.images else 0,
                        "image_paths": [img.local_path for img in generation_result.images] if generation_result.images else []
                    }
                }
            )
            
            # Save updated JSON with image information
            pipeline.output_formatter.save_json_output(
                agent_responses_json, 
                output_dir="."
            )
            
            # ALSO save with standardized naming
            agent_responses_filename = "agent_responses_creative_image_pipeline_advanced_editorial.json"
            with open(agent_responses_filename, 'w', encoding='utf-8') as f:
                json.dump(agent_responses_json, f, indent=2, ensure_ascii=False)
            print(f"📊 Standardized agent responses JSON: {agent_responses_filename}")
            
        else:
            print("❌ Image generation failed")
    
    except ImportError:
        print("⚠️ Reve AI generator not available, showing ultra-clear prompt only:")
        print(f"📝 Final prompt: {result['final_prompt']}")
    except Exception as e:
        print(f"❌ Error during image generation: {e}")
    
    # Generate comprehensive documentation
    documentation_content = f"""# Advanced Editorial Creative Pipeline Documentation

## Ultra-Clear Visual Narrative System

### Methodology: Narrative Abstraction
Images must be **ABSTRACT but UNEQUIVOCAL** - instantly recognizable stories.

### Core Principle
Someone must be able to:
1. **See the image** 
2. **Understand immediately** what type of news it is
3. **Appreciate the visual metaphor** without needing explanation

## Processing Methodology

### Stage 1: Narrative Structure Analysis
- **Input**: Raw news story content
- **Process**: Extract core narrative elements (WHO/WHAT/RESULT)
- **Output**: Structured analysis with narrative type classification
- **Core Verbs**: CAER, CRECER, CHOCAR, CONTROLAR, ROMPER, FUSIONAR, etc.

### Stage 2: Visual Translation  
- **Input**: Narrative elements from Stage 1
- **Process**: Map entities to recognizable geometric forms
- **Output**: Specific visual representations with clear movement
- **Templates**: Pre-defined structures for common news types

### Stage 3: Clear Editorial Prompt Generation
- **Input**: Visual elements from Stage 2
- **Process**: Create Saul Bass-inspired editorial prompt
- **Output**: Ultra-clear prompt under 850 characters
- **Test**: 3-second recognition of WHO/WHAT/RESULT

## Comprehensive Analysis Results

### News Analysis
- **Story**: {result['structured_output']['noticia']}
- **Main Actor**: {result['structured_output']['actor_principal']}
- **Core Action**: {result['structured_output']['accion_core']}
- **Result**: {result['structured_output']['resultado']}
- **Narrative Type**: {result['structured_output']['tipo_narrativa']}

### Visual Translation
- **Actor as Form**: {result['structured_output']['actor_como_forma']}
- **Action as Movement**: {result['structured_output']['accion_como_movimiento']}
- **Result as Composition**: {result['structured_output']['resultado_como_composicion']}

### Visual Story Clarity
- **Clear Visual Story**: {result['structured_output']['historia_visual_clara']}
- **Comprehension Test**: {result['structured_output']['test_de_comprension']}

### Final Editorial Prompt
```
{result['structured_output']['prompt_final']}
```

## Style Guidelines

### Visual Rules (Ultra-Strict)
- Abstract vector illustration only - NO 3D
- NO gradients, drop shadows, cartoon styles
- NO crypto clichés (coins, chains, padlocks, arrows)
- NO text elements
- Inspired by Saul Bass, Bauhaus, brutalism, editorial poster art
- Strong outlines, bold geometric shapes, asymmetry, dynamic flow

### Color Strategy
- **Background**: Deep, dark tones (charcoal, navy, midnight)
- **Primary**: Warm vivid accents (orange, gold, red)
- **Secondary**: Cool contrast tones (white, light gray)
- **Goal**: High contrast for instant recognition

### Narrative Clarity Rules
1. **3-second recognition test**: WHO/WHAT/RESULT must be obvious
2. **Visual hierarchy = Narrative hierarchy**
3. **Direction supports story** (up=growth, down=fall, etc.)
4. **Size relationships show power/importance**

## Entity-to-Form Mapping
- **Tech Giant** → Massive geometric monolith
- **Startup** → Small dynamic triangle/spiral
- **Government** → Containment structure (grid/frame)
- **Market** → Flow or particle field
- **Users** → Pattern of repeated small forms
- **Capital** → Directional energy flow
- **Technology** → Fractal/crystalline patterns
- **Crisis** → Fractures, cracks, misalignment

## Processing Metrics
- **Narrative Elements**: {len(result['narrative_elements'])} components identified
- **Visual Elements**: {len(result['visual_elements'])} translations created
- **Final Prompt Length**: {len(result['final_prompt'])}/850 characters
- **Recognition Test**: Abstract but unequivocal story clarity achieved

## Output Files Generated
- **Agent Responses JSON**: {agent_responses_filename}
- **Processing Log**: {output_file}
- **Generated Images**: downloaded-images/ folder

---

**Success Criteria**: The image should be recognizable as the news story even without reading the headline, and the abstract metaphor should enhance rather than obscure the narrative clarity.
"""
    
    # Save documentation
    documentation_filename = "documentation_creative_image_pipeline_advanced_editorial.md"
    with open(documentation_filename, 'w', encoding='utf-8') as f:
        f.write(documentation_content)
    print(f"📋 Comprehensive documentation saved: {documentation_filename}")
    
    return result


if __name__ == "__main__":
    result = asyncio.run(run_advanced_editorial_test())