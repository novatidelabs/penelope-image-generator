# 🤖 **NOVATIDE PIPELINE AGENTS - COMPREHENSIVE DOCUMENTATION**

## 📋 **OVERVIEW**

This document provides detailed documentation of all AI agents in the Novatide Image Generation Pipeline, including their specific functions, prompts, and operational characteristics.

---

## 🔍 **STORY ANALYSIS DOMAIN**

### **TopStoryAnalyzerAgent**

**📍 Location**: `domains/analysis/story_analyzer.py`

#### **Primary Function**
Analyzes financial news stories to identify visual opportunities and create strategic image insertion maps.

#### **Key Responsibilities**
- Content preprocessing (bibliography removal, citation cleaning)
- Financial theme extraction and market sentiment analysis
- Strategic visual insertion point generation
- Content optimization for downstream processing

#### **Core Methods**

##### **`analyze_story(story_file: Path) -> Dict[str, Any]`**
Main entry point for story analysis.

##### **`_preprocess_story_content(content: str) -> str`**
Advanced content cleaning with bibliography removal patterns:
```python
# Bibliography removal patterns
bibliography_patterns = [
    r'\n\s*References?\s*\n[\s\S]*$',
    r'\n\s*Bibliography\s*\n[\s\S]*$', 
    r'\n\s*Sources?\s*\n[\s\S]*$',
    r'\n\s*Further Reading\s*\n[\s\S]*$'
]
```

##### **`_generate_content_analysis(content: str, story_name: str) -> Dict[str, Any]`**
**OpenAI Prompt**:
```
OPTIMIZED FINANCIAL STORY ANALYSIS (ENGLISH ONLY)
================================================

Analyze this financial news story for visual content generation:

[STORY CONTENT]

Provide structured analysis with:
1. Main Topic and Key Themes (concise, single line)
2. Financial Data Points Mentioned (extract specific numbers, percentages, amounts)
3. Market Sentiment (Bullish/Bearish/Neutral with brief explanation)
4. Key Financial Themes (list 3-5 themes)
5. Visual Opportunities (identify 4 data visualization opportunities)

Focus on actionable insights for image generation.
All responses must be in English and optimized for RevAI prompts.
```

**System Message**: "You are an expert financial content analyst specializing in visual content strategy."

##### **`_generate_insertion_map(analysis: Dict, content: str, story_name: str) -> List[Dict]`**
**OpenAI Prompt**:
```
OPTIMIZED IMAGE INSERTION MAP - EXACTLY 4 IMAGES
==============================================

Based on this financial story analysis, create EXACTLY 4 optimal image positions:

Analysis: {analysis_json}
Paragraph count: {paragraph_count}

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
```

**System Message**: "You are an expert visual content strategist for financial publications."

#### **Output Structure**
```json
{
  "success": true,
  "story_analysis": {
    "content_analysis": {
      "Main Topic and Key Themes": "...",
      "Financial Data Points Mentioned": {...},
      "Market Sentiment": "...",
      "Key Financial Themes": [...]
    },
    "insertion_map": [
      {
        "Paragraph": 2,
        "Visual Type": "Line Chart",
        "Data to Visualize": "...",
        "Visual Complexity Level": "Moderate",
        "Brand Integration Level": "Standard"
      }
    ]
  },
  "execution_time": 25.3,
  "preprocessing_stats": {
    "original_length": 10288,
    "processed_length": 6518,
    "reduction_percentage": 37
  }
}
```

---

## ✍️ **PROMPT GENERATION DOMAIN**

### **ImagePromptDesignerAgent**

**📍 Location**: `domains/prompt_generation/prompt_designer.py`

#### **Primary Function**
Designs high-quality, branded image prompts using advanced methodologies including Two-Shot Prompting and Visual Hooks templates.

#### **Key Responsibilities**
- Integration of Visual Hooks System and Two-Shot Prompting
- Story-specific prompt optimization
- Creative enhancement while maintaining brand consistency
- RevAI-optimized prompt structure

