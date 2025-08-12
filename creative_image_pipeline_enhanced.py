#!/usr/bin/env python3
"""
🎨 ENHANCED CREATIVE IMAGE PIPELINE - ULTRA 2D
==============================================

Pipeline mejorado para mayor creatividad y 2D estricto:
1. Creative Conceptor - Conceptos más creativos basados en noticias
2. 2D Visual Enhancer - Diseño 2D estricto con Novatide branding
3. 2D Prompt Optimizer - Optimización final con 2D garantizado

Versión mejorada del pipeline exitoso con enfoque ultra-2D.
"""

import asyncio
import json
import openai
import time
from pathlib import Path
from typing import Dict, Any, List
from utils.config_loader import load_configuration
from domains.validation.banned_words_filter import filter_banned_words
from utils.output_formatter import PipelineOutputFormatter, get_consistent_story_path, ensure_story_exists
from reve_ai_generator import ReveAIImageGenerator


class Enhanced2DCreativeConceptor:
    """Agent 1: Crea conceptos ultra-creativos y relevantes para noticias."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
    
    def _remove_bibliography(self, content: str) -> str:
        """Remover bibliografía del contenido."""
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
    
    async def create_enhanced_concept(self, story_content: str, story_title: str) -> str:
        """Crear concepto ultra-creativo basado en la noticia."""
        
        # Limpiar contenido
        clean_content = self._remove_bibliography(story_content)
        
        # Prompt mejorado para mayor creatividad
        prompt = f"""
        Create a HIGHLY CREATIVE and SIMPLE 2D visual concept for this financial news story.

        STORY TITLE: {story_title}

        STORY CONTENT: {clean_content[:3000]}

        CREATIVE GUIDELINES:
        1. MUST be a simple, creative 2D illustration concept
        2. Focus on the MAIN NEWS ELEMENT (what happened?)
        3. Use VISUAL METAPHORS that make the financial concept easy to understand
        4. Think like an editorial illustrator for Bloomberg or Financial Times
        5. Make it MEMORABLE and ENGAGING but not complex

        CREATIVE TECHNIQUES TO USE:
        - Visual metaphors (scales for balance, arrows for movement, etc.)
        - Simple symbolic representations of financial concepts
        - Clean, minimalist approach with strong visual impact
        - Focus on ONE main visual idea, not multiple elements

        2D REQUIREMENTS (CRITICAL):
        - MUST be completely flat 2D design
        - NO 3D effects, depth, shadows, or perspective
        - Think flat graphic design, not realistic imagery
        - Simple shapes, icons, and illustrations only

        RESPONSE FORMAT:
        Start with "Creative 2D Concept:" and describe a simple, creative visual concept that captures the essence of this news story in a memorable way.

        Focus on creativity, simplicity, and clear communication of the financial story.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a highly creative visual designer specializing in simple, impactful 2D editorial illustrations for financial news. You create memorable, clean concepts that make complex financial stories easy to understand through visual metaphors."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200,
            temperature=0.9  # Más creatividad
        )
        
        concept = response.choices[0].message.content.strip()
        
        # Guardar respuesta
        self.responses.append({
            "agent": "Enhanced2DCreativeConceptor",
            "story_title": story_title,
            "concept": concept,
            "input_content_length": len(clean_content),
            "timestamp": time.time()
        })
        
        print(f"✅ Enhanced Creative Concept: {concept[:100]}...")
        return concept


class Ultra2DVisualEnhancer:
    """Agent 2: Mejora visual con 2D estricto y branding Novatide."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
    
    async def enhance_with_2d_branding(self, concept: str) -> str:
        """Mejorar concepto con branding Novatide y 2D ultra-estricto."""
        
        prompt = f"""
        Transform this creative concept into a TECHNICAL BLUEPRINT ILLUSTRATION brief that's 100% 2D.

        CREATIVE CONCEPT: {concept}

        NOVATIDE TECHNICAL SPECIFICATIONS (MUST INCLUDE ALL):
        - Dark charcoal background #171717 (mandatory)
        - Primary elements in vibrant orange #F98404 (mandatory)  
        - Secondary elements in golden orange #F9B208 (mandatory)
        - Text and lines in white #FFFFFF (mandatory)

        ULTRA-2D DESIGN REQUIREMENTS (CRITICAL):
        - STRICTLY flat vector design - no depth, shadows, or 3D effects
        - Blueprint/technical drawing aesthetic
        - Clean geometric shapes and lines
        - Simple iconographic elements
        - Grid pattern overlay (subtle)
        - Figtree font for any text elements

        CREATIVE ENHANCEMENT:
        - Keep the creative concept but make it more visually impactful
        - Add visual hierarchy and clear composition
        - Ensure the design tells the financial story clearly
        - Make it suitable for news publication header image

        FORBIDDEN ELEMENTS (NEVER INCLUDE):
        - Photography or realistic textures
        - 3D perspective, depth, or shadows
        - Gradients or complex shading effects
        - Any colors outside the specified Novatide palette

        RESPONSE FORMAT:
        Create a detailed design brief that describes how to create this as a flat 2D technical blueprint illustration with Novatide branding.

        Start with "TECHNICAL BLUEPRINT ILLUSTRATION:" and describe the enhanced visual.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a technical design specialist who creates flat 2D blueprint-style illustrations with specific brand guidelines. You excel at translating creative concepts into technical design specifications while maintaining visual impact."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=250,
            temperature=0.7
        )
        
        enhanced = response.choices[0].message.content.strip()
        
        # Guardar respuesta
        self.responses.append({
            "agent": "Ultra2DVisualEnhancer",
            "concept": concept,
            "enhanced": enhanced,
            "timestamp": time.time()
        })
        
        print(f"✅ Enhanced 2D Design: {enhanced[:100]}...")
        return enhanced


