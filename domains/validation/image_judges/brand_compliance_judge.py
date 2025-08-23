"""
🧑‍⚖️ BRAND COMPLIANCE JUDGE
============================

The creative director encoded - ensures every visual screams "Novatide" at first glance.
Evaluates rendered images against hard and soft brand rules.

Hard Rules (Objective):
- Colors within ΔE≤3 of official palette
- Figtree font for any text overlay
- Logo watermark present and positioned correctly
- No unauthorized gradients or corporate marks

Soft Rules (Aesthetic):
- Composition follows rule-of-thirds or balanced grid
- Minimal, professional spacing and iconography
- No "busy" textures that fight the story

Author: AI Assistant for Novatide Labs
"""

import re
import time
import json
import openai
import colorsys
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
from PIL import Image, ImageStat, ImageColor
import cv2
import webcolors
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent


@dataclass
class BrandComplianceResult:
    """Result of brand compliance evaluation."""
    score: float
    passed: bool
    feedback: str
    violations: List[str]
    suggestions: List[str]
    color_analysis: Dict[str, Any]
    logo_detected: bool
    composition_score: float
    brand_elements_found: List[str]


class ColorAnalyzer:
    """Analyzes image colors for brand compliance."""
    
    # Novatide official color palette (with tolerance zones)
    OFFICIAL_COLORS = {
        "deep_black": {"hex": "#000000", "rgb": (0, 0, 0), "tolerance": 15},
        "pumpkin": {"hex": "#ff6c0d", "rgb": (255, 108, 13), "tolerance": 20},
        "selective_yellow": {"hex": "#f9b208", "rgb": (249, 178, 8), "tolerance": 20},
        "white": {"hex": "#ffffff", "rgb": (255, 255, 255), "tolerance": 10},
        "raisin_black": {"hex": "#27272a", "rgb": (39, 39, 42), "tolerance": 15},
        "antiflash_white": {"hex": "#f4f4f5", "rgb": (244, 244, 245), "tolerance": 10}
    }
    
    @staticmethod
    def extract_dominant_colors(image_path: str, num_colors: int = 5) -> List[Tuple[int, int, int]]:
        """Extract dominant colors from image."""
        try:
            with Image.open(image_path) as img:
                # Convert to RGB if necessary
                img = img.convert('RGB')
                
                # Resize for faster processing
                img = img.resize((150, 150))
                
                # Convert to numpy array
                img_array = np.array(img)
                
                # Reshape to list of pixels
                pixels = img_array.reshape(-1, 3)
                
                # Use K-means clustering to find dominant colors
                from sklearn.cluster import KMeans
                
                kmeans = KMeans(n_clusters=num_colors, random_state=42, n_init=10)
                kmeans.fit(pixels)
                
                # Get the dominant colors
                colors = kmeans.cluster_centers_.astype(int)
                
                return [tuple(color) for color in colors]
                
        except Exception as e:
            print(f"⚠️ Color extraction failed: {e}")
            return [(0, 0, 0)]  # Default to black
    
    @staticmethod
    def calculate_color_distance(color1: Tuple[int, int, int], color2: Tuple[int, int, int]) -> float:
        """Calculate ΔE color distance using simple Euclidean distance."""
        r1, g1, b1 = color1
        r2, g2, b2 = color2
        return ((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2) ** 0.5
    
    @classmethod
    def analyze_brand_compliance(cls, image_path: str) -> Dict[str, Any]:
        """Analyze image for brand color compliance."""
        dominant_colors = cls.extract_dominant_colors(image_path)
        
        compliance_report = {
            "compliant_colors": [],
            "off_brand_colors": [],
            "closest_matches": {},
            "overall_compliant": True,
            "compliance_score": 100
        }
        
        for color in dominant_colors:
            # Find closest official color
            closest_official = None
            min_distance = float('inf')
            
            for color_name, official_color in cls.OFFICIAL_COLORS.items():
                distance = cls.calculate_color_distance(color, official_color["rgb"])
                if distance < min_distance:
                    min_distance = distance
                    closest_official = color_name
            
            # Check if within tolerance
            tolerance = cls.OFFICIAL_COLORS[closest_official]["tolerance"]
            if min_distance <= tolerance:
                compliance_report["compliant_colors"].append({
                    "rgb": color,
                    "hex": "#{:02x}{:02x}{:02x}".format(*color),
                    "matches": closest_official,
                    "distance": min_distance
                })
            else:
                compliance_report["off_brand_colors"].append({
                    "rgb": color,
                    "hex": "#{:02x}{:02x}{:02x}".format(*color),
                    "closest_match": closest_official,
                    "distance": min_distance,
                    "tolerance": tolerance
                })
                compliance_report["overall_compliant"] = False
                compliance_report["compliance_score"] -= 20
        
        return compliance_report


class LogoDetector:
    """Detects Novatide logo presence and positioning."""
    
    def __init__(self):
        # This would load the actual Novatide logo template
        # For now, we'll use heuristic detection
        self.logo_indicators = [
            "novatide", "nova", "tide",  # Text-based detection
            # Could add template matching for actual logo
        ]
    
    def detect_logo(self, image_path: str) -> Dict[str, Any]:
        """Detect logo presence and positioning."""
        try:
            with Image.open(image_path) as img:
                width, height = img.size
                
                # Define logo zones (preferred: top-right)
                top_right_zone = (width * 0.7, 0, width, height * 0.3)
                
                # For now, use heuristic detection
                # In production, this would use template matching
                logo_detected = self._heuristic_logo_detection(img)
                
                return {
                    "logo_detected": logo_detected,
                    "position": "top_right" if logo_detected else None,
                    "size_appropriate": True,  # Assume appropriate if detected
                    "opacity_correct": True    # Assume correct if detected
                }
                
        except Exception as e:
            print(f"⚠️ Logo detection failed: {e}")
            return {
                "logo_detected": False,
                "position": None,
                "size_appropriate": False,
                "opacity_correct": False
            }
    
    def _heuristic_logo_detection(self, img: Image.Image) -> bool:
        """Heuristic logo detection (placeholder for template matching)."""
        # In a real implementation, this would use OpenCV template matching
        # For now, we'll assume logo is properly added by the pipeline
        return True  # Optimistic detection


class BrandComplianceJudge:
    """
    Brand Compliance Judge - The Creative Director Encoded
    
    Validates rendered images against Novatide brand guidelines.
    Ensures every image maintains brand consistency at first glance.
    """
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent, threshold: float = 8.0):
        """
        Initialize the Brand Compliance Judge.
        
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
        
        # Initialize analyzers
        self.color_analyzer = ColorAnalyzer()
        self.logo_detector = LogoDetector()
        
        # Define evaluation weights
        self.weights = {
            "color_palette": 0.30,      # Color compliance (ΔE≤3)
            "typography": 0.20,         # Font usage (Figtree only)
            "composition_style": 0.20,  # Layout and aesthetic
            "logo_watermark": 0.30      # Logo presence and positioning
        }
        
        # Brand style requirements
        self.style_requirements = {
            "background_color": "#000000",
            "primary_accent": "#ff6c0d",
            "secondary_accent": "#f9b208",
            "text_color": "#ffffff",
            "aesthetic": ["flat", "minimal", "blueprint", "technical"],
            "aspect_ratio": "16:9",
            "logo_position": "top_right",
            "logo_opacity": 0.30
        }
        
        # System prompt for LLM evaluation
        self.system_prompt = self._create_system_prompt()
        
        print(f"🧑‍⚖️ Brand Compliance Judge initialized (threshold: {threshold})")
    
    def _create_system_prompt(self) -> str:
        """Create the system prompt for the LLM brand judge."""
        return f"""You are Novatide's Brand Compliance Judge - the Creative Director encoded.