#### **Core Methods**

##### **`design_prompts(story_file: Path, analysis_data: Dict) -> Dict[str, Any]`**
Main orchestration method combining multiple prompt enhancement techniques.

##### **`_generate_basic_branded_prompt(analysis: Dict, insertion_point: Dict, story_name: str) -> str`**
**OpenAI Prompt**:
```
OPTIMIZED IMAGE PROMPT GENERATION (ENGLISH ONLY)
=============================================

Story Analysis: {story_context}
Insertion Point: {insertion_details}

Generate a professional image prompt for this financial visualization:

MANDATORY BRANDING:
- Color Palette: Deep navy (#171717), vibrant orange (#F98404), gold (#F9B208)
- Style: Professional business photography, clean minimalist composition
- Elements: Modern flat design, technical blueprint overlays, bold typography

OUTPUT REQUIREMENTS:
1. Be specific to this story's financial content
2. Include relevant data visualization type
3. Apply the color palette naturally
4. Maintain professional financial publication aesthetic
5. Keep concise for RevAI optimization
6. All content in English

Generate a complete, branded image prompt that captures this story's specific financial narrative.
```

**System Message**: "You are an expert prompt engineer for high-quality financial visualizations."

#### **Integration with Advanced Systems**

##### **Visual Hooks System**
- Template-based enhancement using `novatide_templates.yaml`
- 7 specialized visual templates for different financial contexts
- Dynamic template selection based on story content

##### **Two-Shot Prompting Method**
- Dual-phase creative generation process
- Enhanced creativity through iterative prompt refinement
- Maximum energy and visual impact optimization

---

### **TwoShotPromptingAgent**

**📍 Location**: `domains/prompt_generation/two_shot_prompting.py`

#### **Primary Function**
Implements the Two-Shot Prompting methodology for enhanced creative prompt generation.

#### **Key Responsibilities**
- Dual-phase prompt generation (Creative + Refinement)
- Maximum energy and visual impact
- Story-specific metaphor creation
- Dynamic visual element generation

#### **Core Methods**

##### **`generate_two_shot_prompts(story_analysis: Dict, insertion_points: List, story_name: str) -> Dict[str, Any]`**
Main orchestration for two-shot generation process.

##### **`_shot_1_creative_generation(story_analysis: Dict, insertion_point: Dict, story_name: str) -> str`**
**OpenAI Prompt**:
```
🚀 ENERGETIC VISUAL GENERATION CHALLENGE
=======================================

Financial Story Context: 
{story_context}
{key_facts}

YOUR MISSION: Generate an EXPLOSIVE, ENERGETIC visual prompt following this EXACT structure:

1. **Visual Generation Prompt:**
Create a dynamic, energetic description that PULSES with financial energy. Use words like "dynamic", "pulsing", "blazing", "electric", "explosive", "turbo-charged". The image should feel like a high-tech financial command center managing global economic forces!

2. **Palette Logic:**
Describe colors that IGNITE and GLOW! Use phrases like "blast electric", "pulse with energy", "neon-bright", "sparkle and flow", "blazing accents". Make the colors feel ALIVE and energetic!

3. **Geometric Narrative:**
Create hyper-dynamic elements that MOVE and INTERACT! Use "spinning squares", "pulsing circles", "rotating hexagons", "spiraling energy fields", "cascading waterfalls", "explosive starburst patterns". Make geometry feel DYNAMIC!

4. **Metaphor Mandate:**
Create ONE explosive metaphor that captures this specific financial story with maximum energy! Think "turbo-charged spaceship", "financial command center", "cosmic control panel", "energy-charged reactor core"!

5. **Tone & Syntax:**
MAXIMUM ENERGY! Use exclamation points, dynamic verbs, and explosive descriptions. Make every word buzz with financial excitement!

STORY-SPECIFIC REQUIREMENTS:
- Focus on: {data_to_visualize}
- Visual type: {visual_type}
- Energy level: MAXIMUM
- Make it specifically about THIS financial story, not generic!

Generate a COMPLETE energetic visual prompt that makes this financial story feel like commanding a financial spaceship through economic hyperspace!
```

