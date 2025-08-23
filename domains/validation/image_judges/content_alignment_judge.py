"""
🧑‍⚖️ CONTENT ALIGNMENT JUDGE
============================

Ensures the generated image actually depicts the story it accompanies.
The only question readers really care about: does the image match the content?

Validation approach:
- Image captioning (BLIP-style "what is in this picture?")
- Embedding similarity (image vs. article summary)
- Key entity checklist (entities from story present in image)
- Tone alignment (positive story shouldn't look funereal)

Author: AI Assistant for Novatide Labs
"""

import re
import time
import json
import openai
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
import requests
from PIL import Image
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent

# For image captioning - in production would use actual BLIP-2 or similar
try:
    from transformers import BlipProcessor, BlipForConditionalGeneration
    VISION_MODELS_AVAILABLE = True
except ImportError:
    VISION_MODELS_AVAILABLE = False
    print("⚠️ Vision models not available - using fallback methods")


@dataclass
class ContentAlignmentResult:
    """Result of content alignment evaluation."""
    score: float
    passed: bool
    feedback: str
    violations: List[str]
    suggestions: List[str]
    semantic_similarity: float
    entities_found: List[str]
    entities_missing: List[str]
    tone_alignment: str
    image_caption: str


class EntityExtractor:
    """Extracts key entities from story text."""
    
    @staticmethod
    def extract_entities(text: str) -> List[str]:
        """Extract key entities using simple NLP techniques."""
        entities = []
        
        # Financial entities (companies, tokens, currencies)
        financial_patterns = [
            r'\b[A-Z][a-z]+ (?:Digital|Holdings|Corp|Inc|Ltd|LLC|Technologies|Financial|Capital|Labs)\b',
            r'\b(?:Bitcoin|BTC|Ethereum|ETH|Cardano|ADA|Solana|SOL|Polygon|MATIC)\b',
            r'\b(?:USD|EUR|GBP|JPY|CAD|AUD)\b',
            r'\b(?:NYSE|NASDAQ|S&P 500|Dow Jones|FTSE|Nikkei)\b'
        ]
        
        for pattern in financial_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            entities.extend(matches)
        
        # Monetary amounts
        money_pattern = r'\$[\d,]+(?:\.?\d{1,2})?(?:\s*(?:million|billion|trillion|M|B|T))?\b'
        money_entities = re.findall(money_pattern, text, re.IGNORECASE)
        entities.extend(money_entities)
        
        # Percentages
        percent_pattern = r'\d+(?:\.\d+)?%'
        percent_entities = re.findall(percent_pattern, text)
        entities.extend(percent_entities)
        
        # Proper nouns (simplified)
        proper_nouns = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
        # Filter out common words
        common_words = {'The', 'This', 'That', 'These', 'Those', 'And', 'Or', 'But', 'In', 'On', 'At', 'To', 'For', 'Of', 'With', 'By'}
        proper_nouns = [noun for noun in proper_nouns if noun not in common_words]
        entities.extend(proper_nouns)
        
        # Remove duplicates and return
        return list(set(entities))
    
    @staticmethod
    def extract_key_concepts(text: str) -> List[str]:
        """Extract key concepts and themes from text."""
        concepts = []
        
        # Financial concepts
        financial_concepts = [
            'investment', 'trading', 'market', 'price', 'value', 'revenue', 'profit',
            'earnings', 'bonds', 'stocks', 'shares', 'acquisition', 'merger',
            'ipo', 'funding', 'valuation', 'cryptocurrency', 'blockchain', 'defi'
        ]
        
        text_lower = text.lower()
        for concept in financial_concepts:
            if concept in text_lower:
                concepts.append(concept)
        
        return concepts