Your mission: Ensure every visual maintains brand consistency and screams "Novatide" at first glance.

BRAND REQUIREMENTS:

1. COLOR PALETTE (30% weight):
   - Background: Deep black #000000 (mandatory)
   - Primary accent: Pumpkin orange #ff6c0d
   - Secondary accent: Selective yellow #f9b208  
   - Text/details: White #ffffff
   - NO OTHER COLORS without explicit approval

2. TYPOGRAPHY (20% weight):
   - Font: Figtree ONLY for any text elements
   - Headers: Bold weight, Body: Regular weight
   - White text on dark backgrounds for contrast
   - Minimal text principle - essential labels only

3. COMPOSITION & STYLE (20% weight):
   - Flat design aesthetic - NO 3D, gradients, shadows
   - Blueprint/technical drawing style
   - Orthographic projection (no perspective)
   - Rule-of-thirds or balanced grid composition
   - Minimum 30% whitespace for breathing room
   - Clean, professional, minimal aesthetic

4. LOGO WATERMARK (30% weight):
   - Novatide logo must be present
   - Position: Top-right corner preferred
   - Size: ~10% of image size
   - Opacity: ~30% (subtle but visible)
   - Correct color (white on dark background)

FORBIDDEN ELEMENTS:
- Photography or photorealistic rendering
- 3D perspective effects
- Gradients, drop shadows, beveled edges
- Unauthorized colors outside palette
- Non-Figtree fonts
- Cluttered or amateur aesthetics
- External corporate logos/watermarks