**System Message**: "You are an ENERGETIC financial visualization wizard who creates EXPLOSIVE, DYNAMIC prompts that make financial news feel like commanding a high-tech spaceship! Your prompts must PULSE with energy, use dynamic action words, and make every financial concept feel ELECTRIFYING!"

##### **`_shot_2_refinement_polish(shot_1_result: str, story_analysis: Dict, insertion_point: Dict, story_name: str) -> str`**
**OpenAI Prompt**:
```
⚡ PROMPT REFINEMENT & POLISH WORKSHOP
====================================

Original energetic prompt from Shot 1:
{shot_1_result}

YOUR MISSION: Transform this explosive energy into a REFINED, PUBLICATION-READY prompt that maintains maximum visual impact while being optimized for RevAI generation.

REFINEMENT REQUIREMENTS:

1. **Energy Preservation:**
Keep the explosive energy but make it more structured and professional. The excitement should feel controlled and purposeful.

2. **Visual Precision:**
Make the visual elements more specific and actionable. Convert "explosive energy" into precise visual descriptions.

3. **Technical Optimization:**
- Ensure the prompt is under 850 characters
- Remove redundant words while keeping impact
- Structure for optimal RevAI interpretation

4. **Professional Polish:**
Make it feel like it belongs in a high-end financial publication while maintaining the dynamic energy.

5. **Story Integration:**
Ensure the prompt specifically captures THIS story's unique financial narrative, not generic financial imagery.

OUTPUT: A refined, publication-ready prompt that maintains explosive visual energy while being optimized for professional image generation.
```

**System Message**: "You are a master prompt refinement specialist who transforms explosive creative energy into polished, professional prompts optimized for high-quality image generation."

---

## 🎨 **VALIDATION DOMAIN**

### **BrandingValidatorAgent**

**📍 Location**: `domains/validation/branding_validator.py`

#### **Primary Function**
Validates and enhances prompts for brand compliance while maintaining RevAI optimization.

#### **Key Responsibilities**
- Dynamic brand profile loading from documentation
- Subtle brand enhancement without explicit company mentions
- RevAI character limit compliance
- Quality scoring and validation

#### **Core Components**

##### **BrandProfile Class**
```python
@dataclass
class BrandProfile:
    brand_name: str
    colors: Dict[str, str]
    style_descriptors: List[str]
    tone_descriptors: List[str]
    forbidden_content: List[str]
    required_elements: List[str]
    composition_hints: List[str]
    technical_settings: Dict[str, Any]
    visual_dna_specs: Dict[str, Any]
    template_corpus: Dict[str, Any]
```

##### **BrandingDocumentParser Class**
Dynamically parses branding documentation from `branding_documentation/` folder:

**Parsed Documents**:
- `Visual DNA Specification – AI Alpha (Image-Generation Guidelines 2.txt`
- `Novatide Visual Hooks Image-Template Corpus (YAML with Rationales).txt`
- `Revised Novatide Visual Hooks Image-Template Corpus.txt`

**Color Palette Extraction**:
```python
colors = {
    "primary_dark": "#171717",      # Deep charcoal
    "primary_accent": "#F98404",    # Vibrant orange
    "secondary_gold": "#F9B208",    # Gold accent
    "accent_white": "#FFFFFF",      # High contrast white
    "midnight_navy": "#0B1D4A",     # Blueprint base
    "cadet_gray": "#A1A1AA",        # Typography
    "cautionary_coral": "#F25C5C",  # Alert accent
    "success_green": "#10B981",     # Positive indicators
    "neutral_slate": "#64748B"      # Secondary text
}
```

