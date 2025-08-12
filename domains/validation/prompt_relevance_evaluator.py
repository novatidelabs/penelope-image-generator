"""
🎯 PROMPT RELEVANCE EVALUATOR
=============================

Agent that ensures prompts stay focused on actual story content using embeddings-based
cosine similarity testing.

Author: AI Assistant for Novatide Labs
"""

import time
from typing import Dict, Any, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class PromptRelevanceEvaluator:
    """Lightweight agent to ensure prompts remain story-relevant."""
    
    def __init__(self):
        """Initialize with local sentence transformer model."""
        # Use a lightweight model for speed
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.similarity_threshold = 0.25
        
    def evaluate_relevance(self, story_abstract: str, prompt: str, 
                          story_entities: list = None) -> Dict[str, Any]:
        """
        Check if prompt maintains focus on story content.
        
        Args:
            story_abstract: Key story content and nouns
            prompt: Generated image prompt to evaluate
            story_entities: Key entities that should appear in prompt
            
        Returns:
            Dict with relevance score and recommendations
        """
        start_time = time.time()
        
        try:
            # Generate embeddings
            story_embedding = self.model.encode([story_abstract])
            prompt_embedding = self.model.encode([prompt])
            
            # Calculate cosine similarity
            similarity_score = cosine_similarity(story_embedding, prompt_embedding)[0][0]
            
            # Check entity coverage if provided
            entity_coverage = 0.0
            missing_entities = []
            if story_entities:
                entity_coverage, missing_entities = self._check_entity_coverage(prompt, story_entities)
            
            # Combined relevance score
            final_score = (similarity_score * 0.7) + (entity_coverage * 0.3)
            
            # Check if meets threshold
            is_relevant = final_score >= self.similarity_threshold
            
            # Extract key nouns for injection if needed
            missing_elements = self._identify_missing_story_elements(story_abstract, prompt)
            
            result = {
                "relevant": is_relevant,
                "similarity_score": float(similarity_score),
                "threshold": self.similarity_threshold,
                "missing_elements": missing_elements,
                "processing_time": time.time() - start_time,
                "recommendation": "approved" if is_relevant else "regenerate_with_story_nouns"
            }
            
            if not is_relevant:
                print(f"⚠️ Prompt relevance below threshold: {similarity_score:.3f} < {self.similarity_threshold}")
                print(f"🔍 Missing story elements: {missing_elements}")
            else:
                print(f"✅ Prompt relevance approved: {similarity_score:.3f}")
            
            return result
            
        except Exception as e:
            return {
                "relevant": False,
                "error": str(e),
                "recommendation": "fallback_to_story_abstract"
            }
    
    def _identify_missing_story_elements(self, story_abstract: str, prompt: str) -> list:
        """Identify key story nouns missing from the prompt."""
        
        # Simple keyword extraction - key financial and story terms
        story_keywords = self._extract_key_terms(story_abstract.lower())
        prompt_keywords = self._extract_key_terms(prompt.lower())
        
        # Find missing critical terms
        missing = []
        for keyword in story_keywords:
            if keyword not in prompt_keywords and len(keyword) > 3:
                missing.append(keyword)
        
        return missing[:5]  # Return top 5 missing elements
    
    def _extract_key_terms(self, text: str) -> set:
        """Extract key financial and story terms."""
        
        # Key term patterns for financial news
        import re
        
        # Extract company names, numbers, and key financial terms
        terms = set()
        
        # Company names (capitalized words)
        companies = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
        terms.update([c.lower() for c in companies])
        
        # Financial amounts
        amounts = re.findall(r'\$[\d,]+[KMBkmb]?', text)
        terms.update(amounts)
        
        # Key financial terms
        financial_terms = [
            'bitcoin', 'ethereum', 'crypto', 'treasury', 'trading', 'investment',
            'market', 'price', 'fund', 'portfolio', 'strategy', 'regulation',
            'exchange', 'mining', 'staking', 'defi', 'nft', 'blockchain'
        ]
        
        for term in financial_terms:
            if term in text:
                terms.add(term)
        
        return terms
    
    def enhance_prompt_with_missing_elements(self, prompt: str, missing_elements: list) -> str:
        """Inject missing story elements into prompt while staying under 850 chars."""
        
        if not missing_elements:
            return prompt
        
        # Add most critical missing elements
        enhancement = f" Include: {', '.join(missing_elements[:3])}"
        
        # Check if we have room
        if len(prompt + enhancement) <= 850:
            return prompt + enhancement
        else:
            # Try with fewer elements
            for i in range(2, 0, -1):
                enhancement = f" Include: {', '.join(missing_elements[:i])}"
                if len(prompt + enhancement) <= 850:
                    return prompt + enhancement
        
        return prompt  # Return original if no room
    
    def _check_entity_coverage(self, prompt: str, entities: list) -> tuple:
        """
        Check what percentage of key entities appear in the prompt.
        
        Returns:
            Tuple of (coverage_percentage, missing_entities)
        """
        if not entities:
            return 1.0, []
            
        prompt_lower = prompt.lower()
        missing_entities = []
        covered_count = 0
        
        for entity in entities:
            if entity.lower() in prompt_lower:
                covered_count += 1
            else:
                missing_entities.append(entity)
        
        coverage = covered_count / len(entities)
        return coverage, missing_entities


def evaluate_prompt_relevance(story_abstract: str, prompt: str) -> Dict[str, Any]:
    """Convenience function for quick relevance evaluation."""
    evaluator = PromptRelevanceEvaluator()
    return evaluator.evaluate_relevance(story_abstract, prompt)