#!/usr/bin/env python3
"""
CREATIVE IMAGE PIPELINE - SAUL BASS RECALIBRATED
===============================================
Editorial vector illustrations with extreme simplicity and dramatic impact.

🚨 CRITICAL RECALIBRATION: 
- NO 3D elements, NO gradients, NO realistic lighting
- YES editorial vector style, YES Saul Bass aesthetic, YES dramatic simplicity

CORE PRINCIPLE: "1-1-1 RULE + EDITORIAL VECTOR"
- 1 elemento principal (80% peso visual)
- 1 acción clara (dramática y obvia)  
- 1 resultado visible (impacto directo)
- Estilo vectorial editorial puro
"""

import asyncio
import json
import openai
import time
from pathlib import Path
from typing import Dict, Any, List
from utils.config_loader import load_configuration
from utils.output_formatter import PipelineOutputFormatter, get_consistent_story_path, ensure_story_exists


class SimplifiedNarrativeAgent:
    """Stage 1: Extract simple narrative following 1-1-1 rule."""
    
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
    
    async def extract_simple_narrative(self, story_content: str, story_title: str) -> Dict[str, str]:
        """Extract simplified narrative following 1-1-1 rule."""
        
        clean_content = self._remove_bibliography(story_content)
        
        print(f"📋 STAGE 1: SIMPLIFIED NARRATIVE EXTRACTION")
        print("=" * 60)
        print(f"📰 TITLE: {story_title}")
        print(f"📄 CONTENT: {len(clean_content)} chars")
        print("🎯 RULE: 1 elemento + 1 acción + 1 resultado")
        print("=" * 60)
        print()
        
        prompt = f"""
        Extract the story essence using the 1-1-1 RULE for editorial vector illustration.

        NEWS STORY:
        TITLE: {story_title}
        CONTENT: {clean_content}

        CRITICAL RULES - NO EXCEPTIONS:
        
        1. SIMPLICIDAD EXTREMA - Regla del 1-1-1:
           - 1 elemento principal (80% del peso visual)
           - 1 acción clara (cayendo/rompiendo/creciendo/colisionando)
           - 1 resultado visible (fragmentado/elevado/contenido/transformado)

        2. PROHIBIDO ABSOLUTAMENTE:
           - Más de 3 elementos en la escena
           - Descripciones literales ("building representing company")
           - Múltiples acciones simultáneas
           - Narrativas complejas con subtramas

        3. OBLIGATORIO:
           - Metáforas visuales abstractas pero comprensibles
           - Una sola historia clara
           - Elementos geométricos simples
           - Acción dramática obvia

        VISUAL METAPHOR LIBRARY - USE ONLY THESE:
        Business Concepts → Abstract Geometric Forms:
        - Large Company → "Monolito geométrico" / "Cofre angular" / "Torre triangular"
        - Investment → "Flujo de partículas" / "Energía convergente" / "Rayos dorados"
        - Loss/Crisis → "Grietas expandiéndose" / "Fragmentación" / "Colapso estructural"
        - Growth → "Expansión radial" / "Espiral ascendente" / "Multiplicación celular"
        - Government → "Mano angular" / "Marco contenedor" / "Prensa geométrica"
        - Competition → "Colisión frontal" / "Fuerzas opuestas" / "Tensión bilateral"

        ACTION VOCABULARY - USE ONLY THESE:
        - "expandiéndose", "agrietándose", "fragmentándose"
        - "colisionando", "comprimiendo", "explotando"
        - "ascendiendo", "cayendo", "rotando"
        - "multiplicándose", "disolviéndose", "fusionándose"

        OUTPUT FORMAT (STRICT):
        elemento_principal: [UN solo elemento geométrico abstracto]
        accion_especifica: [UNA sola acción dramática]
        elementos_apoyo: [Máximo 1-2 elementos simples de apoyo]
        resultado_visual: [UN resultado claro y directo]

        EJEMPLOS CORRECTOS:
        elemento_principal: "Cofre geométrico inflándose"
        accion_especifica: "Agrietándose por presión interna"
        elementos_apoyo: "Líneas de fractura radiantes"
        resultado_visual: "Explosión inminente desde dentro"

        EJEMPLOS INCORRECTOS (NO HACER):
        ❌ "large geometric building representing Large Company positioned centrally"
        ❌ múltiples acciones: "swapping coins while government extends hand while..."
        ❌ elementos complejos: "small figures, geometric device, government hand, flowing coins..."

        Extract the essence with MAXIMUM simplicity and dramatic impact.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an editorial illustration specialist who extracts maximum narrative impact using minimal geometric elements. You follow the 1-1-1 rule strictly: 1 element, 1 action, 1 result. You create abstract metaphors, not literal representations."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200,
            temperature=0.2
        )
        
        analysis = response.choices[0].message.content.strip()
        
        # Parse the response
        narrative_elements = {
            'elemento_principal': '',
            'accion_especifica': '',
            'elementos_apoyo': '',
            'resultado_visual': ''
        }
        
        lines = analysis.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            for key in narrative_elements.keys():
                if f"{key}:" in line.lower():
                    if ':' in line:
                        value = line.split(':', 1)[1].strip()
                        # Clean up quotes and extra formatting
                        value = value.replace('"', '').replace("'", '').strip()
                        narrative_elements[key] = value
                        break
        
        # Save response
        self.responses.append({
            "stage": "Simplified_Narrative_Extraction",
            "story_title": story_title,
            "analysis": analysis,
            "narrative_elements": narrative_elements,
            "input_content_length": len(clean_content),
            "rule_applied": "1-1-1 Rule: 1 elemento + 1 acción + 1 resultado",
            "timestamp": time.time()
        })
        
        print(f"🎯 SIMPLIFIED NARRATIVE (1-1-1):")
        print(f"   Elemento Principal: {narrative_elements.get('elemento_principal', 'N/A')}")
        print(f"   Acción Específica: {narrative_elements.get('accion_especifica', 'N/A')}")
        print(f"   Elementos Apoyo: {narrative_elements.get('elementos_apoyo', 'N/A')}")
        print(f"   Resultado Visual: {narrative_elements.get('resultado_visual', 'N/A')}")
        print()
        
        return narrative_elements


class EditorialVectorPromptAgent:
    """Stage 2: Generate editorial vector prompts in Saul Bass style."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
        # Import banned words filter
        from domains.validation.banned_words_filter import BannedWordsFilter
        self.banned_words_filter = BannedWordsFilter()
    
    def validate_prompt(self, prompt: str) -> Dict[str, bool]:
        """Validate prompt against Saul Bass editorial requirements."""
        
        # MUST HAVE elements
        must_have_checks = {
            "vector_illustration": any(term in prompt.lower() for term in ["vector illustration", "editorial vector"]),
            "editorial_style": any(style in prompt.lower() for style in ["saul bass", "constructivist", "bauhaus"]),
            "flat_specification": "flat" in prompt.lower(),
            "no_gradients": "no gradients" in prompt.lower(),
            "no_3d": "no 3d" in prompt.lower() or "no 3D" in prompt
        }
        
        # BANNED elements
        banned_checks = {
            "no_3d_rendered": "3d rendered" not in prompt.lower(),
            "no_smooth_gradients": "smooth gradient" not in prompt.lower(),
            "no_realistic": "realistic" not in prompt.lower(),
            "no_photorealistic": "photorealistic" not in prompt.lower(),
            "no_lighting_effects": "lighting effects" not in prompt.lower()
        }
        
        # LIMITS
        word_count = len(prompt.split())
        limit_checks = {
            "word_limit": word_count <= 50,
            "reasonable_length": len(prompt) <= 400
        }
        
        all_validations = {**must_have_checks, **banned_checks, **limit_checks}
        
        return all_validations
    
    async def create_editorial_prompt(self, narrative_elements: Dict[str, str]) -> str:
        """Create editorial vector prompt following Saul Bass aesthetic."""
        
        print(f"📋 STAGE 2: EDITORIAL VECTOR PROMPT GENERATION")
        print("=" * 60)
        print(f"🎯 INPUT: {narrative_elements}")
        print("🎨 TARGET: Saul Bass editorial vector style")
        print("=" * 60)
        print()
        
        prompt = f"""
        Create an editorial vector illustration prompt in Saul Bass style.

        SIMPLIFIED NARRATIVE ELEMENTS:
        - Elemento Principal: {narrative_elements.get('elemento_principal', '')}
        - Acción Específica: {narrative_elements.get('accion_especifica', '')}
        - Elementos Apoyo: {narrative_elements.get('elementos_apoyo', '')}
        - Resultado Visual: {narrative_elements.get('resultado_visual', '')}

        MANDATORY TEMPLATE STRUCTURE:
        Editorial vector illustration in [STYLE] style showing [ELEMENTO] [ACCIÓN],
        [COMPOSICIÓN], [COLORES] against [FONDO] background,
        bold geometric outlines, flat shapes, no gradients, no 3D effects

        VOCABULARIO OBLIGATORIO (MUST INCLUDE):
        - "Editorial vector illustration"
        - "Saul Bass style" OR "constructivist style" OR "Bauhaus style"
        - "bold outlines" OR "sharp geometric outlines"
        - "flat geometric shapes"
        - "no gradients, no 3D"
        - "against [black/dark navy/charcoal] background"

        VOCABULARIO PROHIBIDO (NEVER USE):
        - "3D rendered"
        - "smooth gradients"
        - "realistic" / "photorealistic"
        - "digital art illustration"
        - "contemporary fintech visualization"
        - "lighting effects"

        COLOR PALETTE OPTIONS (MAX 3 COLORS):
        - Orange + Black background
        - Red + Dark blue background  
        - Yellow + Charcoal background
        - White + Red + Black background

        COMPOSITION OPTIONS:
        - "asymmetrical composition"
        - "diagonal composition tilted left/right"
        - "centered dramatic tension"
        - "off-center balance"

        STYLE REQUIREMENTS:
        - Maximum 50 words total
        - Only flat geometric shapes
        - Bold outlines mandatory
        - No realistic elements

        EXAMPLE CORRECT OUTPUTS:
        "Editorial vector illustration in Saul Bass style showing geometric vault expanding with angular cracks spreading from center, asymmetrical composition, orange glow through cracks against black background, bold outlines, flat geometric shapes, no gradients, no 3D effects"

        "Editorial vector illustration in constructivist style showing triangular monolith breaking into falling fragments, diagonal composition tilted left, red-orange pieces against dark blue background, sharp geometric outlines, flat shapes only, no gradients, no 3D"

        OUTPUT REQUIRED:
        prompt_editorial_vectorial: [Complete editorial vector prompt following exact template]

        Create a dramatic, simplified editorial vector prompt with maximum visual impact.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a master of editorial vector illustration prompts in the style of Saul Bass. You create dramatic, simplified prompts that produce flat geometric illustrations with bold outlines and maximum visual impact. You NEVER include 3D elements, gradients, or realistic details."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=150,
            temperature=0.1
        )
        
        prompt_response = response.choices[0].message.content.strip()
        
        # Extract the editorial prompt
        final_prompt = ""
        if "prompt_editorial_vectorial:" in prompt_response.lower():
            final_prompt = prompt_response.split(':', 1)[1].strip()
        else:
            final_prompt = prompt_response.strip()
        
        # Clean up the prompt
        final_prompt = final_prompt.replace('"', '').replace("'", '').strip()
        
        # Validate against Saul Bass requirements
        validations = self.validate_prompt(final_prompt)
        
        print(f"🔍 SAUL BASS VALIDATION:")
        for check, passed in validations.items():
            status = "✅" if passed else "❌"
            print(f"    {check}: {status}")
        
        # If critical validations fail, apply corrections
        if not validations.get("vector_illustration", False):
            final_prompt = "Editorial vector illustration " + final_prompt
        
        if not validations.get("no_3d", False):
            final_prompt = final_prompt.replace("3D rendered", "").replace("3d rendered", "")
            if "no 3D" not in final_prompt:
                final_prompt += ", no 3D effects"
        
        if not validations.get("no_gradients", False):
            final_prompt = final_prompt.replace("smooth gradients", "").replace("gradients", "")
            if "no gradients" not in final_prompt:
                final_prompt += ", no gradients"
        
        # Filter banned words
        filtered_prompt, violations = self.banned_words_filter.filter_prompt(final_prompt)
        if violations:
            print(f"⚠️ Filtered banned words: {violations}")
        
        # Ensure under 850 characters for Reve AI
        if len(filtered_prompt) > 850:
            filtered_prompt = filtered_prompt[:847] + "..."
        
        print(f"🎯 Final prompt length: {len(filtered_prompt)}/850 characters")
        print(f"📝 Word count: {len(filtered_prompt.split())}/50 words")
        
        final_prompt = filtered_prompt
        
        # Re-validate final prompt
        final_validations = self.validate_prompt(final_prompt)
        
        # Save response
        self.responses.append({
            "stage": "Editorial_Vector_Prompt_Generation",
            "input_narrative": narrative_elements,
            "prompt_response": prompt_response,
            "prompt_editorial_vectorial": final_prompt,
            "prompt_length": len(final_prompt),
            "word_count": len(final_prompt.split()),
            "saul_bass_validations": validations,
            "final_validations": final_validations,
            "banned_words_filtered": violations if violations else None,
            "timestamp": time.time()
        })
        
        return final_prompt


class SaulBassRecalibratedPipeline:
    """Main pipeline for editorial vector illustrations in Saul Bass style."""
    
    def __init__(self, config_path: str = "config.env"):
        self.config = load_configuration(config_path)
        self.narrative_agent = SimplifiedNarrativeAgent(self.config)
        self.prompt_agent = EditorialVectorPromptAgent(self.config)
        self.session_responses = []
        self.output_formatter = PipelineOutputFormatter("creative_image_pipeline_saul_bass_recalibrated")
    
    async def process_story(self, story_file: Path) -> Dict[str, Any]:
        """Process story through Saul Bass recalibrated pipeline."""
        
        print(f"📰 SAUL BASS RECALIBRATED PIPELINE")
        print(f"🎯 Processing: {story_file.name}")
        print("=" * 80)
        print("🚨 CRITICAL RECALIBRATION APPLIED:")
        print("   ❌ NO 3D elements, NO gradients, NO realistic lighting")
        print("   ✅ YES editorial vector style, YES Saul Bass aesthetic")
        print("   🎯 1-1-1 RULE: 1 elemento + 1 acción + 1 resultado")
        print("=" * 80)
        print()
        
        # Read story
        story_content = story_file.read_text(encoding='utf-8')
        story_title = story_file.stem
        
        print(f"📄 Story length: {len(story_content)} characters")
        print()
        
        # Stage 1: Extract Simplified Narrative (1-1-1 Rule)
        narrative_elements = await self.narrative_agent.extract_simple_narrative(story_content, story_title)
        
        # Stage 2: Generate Editorial Vector Prompt
        final_prompt = await self.prompt_agent.create_editorial_prompt(narrative_elements)
        
        # Create structured output following Saul Bass format
        structured_output = {
            # Simplified Narrative Analysis (1-1-1)
            "noticia": story_title,
            "elemento_principal": narrative_elements.get('elemento_principal', ''),
            "accion_especifica": narrative_elements.get('accion_especifica', ''),
            "elementos_apoyo": narrative_elements.get('elementos_apoyo', ''),
            "resultado_visual": narrative_elements.get('resultado_visual', ''),
            
            # Editorial Vector Prompt
            "prompt_editorial_vectorial": final_prompt,
            
            # Saul Bass Validation
            "validacion_saul_bass": self.prompt_agent.validate_prompt(final_prompt)
        }
        
        # Collect all responses
        all_responses = {
            "narrative_agent_responses": self.narrative_agent.responses,
            "prompt_agent_responses": self.prompt_agent.responses
        }
        
        result = {
            "story_title": story_title,
            "structured_output": structured_output,
            "narrative_elements": narrative_elements,
            "final_prompt": final_prompt,
            "agent_responses": all_responses
        }
        
        return result
    
    def save_responses(self, result: Dict[str, Any], output_file: str):
        """Save all agent responses to file."""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"💾 Responses saved to: {output_file}")
    
    def print_saul_bass_yaml(self, structured_output: Dict[str, Any]):
        """Print the Saul Bass editorial YAML output."""
        print()
        print("🎯 SAUL BASS EDITORIAL OUTPUT:")
        print("=" * 80)
        print("```yaml")
        print("# ANÁLISIS NARRATIVO SIMPLIFICADO (1-1-1)")
        print(f"noticia: >\n  {structured_output['noticia']}")
        print()
        print(f"elemento_principal: >\n  {structured_output['elemento_principal']}")
        print()
        print(f"accion_especifica: >\n  {structured_output['accion_especifica']}")
        print()
        print(f"elementos_apoyo: >\n  {structured_output['elementos_apoyo']}")
        print()
        print(f"resultado_visual: >\n  {structured_output['resultado_visual']}")
        print()
        print("# PROMPT EDITORIAL VECTORIAL")
        print(f"prompt_editorial_vectorial: >\n  {structured_output['prompt_editorial_vectorial']}")
        print()
        print("# VALIDACIÓN SAUL BASS")
        validation = structured_output['validacion_saul_bass']
        for check, passed in validation.items():
            status = "✅" if passed else "❌"
            print(f"{check}: {status}")
        print("```")
        print("=" * 80)


async def run_saul_bass_recalibration_test():
    """Run Saul Bass recalibrated pipeline test."""
    
    print("CREATIVE IMAGE PIPELINE - SAUL BASS RECALIBRATED")
    print("=" * 50)
    print("🚨 CRITICAL RECALIBRATION")
    print("🎨 Editorial Vector Illustrations Only")
    print("📐 1-1-1 Rule: Maximum Simplicity, Maximum Impact")
    print("🚫 ZERO 3D, ZERO Gradients, ZERO Realism")
    print("=" * 50)
    print()
    
    # Initialize pipeline
    pipeline = SaulBassRecalibratedPipeline()
    
    # Use consistent story for comparison
    if not ensure_story_exists():
        print("❌ Consistent story not found!")
        return
    
    story_file = get_consistent_story_path()
    print(f"📄 Using consistent story: {story_file.name}")
    print()
    
    # Process story through Saul Bass recalibrated pipeline
    result = await pipeline.process_story(story_file)
    
    # Display Saul Bass editorial YAML output
    pipeline.print_saul_bass_yaml(result["structured_output"])
    
    # Save responses
    output_file = f"saul_bass_recalibration_test_{int(time.time())}.json"
    pipeline.save_responses(result, output_file)
    
    # Generate standardized agent responses JSON
    agent_responses_json = pipeline.output_formatter.generate_agent_responses_json(
        story_title=result["story_title"],
        agent_responses=result["agent_responses"],
        additional_data={
            "story_processing": result,
            "structured_output": result["structured_output"],
            "methodology": {
                "approach": "Saul Bass Recalibrated Editorial Vector",
                "core_principle": "1-1-1 Rule: 1 elemento + 1 acción + 1 resultado",
                "critical_correction": "NO 3D, NO gradients, YES editorial vector style"
            },
            "narrative_analysis": result["narrative_elements"],
            "final_prompt": result["final_prompt"],
            "processing_metrics": {
                "narrative_elements_count": len([v for v in result["narrative_elements"].values() if v]),
                "final_prompt_length": len(result["final_prompt"]),
                "word_count": len(result["final_prompt"].split()),
                "saul_bass_validations_passed": sum(result["structured_output"]["validacion_saul_bass"].values())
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
    print("🚀 GENERATING SAUL BASS EDITORIAL VECTOR IMAGE...")
    print("=" * 60)
    
    try:
        from reve_ai_generator import ReveAIImageGenerator
        
        # Initialize generator
        reve_generator = ReveAIImageGenerator()
        
        # Generate images with the editorial vector prompt
        print(f"📝 Using Saul Bass editorial prompt:")
        print(f"    {result['final_prompt'][:100]}...")
        print(f"🎯 Prompt length: {len(result['final_prompt'])} characters")
        print(f"📝 Word count: {len(result['final_prompt'].split())}/50 words")
        print()
        print("🎨 Saul Bass validations:")
        validation = result["structured_output"]["validacion_saul_bass"]
        for check, passed in validation.items():
            status = "✅" if passed else "❌"
            print(f"    {check}: {status}")
        print()
        print("🖼️ Starting editorial vector generation...")
        
        # Generate the image
        generation_result = await reve_generator.generate_image(result['final_prompt'])
        
        if generation_result and generation_result.success:
            print("✅ Saul Bass editorial vector generation completed!")
            print(f"🎨 Images saved to: downloaded-images/")
            
            # Update agent responses JSON with image information
            agent_responses_json = pipeline.output_formatter.generate_agent_responses_json(
                story_title=result["story_title"],
                agent_responses=result["agent_responses"],
                generation_result=generation_result,
                additional_data={
                    "story_processing": result,
                    "structured_output": result["structured_output"],
                    "methodology": {
                        "approach": "Saul Bass Recalibrated Editorial Vector",
                        "core_principle": "1-1-1 Rule: 1 elemento + 1 acción + 1 resultado",
                        "critical_correction": "NO 3D, NO gradients, YES editorial vector style"
                    },
                    "narrative_analysis": result["narrative_elements"],
                    "final_prompt": result["final_prompt"],
                    "processing_metrics": {
                        "narrative_elements_count": len([v for v in result["narrative_elements"].values() if v]),
                        "final_prompt_length": len(result["final_prompt"]),
                        "word_count": len(result["final_prompt"].split()),
                        "saul_bass_validations_passed": sum(result["structured_output"]["validacion_saul_bass"].values())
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
            agent_responses_filename = "agent_responses_creative_image_pipeline_saul_bass_recalibrated.json"
            with open(agent_responses_filename, 'w', encoding='utf-8') as f:
                json.dump(agent_responses_json, f, indent=2, ensure_ascii=False)
            print(f"📊 Standardized agent responses JSON: {agent_responses_filename}")
            
        else:
            print("❌ Image generation failed")
    
    except ImportError:
        print("⚠️ Reve AI generator not available, showing editorial prompt only:")
        print(f"📝 Final editorial vector prompt: {result['final_prompt']}")
    except Exception as e:
        print(f"❌ Error during image generation: {e}")
    
    # Generate comprehensive documentation
    documentation_content = f"""# Saul Bass Recalibrated Creative Pipeline Documentation