##### **Style Descriptors**:
```python
style_descriptors = [
    "Professional business photography aesthetic",
    "High-end commercial editorial style", 
    "Clean minimalist composition with purposeful whitespace",
    "Modern flat design with subtle geometric elements",
    "Technical blueprint overlay at 15% opacity",
    "Bold typography hierarchy using Figtree font family",
    "Monochromatic iconography with selective color accents",
    "Financial data visualization focus",
    "Premium editorial design standards",
    "Sophisticated color balance and contrast",
    "Strategic whitespace utilization (minimum 25%)",
    "φ-grid (golden ratio) composition structure"
]
```

#### **Core Methods**

##### **`validate_prompts(generated_prompts: List[Dict], story_name: str) -> Dict[str, Any]`**
Main validation and enhancement method that limits to exactly 4 prompts and applies brand enhancements.

##### **`enhance_prompt_with_branding(prompt: str, tone: str = "professional") -> str`**
**Subtle Brand Enhancement Logic**:
```python
# Core brand elements (prioritized for 850-char limit)
brand_elements = [
    "Dark navy backgrounds, bright orange accents",
    "Professional business photography", 
    "Clean minimalist composition",
    "φ-grid layout structure"
]

# Tone-specific additions
tone_elements = {
    "energetic": ["Dynamic visual energy", "High-impact data visualization"],
    "professional": ["Editorial design standards", "Strategic whitespace"],
    "innovative": ["Modern geometric elements", "Technical blueprint overlays"]
}
```

**Enhancement Algorithm**:
1. Calculate available character budget (850 - current_length)
2. Prioritize most impactful brand elements
3. Add tone-specific elements if space permits
4. Ensure final length ≤ 850 characters

##### **`validate_prompt_compliance(prompt: str) -> Dict[str, Any]`**
**Validation Criteria**:
- **Length Check**: Prompt ≤ 850 characters
- **Forbidden Content**: Top 5 most important restrictions
- **Required Elements**: Top 3 essential style elements
- **Scoring Algorithm**: Weighted compliance score (0-100)

**Validation Logic**:
```python
def validate_prompt_compliance(self, prompt: str) -> Dict[str, Any]:
    validation_score = 0
    issues = []
    
    # Length validation (40 points)
    if len(prompt) <= self.brand_profile.technical_settings.get("prompt_max_length", 850):
        validation_score += 40
    else:
        issues.append(f"Prompt too long: {len(prompt)} chars")
    
    # Forbidden content check (30 points)
    forbidden_found = 0
    top_forbidden = self.brand_profile.forbidden_content[:5]
    for forbidden in top_forbidden:
        if forbidden.lower() in prompt.lower():
            forbidden_found += 1
    validation_score += max(0, 30 - forbidden_found * 6)
    
    # Required elements check (30 points)
    required_found = 0
    top_required = self.brand_profile.required_elements[:3]
    for required in top_required:
        if any(keyword in prompt.lower() for keyword in required.lower().split()):
            required_found += 1
    validation_score += required_found * 10
    
    return {
        "score": validation_score,
        "issues": issues,
        "length": len(prompt),
        "compliant": validation_score >= 70
    }
```

---

## 🖼️ **IMAGE GENERATION DOMAIN**

### **RevAIConnectorAgent**

**📍 Location**: `domains/image_generation/revai_connector.py`

#### **Primary Function**
Manages integration with RevAI platform for professional image generation.

#### **Key Responsibilities**
- RevAI platform authentication and session management
- Prompt compression for 850-character compliance
- Multi-variant image generation (4 per prompt)
- High-quality image download and metadata preservation

#### **Core Methods**

##### **`generate_images(validated_prompts: List[Dict]) -> Dict[str, Any]`**
Main image generation orchestration with batch processing.

