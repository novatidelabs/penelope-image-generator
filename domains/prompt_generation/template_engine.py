#!/usr/bin/env python3
"""
📝 PROMPT TEMPLATE ENGINE
========================

Brand-first prompt templates optimized for story relevance and brand compliance.
Implements Template A (workhorse), Template B (nuanced), and Template C (fallback).

Author: AI Assistant for Novatide Labs
"""

from typing import Dict, Any, Optional
from enum import Enum
import re


class TemplateType(Enum):
    """Template types for different use cases."""
    A_WORKHORSE = "A"  # Single-sentence content + compact style tag
    B_NUANCED = "B"    # Context line → visual line for complex stories
    C_FALLBACK = "C"   # Structured slot-fill safety net


class PromptTemplateEngine:
    """
    Brand-first prompt generator using optimized templates.
    
    Key principles:
    - 65% of tokens devoted to story nouns and verbs
    - Under 850 character ceiling
    - Consistent negative clause from banned-words PDF
    """
    
    # Novatide Brand constants - OFFICIAL SPECIFICATION
    BRAND_PALETTE = "#171717,#F98404,#F9B208,#FFFFFF"  # Novatide official colors
    BRAND_STYLE_TAG = "blueprint technical flat design, dark charcoal background #171717, blueprint grid pattern, Figtree font"
    NEGATIVE_CLAUSE = "No photography, no 3D perspective, no gradients, no realistic textures, no off-palette colors"
    
    # Story content prioritization (65% tokens minimum)
    STORY_WEIGHT = 0.65  # 65% tokens for story content
    STYLE_WEIGHT = 0.35  # 35% tokens for style/branding
    
    def __init__(self):
        """Initialize template engine."""
        self.char_limit = 850
        self.story_token_target = 0.65  # 65% for story content
        
    def generate_prompt(self, 
                       story_analysis: Dict[str, Any], 
                       template_type: TemplateType = TemplateType.A_WORKHORSE,
                       custom_context: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate optimized prompt using specified template.
        
        Args:
            story_analysis: Story content and analysis data
            template_type: Which template to use (A, B, or C)
            custom_context: Optional context override
            
        Returns:
            Dict with generated prompt and metadata
        """
        
        # Extract story elements
        story_elements = self._extract_story_elements(story_analysis)
        
        # Generate based on template type
        if template_type == TemplateType.A_WORKHORSE:
            prompt = self._generate_template_a(story_elements, custom_context)
        elif template_type == TemplateType.B_NUANCED:
            prompt = self._generate_template_b(story_elements, custom_context)
        else:  # Template C fallback
            prompt = self._generate_template_c(story_elements, custom_context)
        
        # Validate and truncate if needed
        final_prompt = self._validate_and_truncate(prompt)
        
        return {
            "prompt": final_prompt,
            "template_used": template_type.value,
            "character_count": len(final_prompt),
            "story_token_ratio": self._calculate_story_ratio(final_prompt, story_elements),
            "brand_compliant": self._check_brand_compliance(final_prompt)
        }
    
    def _extract_story_elements(self, story_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Extract key story elements for prompt generation."""
        content_analysis = story_analysis.get("content_analysis", {})
        
        return {
            "main_topic": content_analysis.get("main_topic", "financial news"),
            "key_actors": content_analysis.get("key_entities", [])[:3],  # Top 3 entities
            "key_numbers": content_analysis.get("key_numbers", [])[:2],  # Top 2 numbers
            "main_action": content_analysis.get("main_action", ""),
            "story_tone": content_analysis.get("tone", "analytical"),
            "headline": story_analysis.get("headline", "")
        }
    
    def _generate_template_a(self, elements: Dict[str, Any], context: Optional[str]) -> str:
        """
        Template A - Strategic Template with 65% story content
        Single narrative sentence + compact style tag approach
        """
        
        # Step 1: Clean and intelligently prepare title
        clean_title = self._prepare_intelligent_title(elements)
        needs_text = self._analyze_text_necessity(elements, clean_title)
        
        # Step 2: Build story-focused narrative (65% of tokens)
        story_narrative = self._build_story_narrative(elements)
        
        # Step 3: Add text element if needed
        text_element = f" with text '{clean_title}'" if needs_text else ""
        
        # Step 4: Template A format: STRONG Novatide Blueprint Style
        prompt = f"TECHNICAL BLUEPRINT ILLUSTRATION: {story_narrative}{text_element}. MANDATORY: Dark charcoal background #{self.BRAND_PALETTE.split(',')[0][1:]}, primary elements in vibrant orange #{self.BRAND_PALETTE.split(',')[1][1:]}, secondary elements in golden orange #{self.BRAND_PALETTE.split(',')[2][1:]}, text/lines in white #{self.BRAND_PALETTE.split(',')[3][1:]}. STYLE: Flat vector blueprint design, technical grid pattern, Figtree font. FORBIDDEN: Photography, 3D perspective, gradients, realistic textures, any colors not specified above"
        
        return self._ensure_char_limit(prompt)
    
    def _prepare_intelligent_title(self, elements: Dict[str, Any]) -> str:
        """Clean title by removing numbers, symbols, and unnecessary elements."""
        import re
        
        headline = elements.get("headline", "")
        if not headline:
            # Create from story elements
            if elements["key_actors"] and elements["key_numbers"]:
                headline = f"{elements['key_actors'][0]} {elements['key_numbers'][0]}"
            else:
                headline = elements["main_topic"]
        
        # Clean the title step by step
        clean_title = headline
        
        # Remove leading numbers and dashes (e.g., "4 - " or "1 - ")
        clean_title = re.sub(r'^\d+\s*[-_]\s*', '', clean_title)
        
        # Remove file extensions
        clean_title = re.sub(r'\.txt$', '', clean_title, flags=re.IGNORECASE)
        
        # Replace underscores with spaces
        clean_title = re.sub(r'_+', ' ', clean_title)
        
        # Keep only alphanumeric, spaces, and common punctuation (preserve dollar amounts)
        clean_title = re.sub(r'[^\w\s\'\"\$\%\,\.\!\?\:\;0-9]', ' ', clean_title)
        
        # Clean up multiple spaces
        clean_title = re.sub(r'\s+', ' ', clean_title).strip()
        
        # Smart truncation - try to keep complete words and avoid cutting mid-word
        if len(clean_title) > 80:
            # Find the last space before character 75 to avoid cutting words
            truncate_point = clean_title.rfind(' ', 0, 75)
            if truncate_point > 40:  # Only truncate if we have a reasonable amount of text
                clean_title = clean_title[:truncate_point].strip()
            else:
                clean_title = clean_title[:75].strip()
        
        return clean_title if clean_title else elements["main_topic"]
    
    def _analyze_text_necessity(self, elements: Dict[str, Any], title: str) -> bool:
        """Determine if image needs text overlay based on content analysis."""
        
        # Always include text for financial/news content with specific data
        if elements.get("key_numbers") and any(term in title.lower() for term in 
                                              ['billion', 'million', 'trillion', '%', 'dollar', '$']):
            return True
            
        # Include text for company/entity names
        if elements.get("key_actors") and any(actor.lower() in title.lower() 
                                              for actor in elements["key_actors"]):
            return True
            
        # Include for market movements or price changes
        if any(term in title.lower() for term in 
               ['push', 'past', 'boom', 'rally', 'siphon', 'grab', 'trades']):
            return True
            
        # Skip text for abstract concepts that work better as pure visual
        if any(term in title.lower() for term in 
               ['wrapped', 'overhang', 'platform', 'portfolio']):
            return False
            
        # Default: include text for clarity
        return True
    
    def _build_story_narrative(self, elements: Dict[str, Any]) -> str:
        """Build the main story narrative using 65% of available tokens."""
        
        # Extract key story elements
        actors = elements.get("key_actors", [])
        numbers = elements.get("key_numbers", [])
        topic = elements["main_topic"]
        action = elements.get("main_action", "")
        
        # Build narrative focusing on story nouns and verbs
        if actors and numbers and action:
            narrative = f"{actors[0]} {action} {numbers[0]} in {topic}"
        elif actors and numbers:
            narrative = f"{actors[0]} reaches {numbers[0]} in {topic} market"
        elif numbers and action:
            narrative = f"{topic} {action} {numbers[0]} milestone"
        elif actors and action:
            narrative = f"{actors[0]} {action} in {topic} sector"
        else:
            narrative = f"{topic} market development"
            
        # Get visual metaphor
        visual = self._get_news_visual(topic)
        
        return f"{narrative} shown as {visual}"
    
    def _ensure_char_limit(self, prompt: str) -> str:
        """Ensure prompt stays under 850 character limit."""
        if len(prompt) <= self.char_limit:
            return prompt
            
        # Truncate while preserving style tags
        if '--palette' in prompt:
            narrative_part = prompt.split('--palette')[0].strip()
            style_part = '--palette' + prompt.split('--palette')[1]
            
            # Reduce narrative to fit
            available_chars = self.char_limit - len(style_part) - 5  # buffer
            if len(narrative_part) > available_chars:
                narrative_part = narrative_part[:available_chars].strip()
                
            return f"{narrative_part}. {style_part}"
        else:
            return prompt[:self.char_limit]
    
    def _generate_template_b(self, elements: Dict[str, Any], context: Optional[str]) -> str:
        """
        Template B - Context line → visual line approach
        Factual context first, then visual command with style footer
        """
        
        # Step 1: Build factual context line (story-focused)
        clean_title = self._prepare_intelligent_title(elements)
        context_line = self._build_context_line(elements)
        
        # Step 2: Build visual command line
        visual_line = self._build_visual_command(elements, clean_title)
        
        # Step 3: Template B format: context → visual → style
        prompt = f"{context_line}. {visual_line}. --palette {self.BRAND_PALETTE}; {self.BRAND_STYLE_TAG}. {self.NEGATIVE_CLAUSE}."
        
        return self._ensure_char_limit(prompt)
    
    def _build_context_line(self, elements: Dict[str, Any]) -> str:
        """Build factual context focusing on story elements."""
        
        actors = elements.get("key_actors", [])
        numbers = elements.get("key_numbers", [])
        topic = elements["main_topic"]
        
        if actors and numbers:
            return f"{actors[0]} reports {numbers[0]} impact in {topic} market"
        elif numbers:
            return f"{topic} shows {numbers[0]} movement in financial markets"  
        elif actors:
            return f"{actors[0]} announces development in {topic} sector"
        else:
            return f"{topic} experiences significant market activity"
    
    def _build_visual_command(self, elements: Dict[str, Any], title: str) -> str:
        """Build visual command with optional text."""
        
        visual = self._get_news_visual(elements["main_topic"])
        needs_text = self._analyze_text_necessity(elements, title)
        
        text_part = f" with '{title}' text" if needs_text else ""
        return f"Visualized as {visual}{text_part}"
    
    def _generate_template_c(self, elements: Dict[str, Any], context: Optional[str]) -> str:
        """
        Template C - Ultra-Simple 2D
        Minimal flat design with essential text only
        """
        
        # Extract core elements and create simple title
        subject = elements["key_actors"][0] if elements["key_actors"] else elements["main_topic"]
        topic = elements["main_topic"]
        simple_title = f"{topic} News"
        
        # Create ultra-simple 2D prompt
        prompt = f"Simple flat 2D graphic about {subject} in {topic}, with title '{simple_title}', minimalist style, navy blue and orange colors only, completely flat design, no 3D, no shadows, no depth"
        
        return prompt
    
    def _get_news_visual(self, topic: str) -> str:
        """Get conceptual visual metaphor for topic."""
        visual_concepts = {
            "bitcoin": "golden coins and rising arrows",
            "ethereum": "interconnected network nodes", 
            "crypto": "digital currency symbols",
            "regulation": "balance scales with documents",
            "trading": "upward and downward trend arrows",
            "market": "flowing charts and graphs",
            "treasury": "vault with digital assets",
            "investment": "growing bar charts",
            "price": "ascending price curves",
            "rally": "upward momentum arrows",
            "decline": "downward trending lines",
            "analysis": "organized data charts",
            "supply": "flow diagrams",
            "microstrategy": "corporate building with bitcoin symbols",
            "default": "structured infographic elements"
        }
        
        topic_lower = topic.lower()
        for key, visual in visual_concepts.items():
            if key in topic_lower:
                return visual
                
        return visual_concepts["default"]
    
    def _validate_and_truncate(self, prompt: str) -> str:
        """Ensure prompt meets character limit."""
        if len(prompt) <= self.char_limit:
            return prompt
            
        # Truncate preserving essential elements
        essential_parts = prompt.split(". ")
        truncated = ""
        
        for part in essential_parts:
            test_addition = truncated + part + ". "
            if len(test_addition) <= self.char_limit - 50:  # Leave buffer
                truncated = test_addition
            else:
                break
        
        # Ensure we have negative clause
        if self.NEGATIVE_CLAUSE not in truncated:
            truncated = truncated.rstrip(". ") + f". {self.NEGATIVE_CLAUSE}"
        
        return truncated[:self.char_limit]
    
    def _calculate_story_ratio(self, prompt: str, elements: Dict[str, Any]) -> float:
        """Calculate what percentage of prompt is devoted to story content."""
        story_words = set()
        
        # Add story-specific words
        for actor in elements["key_actors"]:
            story_words.update(actor.lower().split())
        
        story_words.update(elements["main_topic"].lower().split())
        
        if elements["main_action"]:
            story_words.update(elements["main_action"].lower().split())
        
        # Count story words in prompt
        prompt_words = re.findall(r'\b\w+\b', prompt.lower())
        story_word_count = sum(1 for word in prompt_words if word in story_words)
        
        return story_word_count / len(prompt_words) if prompt_words else 0.0
    
    def _check_brand_compliance(self, prompt: str) -> bool:
        """Quick brand compliance check."""
        required_elements = [
            any(color in prompt for color in ["#0B1D4A", "#FF6C0D", "#F9B208"]),
            "flat" in prompt.lower(),
            "no photo" in prompt.lower() or "no 3d" in prompt.lower()
        ]
        
        return all(required_elements)


# Convenience functions
def generate_template_a_prompt(story_analysis: Dict[str, Any]) -> str:
    """Generate Template A prompt for story."""
    engine = PromptTemplateEngine()
    result = engine.generate_prompt(story_analysis, TemplateType.A_WORKHORSE)
    return result["prompt"]


def generate_template_b_prompt(story_analysis: Dict[str, Any]) -> str:
    """Generate Template B prompt for story."""
    engine = PromptTemplateEngine()
    result = engine.generate_prompt(story_analysis, TemplateType.B_NUANCED)
    return result["prompt"]


def generate_template_c_prompt(story_analysis: Dict[str, Any]) -> str:
    """Generate Template C prompt for story."""
    engine = PromptTemplateEngine()
    result = engine.generate_prompt(story_analysis, TemplateType.C_FALLBACK)
    return result["prompt"]