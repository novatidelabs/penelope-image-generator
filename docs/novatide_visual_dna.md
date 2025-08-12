# Novatide Visual DNA & Brand Guidelines

## Core Brand Palette

**Primary Colors:**
- **Midnight Navy**: #171717 (Dark base color)
- **Pumpkin UI Orange**: #F98404 (Primary accent, ≤15% usage)
- **Selective Yellow**: #F9B208 (Secondary accent, ≤15% usage)  
- **White**: #FFFFFF (Contrast and text)

**Special Use Colors:**
- **Coral Red**: #F25C5C (For warnings/negatives only)

## Design Principles

### φ-Grid System
- All elements aligned to golden ratio grid (38.2%/61.8% intersections)
- Creates balanced, harmonious compositions
- Key elements positioned at φ-grid nodes for optimal visual impact

### Whitespace Requirements
- Minimum 35% whitespace in all designs
- Typical range: 35-60% depending on complexity
- Preserves clean, uncluttered aesthetic

### Typography
- **Primary Font**: Figtree
- **Size**: 14pt for data call-outs
- **Color**: Cadet Gray #A1A1AA for subtlety

### Blueprint Aesthetic
- **Line Style**: 2px stroke, round caps
- **Projection**: Flat orthographic (no 3D effects)
- **Style**: Technical blueprint drawings
- Clean line work, minimal detail

## Visual Templates & Hooks

### Image Template Structure
Each template includes:
- **Hook Reference**: Links to corresponding text hooks
- **Tone Alignment**: Matches editorial voice
- **Mood Tags**: anticipatory, cautionary, celebratory, diagnostic
- **Complexity Targets**: 3-8 elements per design
- **Chain Specificity**: BTC, ETH, SOL customizations

### Template Categories
1. **Price Action**: Market movements, rallies, corrections
2. **Macro Correlation**: Fed policy, inflation, global markets
3. **Protocol Upgrades**: Network improvements, merges, scaling
4. **On-Chain Metrics**: Hash rate, gas fees, TVL, validators
5. **Regulation/Policy**: Legal actions, ETF approvals, frameworks

### Dynamic Elements
- **<CHAIN_ICON>**: Bitcoin, Ethereum, or Solana logos
- **<CONCEPT_SEED>**: Context-specific metaphor icons
- **<DATA_CUE>**: Key metrics or data points

## Quality Assurance Standards

### Automated Checks
- **Palette Compliance**: All pixels within ΔE<3 of approved colors
- **Icon Verification**: Perceptual hash matching for correct symbols
- **Whitespace Validation**: Percentage within acceptable bounds
- **Grid Alignment**: Elements positioned at φ-grid intersections

### Brand Sentinel Monitoring
- **Template Entropy**: Rolling diversity measurement
- **Usage Patterns**: Prevents visual repetition
- **Style Drift**: Monitors for brand deviation
- **Performance Metrics**: Generation speed and quality

## Negative Prompts (Forbidden Styles)
- "photograph" (maintains blueprint aesthetic)
- "bevel" (avoids 3D effects)
- "emoji" (prevents cartoonish elements)
- "glass-morphism" (maintains flat design)

## Implementation Guidelines

### Prompt Structure
```
CONTEXT: [Brief description]
PALETTE: [Specific hex codes]
GEOMETRY: φ-grid, [whitespace %], orthographic
METAPHOR: [Visual concept with data integration]
NEGATIVE_PROMPTS: [Forbidden styles]
```

### Brand Compliance Workflow
1. Generate with brand template
2. Validate against Visual DNA
3. Apply corrections if needed
4. Log metrics for optimization
5. Archive with metadata

This system ensures every generated image maintains Novatide's distinctive visual identity while supporting diverse content needs across crypto and financial narratives. 