## 🚨 CRITICAL RECALIBRATION: Editorial Vector Only

### Problem Corrected
The system was generating **3D realistic illustrations** instead of **editorial vector art**.

**BEFORE (WRONG):**
- "3D rendered digital art style"
- "smooth gradients"
- "realistic lighting effects"
- Complex multi-element scenes

**AFTER (CORRECT):**
- "Editorial vector illustration in Saul Bass style"
- "flat geometric shapes, no gradients, no 3D"
- "bold outlines"
- Simplified 1-1-1 rule applied

### Core Principle: "1-1-1 RULE + EDITORIAL VECTOR"
- **1 elemento principal** (80% peso visual)
- **1 acción clara** (dramática y obvia)
- **1 resultado visible** (impacto directo)
- **Editorial vector style** mandatory

## Processing Results

### Simplified Narrative Analysis (1-1-1)
- **Story**: {result['structured_output']['noticia']}
- **Elemento Principal**: {result['structured_output']['elemento_principal']}
- **Acción Específica**: {result['structured_output']['accion_especifica']}
- **Elementos Apoyo**: {result['structured_output']['elementos_apoyo']}
- **Resultado Visual**: {result['structured_output']['resultado_visual']}

### Final Editorial Vector Prompt
```
{result['structured_output']['prompt_editorial_vectorial']}
```

