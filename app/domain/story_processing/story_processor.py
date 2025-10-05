"""
Story Processing Domain - Core business logic for analyzing stories and generating creative prompts

This module contains the core domain logic for:
- Story content analysis and theme extraction
- Creative metaphor mapping and selection
- Structured prompt generation with Saul Bass aesthetic
- Color palette selection based on sentiment analysis
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from enum import Enum
import json
import re
from datetime import datetime


class StoryTheme(Enum):
    """Enumeration of supported story themes for metaphor mapping"""
    BITCOIN = "bitcoin"
    ETHEREUM = "ethereum"
    SOLANA = "solana"
    TREASURY = "treasury"
    ETF = "etf"
    SUPPLY = "supply"
    REGULATION = "regulation"
    TRADING = "trading"
    DEFI = "defi"
    DEFAULT = "default"


class SentimentType(Enum):
    """Sentiment classification for color palette selection"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


@dataclass
class VisualMetaphor:
    """Represents a visual metaphor for story visualization"""
    name: str
    concept: str
    elements: List[str]
    composition_strategy: str
    saul_bass_treatment: str
    symbolic_meaning: str


@dataclass
class ColorPalette:
    """Represents a color palette for image generation"""
    name: str
    background: str
    primary: str
    accent: str
    secondary: str
    mood: str
    description: str


@dataclass
class StructuredPrompt:
    """Represents a complete structured prompt for image generation"""
    story_id: str
    story_title: str
    theme: StoryTheme
    sentiment: SentimentType
    metaphor: VisualMetaphor
    color_palette: ColorPalette
    final_prompt: str
    metadata: Dict[str, Any]
    generation_timestamp: str