##### **`_compress_prompt_for_revai(prompt: str) -> str`**
**Compression Algorithm**:
```python
def _compress_prompt_for_revai(self, prompt: str) -> str:
    if len(prompt) <= 850:
        return prompt
    
    # Smart compression techniques
    compressed = prompt
    
    # Remove redundant words
    redundant_words = ["very", "quite", "rather", "extremely", "incredibly"]
    for word in redundant_words:
        compressed = re.sub(rf'\b{word}\s+', '', compressed, flags=re.IGNORECASE)
    
    # Compress common phrases
    compressions = {
        "high-quality": "quality",
        "state-of-the-art": "advanced", 
        "cutting-edge": "modern",
        "professional-grade": "professional",
        "world-class": "premium"
    }
    
    for long_phrase, short_phrase in compressions.items():
        compressed = compressed.replace(long_phrase, short_phrase)
    
    # Hard truncation if still too long
    if len(compressed) > 850:
        compressed = compressed[:847] + "..."
    
    return compressed
```

##### **`_generate_single_image_set(prompt: str) -> GenerationResult`**
Integration with existing ReveAIImageGenerator:
- **Authentication**: Automated login via Selenium
- **Prompt Injection**: Direct prompt field manipulation
- **Generation Monitoring**: Real-time progress tracking
- **Multi-Variant Capture**: 4 image variations per prompt
- **Quality Enhancement**: URL optimization for higher resolution

#### **Image Metadata Structure**
```json
{
  "image_path": "downloaded-images/reve_ai_prompt_hash_1_timestamp.png",
  "image_url": "https://preview.reve.art/api/project/.../image/...?fit=max&height=1024",
  "file_size": 151738,
  "prompt": "compressed_prompt_text",
  "original_prompt": "full_original_prompt",
  "prompt_index": 0,
  "image_id": "347b8280-b329-45cf-ae14-652addb744e2",
  "filename": "reve_ai_prompt_hash_1_timestamp.png",
  "insertion_point": {
    "Paragraph": 2,
    "Visual Type": "Line Chart",
    "Data to Visualize": "..."
  }
}
```

---

## 📦 **STORAGE DOMAIN**

### **OutputComposerService**

**📍 Location**: `domains/storage/output_composer.py`

#### **Primary Function**
Organizes and structures all pipeline outputs into comprehensive, traceable folder structures.

#### **Key Responsibilities**
- Timestamped folder creation for each story
- Comprehensive metadata preservation
- Image organization and indexing
- JSON documentation generation

#### **Core Methods**

##### **`compose_outputs(story_data: Dict) -> Dict[str, Any]`**
Main output composition orchestration.

##### **`_create_story_folder(story_name: str) -> Path`**
**Folder Naming Convention**: `{SafeStoryName}_{YYYYMMDD}_{HHMMSS}`

##### **`_organize_generated_images(images: List, story_folder: Path) -> Dict`**
**Organization Strategy**:
```
story_folder/
├── images/
│   ├── image_metadata.json
│   └── generated/
│       ├── prompt_0/
│       │   ├── variation_1.png
│       │   ├── variation_2.png
│       │   ├── variation_3.png
│       │   └── variation_4.png
│       ├── prompt_1/
│       └── ...
```

##### **`_generate_story_summary(story_data: Dict, story_folder: Path) -> Dict`**
**Summary Structure**:
```json
{
  "story_name": "...",
  "processing_timestamp": "2025-07-31T12:50:19",
  "total_images_generated": 16,
  "prompts_processed": 4,
  "success_rate": 100.0,
  "total_execution_time": 469.6,
  "folder_path": "data/outputs/Story_Name_20250731_125019/",
  "files_created": [
    "original_story.txt",
    "story_summary.json",
    "analysis/story_analysis.json",
    "prompts/generated_prompts.json",
    "prompts/validation_results.json",
    "images/image_metadata.json"
  ]
}
```

---

## 👁️ **OBSERVABILITY DOMAIN**

### **ObservabilityLoggerAgent**

**📍 Location**: `agents/observability_logger.py`

#### **Primary Function**
Provides comprehensive observability, logging, and performance monitoring across the entire pipeline.