**Prompt Length**: {len(result['final_prompt'])}/850 characters
**Word Count**: {len(result['final_prompt'].split())}/50 words

## Saul Bass Validation Results
{chr(10).join([f"- **{check.replace('_', ' ').title()}**: {'✅ PASSED' if passed else '❌ FAILED'}" for check, passed in result['structured_output']['validacion_saul_bass'].items()])}

## Methodology Details

### Stage 1: Simplified Narrative Extraction (1-1-1 Rule)
- **Input**: Complex news story
- **Process**: Extract using 1-1-1 rule (1 elemento + 1 acción + 1 resultado)
- **Output**: Simplified narrative elements
- **Goal**: Maximum simplicity, maximum impact

**PROHIBITED:**
- ❌ Más de 3 elementos en la escena
- ❌ Descripciones literales ("building representing company")
- ❌ Múltiples acciones simultáneas
- ❌ Narrativas complejas con subtramas

**REQUIRED:**
- ✅ Metáforas visuales abstractas pero comprensibles
- ✅ Una sola historia clara
- ✅ Elementos geométricos simples
- ✅ Acción dramática obvia

### Stage 2: Editorial Vector Prompt Generation
- **Input**: Simplified narrative elements
- **Process**: Apply Saul Bass editorial template
- **Output**: Editorial vector prompt under 50 words
- **Goal**: Pure editorial vector style, no 3D/gradients