class UltraTwoDPromptOptimizer:
    """Agent 3: Optimización final con garantía 2D y palabras prohibidas."""
    
    def __init__(self, config):
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        self.responses = []
    
    async def optimize_for_2d_generation(self, enhanced_brief: str) -> str:
        """Optimizar prompt final para generación 2D garantizada."""
        
        # Primero aplicar filtro de palabras prohibidas
        filtered_brief = filter_banned_words(enhanced_brief)
        
        prompt = f"""
        Optimize this design brief into a perfect prompt for AI image generation that GUARANTEES 2D flat design.

        DESIGN BRIEF: {filtered_brief}

        OPTIMIZATION REQUIREMENTS:
        1. Make the language clear and specific for AI image generation
        2. HEAVILY emphasize 2D/flat design requirements
        3. Include all mandatory Novatide color specifications
        4. Keep it under 400 words but comprehensive
        5. Structure it for maximum AI comprehension

        MANDATORY 2D REINFORCEMENT:
        - Add multiple 2D/flat design keywords
        - Explicitly prohibit any 3D elements
        - Emphasize vector/graphic design style
        - Include "blueprint" and "technical" descriptors

        STRUCTURE THE OPTIMIZED PROMPT AS:
        1. Main concept description
        2. Mandatory color specifications  
        3. Style requirements with 2D emphasis
        4. Forbidden elements list

        Create the most effective prompt possible for generating a perfect 2D Novatide-branded illustration.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an expert at optimizing prompts for AI image generation. You specialize in creating prompts that produce exactly the desired style, especially flat 2D designs with specific branding requirements."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.5  # Más precisión para optimización
        )
        
        optimized = response.choices[0].message.content.strip()
        
        # Aplicar filtro final de palabras prohibidas
        final_prompt, filter_violations = filter_banned_words(optimized)
        
        # Mostrar violaciones si existen
        if filter_violations:
            print(f"⚠️ Final filter violations: {filter_violations}")
        
        # Verificar longitud
        if len(final_prompt) > 850:
            # Truncar manteniendo elementos esenciales
            final_prompt = final_prompt[:850] + "..."
        
        # Guardar respuesta
        self.responses.append({
            "agent": "2DPromptOptimizer",
            "enhanced_brief": enhanced_brief,
            "optimized": optimized,
            "final_prompt": final_prompt,
            "prompt_length": len(final_prompt),
            "timestamp": time.time()
        })
        
        print(f"🎯 Final optimized prompt length: {len(final_prompt)}/850 characters")
        print(f"✅ 2D Optimization Complete")
        
        return final_prompt


class EnhancedCreativeImagePipeline:
    """Pipeline principal mejorado con ultra-2D y mayor creatividad."""
    
    def __init__(self, config_path: str = "config.env"):
        self.config = load_configuration(config_path)
        self.conceptor = Enhanced2DCreativeConceptor(self.config)
        self.enhancer = Ultra2DVisualEnhancer(self.config)
        self.optimizer = UltraTwoDPromptOptimizer(self.config)
        self.session_responses = []
        self.output_formatter = PipelineOutputFormatter("creative_image_pipeline_enhanced")
        
        # Add RevAI generator for real image generation
        self.reve_generator = ReveAIImageGenerator()
    
    async def process_story_enhanced(self, story_file: Path) -> Dict[str, Any]:
        """Procesar historia con pipeline mejorado."""
        
        print(f"📰 Enhanced Processing: {story_file.name}")
        
        # Leer historia
        story_content = story_file.read_text(encoding='utf-8')
        story_title = story_file.stem
        
        print(f"📄 Content: {len(story_content)} characters")
        preview = story_content[:200].replace('\n', ' ').strip()
        print(f"📝 Preview: {preview}...")
        print()
        
        # PASO 1: Concepto creativo mejorado
        print("Step 1: Creating enhanced creative concept...")
        concept = await self.conceptor.create_enhanced_concept(story_content, story_title)
        
        # PASO 2: Mejora visual 2D ultra-estricta
        print("Step 2: Enhancing with ultra-2D Novatide branding...")
        enhanced = await self.enhancer.enhance_with_2d_branding(concept)
        
        # PASO 3: Optimización final 2D
        print("Step 3: Optimizing for guaranteed 2D generation...")
        final_prompt = await self.optimizer.optimize_for_2d_generation(enhanced)
        
        # Recopilar respuestas
        all_responses = {
            "conceptor_responses": self.conceptor.responses,
            "enhancer_responses": self.enhancer.responses,
            "optimizer_responses": self.optimizer.responses
        }
        
        result = {
            "story_title": story_title,
            "concept": concept,
            "enhanced": enhanced,
            "final_prompt": final_prompt,
            "agent_responses": all_responses,
            "pipeline_version": "enhanced_ultra_2d"
        }
        
        return result
    
    async def process_story_with_image_generation(self, story_file: Path) -> Dict[str, Any]:
        """Process story and generate real images with RevAI."""
        print(f"🎨 Enhanced Processing with Image Generation: {story_file.name}")
        
        # Process story to get enhanced prompt
        story_result = await self.process_story_enhanced(story_file)
        final_prompt = story_result["final_prompt"]
        
        print(f"📝 Generated enhanced prompt: {final_prompt[:100]}...")
        
        # Generate images with RevAI
        print(f"🖼️ Generating images with RevAI...")
        generation_result = await self.reve_generator.generate_image(final_prompt)
        
        if generation_result and generation_result.success and generation_result.images:
            print(f"✅ Enhanced generation successful - {len(generation_result.images)} images generated")
            story_result["images_generated"] = True
            story_result["generated_image_count"] = len(generation_result.images)
            story_result["generated_image_paths"] = [img.local_path for img in generation_result.images]
            story_result["generation_time"] = generation_result.execution_time
        else:
            error_msg = getattr(generation_result, 'error_message', 'Unknown error') if generation_result else "Unknown error"
            print(f"❌ Enhanced generation failed: {error_msg}")
            story_result["images_generated"] = False
            story_result["generation_error"] = error_msg
        
        return story_result
    
    def save_enhanced_responses(self, result: Dict[str, Any], output_file: str):
        """Guardar respuestas del pipeline mejorado."""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"📁 Enhanced responses saved to: {output_file}")


# Función de prueba para el pipeline mejorado
async def test_enhanced_pipeline():
    """Test enhanced pipeline with consistent story for comparison."""
    
    print("🎨 TESTING ENHANCED ULTRA-2D CREATIVE PIPELINE")
    print("=" * 60)
    
    # Initialize enhanced pipeline
    pipeline = EnhancedCreativeImagePipeline()
    
    # Use consistent story for comparison
    if not ensure_story_exists():
        print("❌ Consistent story not found!")
        return
    
    story_file = get_consistent_story_path()
    print(f"📄 Using consistent story: {story_file.name}")
    print(f"🎯 Focus: Bitcoin Treasury analysis for enhanced creative pipeline comparison")
    print()
    
    # Procesar historia CON GENERACIÓN DE IMÁGENES
    result = await pipeline.process_story_with_image_generation(story_file)
    
    # Mostrar prompt final
    print()
    print("🎯 FINAL ENHANCED 2D PROMPT:")
    print("=" * 60)
    print(result["final_prompt"])
    print("=" * 60)
    print()
    
    # Mostrar resultados de generación
    if result.get("images_generated"):
        print("🖼️ IMAGE GENERATION RESULTS:")
        print("=" * 60)
        print(f"✅ Images Generated: {result['generated_image_count']}")
        print(f"⏱️ Generation Time: {result.get('generation_time', 0):.2f}s")
        print(f"📁 Image Paths:")
        for path in result.get("generated_image_paths", []):
            print(f"   📸 {path}")
        print("=" * 60)
    else:
        print("❌ IMAGE GENERATION FAILED:")
        print("=" * 60)
        print(f"Error: {result.get('generation_error', 'Unknown error')}")
        print("=" * 60)
    
    # Generate standardized agent responses JSON for creative_image_pipeline_enhanced.py
    agent_responses_json = {
        "pipeline_name": "creative_image_pipeline_enhanced",
        "execution_timestamp": time.time(),
        "story_title": result.get("story_title", "Enhanced Story"),
        "agent_responses": result.get("agent_responses", {}),
        "final_prompt": result.get("final_prompt", ""),
        "images_generated": result.get("images_generated", False),
        "generated_image_count": result.get("generated_image_count", 0),
        "generated_image_paths": result.get("generated_image_paths", []),
        "generated_image_links": result.get("generated_image_paths", []),
        "generation_time": result.get("generation_time", 0),
        "pipeline_version": "enhanced_ultra_2d",
        "quality_metrics": {
            "final_prompt_length": len(result.get("final_prompt", "")),
            "images_generated": result.get("images_generated", False),
            "generation_time": result.get("generation_time", 0)
        }
    }
    
    # Save with standardized naming
    agent_responses_filename = "agent_responses_creative_image_pipeline_enhanced.json"
    with open(agent_responses_filename, 'w', encoding='utf-8') as f:
        json.dump(agent_responses_json, f, indent=2, ensure_ascii=False)
    
    print(f"📊 Agent responses JSON: {agent_responses_filename}")
    
    return result


if __name__ == "__main__":
    result = asyncio.run(test_enhanced_pipeline())