class MetaphorLibrary:
    """Library of visual metaphors mapped to story themes"""
    
    def __init__(self):
        self._metaphors = self._build_metaphor_library()
    
    def _build_metaphor_library(self) -> Dict[StoryTheme, VisualMetaphor]:
        """Build comprehensive library of visual metaphors"""
        return {
            StoryTheme.BITCOIN: VisualMetaphor(
                name="Digital Mountain Ascent",
                concept="Value accumulation and digital scarcity through geometric elevation",
                elements=[
                    "Angular mountain peak with geometric steps",
                    "Golden ratio spiral pathway ascending upward",
                    "Crystalline summit with sharp, precise edges",
                    "Stepped progression platforms showing growth",
                    "Minimalist base representing solid foundation"
                ],
                composition_strategy="Vertical ascent with asymmetrical peak placement, emphasizing upward momentum",
                saul_bass_treatment="Sharp angular forms with dramatic upward movement, minimal color palette for maximum impact",
                symbolic_meaning="Digital asset value accumulation, scarcity economics, and institutional adoption"
            ),
            
            StoryTheme.ETHEREUM: VisualMetaphor(
                name="Interconnected Network Nodes",
                concept="Decentralized ecosystem with smart contract connectivity",
                elements=[
                    "Hexagonal grid system with precise geometric alignment",
                    "Connecting pathways between network nodes",
                    "Pulsing connection points showing activity",
                    "Decentralized node distribution across space",
                    "Flow indicators showing value transfer"
                ],
                composition_strategy="Polycentric network with no single focal point, balanced node distribution",
                saul_bass_treatment="Clean geometric hexagons with connecting lines, rhythmic repetition pattern",
                symbolic_meaning="Decentralized smart contract ecosystem, network effects, and programmable money"
            ),
            
            StoryTheme.SOLANA: VisualMetaphor(
                name="High-Speed Processing Pipeline",
                concept="Speed and efficiency in blockchain transaction processing",
                elements=[
                    "Streamlined tubes with aerodynamic form design",
                    "Velocity indicators and dynamic speed lines",
                    "Compression chambers showing processing efficiency",
                    "Throughput meters and performance gauges",
                    "Parallel processing channels for scalability"
                ],
                composition_strategy="Horizontal speed emphasis with compressed forms, dynamic flow direction",
                saul_bass_treatment="Streamlined geometric forms with motion emphasis, compressed spatial relationships",
                symbolic_meaning="High-performance blockchain, scalability solutions, and processing efficiency"
            ),
            
            StoryTheme.TREASURY: VisualMetaphor(
                name="Corporate Vault Streams",
                concept="Strategic corporate accumulation and reserve management",
                elements=[
                    "Geometric vault chambers with clean architectural lines",
                    "Flowing currency streams represented as ribbons",
                    "Accumulation pools and strategic reservoirs",
                    "Flow control mechanisms and valves",
                    "Security elements and protective barriers"
                ],
                composition_strategy="Central vault with radiating flow channels, controlled distribution system",
                saul_bass_treatment="Rectangular vault forms with directional flow lines, contained geometric spaces",
                symbolic_meaning="Corporate treasury strategy, asset accumulation, and financial reserves"
            ),
            
            StoryTheme.ETF: VisualMetaphor(
                name="Institutional Funnel System",
                concept="Traditional finance channeling into digital asset markets",
                elements=[
                    "Inverted triangular funnels with precision engineering",
                    "Directional flow arrows showing capital movement",
                    "Collection basin at convergence point",
                    "Multiple input streams from various sources",
                    "Filtering mechanisms for institutional requirements"
                ],
                composition_strategy="Systematic channeling from multiple sources to single output, hierarchical flow",
                saul_bass_treatment="Clean funnel shapes with directional emphasis, systematic geometric arrangement",
                symbolic_meaning="Institutional capital flows, traditional finance integration, regulated access"
            ),
            
            StoryTheme.SUPPLY: VisualMetaphor(
                name="Controlled Siphon System",
                concept="Scarcity economics and controlled asset distribution",
                elements=[
                    "Cylindrical reservoirs with measurement indicators",
                    "Siphon mechanisms with precise flow control",
                    "Flow control valves and regulation systems",
                    "Scarcity indicators and depletion gauges",
                    "Distribution networks with controlled access"
                ],
                composition_strategy="Reservoir depletion visualization with controlled flow dynamics",
                saul_bass_treatment="Cylindrical forms with flow control elements, tension through scarcity visualization",
                symbolic_meaning="Asset scarcity, controlled distribution, and supply-demand dynamics"
            ),
            
            StoryTheme.REGULATION: VisualMetaphor(
                name="Architectural Framework Gates",
                concept="Legal structure and institutional approval processes",
                elements=[
                    "Structural framework beams with authoritative presence",
                    "Gateway arches with controlled access points",
                    "Checkpoint barriers and security controls",
                    "Official approval stamps and certification seals",
                    "Institutional pillars supporting the framework"
                ],
                composition_strategy="Architectural stability with controlled access points, authoritative structure",
                saul_bass_treatment="Strong architectural lines with gateway emphasis, authoritative geometric forms",
                symbolic_meaning="Regulatory compliance, legal frameworks, and institutional approval"
            ),
            
            StoryTheme.TRADING: VisualMetaphor(
                name="Mechanical Exchange Engine",
                concept="Systematic value exchange and market mechanics",
                elements=[
                    "Interlocking gear systems with precision engineering",
                    "Rotating exchange wheels and mechanical components",
                    "Value transfer chambers and transaction conduits",
                    "Mechanical precision indicators and gauges",
                    "Systematic rotation and exchange mechanisms"
                ],
                composition_strategy="Mechanical precision with systematic exchange processes, interlocking components",
                saul_bass_treatment="Precise mechanical forms with interlocking relationships, systematic rotation",
                symbolic_meaning="Market mechanics, systematic trading, and value exchange processes"
            ),
            
            StoryTheme.DEFI: VisualMetaphor(
                name="Decentralized Protocol Mesh",
                concept="Interconnected financial protocols and composable systems",
                elements=[
                    "Mesh network with protocol interconnections",
                    "Composable building blocks and modules",
                    "Liquidity pools represented as connected reservoirs",
                    "Protocol bridges and cross-chain connections",
                    "Autonomous system indicators and governance elements"
                ],
                composition_strategy="Distributed mesh with composable elements, no central authority",
                saul_bass_treatment="Modular geometric forms with interconnection emphasis, distributed composition",
                symbolic_meaning="Decentralized finance, protocol composability, and autonomous financial systems"
            ),
            
            StoryTheme.DEFAULT: VisualMetaphor(
                name="Abstract Digital Transformation",
                concept="General digital evolution and market transformation",
                elements=[
                    "Geometric transformation sequences and evolution",
                    "Directional arrows showing change and progress",
                    "Balance mechanisms and equilibrium systems",
                    "Abstract forms representing digital concepts",
                    "Transformation indicators and progress markers"
                ],
                composition_strategy="Progressive transformation with balanced asymmetry, evolutionary flow",
                saul_bass_treatment="Abstract geometric progression with transformation emphasis, balanced tension",
                symbolic_meaning="Digital transformation, market evolution, and technological progress"
            )
        }
    
    def get_metaphor(self, theme: StoryTheme) -> VisualMetaphor:
        """Get visual metaphor for specified theme"""
        return self._metaphors.get(theme, self._metaphors[StoryTheme.DEFAULT])