**MANDATORY TEMPLATE:**
```
Editorial vector illustration in [STYLE] style showing [ELEMENTO] [ACCIÓN],
[COMPOSICIÓN], [COLORES] against [FONDO] background,
bold geometric outlines, flat shapes, no gradients, no 3D effects
```

**VOCABULARIO OBLIGATORIO:**
- ✅ "Editorial vector illustration"
- ✅ "Saul Bass style" OR "constructivist style" OR "Bauhaus style"
- ✅ "bold outlines" OR "sharp geometric outlines"
- ✅ "flat geometric shapes"
- ✅ "no gradients, no 3D"
- ✅ "against [black/dark navy/charcoal] background"

**VOCABULARIO PROHIBIDO:**
- ❌ "3D rendered"
- ❌ "smooth gradients"
- ❌ "realistic" / "photorealistic"
- ❌ "digital art illustration"
- ❌ "contemporary fintech visualization"
- ❌ "lighting effects"

## Validation System
```python
def validate_prompt(prompt):
    # MUST HAVE
    must_have = [
        "vector illustration",
        ("Saul Bass" or "constructivist" or "Bauhaus"),
        "flat",
        "no gradients",
        "no 3D"
    ]
    
    # BANNED
    banned = [
        "3D rendered",
        "smooth gradient",
        "realistic",
        "photorealistic",
        "lighting effects"
    ]
    
    # LIMITS
    word_count <= 50
    return all_validations_pass
```

