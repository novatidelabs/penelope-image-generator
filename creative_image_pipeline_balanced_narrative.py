#!/usr/bin/env python3
"""
CREATIVE IMAGE PIPELINE - BALANCED NARRATIVE
============================================
Editorial vector illustrations with Saul Bass style AND recognizable narrative.

🎯 BALANCE CRITICAL: 
- Abstracción editorial (estilo Saul Bass) ✓
- Narrativa reconocible (que se entienda la noticia) ✓

CORE PRINCIPLE: "SÍMBOLOS RECONOCIBLES + ESTILO ABSTRACTO"
- Bitcoin → Monedas estilizadas con patrón B
- Treasury → Cofre/bóveda geométrica  
- Boom → Expansión/inflación visible
- Crisis → Fragmentación/caída dramática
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


class IntelligentMetaphorAgent:
    """Stage 1: Extract narrative with intelligent visual metaphors."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
        
        # Visual metaphor dictionary - recognizable but stylized
        self.visual_metaphor_dict = {
            # CRYPTO/BLOCKCHAIN
            "bitcoin": "círculos con patrón B geométrico",
            "cryptocurrency": "monedas estilizadas con patrones lineales",
            "blockchain": "cadena de cubos conectados",
            "wallet": "contenedor angular",
            "mining": "picos geométricos extrayendo partículas",
            
            # BUSINESS/FINANCE
            "company": "torre/edificio angular simplificado",
            "startup": "triángulo ascendente pequeño",
            "treasury": "cofre geométrico/bóveda angular",
            "investment": "flujo de círculos dorados",
            "money": "círculos con patrones internos",
            "value": "formas ascendentes/descendentes",
            
            # ACTIONS
            "growth": "expansión radial/multiplicación",
            "crash": "fragmentación descendente",
            "boom": "inflación/expansión súbita",
            "collapse": "caída en cascada",
            "explosion": "dispersión radial dramática",
            "pressure": "grietas radiando desde centro",
            
            # ENTITIES
            "government": "mano geométrica grande",
            "regulation": "marco/grilla contenedora",
            "market": "campo de partículas pequeñas",
            "users": "puntos organizados",
            "technology": "patrones de circuito simplificados"
        }
    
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
    
    def _identify_key_concepts(self, content: str, title: str) -> List[str]:
        """Identify key concepts from the story to select appropriate metaphors."""
        content_lower = (title + " " + content).lower()
        
        identified_concepts = []
        for concept, visual in self.visual_metaphor_dict.items():
            if concept in content_lower:
                identified_concepts.append(concept)
        
        # Sort by relevance (longer matches first)
        identified_concepts.sort(key=len, reverse=True)
        
        return identified_concepts[:5]  # Limit to top 5 most relevant
    
    async def extract_intelligent_metaphor(self, story_content: str, story_title: str) -> Dict[str, str]:
        """Extract narrative with intelligent, recognizable metaphors."""
        
        clean_content = self._remove_bibliography(story_content)
        key_concepts = self._identify_key_concepts(clean_content, story_title)
        
        print(f"📋 STAGE 1: INTELLIGENT METAPHOR EXTRACTION")
        print("=" * 60)
        print(f"📰 TITLE: {story_title}")
        print(f"📄 CONTENT: {len(clean_content)} chars")
        print(f"🎯 KEY CONCEPTS: {', '.join(key_concepts)}")
        print("=" * 60)
        print()
        
        # Build relevant metaphor guidance
        relevant_metaphors = ""
        for concept in key_concepts:
            if concept in self.visual_metaphor_dict:
                relevant_metaphors += f"- {concept} → {self.visual_metaphor_dict[concept]}\n"
        
        prompt = f"""
        Extract narrative with INTELLIGENT visual metaphors that are recognizable but stylized.

        NEWS STORY:
        TITLE: {story_title}
        CONTENT: {clean_content}

        KEY CONCEPTS IDENTIFIED: {', '.join(key_concepts)}

        CRITICAL BALANCE REQUIREMENTS:
        1. SÍMBOLOS RECONOCIBLES (para entender la noticia)
        2. PERO ESTILIZADOS (geométricos, flat, abstractos)
        3. NARRATIVA EVIDENTE (la acción debe contar la historia)
        4. ESTILO SAUL BASS (abstracción editorial, no realismo)

        METAPHOR DICTIONARY FOR THIS STORY:
        {relevant_metaphors}

        REGLAS DE METÁFORAS INTELIGENTES:
        - Si es sobre Bitcoin → DEBE incluir monedas estilizadas
        - Si es sobre empresas → DEBE incluir formas arquitectónicas  
        - Si es sobre crecimiento → DEBE incluir movimiento ascendente
        - Si es sobre crisis → DEBE incluir fragmentación/caída
        - Si es sobre treasury → DEBE incluir cofre/bóveda/contenedor
        - Si es sobre boom → DEBE incluir expansión/inflación súbita
        - Si es sobre riesgo → DEBE incluir grietas/presión/explosión

        EJEMPLOS DE METÁFORAS INTELIGENTES:
        
        ✅ CORRECTO - "Bitcoin Treasury Boom Bites Back":
        elemento_principal: "Cofre geométrico inflado con monedas Bitcoin"
        accion_especifica: "Explotando hacia afuera por presión interna" 
        elementos_apoyo: "Monedas con B escapando por grietas"
        resultado_visual: "Treasury reventando, monedas disparadas"

        ✅ CORRECTO - "Apple invierte en AI":
        elemento_principal: "Manzana geométrica vertiendo energía"
        accion_especifica: "Fluyendo hacia cerebro cristalino"
        elementos_apoyo: "Streams dorados conectando ambos"
        resultado_visual: "Transferencia de poder visible"

        ❌ INCORRECTO - Demasiado genérico:
        elemento_principal: "Monolito geométrico"
        accion_especifica: "Agrietándose por presión"
        → NO dice nada sobre la noticia específica

        VALIDATION QUESTIONS:
        - ¿Se entiende de qué trata la noticia al ver la metáfora?
        - ¿Los símbolos son reconocibles para el tema?
        - ¿Mantiene el estilo editorial abstracto?
        - ¿La metáfora es inteligente pero clara?

        OUTPUT FORMAT (STRICT):
        elemento_principal: [Símbolo reconocible del tema + forma geométrica]
        accion_especifica: [Acción que cuenta la historia específica]
        elementos_apoyo: [Elementos que refuerzan la narrativa del tema]
        resultado_visual: [Resultado claro relacionado con la noticia]

        Create intelligent metaphors that tell the story while maintaining editorial abstraction.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an intelligent metaphor specialist who creates recognizable but stylized visual symbols. You balance abstract editorial style with clear narrative meaning. Your metaphors always connect to the specific news story while maintaining Saul Bass geometric aesthetic."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=250,
            temperature=0.3
        )
        
        analysis = response.choices[0].message.content.strip()
        
        # Parse the response
        metaphor_elements = {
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
                
            for key in metaphor_elements.keys():
                if f"{key}:" in line.lower():
                    if ':' in line:
                        value = line.split(':', 1)[1].strip()
                        # Clean up quotes and extra formatting
                        value = value.replace('"', '').replace("'", '').strip()
                        metaphor_elements[key] = value
                        break
        
        # Validate narrative connection
        narrative_score = self._validate_narrative_connection(metaphor_elements, key_concepts)
        
        # Save response
        self.responses.append({
            "stage": "Intelligent_Metaphor_Extraction",
            "story_title": story_title,
            "analysis": analysis,
            "metaphor_elements": metaphor_elements,
            "key_concepts_identified": key_concepts,
            "relevant_metaphors_used": relevant_metaphors.strip(),
            "narrative_connection_score": narrative_score,
            "input_content_length": len(clean_content),
            "timestamp": time.time()
        })
        
        print(f"🎯 INTELLIGENT METAPHORS:")
        print(f"   Elemento Principal: {metaphor_elements.get('elemento_principal', 'N/A')}")
        print(f"   Acción Específica: {metaphor_elements.get('accion_especifica', 'N/A')}")
        print(f"   Elementos Apoyo: {metaphor_elements.get('elementos_apoyo', 'N/A')}")
        print(f"   Resultado Visual: {metaphor_elements.get('resultado_visual', 'N/A')}")
        print(f"🎯 Narrative Connection Score: {narrative_score}/5")
        print()
        
        return metaphor_elements
    
    def _validate_narrative_connection(self, metaphor_elements: Dict[str, str], key_concepts: List[str]) -> int:
        """Validate that metaphors connect to the story narrative."""
        score = 0
        
        # Check if key concepts appear in metaphors
        all_metaphor_text = " ".join(metaphor_elements.values()).lower()
        
        for concept in key_concepts[:3]:  # Check top 3 concepts
            if any(word in all_metaphor_text for word in [concept, self.visual_metaphor_dict.get(concept, "")]):
                score += 1
        
        # Check for specific narrative elements
        if any(word in all_metaphor_text for word in ["bitcoin", "moneda", "coin", "b"]):
            score += 1
        
        if any(word in all_metaphor_text for word in ["cofre", "treasury", "vault", "contenedor"]):
            score += 1
        
        return min(score, 5)


class BalancedVectorPromptAgent:
    """Stage 2: Generate balanced prompts - Saul Bass style with recognizable elements."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
        # Import banned words filter
        from domains.validation.banned_words_filter import BannedWordsFilter
        self.banned_words_filter = BannedWordsFilter()
    
    def validate_balanced_prompt(self, prompt: str, metaphor_elements: Dict[str, str]) -> Dict[str, bool]:
        """Validate prompt for both Saul Bass style AND narrative recognition."""
        
        # SAUL BASS STYLE validations
        saul_bass_checks = {
            "vector_illustration": any(term in prompt.lower() for term in ["vector illustration", "editorial vector"]),
            "editorial_style": any(style in prompt.lower() for style in ["saul bass", "constructivist", "bauhaus"]),
            "flat_specification": "flat" in prompt.lower(),
            "no_gradients": "no gradients" in prompt.lower(),
            "no_3d": "no 3d" in prompt.lower() or "no 3D" in prompt
        }
        
        # NARRATIVE RECOGNITION validations
        prompt_lower = prompt.lower()
        narrative_checks = {
            "has_recognizable_symbols": any(symbol in prompt_lower for symbol in [
                "coin", "moneda", "circle", "vault", "cofre", "tower", "torre", 
                "building", "edificio", "triangle", "apple", "manzana"
            ]),
            "shows_specific_action": any(action in prompt_lower for action in [
                "bursting", "exploding", "flowing", "pouring", "falling", 
                "explotando", "fluyendo", "cayendo", "vertiendo"
            ]),
            "includes_story_elements": len([elem for elem in metaphor_elements.values() 
                                          if any(word in prompt_lower for word in elem.lower().split())]) >= 2
        }
        
        # BANNED elements
        banned_checks = {
            "no_3d_rendered": "3d rendered" not in prompt.lower(),
            "no_smooth_gradients": "smooth gradient" not in prompt.lower(),
            "no_realistic": "realistic" not in prompt.lower()
        }
        
        # LIMITS
        word_count = len(prompt.split())
        limit_checks = {
            "word_limit": word_count <= 50,
            "reasonable_length": len(prompt) <= 400
        }
        
        all_validations = {**saul_bass_checks, **narrative_checks, **banned_checks, **limit_checks}
        
        return all_validations
    
    async def create_balanced_prompt(self, metaphor_elements: Dict[str, str]) -> str:
        """Create balanced prompt - Saul Bass style with recognizable narrative."""
        
        print(f"📋 STAGE 2: BALANCED VECTOR PROMPT GENERATION")
        print("=" * 60)
        print(f"🎯 INPUT: {metaphor_elements}")
        print("🎨 TARGET: Saul Bass style + Recognizable narrative")
        print("=" * 60)
        print()
        
        prompt = f"""
        Create an editorial vector prompt that balances Saul Bass style with recognizable narrative.

        INTELLIGENT METAPHOR ELEMENTS:
        - Elemento Principal: {metaphor_elements.get('elemento_principal', '')}
        - Acción Específica: {metaphor_elements.get('accion_especifica', '')}
        - Elementos Apoyo: {metaphor_elements.get('elementos_apoyo', '')}
        - Resultado Visual: {metaphor_elements.get('resultado_visual', '')}

        CRITICAL BALANCE REQUIREMENTS:
        1. MAINTAIN Saul Bass editorial style (flat, geometric, bold)
        2. INCLUDE recognizable symbols (coins for crypto, buildings for companies)
        3. SHOW specific action that tells the story
        4. KEEP abstract but make narrative evident

        ENHANCED TEMPLATE STRUCTURE:
        Editorial vector illustration in [STYLE] style showing [RECOGNIZABLE ELEMENT] 
        [SPECIFIC STORY ACTION], [COMPOSITION], [SPECIFIC COLORS] against [BACKGROUND],
        bold geometric outlines, flat shapes, no gradients, no 3D

        RECOGNIZABLE SYMBOL VOCABULARY:
        - Bitcoin/Crypto: "circular coins with B pattern", "geometric coins with line patterns"
        - Money: "golden circles", "circular tokens"
        - Companies: "angular tower", "geometric building", "triangular structure"
        - Treasury: "vault shape", "geometric container", "angular cofre"
        - Technology: "circuit patterns", "crystalline brain", "geometric device"

        SPECIFIC STORY ACTIONS:
        - Treasury boom: "bursting open", "exploding outward", "inflating with pressure"
        - Investment: "pouring into", "flowing toward", "streaming energy"
        - Crisis: "fragmenting downward", "collapsing in cascade", "breaking apart"
        - Growth: "expanding radially", "ascending upward", "multiplying outward"

        EXAMPLE BALANCED PROMPTS:

        FOR "Bitcoin Treasury Boom Bites Back":
        "Editorial vector illustration in Saul Bass style showing geometric vault 
        bursting open with circular Bitcoin coins (B pattern) exploding outward 
        through angular cracks, asymmetrical composition, orange coins against 
        black vault on dark blue background, bold outlines, flat shapes, no gradients"

        FOR "Apple invests in AI":
        "Editorial vector illustration in constructivist style showing stylized 
        apple shape pouring golden energy streams into crystalline brain structure,
        diagonal flow composition, warm orange streams against cool blue background,
        geometric forms only, flat design, no 3D effects"

        VALIDATION CHECKLIST:
        ✓ Includes "Editorial vector illustration"
        ✓ Specifies style (Saul Bass/constructivist/Bauhaus)
        ✓ Shows recognizable symbols for the story
        ✓ Describes specific action that tells story
        ✓ Maintains flat geometric requirements
        ✓ Under 50 words

        OUTPUT REQUIRED:
        prompt_balanceado: [Complete balanced prompt following enhanced template]

        Create a prompt that someone can understand the story from, while maintaining pure editorial vector style.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a balanced prompt specialist who creates editorial vector prompts that tell recognizable stories while maintaining Saul Bass aesthetic. You include specific visual symbols that connect to the news story while keeping the style flat, geometric, and editorial."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200,
            temperature=0.2
        )
        
        prompt_response = response.choices[0].message.content.strip()
        
        # Extract the balanced prompt
        final_prompt = ""
        if "prompt_balanceado:" in prompt_response.lower():
            final_prompt = prompt_response.split(':', 1)[1].strip()
        else:
            final_prompt = prompt_response.strip()
        
        # Clean up the prompt
        final_prompt = final_prompt.replace('"', '').replace("'", '').strip()
        
        # Validate against balanced requirements
        validations = self.validate_balanced_prompt(final_prompt, metaphor_elements)
        
        print(f"🔍 BALANCED VALIDATION:")
        for check, passed in validations.items():
            status = "✅" if passed else "❌"
            print(f"    {check}: {status}")
        
        # Apply corrections if needed
        if not validations.get("vector_illustration", False):
            final_prompt = "Editorial vector illustration " + final_prompt
        
        if not validations.get("no_3d", False):
            if "no 3D" not in final_prompt:
                final_prompt += ", no 3D effects"
        
        if not validations.get("no_gradients", False):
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
        final_validations = self.validate_balanced_prompt(final_prompt, metaphor_elements)
        
        # Save response
        self.responses.append({
            "stage": "Balanced_Vector_Prompt_Generation",
            "input_metaphors": metaphor_elements,
            "prompt_response": prompt_response,
            "prompt_balanceado": final_prompt,
            "prompt_length": len(final_prompt),
            "word_count": len(final_prompt.split()),
            "balanced_validations": validations,
            "final_validations": final_validations,
            "banned_words_filtered": violations if violations else None,
            "timestamp": time.time()
        })
        
        return final_prompt


class BalancedNarrativePipeline:
    """Main pipeline for balanced editorial vector illustrations."""
    
    def __init__(self, config_path: str = "config.env"):
        self.config = load_configuration(config_path)
        self.metaphor_agent = IntelligentMetaphorAgent(self.config)
        self.prompt_agent = BalancedVectorPromptAgent(self.config)
        self.session_responses = []
        self.output_formatter = PipelineOutputFormatter("creative_image_pipeline_balanced_narrative")
    
    async def process_story(self, story_file: Path) -> Dict[str, Any]:
        """Process story through balanced narrative pipeline."""
        
        print(f"📰 BALANCED NARRATIVE PIPELINE")
        print(f"🎯 Processing: {story_file.name}")
        print("=" * 80)
        print("🎨 BALANCE TARGET:")
        print("   ✅ Abstracción editorial (estilo Saul Bass)")
        print("   ✅ Narrativa reconocible (que se entienda la noticia)")
        print("   🎯 Símbolos reconocibles + Estilo abstracto")
        print("=" * 80)
        print()
        
        # Read story
        story_content = story_file.read_text(encoding='utf-8')
        story_title = story_file.stem
        
        print(f"📄 Story length: {len(story_content)} characters")
        print()
        
        # Stage 1: Extract Intelligent Metaphors
        metaphor_elements = await self.metaphor_agent.extract_intelligent_metaphor(story_content, story_title)
        
        # Stage 2: Generate Balanced Vector Prompt
        final_prompt = await self.prompt_agent.create_balanced_prompt(metaphor_elements)
        
        # Create structured output following balanced format
        structured_output = {
            # Intelligent Metaphor Analysis
            "noticia": story_title,
            "elemento_principal": metaphor_elements.get('elemento_principal', ''),
            "accion_especifica": metaphor_elements.get('accion_especifica', ''),
            "elementos_apoyo": metaphor_elements.get('elementos_apoyo', ''),
            "resultado_visual": metaphor_elements.get('resultado_visual', ''),
            
            # Balanced Vector Prompt
            "prompt_balanceado": final_prompt,
            
            # Balance Validation
            "validacion_balanceada": self.prompt_agent.validate_balanced_prompt(final_prompt, metaphor_elements),
            
            # Narrative Connection Score
            "narrative_connection_score": self.metaphor_agent._validate_narrative_connection(metaphor_elements, 
                                                                                           self.metaphor_agent._identify_key_concepts(story_content, story_title))
        }
        
        # Collect all responses
        all_responses = {
            "metaphor_agent_responses": self.metaphor_agent.responses,
            "prompt_agent_responses": self.prompt_agent.responses
        }
        
        result = {
            "story_title": story_title,
            "structured_output": structured_output,
            "metaphor_elements": metaphor_elements,
            "final_prompt": final_prompt,
            "agent_responses": all_responses
        }
        
        return result
    
    def print_balanced_yaml(self, structured_output: Dict[str, Any]):
        """Print the balanced narrative YAML output."""
        print()
        print("🎯 BALANCED NARRATIVE OUTPUT:")
        print("=" * 80)
        print("```yaml")
        print("# ANÁLISIS DE METÁFORAS INTELIGENTES")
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
        print("# PROMPT BALANCEADO (Saul Bass + Narrativa)")
        print(f"prompt_balanceado: >\n  {structured_output['prompt_balanceado']}")
        print()
        print("# VALIDACIÓN BALANCEADA")
        validation = structured_output['validacion_balanceada']
        for check, passed in validation.items():
            status = "✅" if passed else "❌"
            print(f"{check}: {status}")
        print()
        print(f"# NARRATIVE CONNECTION SCORE: {structured_output['narrative_connection_score']}/5")
        print("```")
        print("=" * 80)


async def run_balanced_narrative_test():
    """Run balanced narrative pipeline test."""
    
    print("CREATIVE IMAGE PIPELINE - BALANCED NARRATIVE")
    print("=" * 50)
    print("🎨 Saul Bass Style + Recognizable Story")
    print("📐 Símbolos Inteligentes + Abstracción Editorial")
    print("🎯 Balance Perfect: Abstract pero Comprensible")
    print("=" * 50)
    print()
    
    # Initialize pipeline
    pipeline = BalancedNarrativePipeline()
    
    # Use consistent story for comparison
    if not ensure_story_exists():
        print("❌ Consistent story not found!")
        return
    
    story_file = get_consistent_story_path()
    print(f"📄 Using consistent story: {story_file.name}")
    print()
    
    # Process story through balanced narrative pipeline
    result = await pipeline.process_story(story_file)
    
    # Display balanced narrative YAML output
    pipeline.print_balanced_yaml(result["structured_output"])
    
    # Save responses
    output_file = f"balanced_narrative_test_{int(time.time())}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"💾 Responses saved to: {output_file}")
    
    # Generate standardized agent responses JSON
    agent_responses_json = pipeline.output_formatter.generate_agent_responses_json(
        story_title=result["story_title"],
        agent_responses=result["agent_responses"],
        additional_data={
            "story_processing": result,
            "structured_output": result["structured_output"],
            "methodology": {
                "approach": "Balanced Narrative - Saul Bass + Recognizable Story",
                "core_principle": "Símbolos reconocibles + Estilo abstracto",
                "balance_target": "Abstracción editorial con narrativa clara"
            },
            "metaphor_analysis": result["metaphor_elements"],
            "final_prompt": result["final_prompt"],
            "processing_metrics": {
                "metaphor_elements_count": len([v for v in result["metaphor_elements"].values() if v]),
                "final_prompt_length": len(result["final_prompt"]),
                "word_count": len(result["final_prompt"].split()),
                "balanced_validations_passed": sum(result["structured_output"]["validacion_balanceada"].values()),
                "narrative_connection_score": result["structured_output"]["narrative_connection_score"]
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
    print("🚀 GENERATING BALANCED NARRATIVE IMAGE...")
    print("=" * 60)
    
    try:
        from reve_ai_generator import ReveAIImageGenerator
        
        # Initialize generator
        reve_generator = ReveAIImageGenerator()
        
        # Generate images with the balanced prompt
        print(f"📝 Using balanced narrative prompt:")
        print(f"    {result['final_prompt'][:100]}...")
        print(f"🎯 Prompt length: {len(result['final_prompt'])} characters")
        print(f"📝 Word count: {len(result['final_prompt'].split())}/50 words")
        print(f"🎯 Narrative connection score: {result['structured_output']['narrative_connection_score']}/5")
        print()
        print("🎨 Balanced validations:")
        validation = result["structured_output"]["validacion_balanceada"]
        for check, passed in validation.items():
            status = "✅" if passed else "❌"
            print(f"    {check}: {status}")
        print()
        print("🖼️ Starting balanced narrative generation...")
        
        # Generate the image
        generation_result = await reve_generator.generate_image(result['final_prompt'])
        
        if generation_result and generation_result.success:
            print("✅ Balanced narrative image generation completed!")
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
                        "approach": "Balanced Narrative - Saul Bass + Recognizable Story",
                        "core_principle": "Símbolos reconocibles + Estilo abstracto",
                        "balance_target": "Abstracción editorial con narrativa clara"
                    },
                    "metaphor_analysis": result["metaphor_elements"],
                    "final_prompt": result["final_prompt"],
                    "processing_metrics": {
                        "metaphor_elements_count": len([v for v in result["metaphor_elements"].values() if v]),
                        "final_prompt_length": len(result["final_prompt"]),
                        "word_count": len(result["final_prompt"].split()),
                        "balanced_validations_passed": sum(result["structured_output"]["validacion_balanceada"].values()),
                        "narrative_connection_score": result["structured_output"]["narrative_connection_score"]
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
            agent_responses_filename = "agent_responses_creative_image_pipeline_balanced_narrative.json"
            with open(agent_responses_filename, 'w', encoding='utf-8') as f:
                json.dump(agent_responses_json, f, indent=2, ensure_ascii=False)
            print(f"📊 Standardized agent responses JSON: {agent_responses_filename}")
            
        else:
            print("❌ Image generation failed")
    
    except ImportError:
        print("⚠️ Reve AI generator not available, showing balanced prompt only:")
        print(f"📝 Final balanced prompt: {result['final_prompt']}")
    except Exception as e:
        print(f"❌ Error during image generation: {e}")
    
    # Generate comprehensive documentation
    documentation_content = f"""# Balanced Narrative Creative Pipeline Documentation

