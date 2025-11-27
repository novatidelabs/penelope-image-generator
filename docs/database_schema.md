# Database Schema - ER Diagrams

This document contains all Entity-Relationship (ER) diagrams for the database schema in multiple formats.

## Table of Contents

1. [dbdiagram.io Format](#dbdiagramio-format)
2. [Mermaid Format](#mermaid-format)

---

## dbdiagram.io Format

This format can be used directly in [dbdiagram.io](https://dbdiagram.io) to visualize and export the database schema.

```dbml
///////////////////////////////////////////////////////

// NEWS CLASSIFIER DOMAIN

///////////////////////////////////////////////////////

Table news_classifier_sessions {
  session_id string [pk, note: 'Unique identifier of the classification session']
  start_time datetime [note: 'Session start date and time']
  end_time datetime [null, note: 'Session end date and time (optional)']
  total_articles int [note: 'Total number of articles processed']
  completed_articles int [note: 'Number of successfully processed articles']
  failed_articles int [note: 'Number of articles that failed processing']
  configuration json [note: 'Session configuration: model, temperature, source file']
  results json [note: 'Array of article classification results']
  summary json [note: 'Summarized session statistics']
  
  Note: 'Represents a complete classification session with its metadata and results'
}

Table article_classification_results {
  article_url string [pk, note: 'URL of the classified article']
  article_title string [note: 'Title of the article']
  processing_complete boolean [note: 'Indicates whether processing completed successfully']
  agent_results json [note: 'Dictionary with outputs from the 12 AI agents']
  metadata json [null, note: 'Additional metadata about the article (optional)']
  timestamp datetime [note: 'Date and time when the article was classified']
  error string [null, note: 'Error message if classification failed (optional)']
  session_id string [note: 'Reference to the classification session']
  
  Note: 'Stores the output of classifying one article across all agents'
}

Table aggregate_scores {
  article_url string [pk, note: 'URL of the article (1:1 with article_classification_results)']
  average_score float [note: 'Average score from all agents']
  min_score float [note: 'Minimum score assigned by any agent']
  max_score float [note: 'Maximum score assigned by any agent']
  total_agents int [note: 'Number of agents providing scores (typically 12)']
  agent_scores json [note: 'Dictionary with individual scores per agent']
  
  Note: 'Aggregated scoring data for a classified article'
}

///////////////////////////////////////////////////////

// TOP STORIES DOMAIN

///////////////////////////////////////////////////////

Table top_stories {
  id int [pk, increment]
  source_article_url string [
    not null,
    note: 'URL of the original classified article used to generate this Top Story'
  ]
  original_story text [note: 'Original input content (tweet, news article, etc.)']
  summary text [note: 'Generated summary of the original content']
  improved_story text [note: 'Final improved story ready for publication']
  title text [note: 'Generated headline']
  title_rationale text [note: 'Explanation or justification for the headline']
  metadata jsonb [note: 'Structured metadata: counters, editorial scoring, etc.']
  facts_and_checks jsonb [note: 'Extracted facts and verification results']
  context_research jsonb [note: 'Contextual analysis: precedent, definitions, implications']
  macro_context_research jsonb [note: 'Macro-level research: macroeconomics, regulation, history']
  sections jsonb [note: 'Story sections: name, description, flags, content']
  tags jsonb [note: 'Assigned tags with justification']
  hook_template_info jsonb [note: 'Hook template used and related metadata']
  style_template_info jsonb [note: 'Style template used and related metadata']
  editorial_data jsonb [note: 'Editorial transformation data and drafts']
  content_category content_category_enum [note: 'Story classification: none, breaking news, sensitive topic']
  write_iterations int [note: 'Number of writing/refinement iterations']
  feedback_grade feedback_grade_enum [note: 'Feedback result: pass or fail']
  feedback text [note: 'Detailed editorial feedback']
  created_at timestamp [note: 'Record creation timestamp']
  updated_at timestamp [note: 'Record last update timestamp']
  
  Note: 'Stores the complete lifecycle of a Top Story from input to finalized editorial output'
}

Table hook_template_usage {
  id int [pk, increment]
  story_id int [note: 'Foreign key to top_stories.id']
  hook_template_id int [note: 'Reference ID for the hook template used']
  usage_date date [note: 'Date when the template was used']
  created_at timestamp [note: 'Record creation timestamp']
  
  Note: 'Historical tracking of hook template selections for diversity analysis'
}

Table style_template_usage {
  id int [pk, increment]
  story_id int [note: 'Foreign key to top_stories.id']
  style_template_id int [note: 'Style template identifier (1=Bloomberg, 2=Stratechery, 3=Crypto-Native)']
  usage_date date [note: 'Date when the style template was used']
  created_at timestamp [note: 'Record creation timestamp']
  
  Note: 'Historical tracking of style template usage for selection diversity'
}

// Enum types
Enum content_category_enum {
  none
  breaking_news
  sensitive_topic
}

Enum feedback_grade_enum {
  pass
  fail
}

///////////////////////////////////////////////////////

// IMAGE GENERATION DOMAIN

///////////////////////////////////////////////////////

Table image_generator {
  id uuid [pk, note: 'Unique identifier (UUID v4)']
  top_story_id int [
    note: 'Top Story from which this image generation request was created'
  ]
  title text [not null, note: 'Complete title of the input article/story']
  content text [not null, note: 'Full content used to generate visuals']
  source_file text [note: 'Original source file path (optional)']
  story_type varchar [note: 'Content type: cryptocurrency, finance, technology, etc.']
  metadata jsonb [note: 'Additional metadata: URL, author, publication date, etc.']
  created_at timestamp [not null, note: 'Creation timestamp']
  updated_at timestamp [not null, note: 'Last update timestamp']
  
  Note: 'Stores content that will be used to generate editorial images'
}

Table image_generation_results {
  id uuid [pk, note: 'Unique result identifier']
  image_generator_id uuid [
    not null,
    note: 'Reference to image_generator.id'
  ]
  session_id uuid [note: 'Reference to image_generation_sessions (optional)']
  output_type varchar [not null, note: 'Type: prompt, image, or analysis']
  status varchar [not null, note: 'Processing status: pending, processing, completed, failed']
  s3_url text [note: 'S3 URL of the generated image (if output_type=image)']
  local_file_path text [note: 'Temporary local storage path']
  prompt_data jsonb [note: 'Generated prompt and related instructions']
  image_data jsonb [note: 'Generated image metadata']
  analysis_data jsonb [note: 'Semantic or visual analysis output']
  provider_info jsonb [note: 'Provider data: cost, job ID, remaining credits']
  metadata jsonb [note: 'Extra metadata: quality scores, errors, etc.']
  created_at timestamp [not null, note: 'Creation timestamp']
  completed_at timestamp [note: 'Completion timestamp']
  
  Note: 'Stores different outputs (prompt/image/analysis) generated from a single input story'
}

Table image_generation_sessions {
  id uuid [pk, note: 'Unique image generation session identifier']
  name varchar [not null, note: 'Descriptive session name']
  mode varchar [not null, note: 'Execution mode: complete, prompts-only, midjourney-only, reve-only']
  config jsonb [note: 'Configuration options: target provider, processing flags']
  total_outputs integer [default: 0, note: 'Total outputs generated in this session']
  completed_outputs integer [default: 0, note: 'Successfully completed outputs']
  failed_outputs integer [default: 0, note: 'Failed outputs']
  started_at timestamp [not null, note: 'Session start timestamp']
  completed_at timestamp [note: 'Session end timestamp (if completed)']
  created_at timestamp [not null, note: 'Record creation timestamp']
  updated_at timestamp [not null, note: 'Last update timestamp']
  
  Note: 'Groups image generation results into processing batches'
}

///////////////////////////////////////////////////////

// RELATIONSHIPS

///////////////////////////////////////////////////////

Ref: article_classification_results.session_id > news_classifier_sessions.session_id
Ref: aggregate_scores.article_url - article_classification_results.article_url
Ref: top_stories.source_article_url > article_classification_results.article_url
Ref: hook_template_usage.story_id > top_stories.id
Ref: style_template_usage.story_id > top_stories.id
Ref: image_generator.top_story_id > top_stories.id
Ref: image_generation_results.image_generator_id > image_generator.id
Ref: image_generation_results.session_id - image_generation_sessions.id
```

---

## Mermaid Format

This format can be used in Markdown files and documentation tools that support Mermaid diagrams.

### Image Generation Domain

```mermaid
erDiagram
    image_generator ||--o{ image_generation_results : "generates"
    image_generation_sessions ||--o{ image_generation_results : "contains"
    top_stories ||--o{ image_generator : "triggers"
    
    image_generator {
        uuid id PK "Unique identifier (UUID v4)"
        int top_story_id FK "Reference to top_stories.id"
        text title "Complete title of the input article/story"
        text content "Full content used to generate visuals"
        text source_file "Original source file path (optional)"
        varchar story_type "Content type: cryptocurrency, finance, technology, etc."
        jsonb metadata "Additional metadata: URL, author, publication date, etc."
        timestamp created_at "Creation timestamp"
        timestamp updated_at "Last update timestamp"
    }
    
    image_generation_results {
        uuid id PK "Unique result identifier"
        uuid image_generator_id FK "Reference to image_generator.id"
        uuid session_id FK "Reference to image_generation_sessions (optional)"
        varchar output_type "Type: prompt, image, or analysis"
        varchar status "Processing status: pending, processing, completed, failed"
        text s3_url "S3 URL of the generated image (if output_type=image)"
        text local_file_path "Temporary local storage path"
        jsonb prompt_data "Generated prompt and related instructions"
        jsonb image_data "Generated image metadata"
        jsonb analysis_data "Semantic or visual analysis output"
        jsonb provider_info "Provider data: cost, job ID, remaining credits"
        jsonb metadata "Extra metadata: quality scores, errors, etc."
        timestamp created_at "Creation timestamp"
        timestamp completed_at "Completion timestamp"
    }
    
    image_generation_sessions {
        uuid id PK "Unique image generation session identifier"
        varchar name "Descriptive session name"
        varchar mode "Execution mode: complete, prompts-only, midjourney-only, reve-only"
        jsonb config "Configuration options: target provider, processing flags"
        integer total_outputs "Total outputs generated in this session"
        integer completed_outputs "Successfully completed outputs"
        integer failed_outputs "Failed outputs"
        timestamp started_at "Session start timestamp"
        timestamp completed_at "Session end timestamp (if completed)"
        timestamp created_at "Record creation timestamp"
        timestamp updated_at "Last update timestamp"
    }
```

### News Classifier Domain

```mermaid
erDiagram
    news_classifier_sessions ||--o{ article_classification_results : "contains"
    article_classification_results ||--|| aggregate_scores : "has"
    
    news_classifier_sessions {
        string session_id PK "Unique identifier of the classification session"
        datetime start_time "Session start date and time"
        datetime end_time "Session end date and time (optional)"
        int total_articles "Total number of articles processed"
        int completed_articles "Number of successfully processed articles"
        int failed_articles "Number of articles that failed processing"
        json configuration "Session configuration: model, temperature, source file"
        json results "Array of article classification results"
        json summary "Summarized session statistics"
    }
    
    article_classification_results {
        string article_url PK "URL of the classified article"
        string article_title "Title of the article"
        boolean processing_complete "Indicates whether processing completed successfully"
        json agent_results "Dictionary with outputs from the 12 AI agents"
        json metadata "Additional metadata about the article (optional)"
        datetime timestamp "Date and time when the article was classified"
        string error "Error message if classification failed (optional)"
        string session_id FK "Reference to the classification session"
    }
    
    aggregate_scores {
        string article_url PK "URL of the article (1:1 with article_classification_results)"
        float average_score "Average score from all agents"
        float min_score "Minimum score assigned by any agent"
        float max_score "Maximum score assigned by any agent"
        int total_agents "Number of agents providing scores (typically 12)"
        json agent_scores "Dictionary with individual scores per agent"
    }
```

### Top Stories Domain

```mermaid
erDiagram
    top_stories ||--o{ hook_template_usage : "uses"
    top_stories ||--o{ style_template_usage : "uses"
    top_stories ||--o{ image_generator : "generates"
    article_classification_results ||--o{ top_stories : "creates"
    
    top_stories {
        int id PK "Auto-increment primary key"
        string source_article_url FK "URL of the original classified article"
        text original_story "Original input content (tweet, news article, etc.)"
        text summary "Generated summary of the original content"
        text improved_story "Final improved story ready for publication"
        text title "Generated headline"
        text title_rationale "Explanation or justification for the headline"
        jsonb metadata "Structured metadata: counters, editorial scoring, etc."
        jsonb facts_and_checks "Extracted facts and verification results"
        jsonb context_research "Contextual analysis: precedent, definitions, implications"
        jsonb macro_context_research "Macro-level research: macroeconomics, regulation, history"
        jsonb sections "Story sections: name, description, flags, content"
        jsonb tags "Assigned tags with justification"
        jsonb hook_template_info "Hook template used and related metadata"
        jsonb style_template_info "Style template used and related metadata"
        jsonb editorial_data "Editorial transformation data and drafts"
        content_category_enum content_category "Story classification: none, breaking news, sensitive topic"
        int write_iterations "Number of writing/refinement iterations"
        feedback_grade_enum feedback_grade "Feedback result: pass or fail"
        text feedback "Detailed editorial feedback"
        timestamp created_at "Record creation timestamp"
        timestamp updated_at "Record last update timestamp"
    }
    
    hook_template_usage {
        int id PK "Auto-increment primary key"
        int story_id FK "Foreign key to top_stories.id"
        int hook_template_id "Reference ID for the hook template used"
        date usage_date "Date when the template was used"
        timestamp created_at "Record creation timestamp"
    }
    
    style_template_usage {
        int id PK "Auto-increment primary key"
        int story_id FK "Foreign key to top_stories.id"
        int style_template_id "Style template identifier (1=Bloomberg, 2=Stratechery, 3=Crypto-Native)"
        date usage_date "Date when the style template was used"
        timestamp created_at "Record creation timestamp"
    }
```

---

## Important Notes

- **Image Storage**: Images are stored in S3 (Amazon S3 or compatible). The `image_generation_results` table only contains the reference URL (`s3_url`) when `output_type='image'`, not the binary files.
- **JSONB Fields**: JSONB fields are used to store flexible metadata and complex structures (colors, technical parameters, etc.).
- **Audit Trail**: All main tables include `created_at` and `updated_at` fields for auditing.
- **UUIDs**: All primary keys in the image generation domain use UUID to facilitate distribution and avoid collisions.
- **Timestamps**: Use `timestamp with time zone` to correctly handle time zones.
- **JSONB**: Use JSONB instead of JSON for better performance in queries and searches. JSONB fields allow flexibility and avoid multiple tables.

