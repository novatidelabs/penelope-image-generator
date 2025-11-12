# ER Diagram - PostgreSQL Database
## Editorial Image Generation System

This document contains the Entity-Relationship (ER) diagram in Mermaid format for the PostgreSQL database of the automated editorial image generation system.

## Important Notes

- **Image Storage**: Images are stored in S3 (Amazon S3 or compatible). The `generation_results` table only contains the reference URL (`s3_url`) when `output_type='image'`, not the binary files.
- **JSONB Fields**: JSONB fields are used to store flexible metadata and complex structures (colors, technical parameters, etc.).
- **Audit Trail**: All main tables include `created_at` and `updated_at` fields for auditing.

## ER Diagram

```mermaid
erDiagram
    stories ||--o{ generation_results : "generates"
    sessions ||--o{ generation_results : "contains"
    
    stories {
        uuid id PK "Unique identifier (UUID v4)"
        text title "Complete article/news title"
        text content "Complete article content in plain text"
        text source_file "Original source file path"
        varchar story_type "Type/category: cryptocurrency, finance, technology"
        jsonb metadata "Additional metadata: source_url, author, published_date, etc."
        timestamp created_at "Creation date and time"
        timestamp updated_at "Last update date and time"
    }
    
    generation_results {
        uuid id PK "Unique generation result identifier"
        uuid story_id FK "Reference to the story that generated this result"
        uuid session_id FK "Reference to the session (optional, for grouping results)"
        varchar output_type "Type: prompt, image, analysis"
        varchar status "Status: pending, processing, completed, failed"
        text s3_url "Image URL in S3 (only for type=image, NULL for others)"
        text local_file_path "Temporary local path (optional, only during processing)"
        jsonb prompt_data "Prompt data: prompt_text, style_instructions, technical_parameters, generation_method, metaphor_domain, visual_concept, target_provider"
        jsonb image_data "Image data: file_size_bytes, dimensions {width, height}, aspect_ratio, format, generation_time_seconds, provider_job_id, generation_parameters"
        jsonb analysis_data "Analysis data: theme, sentiment, keywords, confidence_scores, topics"
        jsonb provider_info "Provider info: provider (reve_ai/midjourney), credits_used, credits_remaining, provider_response"
        jsonb metadata "Complete metadata: brand_profile, visual_concept, error_message, quality_metrics, etc."
        timestamp created_at "Creation date and time"
        timestamp completed_at "Completion date and time (NULL if in progress)"
    }
    
    sessions {
        uuid id PK "Unique session identifier"
        varchar name "Descriptive name: Complete Generation Workflow, Prompts Only Generation"
        varchar mode "Execution mode: complete, prompts-only, midjourney-only, reve-only"
        jsonb config "Session configuration: target_provider, processing_options, etc."
        integer total_outputs "Total number of generation results in the session"
        integer completed_outputs "Number of successfully completed results"
        integer failed_outputs "Number of failed results"
        timestamp started_at "Session start date and time"
        timestamp completed_at "Session completion date and time (NULL if in progress)"
        timestamp created_at "Creation date and time"
        timestamp updated_at "Last update date and time"
    }
```

## Entity Descriptions

### stories
Stores news articles that will be processed to generate editorial images. This is the system's **input** table.

| Field | Type | Description |
|-------|------|-------------|
| `id` | uuid (PK) | Unique story identifier (UUID v4) |
| `title` | text | Complete article/news title |
| `content` | text | Complete article content in plain text |
| `source_file` | text | Original source file path (e.g.: "top_stories/1 - Can 'Crypto Week' Push Bitcoin Past $120,000_.txt") |
| `story_type` | varchar | Story type/category (e.g.: "cryptocurrency", "finance", "technology") |
| `metadata` | jsonb | Additional flexible metadata: `source_url`, `author`, `published_date`, etc. |
| `created_at` | timestamp | Record creation date and time |
| `updated_at` | timestamp | Record last update date and time |

### generation_results
**Main system generation results table.** Stores all generated results: prompts, images, and analyses. This is the most important table as it contains all the output from the editorial image generation program.

| Field | Type | Description |
|-------|------|-------------|
| `id` | uuid (PK) | Unique generation result identifier |
| `story_id` | uuid (FK) | Reference to the story that generated this result (relationship with `stories.id`) |
| `session_id` | uuid (FK) | Reference to the session that groups this result (optional, relationship with `sessions.id`) |
| `output_type` | varchar | Result type: `prompt` (generated prompt), `image` (generated image), `analysis` (story analysis) |
| `status` | varchar | Result status: `pending`, `processing`, `completed`, `failed` |
| `s3_url` | text | **Complete image URL in S3** (only when `output_type='image'`, NULL for other types) - Format: `https://bucket.s3.region.amazonaws.com/path/to/image.png` |
| `local_file_path` | text | Temporary local file path (optional, only during processing before uploading to S3) |
| `prompt_data` | jsonb | **Prompt data** (only when `output_type='prompt'`): `prompt_text`, `style_instructions`, `technical_parameters` (aspect_ratio, quality, style), `generation_method`, `metaphor_domain`, `visual_concept`, `target_provider` |
| `image_data` | jsonb | **Image data** (only when `output_type='image'`): `file_size_bytes`, `dimensions` {width, height}, `aspect_ratio`, `format` (png/jpg), `generation_time_seconds`, `provider_job_id`, `generation_parameters` (model, seed, steps) |
| `analysis_data` | jsonb | **Analysis data** (only when `output_type='analysis'`): `theme` (bitcoin/ethereum/solana/etc), `sentiment` (positive/negative/neutral), `keywords`, `confidence_scores`, `topics` |
| `provider_info` | jsonb | **Provider information** (only when `output_type='image'`): `provider` (reve_ai/midjourney), `credits_used`, `credits_remaining`, `provider_response` (complete API response) |
| `metadata` | jsonb | **Complete flexible metadata**: `brand_profile`, `visual_concept`, `error_message` (if failed), `quality_metrics`, `compliance_scores`, and any other additional data |
| `created_at` | timestamp | Result creation date and time |
| `completed_at` | timestamp | Result completion date and time (NULL if still in progress) |

