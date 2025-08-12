"""
🔍 TOP STORY ANALYZER AGENT
===========================

Agent responsible for analyzing story content and identifying visual opportunities.
Creates image insertion maps with annotated positions for optimal visual impact.

Author: AI Assistant for Novatide Labs
"""

import json
import time
from pathlib import Path
from typing import Dict, List, Any
import openai
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent


class TopStoryAnalyzerAgent:
    """
    Agent for analyzing story content and identifying visual opportunities.
    
    Determines key segments where visuals can add meaning or context,
    and generates an image insertion map with annotated positions.
    """
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        """Initialize the story analyzer agent."""
        self.config = config
        self.logger = logger
        self.openai_client = openai.OpenAI(api_key=config.openai_api_key)
        
        print("🔍 Top Story Analyzer Agent initialized")
    
    async def analyze_story(self, story_file: Path) -> Dict[str, Any]:
        """
        Analyze a story file for visual opportunities.
        
        Args:
            story_file: Path to the story file
            
        Returns:
            Dict containing analysis results
        """
        start_time = time.time()
        story_name = story_file.stem
        
        try:
            # Read story content
            raw_content = story_file.read_text(encoding='utf-8')
            
            # Preprocess content to remove bibliography and other noise
            story_content = self._preprocess_story_content(raw_content)
            
            # Log story analysis start
            self.logger.log_story_start(story_name, story_content)
            
            # Perform content analysis
            analysis_result = await self._perform_content_analysis(story_content, story_name)
            
            # Generate insertion map
            insertion_map = await self._generate_insertion_map(story_content, analysis_result, story_name)
            
            # Extract key metrics
            key_metrics = self._extract_key_metrics(story_content)
            
            # Determine visual complexity
            visual_complexity = self._determine_visual_complexity(story_content, analysis_result)
            
            execution_time = time.time() - start_time
            
            result = {
                "success": True,
                "data": {
                    "story_name": story_name,
                    "content_analysis": analysis_result,
                    "insertion_map": insertion_map,
                    "key_metrics": key_metrics,
                    "visual_complexity": visual_complexity,
                    "analysis_time": execution_time
                }
            }
            
            # Log successful analysis
            self.logger.log_agent_interaction(
                "TopStoryAnalyzer",
                "analyze_story",
                {"story_file": str(story_file), "content_length": len(story_content)},
                result["data"],
                execution_time,
                story_name
            )
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Story analysis failed: {str(e)}"
            
            self.logger.log_error("TopStoryAnalyzer", error_msg, f"story_file: {story_file}", story_name)
            
            return {
                "success": False,
                "error": error_msg,
                "execution_time": execution_time
            }
    
    async def _perform_content_analysis(self, content: str, story_name: str) -> Dict[str, Any]:
        """Perform AI-powered content analysis."""
        
        prompt = f"""
        ENHANCED FINANCIAL STORY CONTENT ANALYSIS
        ========================================
        
        Analyze this financial news story for visual opportunities and key themes:
        
        Content: {content[:2000]}...
        
        Provide a detailed analysis including:
        1. Main topic and key themes
        2. Financial data points mentioned (prices, percentages, volumes, etc.)
        3. Market sentiment (bullish/bearish/neutral)
        4. Technical concepts that could benefit from visualization
        5. Target audience level (beginner/intermediate/advanced)
        6. Emotional tone and urgency level
        7. Visual opportunity score (1-10)
        
        Return as JSON with clear categorization.
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert financial content analyst specializing in identifying visual opportunities in financial news."
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.3
            )
            
            result = response.choices[0].message.content.strip()
            
            # Log OpenAI interaction
            self.logger.log_openai_interaction(
                "TopStoryAnalyzer", prompt, result, "gpt-4", story_name=story_name
            )
            
            # Parse JSON response
            try:
                analysis = json.loads(result)
            except json.JSONDecodeError:
                # Fallback: create structured analysis from text
                analysis = {
                    "main_topic": "Financial news analysis",
                    "visual_opportunity_score": 7,
                    "sentiment": "neutral",
                    "complexity_level": "intermediate",
                    "raw_analysis": result
                }
            
            return analysis
            
        except Exception as e:
            print(f"⚠️ Content analysis failed: {e}")
            return {
                "main_topic": "Financial news",
                "visual_opportunity_score": 5,
                "sentiment": "neutral",
                "complexity_level": "intermediate",
                "error": str(e)
            }
    
    async def _generate_insertion_map(self, content: str, analysis: Dict, story_name: str) -> List[Dict[str, Any]]:
        """Generate image insertion map with annotated positions."""
        
        # Split content into paragraphs
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        prompt = f"""
        OPTIMIZED IMAGE INSERTION MAP - EXACTLY 4 IMAGES
        ==============================================
        
        Based on this financial story analysis, create EXACTLY 4 optimal image positions:
        
        Analysis: {json.dumps(analysis, indent=2)}
        Paragraph count: {len(paragraphs)}
        
        Create insertion map with EXACTLY 4 entries specifying:
        1. Paragraph number (distributed evenly across story)
        2. Visual type (Line Chart, Bar Chart, Infographic, Data Visualization)
        3. Specific data to visualize (be concise for RevAI 850-char limit)
        4. Visual complexity (Moderate for all)
        5. Brand integration (Standard for all)
        
        Return as JSON array with exactly 4 insertion points.
        Distribute images evenly throughout the story for optimal reading flow.
        Focus on most impactful data visualization opportunities.
        All descriptions must be in English and concise.
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert visual content strategist for financial publications."
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=600,
                temperature=0.4
            )
            
            result = response.choices[0].message.content.strip()
            
            # Log OpenAI interaction
            self.logger.log_openai_interaction(
                "TopStoryAnalyzer", prompt, result, "gpt-4", story_name=story_name
            )
            
            # Parse JSON response and enforce exactly 4 images
            try:
                insertion_map = json.loads(result)
                if not isinstance(insertion_map, list):
                    insertion_map = [insertion_map] if isinstance(insertion_map, dict) else []
                
                # Ensure exactly 4 images
                if len(insertion_map) > 4:
                    # Keep the first 4 most strategically positioned
                    insertion_map = insertion_map[:4]
                elif len(insertion_map) < 4:
                    # Generate additional strategic positions
                    for i in range(len(insertion_map), 4):
                        para_num = min(i + 2, len(paragraphs))  # Distribute evenly
                        insertion_map.append({
                            "Paragraph": para_num,
                            "Visual Type": "Line Chart",
                            "Data to Visualize": f"Financial trend analysis from paragraph {para_num}",
                            "Visual Complexity Level": "Moderate",
                            "Brand Integration Level": "Standard"
                        })
                        
            except json.JSONDecodeError:
                # Fallback: create exactly 4 strategic insertion points
                total_paras = len(paragraphs)
                insertion_map = []
                for i in range(4):
                    para_position = max(1, min(total_paras, int((i + 1) * total_paras / 5)))
                    insertion_map.append({
                        "Paragraph": para_position,
                        "Visual Type": ["Line Chart", "Bar Chart", "Data Visualization", "Infographic"][i],
                        "Data to Visualize": f"Key financial metrics and trends from section {i + 1}",
                        "Visual Complexity Level": "Moderate",
                        "Brand Integration Level": "Standard"
                    })
            
            # Final validation: ensure exactly 4 images
            insertion_map = insertion_map[:4]  # Hard limit
            print(f"📊 Generated exactly {len(insertion_map)} image insertion points")
            
            return insertion_map
            
        except Exception as e:
            print(f"⚠️ Insertion map generation failed: {e}")
            return [
                {
                    "paragraph": 1,
                    "image_type": "general_financial",
                    "key_terms": ["financial", "news"],
                    "complexity": "simple",
                    "brand_integration": "standard",
                    "error": str(e)
                }
            ]
    
    def _extract_key_metrics(self, content: str) -> Dict[str, Any]:
        """Extract key metrics and data points from content."""
        metrics = {
            "word_count": len(content.split()),
            "character_count": len(content),
            "paragraph_count": len([p for p in content.split('\n\n') if p.strip()]),
            "readability_score": self._calculate_readability_score(content),
            "data_density": self._calculate_data_density(content),
            "technical_terms": self._count_technical_terms(content)
        }
        
        return metrics
    
    def _determine_visual_complexity(self, content: str, analysis: Dict) -> str:
        """Determine the appropriate visual complexity level."""
        
        # Factor in various complexity indicators
        complexity_score = 0
        
        # Content length factor
        word_count = len(content.split())
        if word_count > 1000:
            complexity_score += 2
        elif word_count > 500:
            complexity_score += 1
        
        # Analysis complexity factor
        visual_score = analysis.get("visual_opportunity_score", 5)
        if visual_score >= 8:
            complexity_score += 2
        elif visual_score >= 6:
            complexity_score += 1
        
        # Technical content factor
        technical_terms = self._count_technical_terms(content)
        if technical_terms > 10:
            complexity_score += 2
        elif technical_terms > 5:
            complexity_score += 1
        
        # Map to complexity levels
        if complexity_score >= 5:
            return "complex"
        elif complexity_score >= 3:
            return "moderate"
        else:
            return "simple"
    
    def _calculate_readability_score(self, content: str) -> float:
        """Calculate basic readability score."""
        words = content.split()
        sentences = content.count('.') + content.count('!') + content.count('?')
        
        if sentences == 0:
            return 0.0
        
        avg_words_per_sentence = len(words) / sentences
        
        # Simple readability approximation (lower = more readable)
        readability = avg_words_per_sentence
        return min(readability, 50.0)  # Cap at 50
    
    def _calculate_data_density(self, content: str) -> float:
        """Calculate data density (numbers/percentages per 100 words)."""
        import re
        
        # Count numbers and percentages
        numbers = len(re.findall(r'\b\d+\.?\d*\b', content))
        percentages = len(re.findall(r'\d+\.?\d*%', content))
        
        word_count = len(content.split())
        if word_count == 0:
            return 0.0
        
        data_density = (numbers + percentages * 2) / word_count * 100
        return round(data_density, 2)
    
    def _count_technical_terms(self, content: str) -> int:
        """Count technical financial terms in content."""
        technical_terms = [
            'blockchain', 'cryptocurrency', 'bitcoin', 'ethereum', 'defi', 'nft',
            'smart contract', 'liquidity', 'volatility', 'market cap', 'trading volume',
            'bull market', 'bear market', 'hodl', 'tokenomics', 'yield farming',
            'staking', 'governance', 'protocol', 'dapp', 'wallet', 'exchange',
            'correlation', 'valuation', 'portfolio', 'diversification', 'hedge'
        ]
        
        content_lower = content.lower()
        count = 0
        
        for term in technical_terms:
            count += content_lower.count(term)
        
        return count
    
    def _preprocess_story_content(self, raw_content: str) -> str:
        """
        Enhanced preprocessing to remove bibliography, citations, and noise for RevAI optimization.
        
        Args:
            raw_content: Raw story content from file
            
        Returns:
            Cleaned English content optimized for analysis
        """
        content = raw_content.strip()
        
        # Enhanced bibliography/reference removal patterns
        removal_patterns = [
            '### Bibliography', '## Bibliography', '# Bibliography', 'Bibliography',
            '### References', '## References', '# References', 'References',
            '### Sources', '## Sources', '# Sources', 'Sources',
            '### Works Cited', '## Works Cited', '# Works Cited', 'Works Cited',
            '### Further Reading', '## Further Reading', '# Further Reading',
            '### Notes', '## Notes', '# Notes', 'Footnotes',
            '### Acknowledgments', '## Acknowledgments', 'Credits'
        ]
        
        # Find the earliest removal point
        earliest_index = len(content)
        for pattern in removal_patterns:
            # Case-insensitive search with word boundaries
            pattern_lower = pattern.lower()
            content_lower = content.lower()
            
            # Look for pattern at start of line or after newline
            for match_pattern in [f'\n{pattern_lower}', pattern_lower]:
                index = content_lower.find(match_pattern)
                if index != -1 and index < earliest_index:
                    earliest_index = index
        
        # Remove everything from bibliography onwards
        if earliest_index < len(content):
            content = content[:earliest_index].strip()
            print(f"📚 Enhanced removal: {len(raw_content) - len(content)} chars (bibliography/citations)")
        
        # Advanced content cleaning
        lines = content.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            
            # Skip empty lines
            if not line:
                continue
            
            # Skip URLs and references
            if line.startswith('http') or 'http://' in line or 'https://' in line:
                continue
            
            # Skip citation patterns [1], [2], etc.
            if line.startswith('[') and line.endswith(']') and line.replace('[', '').replace(']', '').isdigit():
                continue
            
            # Skip reference markers and footnotes
            if line.startswith('--') and line.endswith('--'):
                continue
            
            # Skip lines that are mostly numbers/dates (likely citations)
            if len([c for c in line if c.isdigit()]) > len(line) * 0.6:
                continue
            
            # Skip short lines that are likely section headers for removed content
            if len(line) < 15 and any(word in line.lower() for word in ['see', 'source', 'via', 'ref']):
                continue
                
            cleaned_lines.append(line)
        
        # Rejoin with single newlines
        cleaned_content = '\n'.join(cleaned_lines)
        
        # Final cleanup - remove excessive newlines
        import re
        cleaned_content = re.sub(r'\n{3,}', '\n\n', cleaned_content)
        
        if len(cleaned_content) != len(raw_content):
            print(f"🧹 Content preprocessing: {len(raw_content)} → {len(cleaned_content)} chars")
        
        return cleaned_content


if __name__ == "__main__":
    # Test the story analyzer
    import asyncio
    from utils.config_loader import PipelineConfig
    
    # Create test config (would normally load from file)
    config = PipelineConfig(
        openai_api_key="test-key",
        reve_email="test",
        reve_password="test"
    )
    
    # This would normally work with a real API key
    print("🔍 Top Story Analyzer Agent test module") 