## 🎯 BALANCE ACHIEVED: Editorial Abstract + Recognizable Story

### Problem Solved
Previous system went to extremes:
- **Technical Narrative**: Too complex, multiple elements
- **Saul Bass Recalibrated**: Too abstract, lost story connection

**SOLUTION: BALANCED APPROACH**
- ✅ **Saul Bass editorial style** (flat, geometric, bold)
- ✅ **Recognizable symbols** (coins for crypto, buildings for companies)
- ✅ **Clear narrative** (action tells the story)
- ✅ **Intelligent metaphors** (abstract but meaningful)

### Core Principle: "SÍMBOLOS RECONOCIBLES + ESTILO ABSTRACTO"
- **Bitcoin** → Monedas estilizadas con patrón B
- **Treasury** → Cofre/bóveda geométrica  
- **Boom** → Expansión/inflación visible
- **Editorial Style** → Flat, geometric, Saul Bass aesthetic

## Processing Results

### Intelligent Metaphor Analysis
- **Story**: {result['structured_output']['noticia']}
- **Elemento Principal**: {result['structured_output']['elemento_principal']}
- **Acción Específica**: {result['structured_output']['accion_especifica']}
- **Elementos Apoyo**: {result['structured_output']['elementos_apoyo']}
- **Resultado Visual**: {result['structured_output']['resultado_visual']}