## Success Criteria
✅ **Editorial Style**: Pure vector illustration style
✅ **Simplicity**: 1-1-1 rule applied
✅ **Saul Bass Aesthetic**: Bold outlines, flat shapes
✅ **Zero Realism**: No 3D, no gradients, no realistic elements
✅ **Maximum Impact**: Dramatic simplicity

## Processing Metrics
- **Narrative Elements**: {len([v for v in result['narrative_elements'].values() if v])} components (simplified)
- **Final Prompt Length**: {len(result['final_prompt'])}/850 characters
- **Word Count**: {len(result['final_prompt'].split())}/50 words
- **Saul Bass Validations Passed**: {sum(result['structured_output']['validacion_saul_bass'].values())}/{len(result['structured_output']['validacion_saul_bass'])}

## Output Files Generated
- **Agent Responses JSON**: {agent_responses_filename}
- **Processing Log**: {output_file}
- **Generated Images**: downloaded-images/ folder

---

**Core Achievement**: Successfully recalibrated system to generate pure editorial vector illustrations in Saul Bass style, eliminating all 3D and gradient elements while maintaining narrative clarity through extreme simplification.

**TARGET RESULT**: Editorial vector illustrations that look like Saul Bass movie posters - dramatic, simplified, with bold geometric shapes and maximum visual impact.
"""
    
    # Save documentation
    documentation_filename = "documentation_creative_image_pipeline_saul_bass_recalibrated.md"
    with open(documentation_filename, 'w', encoding='utf-8') as f:
        f.write(documentation_content)
    print(f"📋 Comprehensive documentation saved: {documentation_filename}")
    
    return result


if __name__ == "__main__":
    result = asyncio.run(run_saul_bass_recalibration_test())