#### **Key Responsibilities**
- Session management and unique ID generation
- Agent interaction logging
- OpenAI API call tracking
- Performance metrics collection
- Error reporting and analysis

#### **Core Methods**

##### **`start_session() -> str`**
Creates unique session identifier: `session_YYYYMMDD_HHMMSS`

##### **`log_agent_completion(agent_name: str, method_name: str, success: bool, story_name: str)`**
**Logging Structure**:
```json
{
  "timestamp": "2025-07-31T12:42:29.913",
  "agent": "TopStoryAnalyzer",
  "method": "analyze_story", 
  "success": true,
  "story_name": "10 - Can Solana Handle Bullish's $1.4 Trillion Speed Test_",
  "session_id": "session_20250731_124229"
}
```

##### **`log_openai_interaction(agent_name: str, prompt: str, response: str, model: str, story_name: str)`**
**OpenAI Tracking**:
```json
{
  "timestamp": "2025-07-31T12:42:42.948",
  "agent": "TopStoryAnalyzer",
  "model": "gpt-4",
  "prompt_length": 1200,
  "response_length": 980,
  "story_name": "...",
  "session_id": "..."
}
```

##### **`generate_final_report() -> str`**
**Comprehensive Pipeline Report**:
```
🎯 PIPELINE COMPLETION SUMMARY
============================================================
Generated: 2025-07-31 12:50:19

📈 PROCESSING STATISTICS:
- Stories Processed: 1
- Successful: 1
- Failed: 0
- Success Rate: 100.0%

🎨 IMAGE GENERATION:
- Total Images Generated: 16
- Average per Story: 16.0

❌ ERRORS:
- Total Errors: 0
- Error Rate: 0.0%

📁 LOG FILES CREATED:
- Session Data: session_complete.json
- Agent Interactions: agent_interactions.json  
- OpenAI Interactions: openai_interactions_*.json
- Reve Generations: reve_generations.json
```

### **AgentCommunicationTracker**

**📍 Location**: `domains/observability/agent_communication_tracker.py`

#### **Primary Function**
Tracks inter-agent communications within LangGraph orchestration.

#### **Core Components**

##### **AgentCommunication Class**
```python
@dataclass
class AgentCommunication:
    timestamp: str
    from_agent: str
    to_agent: str
    message_type: str  # "request" | "response" | "error"
    story_context: str
```

##### **Communication Logging**
```json
{
  "timestamp": "2025-07-31T12:42:29.911",
  "from_agent": "LangGraphOrchestrator", 
  "to_agent": "StoryAnalyzer",
  "message_type": "request",
  "story_context": "10 - Can Solana Handle Bullish's $1.4 Trillion Speed Test_"
}
```

---

## 🔀 **ORCHESTRATION DOMAIN**

### **LangGraphPipelineOrchestrator**

**📍 Location**: `domains/orchestration/langgraph_pipeline.py`

#### **Primary Function**
Manages multi-agent workflow orchestration using LangGraph for resilient, stateful pipeline execution.

#### **Key Responsibilities**
- State management across agent interactions
- Error recovery and retry logic
- Parallel processing coordination
- Workflow optimization and monitoring

#### **Core Workflow Nodes**

##### **`_analyze_story_node(state: PipelineState) -> PipelineState`**
Story analysis coordination with error handling.

##### **`_design_prompts_node(state: PipelineState) -> PipelineState`**
Prompt generation orchestration.

##### **`_validate_branding_node(state: PipelineState) -> PipelineState`**
Brand validation coordination.

##### **`_save_agent_responses_node(state: PipelineState) -> PipelineState`**
**Consolidated Response Saving**:
```json
{
  "story_name": "...",
  "timestamp": "2025-07-31T12:46:46.372",
  "story_analysis": {
    "success": true,
    "execution_time": 26.3,
    "content_analysis": {...},
    "insertion_map": [...]
  },
  "prompt_design": {
    "success": true,
    "execution_time": 280.1,
    "generated_prompts": [...],
    "methodology": "Two-Shot Prompting with Visual Hooks"
  },
  "branding_validation": {
    "success": true,
    "execution_time": 0.05,
    "validated_prompts": [...],
    "average_score": 52.5,
    "compliance_rate": 100.0
  }
}
```