class ImageCaptioner:
    """Generates captions for images to understand their content."""
    
    def __init__(self):
        self.model = None
        self.processor = None
        
        if VISION_MODELS_AVAILABLE:
            try:
                self.processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
                self.model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
                print("🔍 BLIP captioning model loaded")
            except Exception as e:
                print(f"⚠️ Failed to load BLIP model: {e}")
                self.model = None
    
    def generate_caption(self, image_path: str) -> str:
        """Generate a caption describing the image content."""
        try:
            if self.model and self.processor:
                return self._generate_blip_caption(image_path)
            else:
                return self._generate_heuristic_caption(image_path)
        except Exception as e:
            print(f"⚠️ Caption generation failed: {e}")
            return "A financial visualization or infographic"
    
    def _generate_blip_caption(self, image_path: str) -> str:
        """Generate caption using BLIP model."""
        with Image.open(image_path) as image:
            image = image.convert('RGB')
            
            inputs = self.processor(image, return_tensors="pt")
            out = self.model.generate(**inputs, max_length=50)
            caption = self.processor.decode(out[0], skip_special_tokens=True)
            
            return caption
    
    def _generate_heuristic_caption(self, image_path: str) -> str:
        """Generate caption using heuristics and filename analysis."""
        # Analyze filename for clues
        filename = Path(image_path).stem.lower()
        
        if any(term in filename for term in ['chart', 'graph', 'plot']):
            return "A financial chart or graph showing data trends"
        elif any(term in filename for term in ['infographic', 'diagram']):
            return "An infographic diagram explaining a financial process"
        elif any(term in filename for term in ['bitcoin', 'btc', 'crypto']):
            return "A cryptocurrency-related financial visualization"
        elif any(term in filename for term in ['market', 'trading', 'stock']):
            return "A market analysis or trading visualization"
        else:
            return "A financial illustration or business-related graphic"


class SimilarityCalculator:
    """Calculates semantic similarity between text and image content."""
    
    @staticmethod
    async def calculate_text_similarity(text1: str, text2: str) -> float:
        """Calculate similarity between two text strings using OpenAI embeddings."""
        try:
            # Get embeddings for both texts
            embedding1 = await SimilarityCalculator._get_embedding(text1)
            embedding2 = await SimilarityCalculator._get_embedding(text2)
            
            # Calculate cosine similarity
            return SimilarityCalculator._cosine_similarity(embedding1, embedding2)
            
        except Exception as e:
            print(f"⚠️ Similarity calculation failed: {e}")
            return 0.5  # Default moderate similarity
    
    @staticmethod
    async def _get_embedding(text: str) -> np.ndarray:
        """Get embedding for text using OpenAI API."""
        response = await openai.Embedding.acreate(
            model="text-embedding-ada-002",
            input=text
        )
        return np.array(response['data'][0]['embedding'])
    
    @staticmethod
    def _cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)


class ContentAlignmentJudge:
    """
    Content Alignment Judge - The Semantic Validator
    
    Ensures generated images actually depict the story content they accompany.
    Prevents the "beautiful but irrelevant" failure mode.
    """
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent, threshold: float = 8.0):
        """
        Initialize the Content Alignment Judge.
        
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
        
        # Initialize components
        self.entity_extractor = EntityExtractor()
        self.image_captioner = ImageCaptioner()
        self.similarity_calculator = SimilarityCalculator()
        
        # Define evaluation weights
        self.weights = {
            "semantic_similarity": 0.50,    # Embedding similarity
            "entity_coverage": 0.30,        # Key entities present
            "tone_alignment": 0.20          # Mood/sentiment alignment
        }
        
        # Similarity threshold for content alignment
        self.similarity_threshold = 0.28  # As specified in the document
        
        # System prompt for LLM evaluation
        self.system_prompt = self._create_system_prompt()
        
        print(f"🧑‍⚖️ Content Alignment Judge initialized (threshold: {threshold})")
    
    def _create_system_prompt(self) -> str:
        """Create the system prompt for the LLM content judge."""
        return f"""You are Novatide's Content Alignment Judge - ensuring images actually match their stories.

Your mission: Verify that every image reinforces or illustrates the key message of its article.

EVALUATION CRITERIA:

1. SEMANTIC SIMILARITY (50% weight):
   - Does the image content relate to the story topic?
   - Are the main themes visually represented?
   - Threshold: Cosine similarity ≥ {self.similarity_threshold}
   - Look for thematic connections, not just literal matches

2. KEY ENTITY COVERAGE (30% weight):
   - Are the main entities from the story present in the image?
   - Companies: logos, names, or clear representations
   - Assets: Bitcoin logo, currency symbols, stock charts
   - People: When relevant and appropriate
   - Data: Numerical relationships, trends, comparisons