### sessions
Groups related generation results in a processing session. Useful for organizing and tracking batch jobs.

| Field | Type | Description |
|-------|------|-------------|
| `id` | uuid (PK) | Unique session identifier |
| `name` | varchar | Descriptive session name (e.g.: "Complete Generation Workflow", "Prompts Only Generation") |
| `mode` | varchar | Execution mode: `complete`, `prompts-only`, `midjourney-only`, `reve-only` |
| `config` | jsonb | Session configuration: `target_provider`, `processing_options`, limits, etc. |
| `total_outputs` | integer | Total number of generation results in the session |
| `completed_outputs` | integer | Number of successfully completed results |
| `failed_outputs` | integer | Number of results that failed during processing |
| `started_at` | timestamp | Session start date and time |
| `completed_at` | timestamp | Session completion date and time (NULL if still in progress) |
| `created_at` | timestamp | Record creation date and time |
| `updated_at` | timestamp | Record last update date and time |

## Recommended Indexes

```sql
-- Indexes for frequent searches
CREATE INDEX idx_stories_created_at ON stories(created_at);
CREATE INDEX idx_stories_story_type ON stories(story_type);

-- Indexes for generation_results (main results table)
CREATE INDEX idx_generation_results_story_id ON generation_results(story_id);
CREATE INDEX idx_generation_results_session_id ON generation_results(session_id);
CREATE INDEX idx_generation_results_output_type ON generation_results(output_type);
CREATE INDEX idx_generation_results_status ON generation_results(status);
CREATE INDEX idx_generation_results_created_at ON generation_results(created_at);
CREATE INDEX idx_generation_results_completed_at ON generation_results(completed_at);

-- Indexes for sessions
CREATE INDEX idx_sessions_mode ON sessions(mode);
CREATE INDEX idx_sessions_started_at ON sessions(started_at);
CREATE INDEX idx_sessions_completed_at ON sessions(completed_at);

-- Indexes for frequently queried JSONB fields
CREATE INDEX idx_stories_metadata_gin ON stories USING GIN(metadata);
CREATE INDEX idx_generation_results_prompt_data_gin ON generation_results USING GIN(prompt_data) WHERE output_type = 'prompt';
CREATE INDEX idx_generation_results_image_data_gin ON generation_results USING GIN(image_data) WHERE output_type = 'image';
CREATE INDEX idx_generation_results_analysis_data_gin ON generation_results USING GIN(analysis_data) WHERE output_type = 'analysis';
CREATE INDEX idx_generation_results_metadata_gin ON generation_results USING GIN(metadata);
```

## Key Relationships

1. **stories → generation_results**: 1:N relationship. A story can generate multiple results (prompts, images, analyses).
2. **sessions → generation_results**: 1:N relationship. A session can contain multiple results (optional, for grouping batch jobs).

## JSONB Data Structure

### prompt_data (when output_type='prompt')
```json
{
  "prompt_text": "Editorial magazine cover illustration...",
  "style_instructions": "Pure Saul Bass aesthetic...",
  "technical_parameters": {
    "aspect_ratio": "9:16",
    "quality": "high",
    "style": "editorial"
  },
  "generation_method": "precision_prompt_engine",
  "metaphor_domain": "Digital Mountain Ascent",
  "visual_concept": "Bitcoin Treasury",
  "target_provider": "reve_ai"
}
```

### image_data (when output_type='image')
```json
{
  "file_size_bytes": 245678,
  "dimensions": {"width": 1080, "height": 1920},
  "aspect_ratio": "9:16",
  "format": "png",
  "generation_time_seconds": 45.2,
  "provider_job_id": "job_12345",
  "generation_parameters": {
    "model": "reve-ai-v1",
    "seed": 42,
    "steps": 50
  }
}
```

### analysis_data (when output_type='analysis')
```json
{
  "theme": "bitcoin",
  "sentiment": "positive",
  "keywords": ["bitcoin", "etf", "institutional"],
  "confidence_scores": {
    "theme": 0.95,
    "sentiment": 0.87
  },
  "topics": ["cryptocurrency", "finance", "regulation"]
}
```

### provider_info (when output_type='image')
```json
{
  "provider": "reve_ai",
  "credits_used": 1,
  "credits_remaining": 99,
  "provider_response": {
    "job_id": "job_12345",
    "status": "completed",
    "image_url": "https://..."
  }
}
```

## Implementation Considerations

1. **UUIDs**: All primary keys use UUID to facilitate distribution and avoid collisions.
2. **Timestamps**: Use `timestamp with time zone` to correctly handle time zones.
3. **JSONB**: Use JSONB instead of JSON for better performance in queries and searches. JSONB fields allow flexibility and avoid multiple tables.
4. **S3 Integration**: Implement a service that uploads images to S3 and updates the `s3_url` field in `generation_results` when `output_type='image'`.
5. **Output Type**: The `output_type` field determines which JSONB fields are populated. Validate in the application that data corresponds to the type.
6. **Queries by Type**: Use `WHERE output_type='image'` or `WHERE output_type='prompt'` to filter specific results.
7. **Soft Deletes**: Consider adding a `deleted_at` field if soft delete is required.
8. **Backups**: Ensure regular backups, especially of the `generation_results` table which contains all the system output.