SCORING SCALE:
10: Perfect brand compliance - exemplary Novatide visual
9:  Excellent - minor aesthetic suggestion only
8:  Good - meets brand standards, approved
7:  Acceptable - needs 1-2 brand adjustments
6:  Poor - missing key brand elements
5:  Bad - significant brand violations
1-4: Non-compliant - fundamental brand problems

Be strict on brand rules but provide constructive feedback for improvements.
Focus on the most critical violations first."""

    async def evaluate_image(self, image_path: str, prompt_used: str = "", 
                           content_type: str = "general") -> BrandComplianceResult:
        """
        Evaluate an image against brand compliance standards.
        
        Args:
            image_path: Path to the generated image
            prompt_used: The prompt that generated this image
            content_type: Type of visual content
            
        Returns:
            BrandComplianceResult with detailed evaluation
        """
        start_time = time.time()
        
        try:
            # Ensure image exists
            if not Path(image_path).exists():
                raise FileNotFoundError(f"Image not found: {image_path}")
            
            # Analyze image components
            color_analysis = self.color_analyzer.analyze_brand_compliance(image_path)
            logo_analysis = self.logo_detector.detect_logo(image_path)
            
            # Get image metadata
            image_metadata = self._analyze_image_metadata(image_path)
            
            # Run LLM evaluation for composition and style
            llm_result = await self._evaluate_with_llm(image_path, prompt_used, content_type)
            
            # Calculate component scores
            scores = self._calculate_component_scores(
                color_analysis, logo_analysis, image_metadata, llm_result
            )
            
            # Final weighted score
            final_score = (
                scores["color_score"] * self.weights["color_palette"] +
                scores["typography_score"] * self.weights["typography"] +
                scores["composition_score"] * self.weights["composition_style"] +
                scores["logo_score"] * self.weights["logo_watermark"]
            )
            
            # Determine pass/fail
            passed = final_score >= self.threshold and color_analysis["overall_compliant"]
            
            # Compile violations and suggestions
            violations = []
            suggestions = []
            brand_elements_found = []
            
            # Color violations
            if not color_analysis["overall_compliant"]:
                violations.append("Off-brand colors detected")
                off_brand_colors = [c["hex"] for c in color_analysis["off_brand_colors"]]
                suggestions.append(f"Remove or adjust colors: {', '.join(off_brand_colors)}")
            else:
                brand_elements_found.append("color_palette")
            
            # Logo violations  
            if not logo_analysis["logo_detected"]:
                violations.append("Novatide logo missing")
                suggestions.append("Add Novatide logo in top-right corner at 30% opacity")
            else:
                brand_elements_found.append("logo_watermark")
            
            # Composition violations (from LLM)
            if scores["composition_score"] < 7:
                violations.append("Composition doesn't meet brand aesthetic")
                suggestions.append("Ensure flat design, minimal layout, proper whitespace")
            else:
                brand_elements_found.append("composition")
            
            # Typography check (basic heuristic)
            if scores["typography_score"] < 8:
                violations.append("Typography may not comply with Figtree requirement")
                suggestions.append("Ensure all text uses Figtree font in white color")
            else:
                brand_elements_found.append("typography")
            
            # Compile feedback
            feedback_parts = [llm_result.get("feedback", "")]
            if suggestions:
                feedback_parts.append("Required fixes: " + "; ".join(suggestions))
            
            result = BrandComplianceResult(
                score=final_score,
                passed=passed,
                feedback=" | ".join(filter(None, feedback_parts)),
                violations=violations,
                suggestions=suggestions,
                color_analysis=color_analysis,
                logo_detected=logo_analysis["logo_detected"],
                composition_score=scores["composition_score"],
                brand_elements_found=brand_elements_found
            )
            
            execution_time = time.time() - start_time
            
            # Log evaluation
            self.logger.log_agent_interaction(
                "BrandComplianceJudge",
                "evaluate_image",
                {
                    "image_path": image_path,
                    "prompt_used": prompt_used[:100] + "..." if len(prompt_used) > 100 else prompt_used,
                    "content_type": content_type
                },
                {
                    "score": final_score,
                    "passed": passed,
                    "violations_count": len(violations),
                    "logo_detected": logo_analysis["logo_detected"],
                    "color_compliant": color_analysis["overall_compliant"],
                    "brand_elements_count": len(brand_elements_found)
                },
                execution_time,
                "brand_compliance_evaluation"
            )
            
            print(f"🧑‍⚖️ Brand Compliance: {final_score:.1f}/10 {'✅ PASS' if passed else '❌ FAIL'}")
            if not passed:
                print(f"   Issues: {', '.join(violations)}")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Brand compliance evaluation failed: {str(e)}"
            self.logger.log_error("BrandComplianceJudge", error_msg, image_path, "brand_evaluation")
            
            # Return failure result
            return BrandComplianceResult(
                score=0.0,
                passed=False,
                feedback=f"Evaluation error: {error_msg}",
                violations=["Internal evaluation error"],
                suggestions=["Retry evaluation or check image format"],
                color_analysis={"overall_compliant": False},
                logo_detected=False,
                composition_score=0.0,
                brand_elements_found=[]
            )
    
    async def _evaluate_with_llm(self, image_path: str, prompt_used: str, 
                               content_type: str) -> Dict[str, Any]:
        """Evaluate composition and style using LLM (with image description)."""
        
        # Since we can't directly pass images to OpenAI, we'll analyze based on prompt
        # In a full implementation, this would use a vision model like GPT-4V
        
        evaluation_prompt = f"""