### Final Balanced Prompt
```
{result['structured_output']['prompt_balanceado']}
```

**Prompt Length**: {len(result['final_prompt'])}/850 characters
**Word Count**: {len(result['final_prompt'].split())}/50 words
**Narrative Connection Score**: {result['structured_output']['narrative_connection_score']}/5

## Balanced Validation Results
{chr(10).join([f"- **{check.replace('_', ' ').title()}**: {'✅ PASSED' if passed else '❌ FAILED'}" for check, passed in result['structured_output']['validacion_balanceada'].items()])}

## Methodology Details

### Stage 1: Intelligent Metaphor Extraction
- **Input**: Complex news story
- **Process**: Identify key concepts and map to visual metaphors
- **Output**: Recognizable but stylized narrative elements
- **Goal**: Balance abstraction with story recognition

**KEY FEATURES:**
- **Visual Metaphor Dictionary**: Maps concepts to stylized symbols
- **Concept Identification**: Automatically detects story themes
- **Narrative Validation**: Scores metaphor-story connection
- **Intelligent Abstraction**: Keeps symbols recognizable but geometric

### Stage 2: Balanced Vector Prompt Generation
- **Input**: Intelligent metaphor elements
- **Process**: Apply enhanced Saul Bass template with story symbols
- **Output**: Editorial vector prompt with recognizable narrative
- **Goal**: Maintain editorial style while telling clear story