class ColorPaletteLibrary:
    """Library of color palettes based on sentiment analysis"""
    
    def __init__(self):
        self._palettes = self._build_palette_library()
    
    def _build_palette_library(self) -> Dict[SentimentType, ColorPalette]:
        """Build comprehensive library of color palettes"""
        return {
            SentimentType.POSITIVE: ColorPalette(
                name="Optimistic Growth Palette",
                background="#f4f4f5",
                primary="#27272a",
                accent="#ff6c0d",
                secondary="#f9b208",
                mood="Confident and forward-moving",
                description="Warm orange accents suggesting growth, opportunity, and positive market momentum"
            ),
            
            SentimentType.NEGATIVE: ColorPalette(
                name="Cautionary Analysis Palette",
                background="#f4f4f5",
                primary="#27272a",
                accent="#e31c23",
                secondary="#8b0000",
                mood="Alert and analytical",
                description="Red accents indicating caution, risk analysis, and market warnings"
            ),
            
            SentimentType.NEUTRAL: ColorPalette(
                name="Balanced Editorial Palette",
                background="#f4f4f5",
                primary="#27272a",
                accent="#367fba",
                secondary="#56666a",
                mood="Balanced and authoritative",
                description="Blue accents for objective editorial perspective and professional analysis"
            )
        }
    
    def get_palette(self, sentiment: SentimentType) -> ColorPalette:
        """Get color palette for specified sentiment"""
        return self._palettes.get(sentiment, self._palettes[SentimentType.NEUTRAL])