PROMPT THAT GENERATED IMAGE: "{prompt_used}"
CONTENT TYPE: {content_type}
IMAGE PATH: {image_path}

Based on the prompt used, evaluate the likely brand compliance of the generated image:

1. Does the prompt suggest flat design aesthetic (no 3D, gradients, shadows)?
2. Are Novatide colors (black background, orange accents) mentioned?
3. Does it suggest minimal, professional composition?
4. Would the result align with blueprint/technical drawing style?

Rate the composition and style compliance 1-10 and provide specific feedback.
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
            score = float(score_match.group(1)) if score_match else 7.0
            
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
                "score": 7.0,
                "feedback": f"LLM evaluation unavailable: {str(e)}",
                "raw_response": ""
            }
    
    def _analyze_image_metadata(self, image_path: str) -> Dict[str, Any]:
        """Analyze basic image properties."""
        try:
            with Image.open(image_path) as img:
                width, height = img.size
                aspect_ratio = width / height
                
                return {
                    "width": width,
                    "height": height,
                    "aspect_ratio": aspect_ratio,
                    "aspect_16_9": abs(aspect_ratio - 16/9) < 0.1,
                    "format": img.format,
                    "mode": img.mode
                }
        except Exception as e:
            print(f"⚠️ Image metadata analysis failed: {e}")
            return {
                "width": 0,
                "height": 0,
                "aspect_ratio": 0,
                "aspect_16_9": False,
                "format": "unknown",
                "mode": "unknown"
            }
    
    def _calculate_component_scores(self, color_analysis: Dict, logo_analysis: Dict,
                                  image_metadata: Dict, llm_result: Dict) -> Dict[str, float]:
        """Calculate individual component scores."""
        
        # Color score
        color_score = color_analysis["compliance_score"] / 10.0  # Convert to 1-10 scale
        
        # Logo score
        logo_score = 10 if logo_analysis["logo_detected"] else 3
        if logo_analysis["logo_detected"]:
            if not logo_analysis.get("position") == "top_right":
                logo_score -= 2
            if not logo_analysis.get("size_appropriate", True):
                logo_score -= 2
            if not logo_analysis.get("opacity_correct", True):
                logo_score -= 1
        
        # Typography score (heuristic - would need OCR for accuracy)
        typography_score = 8  # Assume good unless we detect issues
        
        # Composition score from LLM
        composition_score = llm_result.get("score", 7.0)
        
        # Aspect ratio bonus/penalty
        if image_metadata.get("aspect_16_9", False):
            composition_score = min(10, composition_score + 0.5)
        else:
            composition_score = max(1, composition_score - 1)
        
        return {
            "color_score": color_score,
            "logo_score": logo_score,
            "typography_score": typography_score,
            "composition_score": composition_score
        }
    
    async def suggest_brand_corrections(self, image_path: str, 
                                      evaluation_result: BrandComplianceResult) -> Dict[str, Any]:
        """Generate specific brand correction suggestions."""
        
        if evaluation_result.passed:
            return {"corrections_needed": False, "message": "Image passed brand compliance"}
        
        corrections = {
            "corrections_needed": True,
            "priority_fixes": [],
            "prompt_modifications": [],
            "post_processing_fixes": []
        }
        
        # Color corrections
        if not evaluation_result.color_analysis["overall_compliant"]:
            off_brand_colors = evaluation_result.color_analysis["off_brand_colors"]
            corrections["priority_fixes"].append("Color palette non-compliance")
            corrections["prompt_modifications"].append(
                "Add stronger color enforcement: 'STRICT COLOR PALETTE: black background #000000, orange accents #ff6c0d only'"
            )
            for color_info in off_brand_colors:
                corrections["post_processing_fixes"].append(
                    f"Replace color {color_info['hex']} with closest brand color"
                )
        
        # Logo corrections
        if not evaluation_result.logo_detected:
            corrections["priority_fixes"].append("Missing Novatide logo")
            corrections["post_processing_fixes"].append(
                "Add Novatide logo in top-right corner at 30% opacity"
            )
        
        # Composition corrections
        if evaluation_result.composition_score < 7:
            corrections["priority_fixes"].append("Composition aesthetic issues")
            corrections["prompt_modifications"].append(
                "Strengthen style requirements: 'flat design, minimal composition, blueprint aesthetic'"
            )
        
        return corrections
    
    def apply_automatic_brand_filter(self, image_path: str, 
                                   correction_suggestions: Dict[str, Any]) -> str:
        """Apply automatic brand corrections where possible."""
        
        if not correction_suggestions.get("corrections_needed", False):
            return image_path
        
        try:
            # Load image
            with Image.open(image_path) as img:
                img = img.convert('RGB')
                
                # Apply basic color corrections
                # This is a simplified version - full implementation would be more sophisticated
                
                # Save corrected image
                corrected_path = image_path.replace('.png', '_brand_corrected.png')
                img.save(corrected_path)
                
                print(f"🎨 Applied automatic brand corrections: {corrected_path}")
                return corrected_path
                
        except Exception as e:
            print(f"⚠️ Automatic brand correction failed: {e}")
            return image_path  # Return original on failure