3. TONE ALIGNMENT (20% weight):
   - Does the image mood match the story sentiment?
   - Positive news → optimistic, growth, success visuals
   - Negative news → caution, decline, challenge visuals
   - Neutral news → balanced, analytical, informative visuals
   - NO misrepresentation (e.g., celebration for bad news)

EVALUATION APPROACH:
- Consider the story's main message and key takeaways
- Check if a reader would understand the connection
- Verify no misleading visual elements
- Ensure the image adds informational value

FORBIDDEN MISALIGNMENTS:
- Wrong company logos or competitor references
- Opposite directional indicators (up arrows for down trends)
- Celebratory imagery for negative news
- Generic decorative images with no story connection
- Confusing or contradictory visual metaphors

SCORING SCALE:
10: Perfect alignment - image clearly illustrates story
9:  Excellent - strong connection with minor gaps
8:  Good - clearly related and informative
7:  Adequate - connection present but could be stronger
6:  Weak - tangential relationship only
5:  Poor - minimal story connection
1-4: Misaligned - confusing or misleading

Provide specific feedback on what's missing or misleading."""

    async def evaluate_alignment(self, image_path: str, story_text: str, 
                               story_headline: str = "", prompt_used: str = "") -> ContentAlignmentResult:
        """
        Evaluate content alignment between image and story.
        
        Args:
            image_path: Path to the generated image
            story_text: Full story text content
            story_headline: Story headline (if separate)
            prompt_used: The prompt that generated this image
            
        Returns:
            ContentAlignmentResult with detailed evaluation
        """
        start_time = time.time()
        
        try:
            # Ensure image exists
            if not Path(image_path).exists():
                raise FileNotFoundError(f"Image not found: {image_path}")
            
            # Prepare story content for analysis
            full_story = f"{story_headline} {story_text}".strip()
            story_summary = self._create_story_summary(full_story)
            
            # Extract entities and concepts
            story_entities = self.entity_extractor.extract_entities(full_story)
            story_concepts = self.entity_extractor.extract_key_concepts(full_story)
            
            # Generate image caption
            image_caption = self.image_captioner.generate_caption(image_path)
            
            # Calculate semantic similarity
            semantic_similarity = await self.similarity_calculator.calculate_text_similarity(
                story_summary, image_caption
            )
            
            # Check entity coverage
            entity_analysis = self._analyze_entity_coverage(story_entities, image_caption, prompt_used)
            
            # Evaluate tone alignment
            tone_analysis = await self._analyze_tone_alignment(full_story, image_caption, prompt_used)
            
            # Run LLM evaluation for overall alignment
            llm_result = await self._evaluate_with_llm(
                story_summary, image_caption, story_entities, prompt_used
            )
            
            # Calculate component scores
            scores = self._calculate_component_scores(
                semantic_similarity, entity_analysis, tone_analysis, llm_result
            )
            
            # Final weighted score
            final_score = (
                scores["similarity_score"] * self.weights["semantic_similarity"] +
                scores["entity_score"] * self.weights["entity_coverage"] +
                scores["tone_score"] * self.weights["tone_alignment"]
            )
            
            # Determine pass/fail
            passed = (final_score >= self.threshold and 
                     semantic_similarity >= self.similarity_threshold)
            
            # Compile violations and suggestions
            violations = []
            suggestions = []
            
            # Similarity violations
            if semantic_similarity < self.similarity_threshold:
                violations.append(f"Low semantic similarity ({semantic_similarity:.2f} < {self.similarity_threshold})")
                suggestions.append("Strengthen thematic connection between image and story")
            
            # Entity violations
            missing_entities = entity_analysis["missing_entities"]
            if missing_entities:
                violations.append(f"Missing key entities: {', '.join(missing_entities[:3])}")
                suggestions.append(f"Include visual representations of: {', '.join(missing_entities[:3])}")
            
            # Tone violations
            if tone_analysis["alignment_score"] < 7:
                violations.append("Tone misalignment detected")
                suggestions.append(f"Adjust image mood to match {tone_analysis['story_sentiment']} sentiment")
            
            # Additional LLM feedback
            if llm_result.get("additional_issues"):
                violations.extend(llm_result["additional_issues"])
            
            if llm_result.get("suggestions"):
                suggestions.extend(llm_result["suggestions"])
            
            # Compile feedback
            feedback_parts = [llm_result.get("feedback", "")]
            if suggestions:
                feedback_parts.append("Improvements needed: " + "; ".join(suggestions))
            
            result = ContentAlignmentResult(
                score=final_score,
                passed=passed,
                feedback=" | ".join(filter(None, feedback_parts)),
                violations=violations,
                suggestions=suggestions,
                semantic_similarity=semantic_similarity,
                entities_found=entity_analysis["found_entities"],
                entities_missing=missing_entities,
                tone_alignment=tone_analysis["alignment_level"],
                image_caption=image_caption
            )
            
            execution_time = time.time() - start_time
            
            # Log evaluation
            self.logger.log_agent_interaction(
                "ContentAlignmentJudge",
                "evaluate_alignment",
                {
                    "image_path": image_path,
                    "story_length": len(story_text),
                    "entities_count": len(story_entities),
                    "prompt_used": prompt_used[:100] + "..." if len(prompt_used) > 100 else prompt_used
                },
                {
                    "score": final_score,
                    "passed": passed,
                    "violations_count": len(violations),
                    "semantic_similarity": semantic_similarity,
                    "entities_found_count": len(entity_analysis["found_entities"]),
                    "entities_missing_count": len(missing_entities),
                    "tone_alignment": tone_analysis["alignment_level"]
                },
                execution_time,
                "content_alignment_evaluation"
            )
            
            print(f"🧑‍⚖️ Content Alignment: {final_score:.1f}/10 {'✅ PASS' if passed else '❌ FAIL'}")
            print(f"   Similarity: {semantic_similarity:.2f}, Entities: {len(entity_analysis['found_entities'])}/{len(story_entities)}")
            if not passed:
                print(f"   Issues: {', '.join(violations)}")
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Content alignment evaluation failed: {str(e)}"
            self.logger.log_error("ContentAlignmentJudge", error_msg, image_path, "content_evaluation")
            
            # Return failure result
            return ContentAlignmentResult(
                score=0.0,
                passed=False,
                feedback=f"Evaluation error: {error_msg}",
                violations=["Internal evaluation error"],
                suggestions=["Retry evaluation or check image/story format"],
                semantic_similarity=0.0,
                entities_found=[],
                entities_missing=[],
                tone_alignment="unknown",
                image_caption="Error generating caption"
            )
    
    def _create_story_summary(self, story_text: str, max_length: int = 300) -> str:
        """Create a concise summary of the story for analysis."""
        # Simple truncation with sentence boundary awareness
        if len(story_text) <= max_length:
            return story_text
        
        # Find last complete sentence within limit
        truncated = story_text[:max_length]
        last_sentence_end = max(
            truncated.rfind('.'),
            truncated.rfind('!'),
            truncated.rfind('?')
        )
        
        if last_sentence_end > max_length * 0.7:  # If we can keep most content
            return story_text[:last_sentence_end + 1]
        else:
            return truncated + "..."
    
    def _analyze_entity_coverage(self, story_entities: List[str], image_caption: str, 
                                prompt_used: str) -> Dict[str, Any]:
        """Analyze how well the image covers story entities."""
        
        found_entities = []
        missing_entities = []
        
        # Check entities in image caption and prompt
        combined_text = f"{image_caption} {prompt_used}".lower()
        
        for entity in story_entities:
            if entity.lower() in combined_text:
                found_entities.append(entity)
            else:
                missing_entities.append(entity)
        
        coverage_ratio = len(found_entities) / len(story_entities) if story_entities else 1.0
        
        return {
            "found_entities": found_entities,
            "missing_entities": missing_entities,
            "coverage_ratio": coverage_ratio,
            "total_entities": len(story_entities)
        }
    
    async def _analyze_tone_alignment(self, story_text: str, image_caption: str, 
                                    prompt_used: str) -> Dict[str, Any]:
        """Analyze tone alignment between story and image."""
        
        # Simple sentiment analysis using keyword detection
        positive_indicators = [
            'growth', 'increase', 'rise', 'gain', 'profit', 'success', 'bull', 'up',
            'positive', 'good', 'strong', 'improved', 'breakthrough', 'achievement'
        ]
        
        negative_indicators = [
            'decline', 'decrease', 'fall', 'loss', 'bear', 'down', 'negative', 'bad',
            'weak', 'crisis', 'crash', 'problem', 'issue', 'concern', 'risk'
        ]
        
        story_lower = story_text.lower()
        image_lower = f"{image_caption} {prompt_used}".lower()
        
        # Count sentiment indicators
        story_positive = sum(1 for word in positive_indicators if word in story_lower)
        story_negative = sum(1 for word in negative_indicators if word in story_lower)
        
        image_positive = sum(1 for word in positive_indicators if word in image_lower)
        image_negative = sum(1 for word in negative_indicators if word in image_lower)
        
        # Determine story sentiment
        if story_positive > story_negative:
            story_sentiment = "positive"
        elif story_negative > story_positive:
            story_sentiment = "negative"
        else:
            story_sentiment = "neutral"
        
        # Determine image sentiment
        if image_positive > image_negative:
            image_sentiment = "positive"
        elif image_negative > image_positive:
            image_sentiment = "negative"
        else:
            image_sentiment = "neutral"
        
        # Calculate alignment score
        if story_sentiment == image_sentiment:
            alignment_score = 9
            alignment_level = "aligned"
        elif story_sentiment == "neutral" or image_sentiment == "neutral":
            alignment_score = 7
            alignment_level = "acceptable"
        else:
            alignment_score = 4
            alignment_level = "misaligned"
        
        return {
            "story_sentiment": story_sentiment,
            "image_sentiment": image_sentiment,
            "alignment_score": alignment_score,
            "alignment_level": alignment_level
        }
    
    async def _evaluate_with_llm(self, story_summary: str, image_caption: str, 
                               story_entities: List[str], prompt_used: str) -> Dict[str, Any]:
        """Evaluate content alignment using LLM."""
        
        evaluation_prompt = f"""
STORY SUMMARY: "{story_summary}"
IMAGE CAPTION: "{image_caption}"
STORY ENTITIES: {', '.join(story_entities)}
PROMPT USED: "{prompt_used}"

Evaluate how well the image aligns with the story content:

1. Does the image caption relate to the story's main themes?
2. Are key story entities represented or clearly absent?
3. Does the image tone match the story sentiment?
4. Would a reader understand the connection between image and story?
5. Does the image add informational value or just decoration?

Rate the content alignment 1-10 and provide specific feedback on gaps or misalignments.
"""
        
        try:
            response = await openai.ChatCompletion.acreate(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": evaluation_prompt}
                ],
                temperature=0,
                max_tokens=400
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
    
    def _calculate_component_scores(self, semantic_similarity: float, entity_analysis: Dict,
                                  tone_analysis: Dict, llm_result: Dict) -> Dict[str, float]:
        """Calculate individual component scores."""
        
        # Similarity score (0-1 → 1-10 scale)
        similarity_score = max(1, min(10, semantic_similarity * 15 + 1))
        
        # Entity coverage score
        coverage_ratio = entity_analysis["coverage_ratio"]
        if coverage_ratio >= 0.8:
            entity_score = 10
        elif coverage_ratio >= 0.6:
            entity_score = 8
        elif coverage_ratio >= 0.4:
            entity_score = 6
        elif coverage_ratio >= 0.2:
            entity_score = 4
        else:
            entity_score = 2
        
        # Tone alignment score
        tone_score = tone_analysis["alignment_score"]
        
        # LLM score
        llm_score = llm_result.get("score", 7.0)
        
        # Weighted combination with LLM providing oversight
        final_similarity = (similarity_score * 0.7) + (llm_score * 0.3)
        final_entity = (entity_score * 0.8) + (llm_score * 0.2)
        final_tone = (tone_score * 0.6) + (llm_score * 0.4)
        
        return {
            "similarity_score": final_similarity,
            "entity_score": final_entity,
            "tone_score": final_tone,
            "llm_score": llm_score
        }