class StoryAnalyzer:
    """Analyzes story content to extract themes and sentiment"""
    
    def __init__(self):
        self._theme_keywords = self._build_theme_keywords()
        self._sentiment_indicators = self._build_sentiment_indicators()
    
    def _build_theme_keywords(self) -> Dict[StoryTheme, List[str]]:
        """Build keyword mapping for theme identification"""
        return {
            StoryTheme.BITCOIN: [
                "bitcoin", "btc", "digital gold", "treasury", "microstrategy", 
                "corporate bitcoin", "bitcoin reserves", "bitcoin adoption"
            ],
            StoryTheme.ETHEREUM: [
                "ethereum", "eth", "ether", "smart contract", "defi", "erc-20",
                "ethereum network", "ethereum upgrade", "ethereum 2.0"
            ],
            StoryTheme.SOLANA: [
                "solana", "sol", "speed test", "fast", "throughput", "tps",
                "solana network", "solana ecosystem", "high performance"
            ],
            StoryTheme.TREASURY: [
                "treasury", "corporate", "reserves", "balance sheet", "accumulation",
                "corporate strategy", "financial reserves", "asset allocation"
            ],
            StoryTheme.ETF: [
                "etf", "fund", "institutional", "blackrock", "spot etf", "bitcoin etf",
                "ethereum etf", "institutional adoption", "regulated fund"
            ],
            StoryTheme.SUPPLY: [
                "supply", "siphon", "scarcity", "distribution", "circulation",
                "token supply", "supply dynamics", "supply shortage"
            ],
            StoryTheme.REGULATION: [
                "regulation", "sec", "approval", "legal", "compliance", "regulatory",
                "government", "policy", "regulatory framework"
            ],
            StoryTheme.TRADING: [
                "trading", "exchange", "liquidity", "market", "volume", "trading volume",
                "market making", "trading platform", "price action"
            ],
            StoryTheme.DEFI: [
                "defi", "decentralized finance", "protocol", "yield", "liquidity pool",
                "amm", "dex", "defi protocol", "decentralized exchange"
            ]
        }
    
    def _build_sentiment_indicators(self) -> Dict[SentimentType, List[str]]:
        """Build sentiment keyword indicators"""
        return {
            SentimentType.POSITIVE: [
                "growth", "surge", "bullish", "optimistic", "breakthrough", "success",
                "adoption", "gains", "rally", "boom", "positive", "upward", "rising"
            ],
            SentimentType.NEGATIVE: [
                "crash", "bearish", "decline", "warning", "risk", "concern", "drop",
                "fall", "negative", "caution", "danger", "threat", "downward", "bites back"
            ],
            SentimentType.NEUTRAL: [
                "analysis", "report", "study", "overview", "examination", "review",
                "wrapped", "platform", "system", "framework", "structure"
            ]
        }
    
    def analyze_theme(self, title: str, content: str) -> StoryTheme:
        """Analyze story content to determine primary theme"""
        title_lower = title.lower()
        content_lower = content.lower()
        
        # Score each theme based on keyword matches
        theme_scores = {}
        for theme, keywords in self._theme_keywords.items():
            score = 0
            for keyword in keywords:
                # Higher weight for title matches
                if keyword in title_lower:
                    score += 3
                # Standard weight for content matches
                if keyword in content_lower:
                    score += 1
            theme_scores[theme] = score
        
        # Return theme with highest score, or default if no matches
        if not theme_scores or max(theme_scores.values()) == 0:
            return StoryTheme.DEFAULT
        
        return max(theme_scores, key=theme_scores.get)
    
    def analyze_sentiment(self, title: str, content: str) -> SentimentType:
        """Analyze story sentiment for color palette selection"""
        title_lower = title.lower()
        content_lower = content.lower()
        
        # Score each sentiment based on indicator matches
        sentiment_scores = {}
        for sentiment, indicators in self._sentiment_indicators.items():
            score = 0
            for indicator in indicators:
                # Higher weight for title matches
                if indicator in title_lower:
                    score += 2
                # Standard weight for content matches
                if indicator in content_lower:
                    score += 1
            sentiment_scores[sentiment] = score
        
        # Return sentiment with highest score, or neutral if no clear match
        if not sentiment_scores or max(sentiment_scores.values()) == 0:
            return SentimentType.NEUTRAL
        
        return max(sentiment_scores, key=sentiment_scores.get)