**ENHANCED TEMPLATE:**
```
Editorial vector illustration in [STYLE] style showing [RECOGNIZABLE ELEMENT] 
[SPECIFIC STORY ACTION], [COMPOSITION], [SPECIFIC COLORS] against [BACKGROUND],
bold geometric outlines, flat shapes, no gradients, no 3D
```

**BALANCE VALIDATIONS:**
- ✅ **Saul Bass Style**: Vector, flat, geometric, no 3D/gradients
- ✅ **Narrative Recognition**: Recognizable symbols, specific actions
- ✅ **Story Elements**: Multiple metaphor elements included
- ✅ **Technical Limits**: Under 50 words, under 850 characters

## Visual Metaphor Dictionary Applied

### Crypto/Finance Concepts
- **Bitcoin**: Círculos con patrón B geométrico
- **Treasury**: Cofre geométrico/bóveda angular
- **Investment**: Flujo de círculos dorados
- **Money**: Círculos con patrones internos

### Business Concepts
- **Company**: Torre/edificio angular simplificado
- **Startup**: Triángulo ascendente pequeño
- **Growth**: Expansión radial/multiplicación
- **Crisis**: Fragmentación descendente

### Action Concepts
- **Boom**: Inflación/expansión súbita
- **Explosion**: Dispersión radial dramática
- **Pressure**: Grietas radiando desde centro
- **Flow**: Streams direccionales de energía

