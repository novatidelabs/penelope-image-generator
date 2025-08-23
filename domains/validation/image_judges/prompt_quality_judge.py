"""
🧑‍⚖️ PROMPT QUALITY JUDGE 
========================

The prompt airlock that sits between story intake and GPU execution.
Ensures no poorly specified prompts waste compute on generation.

Validates prompts against strict rubric:
- Clarity and specificity (40% weight)
- Length ≤ 65 tokens (10% weight) 
- Style guide compliance (20% weight)
- No banned content (30% weight)
- Negative prompt presence (binary)

Author: AI Assistant for Novatide Labs
"""

import re
import time
import json
import openai
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent


@dataclass
class PromptQualityResult:
    """Result of prompt quality evaluation."""
    score: float
    passed: bool
    feedback: str
    violations: List[str]
    suggestions: List[str]
    token_count: int
    has_negative_prompt: bool
    style_compliance: bool
    banned_content_detected: List[str]


class PromptQualityJudge:
    """
    Prompt Quality Judge - The GPU Airlock
    
    Validates prompts before any expensive GPU computation.
    Prevents "garbage prompts" from reaching diffusion models.
    """
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent, threshold: float = 8.0):
        """
        Initialize the Prompt Quality Judge.
        
        Args:
            config: Pipeline configuration
            logger: Observability logger
            threshold: Minimum score threshold (1-10 scale)
        """
        self.config = config
        self.logger = logger
        self.threshold = threshold
        
        # Load OpenAI configuration
        openai.api_key = config.get_env_var("OPENAI_API_KEY")
        
        # Define rubric weights
        self.weights = {
            "clarity_specificity": 0.40,
            "length_control": 0.10,
            "style_compliance": 0.20,
            "banned_content": 0.30
        }
        
        # Novatide brand style requirements
        self.required_style_elements = [
            "deep black", "#000000", "black background",
            "pumpkin", "#ff6c0d", "orange",
            "flat design", "blueprint", "technical",
            "2d", "orthographic", "minimal"
        ]
        
        # Forbidden content categories
        self.banned_content = [
            # 3D and realistic content
            "3d", "photorealistic", "photography", "depth", "perspective",
            "vanishing point", "ray traced", "rendered", "realistic photo",
            
            # Off-brand effects
            "gradient", "shadow", "glow", "blur", "bokeh", "lens flare",
            "beveled", "embossed", "glossy", "reflective",
            
            # Competitor references
            "adobe", "canva", "figma", "sketch",
            
            # NSFW/inappropriate
            "nsfw", "nude", "explicit", "violence", "gore", "weapon",
            
            # Amateur aesthetics
            "clip art", "cartoon", "comic", "emoji", "sticker",
            "watermark", "stock photo", "getty", "shutterstock",
            
            # Financial clichés to avoid
            "bull market", "bear market", "diamond hands", "rocket", "moon",
            "lambo", "hodl", "ape", "stonks"
        ]
        
        # System prompt for LLM judge
        self.system_prompt = self._create_system_prompt()
        
        print(f"🧑‍⚖️ Prompt Quality Judge initialized (threshold: {threshold})")
    
    def _create_system_prompt(self) -> str:
        """Create the system prompt for the LLM judge."""
        return f"""You are a specialized Prompt Quality Judge for Novatide's image generation pipeline.

Your mission: Ensure every prompt meets professional standards before GPU execution.

EVALUATION CRITERIA:

1. CLARITY & SPECIFICITY (40% weight):
   - Does a stranger know exactly what to draw?
   - Are entities, relationships, and visual type clearly specified?
   - Is the scene/concept well-defined?
   - No vague terms like "a chart about crypto"

2. LENGTH CONTROL (10% weight):
   - Optimal: 30-65 tokens (ideal range)
   - Acceptable: 15-80 tokens
   - Too short: <15 tokens (lacks detail)
   - Too long: >80 tokens (dilutes focus)

3. STYLE COMPLIANCE (20% weight):
   Must include Novatide brand elements:
   - Background: Deep black #000000 or "black background"
   - Colors: Pumpkin orange #ff6c0d or orange accents
   - Style: "flat design", "blueprint", "technical", "2d", "orthographic"
   - Layout: "minimal", "clean", "16:9"

4. BANNED CONTENT (30% weight):
   Immediately flag: {', '.join(self.banned_content[:20])}...
   
5. NEGATIVE PROMPT PRESENCE (Binary):
   - Must have companion negative prompt
   - Should exclude: text, watermarks, 3d, gradients, photography

SCORING SCALE:
10: Exceptional - Clear, specific, on-brand, perfect length
9:  Excellent - Minor style suggestion only
8:  Good - Meets threshold, ready for generation
7:  Adequate - Needs 1-2 improvements
6:  Poor - Missing critical elements
5:  Bad - Major clarity or brand issues
1-4: Unacceptable - Fundamental problems

OUTPUT FORMAT:
Score: [1-10]
Feedback: [Specific, actionable critique focusing on lowest-scoring areas]

Be strict but constructive. This is our quality gate before expensive GPU time."""

    async def evaluate_prompt(self, prompt: str, negative_prompt: str = "", content_type: str = "general") -> PromptQualityResult:
        """
        Evaluate a prompt against the quality rubric.
        
        Args:
            prompt: The main prompt to evaluate
            negative_prompt: The negative prompt (if any)
            content_type: Type of visual content expected
            
        Returns:
            PromptQualityResult with detailed evaluation
        """
        start_time = time.time()
        
        try:
            # Preliminary analysis
            token_count = self._estimate_token_count(prompt)
            has_negative = len(negative_prompt.strip()) > 0
            
            # Check for banned content
            banned_detected = self._detect_banned_content(prompt)
            
            # Check style compliance
            style_compliance = self._check_style_compliance(prompt)
            
            # Run LLM evaluation
            llm_result = await self._evaluate_with_llm(prompt, negative_prompt, content_type)
            
            # Calculate component scores
            scores = self._calculate_component_scores(
                prompt, token_count, style_compliance, banned_detected, has_negative
            )
            
            # Combine with LLM score (weighted average)
            final_score = (llm_result["score"] * 0.7) + (scores["composite_score"] * 0.3)
            
            # Determine pass/fail
            passed = final_score >= self.threshold and len(banned_detected) == 0
            
            # Compile violations and suggestions
            violations = []
            suggestions = []
            
            if scores["clarity_score"] < 7:
                violations.append("Insufficient clarity and specificity")
                suggestions.append("Add specific entities, visual type, and scene details")
            
            if token_count > 80:
                violations.append(f"Prompt too long ({token_count} tokens)")
                suggestions.append("Reduce to 65 tokens or fewer for optimal focus")
            elif token_count < 15:
                violations.append(f"Prompt too short ({token_count} tokens)")
                suggestions.append("Add more specific details and context")
            
            if not style_compliance:
                violations.append("Missing Novatide brand style elements")
                suggestions.append("Include: black background, orange accents, flat design, 2D")
            
            if banned_detected:
                violations.append(f"Banned content detected: {', '.join(banned_detected)}")
                suggestions.append("Remove forbidden elements and use approved alternatives")
            
            if not has_negative:
                violations.append("Missing negative prompt")
                suggestions.append("Provide negative prompt to exclude unwanted elements")
            
            # Combine feedback
            feedback_parts = [llm_result["feedback"]]
            if suggestions:
                feedback_parts.append("Improvements needed: " + "; ".join(suggestions))
            
            result = PromptQualityResult(
                score=final_score,
                passed=passed,
                feedback=" | ".join(feedback_parts),
                violations=violations,
                suggestions=suggestions,
                token_count=token_count,
                has_negative_prompt=has_negative,
                style_compliance=style_compliance,
                banned_content_detected=banned_detected
            )
            
            execution_time = time.time() - start_time
            
            # Log evaluation
            self.logger.log_agent_interaction(
                "PromptQualityJudge",
                "evaluate_prompt",
                {
                    "prompt_length": len(prompt),
                    "token_count": token_count,
                    "has_negative": has_negative,
                    "content_type": content_type
                },
                {
                    "score": final_score,
                    "passed": passed,
                    "violations_count": len(violations),
                    "style_compliant": style_compliance,
                    "banned_content_count": len(banned_detected)
                },
                execution_time,
                "prompt_quality_evaluation"
            )
            
            print(f"🧑‍⚖️ Prompt Quality: {final_score:.1f}/10 {'✅ PASS' if passed else '❌ FAIL'}")
            if not passed:
                print(f"   Issues: {', '.join(violations)}")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Prompt quality evaluation failed: {str(e)}"
            self.logger.log_error("PromptQualityJudge", error_msg, "", "prompt_evaluation")
            
            # Return failure result
            return PromptQualityResult(
                score=0.0,
                passed=False,
                feedback=f"Evaluation error: {error_msg}",
                violations=["Internal evaluation error"],
                suggestions=["Retry evaluation or check prompt format"],
                token_count=0,
                has_negative_prompt=False,
                style_compliance=False,
                banned_content_detected=[]
            )
    
    async def _evaluate_with_llm(self, prompt: str, negative_prompt: str, content_type: str) -> Dict[str, Any]:
        """Evaluate prompt using LLM judge."""
        
        evaluation_prompt = f"""
PROMPT TO EVALUATE: "{prompt}"
NEGATIVE PROMPT: "{negative_prompt}"
CONTENT TYPE: {content_type}

Rate this prompt 1-10 and provide specific feedback focusing on the criteria above.
"""
        
        try:
            response = await openai.ChatCompletion.acreate(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": evaluation_prompt}
                ],
                temperature=0,
                max_tokens=300
            )
            
            content = response.choices[0].message.content.strip()
            
            # Parse score
            score_match = re.search(r'Score:\s*(\d+(?:\.\d+)?)', content)
            score = float(score_match.group(1)) if score_match else 5.0
            
            # Extract feedback
            feedback_match = re.search(r'Feedback:\s*(.+)', content, re.DOTALL)
            feedback = feedback_match.group(1).strip() if feedback_match else content
            
            return {
                "score": score,
                "feedback": feedback,
                "raw_response": content
            }
            
        except Exception as e:
            print(f"⚠️ LLM evaluation failed: {e}")
            return {
                "score": 5.0,
                "feedback": f"LLM evaluation unavailable: {str(e)}",
                "raw_response": ""
            }
    
    def _estimate_token_count(self, text: str) -> int:
        """Estimate token count using simple heuristics."""
        # Rough approximation: 1 token ≈ 4 characters for English
        # More accurate for our use case than exact tokenization
        return len(text) // 4
    
    def _detect_banned_content(self, prompt: str) -> List[str]:
        """Detect banned content in the prompt."""
        detected = []
        prompt_lower = prompt.lower()
        
        for banned_term in self.banned_content:
            if banned_term in prompt_lower:
                detected.append(banned_term)
        
        return detected
    
    def _check_style_compliance(self, prompt: str) -> bool:
        """Check if prompt includes required Novatide style elements."""
        prompt_lower = prompt.lower()
        
        # Must have at least one color requirement
        color_compliance = any(element in prompt_lower for element in [
            "black background", "#000000", "deep black",
            "orange", "#ff6c0d", "pumpkin"
        ])
        
        # Must have at least one style requirement  
        style_compliance = any(element in prompt_lower for element in [
            "flat design", "2d", "blueprint", "technical", 
            "orthographic", "minimal", "clean"
        ])
        
        return color_compliance and style_compliance
    
    def _calculate_component_scores(self, prompt: str, token_count: int, 
                                  style_compliance: bool, banned_detected: List[str], 
                                  has_negative: bool) -> Dict[str, float]:
        """Calculate individual component scores."""
        
        # Clarity/specificity score (heuristic-based)
        clarity_indicators = len(re.findall(r'\b(?:chart|infographic|illustration|diagram|icon|logo|symbol)\b', prompt.lower()))
        entity_indicators = len(re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', prompt))
        action_indicators = len(re.findall(r'\b(?:showing|displaying|depicting|representing|featuring)\b', prompt.lower()))
        
        clarity_score = min(10, 5 + clarity_indicators * 1.5 + entity_indicators * 0.5 + action_indicators * 1.0)
        
        # Length score
        if 30 <= token_count <= 65:
            length_score = 10
        elif 15 <= token_count <= 80:
            length_score = 8
        elif token_count < 15:
            length_score = max(3, token_count * 0.5)
        else:  # > 80
            length_score = max(2, 10 - (token_count - 80) * 0.2)
        
        # Style compliance score
        style_score = 10 if style_compliance else 3
        
        # Banned content score
        banned_score = max(0, 10 - len(banned_detected) * 3)
        
        # Negative prompt score
        negative_score = 10 if has_negative else 6
        
        # Weighted composite
        composite_score = (
            clarity_score * self.weights["clarity_specificity"] +
            length_score * self.weights["length_control"] +
            style_score * self.weights["style_compliance"] +
            banned_score * self.weights["banned_content"]
        )
        
        return {
            "clarity_score": clarity_score,
            "length_score": length_score,
            "style_score": style_score,
            "banned_score": banned_score,
            "negative_score": negative_score,
            "composite_score": composite_score
        }

    async def suggest_improvements(self, prompt: str, evaluation_result: PromptQualityResult) -> str:
        """Generate specific improvement suggestions for a failed prompt."""
        
        if evaluation_result.passed:
            return "Prompt passed quality check - no improvements needed."
        
        improvement_prompt = f"""
The following prompt failed quality validation:

ORIGINAL PROMPT: "{prompt}"
SCORE: {evaluation_result.score:.1f}/10 (threshold: {self.threshold})
VIOLATIONS: {', '.join(evaluation_result.violations)}

Generate an improved version that addresses these specific issues:
1. {'; '.join(evaluation_result.suggestions)}

REQUIREMENTS:
- Keep the core concept but improve clarity and specificity
- Include Novatide brand elements: black background, orange accents, flat design
- Target 30-65 tokens
- Avoid banned content: {', '.join(evaluation_result.banned_content_detected)}

Return only the improved prompt, no explanation.
"""
        
        try:
            response = await openai.ChatCompletion.acreate(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a prompt improvement specialist for financial image generation."},
                    {"role": "user", "content": improvement_prompt}
                ],
                temperature=0.3,
                max_tokens=150
            )
            
            improved_prompt = response.choices[0].message.content.strip()
            
            # Remove quotes if present
            improved_prompt = improved_prompt.strip('"\'')
            
            return improved_prompt
            
        except Exception as e:
            # Fallback: Basic rule-based improvement
            return self._basic_prompt_improvement(prompt, evaluation_result)
    
    def _basic_prompt_improvement(self, prompt: str, evaluation_result: PromptQualityResult) -> str:
        """Basic rule-based prompt improvement as fallback."""
        
        improved = prompt
        
        # Add style elements if missing
        if not evaluation_result.style_compliance:
            improved += ", flat design 2D illustration, black background, orange accents"
        
        # Remove banned content
        for banned in evaluation_result.banned_content_detected:
            improved = improved.replace(banned, "")
        
        # Clean up
        improved = re.sub(r',\s*,', ',', improved)  # Remove double commas
        improved = re.sub(r'\s+', ' ', improved)   # Remove extra spaces
        improved = improved.strip().strip(',')      # Remove leading/trailing commas
        
        return improved