##### **`_generate_images_node(state: PipelineState) -> PipelineState`**
Image generation coordination.

##### **`_compose_outputs_node(state: PipelineState) -> PipelineState`**
Final output composition.

#### **Error Recovery Logic**
```python
def _should_retry(state: PipelineState) -> bool:
    return (
        state["retry_count"] < 3 and
        len(state["errors"]) > 0 and
        not state.get("fatal_error", False)
    )
```

---

## 🎯 **TEMPLATING DOMAIN**

### **VisualHooksSystem**

**📍 Location**: `domains/templating/visual_hooks_system.py`

#### **Primary Function**
Provides template-based prompt enhancement using predefined visual hooks for different financial contexts.

#### **Template Structure** (`novatide_templates.yaml`)

##### **Available Templates**:
1. **📈 financial_growth**: Growth trends and positive market movements
2. **📉 market_volatility**: Market uncertainty and volatility
3. **🏦 institutional_analysis**: Banking and institutional finance
4. **💰 cryptocurrency_focus**: Digital assets and blockchain
5. **📊 data_visualization**: Pure data presentation
6. **🌐 global_markets**: International finance and markets
7. **⚡ breaking_news**: Urgent financial developments

##### **Template Example**:
```yaml
financial_growth:
  visual_hooks:
    - "ascending trend lines with golden ratio proportions"
    - "upward momentum arrows in vibrant orange (#F98404)"
    - "growth charts with clean geometric progression"
  color_palette:
    primary: "#10B981"  # Success green
    secondary: "#F9B208"  # Gold accent
    background: "#171717"  # Deep charcoal
  composition_hints:
    - "φ-grid layout with emphasis on upper-right quadrant"
    - "25% strategic whitespace for premium feel"
    - "Bold typography hierarchy with Figtree font"
```

---

## 🔧 **UTILITIES & CONFIGURATION**

### **PipelineConfig**

**📍 Location**: `utils/config_loader.py`

#### **Configuration Management**
- Environment variable loading from `config.env`
- Dynamic configuration with runtime updates
- Secure credential management
- Feature flag support

#### **Key Configuration Parameters**
```python
@dataclass
class PipelineConfig:
    openai_api_key: str
    reve_ai_email: str
    reve_ai_password: str
    single_story_mode: bool = True
    max_images_per_story: int = 4
    prompt_max_length: int = 850
    negative_prompt_max_length: int = 256
    use_langgraph: bool = True
    enable_observability: bool = True
```

---

## 📊 **PERFORMANCE CHARACTERISTICS**

### **Agent Performance Metrics**

| Agent | Avg Execution Time | Primary Bottleneck | Optimization Level |
|-------|-------------------|-------------------|-------------------|
| TopStoryAnalyzer | 26.3s | OpenAI API calls | High |
| TwoShotPrompting | 280.1s | Creative generation | Medium |
| BrandingValidator | 0.05s | Local processing | Very High |
| RevAIConnector | 180.0s | External platform | Low |
| OutputComposer | 0.5s | File I/O | High |

### **Resource Utilization**

| Resource | Usage Pattern | Peak Consumption | Optimization |
|----------|---------------|------------------|--------------|
| Memory | Linear growth | <1GB | Efficient |
| CPU | Burst during AI calls | 60% peak | Good |
| Network | API-dependent | 10Mbps peak | Limited by APIs |
| Storage | Accumulative | 5MB per story | Optimized |

---

*This comprehensive agent documentation provides complete technical details for understanding, maintaining, and extending the Novatide Image Generation Pipeline's AI agent ecosystem.*