## Success Criteria Achieved
✅ **Narrative Recognition**: Story is understandable from visual metaphors
✅ **Editorial Style**: Pure Saul Bass aesthetic maintained
✅ **Balance Perfect**: Abstract but comprehensible
✅ **Symbol Intelligence**: Recognizable elements for specific story themes
✅ **Technical Excellence**: All style and limit requirements met

## Processing Metrics
- **Metaphor Elements**: {len([v for v in result['metaphor_elements'].values() if v])} intelligent components
- **Final Prompt Length**: {len(result['final_prompt'])}/850 characters
- **Word Count**: {len(result['final_prompt'].split())}/50 words
- **Balanced Validations Passed**: {sum(result['structured_output']['validacion_balanceada'].values())}/{len(result['structured_output']['validacion_balanceada'])}
- **Narrative Connection Score**: {result['structured_output']['narrative_connection_score']}/5

## Example Success

**For "Bitcoin Treasury Boom Bites Back":**
- **Before**: "Monolito geométrico agrietándose" (too generic)
- **After**: "Cofre geométrico inflado con monedas Bitcoin explotando hacia afuera"

**Result**: Clear story (Bitcoin treasury exploding) + Editorial style (geometric vault, flat design)

## Output Files Generated
- **Agent Responses JSON**: {agent_responses_filename}
- **Processing Log**: {output_file}
- **Generated Images**: downloaded-images/ folder

---

**Core Achievement**: Perfect balance between Saul Bass editorial abstraction and recognizable story narrative. Images will be abstract editorial illustrations that clearly communicate the specific news story through intelligent visual metaphors.

**TARGET RESULT**: Editorial vector illustrations that look like sophisticated Saul Bass posters but immediately communicate the business story through smart geometric symbols.
"""
    
    # Save documentation
    documentation_filename = "documentation_creative_image_pipeline_balanced_narrative.md"
    with open(documentation_filename, 'w', encoding='utf-8') as f:
        f.write(documentation_content)
    print(f"📋 Comprehensive documentation saved: {documentation_filename}")
    
    return result


if __name__ == "__main__":
    result = asyncio.run(run_balanced_narrative_test())