class PromptGenerator:
    """Generates structured prompts for image generation"""
    
    def __init__(self):
        self.metaphor_library = MetaphorLibrary()
        self.color_library = ColorPaletteLibrary()
        self.story_analyzer = StoryAnalyzer()
    
    def generate_structured_prompt(self, story_id: str, story_title: str, 
                                 story_content: str, analysis_data: Optional[Dict] = None) -> StructuredPrompt:
        """Generate complete structured prompt from story data"""
        
        # Analyze story theme and sentiment
        theme = self.story_analyzer.analyze_theme(story_title, story_content)
        sentiment = self.story_analyzer.analyze_sentiment(story_title, story_content)
        
        # Override with analysis data if available
        if analysis_data:
            if 'sentiment' in analysis_data:
                try:
                    sentiment = SentimentType(analysis_data['sentiment'])
                except ValueError:
                    pass  # Keep analyzed sentiment if invalid value
        
        # Get metaphor and color palette
        metaphor = self.metaphor_library.get_metaphor(theme)
        color_palette = self.color_library.get_palette(sentiment)
        
        # Generate final prompt text
        final_prompt = self._build_final_prompt(metaphor, color_palette)
        
        # Create metadata
        metadata = {
            'story_analysis': {
                'theme_detected': theme.value,
                'sentiment_detected': sentiment.value,
                'analysis_source': 'automated' if not analysis_data else 'hybrid'
            },
            'creative_elements': {
                'metaphor_name': metaphor.name,
                'color_palette_name': color_palette.name,
                'saul_bass_treatment': metaphor.saul_bass_treatment
            },
            'technical_specs': {
                'aspect_ratio': '9:16',
                'format': 'Instagram Stories',
                'style': 'Saul Bass Editorial',
                'quality_standard': 'The Economist/Wired magazine cover'
            }
        }
        
        return StructuredPrompt(
            story_id=story_id,
            story_title=story_title,
            theme=theme,
            sentiment=sentiment,
            metaphor=metaphor,
            color_palette=color_palette,
            final_prompt=final_prompt,
            metadata=metadata,
            generation_timestamp=datetime.now().isoformat()
        )
    
    def _build_final_prompt(self, metaphor: VisualMetaphor, color_palette: ColorPalette) -> str:
        """Build the final prompt text for image generation"""
        
        return f"""Editorial magazine cover illustration, Instagram Stories format 9:16 aspect ratio, pure Saul Bass aesthetic.

CREATIVE CONCEPT:
{metaphor.name} - {metaphor.symbolic_meaning}

VISUAL METAPHOR SYSTEM:
- Primary Elements: {', '.join(metaphor.elements)}
- Composition Strategy: {metaphor.composition_strategy}
- Saul Bass Treatment: {metaphor.saul_bass_treatment}

EDITORIAL COMPOSITION:
- Format: Vertical Instagram Stories (9:16 aspect ratio)
- Negative Space: 25% clear area at top for editorial text overlay
- Visual Hierarchy: Asymmetrical balance with dramatic tension
- Reading Flow: Strong vertical emphasis with polycentric focus

COLOR PALETTE - {color_palette.name}:
- Background: {color_palette.background} (clean editorial base)
- Primary Elements: {color_palette.primary} (strong contrast)
- Accent Highlights: {color_palette.accent} (strategic emphasis)
- Secondary Details: {color_palette.secondary} (subtle support)
- Emotional Tone: {color_palette.mood}
- Color Description: {color_palette.description}

SAUL BASS STYLE RULES:
- Pure geometric abstraction with flat vector design
- No gradients, 3D effects, or photographic elements
- Sharp, clean edges with precise geometric relationships
- High contrast editorial sophistication
- Single soft elliptical shadow maximum
- Minimal color palette with maximum impact
- Readable and impactful at thumbnail size

EDITORIAL STANDARDS:
- Quality Level: The Economist/Wired magazine cover standard
- Intellectual Sophistication: Abstract yet immediately comprehensible
- Visual Impact: Dramatic geometric relationships through {metaphor.concept}
- Brand Alignment: Novatide editorial design system

TECHNICAL SPECIFICATIONS:
- Resolution: High-quality vector-style output
- Aspect Ratio: Strict 9:16 for Instagram Stories format
- Style: Editorial illustration, not decorative art
- Complexity: Sophisticated simplicity - maximum impact, minimum elements"""


class StoryProcessor:
    """Main domain service for processing stories and generating prompts"""
    
    def __init__(self):
        self.prompt_generator = PromptGenerator()
    
    def process_story(self, story_data: Dict[str, Any], 
                     analysis_data: Optional[Dict] = None) -> StructuredPrompt:
        """Process a single story and generate structured prompt"""
        
        return self.prompt_generator.generate_structured_prompt(
            story_id=story_data.get('id', ''),
            story_title=story_data.get('title', ''),
            story_content=story_data.get('content', ''),
            analysis_data=analysis_data
        )
    
    def process_multiple_stories(self, stories_data: Dict[str, Any], 
                               analyses_data: Optional[Dict] = None) -> List[StructuredPrompt]:
        """Process multiple stories and generate structured prompts"""
        
        structured_prompts = []
        
        for story_id, story_data in stories_data.items():
            # Get analysis data if available
            analysis = analyses_data.get(story_id) if analyses_data else None
            
            # Process story
            prompt = self.process_story(story_data, analysis)
            structured_prompts.append(prompt)
        
        return structured_prompts
    
    def validate_prompt(self, prompt: StructuredPrompt) -> bool:
        """Validate generated prompt meets quality standards"""
        
        # Check required fields
        if not all([prompt.story_id, prompt.story_title, prompt.final_prompt]):
            return False
        
        # Check prompt length (should be substantial but not excessive)
        if len(prompt.final_prompt) < 500 or len(prompt.final_prompt) > 3000:
            return False
        
        # Check for required Saul Bass elements
        required_elements = [
            "9:16 aspect ratio",
            "Saul Bass",
            "geometric",
            "editorial",
            "Instagram Stories"
        ]
        
        prompt_lower = prompt.final_prompt.lower()
        for element in required_elements:
            if element.lower() not in prompt_lower:
                return False
        
        return True
