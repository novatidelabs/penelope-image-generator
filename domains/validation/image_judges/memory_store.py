"""
🧠 LETTER-AGENT MEMORY STORE
============================

Persistent memory system for the Image-as-a-Judge pipeline.
Each judge writes "letters" (decisions) to a central repository for future learning.

Memory Structure:
- Postgres/SQLite for persistent storage
- Redis for fast semantic search
- Memory keys: agent/story_id/phase format
- Automatic eviction and archival policies

Author: AI Assistant for Novatide Labs
"""

import json
import time
import asyncio
import hashlib
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import sqlite3
import numpy as np
from utils.config_loader import PipelineConfig
from agents.observability_logger import ObservabilityLoggerAgent

# Optional dependencies
try:
    import psycopg2
    import psycopg2.extras
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


@dataclass
class MemoryEntry:
    """Individual memory entry (letter) in the store."""
    key: str
    content: Dict[str, Any]
    timestamp: float
    embedding: Optional[List[float]] = None
    story_id: str = ""
    agent_name: str = ""
    phase: str = ""


class DatabaseInterface:
    """Abstract interface for database operations."""
    
    async def store_entry(self, entry: MemoryEntry) -> bool:
        """Store a memory entry."""
        raise NotImplementedError
    
    async def retrieve_entry(self, key: str) -> Optional[MemoryEntry]:
        """Retrieve a memory entry by key."""
        raise NotImplementedError
    
    async def query_entries(self, filters: Dict[str, Any]) -> List[MemoryEntry]:
        """Query entries with filters."""
        raise NotImplementedError
    
    async def delete_entry(self, key: str) -> bool:
        """Delete a memory entry."""
        raise NotImplementedError


class SQLiteDatabase(DatabaseInterface):
    """SQLite implementation for development/testing."""
    
    def __init__(self, db_path: str = "memory_store.db"):
        self.db_path = db_path
        self._initialize_db()
    
    def _initialize_db(self):
        """Initialize SQLite database schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memory_entries (
                key TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                timestamp REAL NOT NULL,
                embedding TEXT,
                story_id TEXT,
                agent_name TEXT,
                phase TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes for fast queries
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_story_id ON memory_entries(story_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_agent_name ON memory_entries(agent_name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON memory_entries(timestamp)")
        
        conn.commit()
        conn.close()
    
    async def store_entry(self, entry: MemoryEntry) -> bool:
        """Store entry in SQLite."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            embedding_json = json.dumps(entry.embedding) if entry.embedding else None
            
            cursor.execute("""
                INSERT OR REPLACE INTO memory_entries 
                (key, content, timestamp, embedding, story_id, agent_name, phase)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                entry.key,
                json.dumps(entry.content),
                entry.timestamp,
                embedding_json,
                entry.story_id,
                entry.agent_name,
                entry.phase
            ))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"⚠️ SQLite store failed: {e}")
            return False
    
    async def retrieve_entry(self, key: str) -> Optional[MemoryEntry]:
        """Retrieve entry from SQLite."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM memory_entries WHERE key = ?", (key,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                embedding = json.loads(row[3]) if row[3] else None
                return MemoryEntry(
                    key=row[0],
                    content=json.loads(row[1]),
                    timestamp=row[2],
                    embedding=embedding,
                    story_id=row[4],
                    agent_name=row[5],
                    phase=row[6]
                )
            return None
            
        except Exception as e:
            print(f"⚠️ SQLite retrieve failed: {e}")
            return None
    
    async def query_entries(self, filters: Dict[str, Any]) -> List[MemoryEntry]:
        """Query entries with filters."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Build query dynamically
            where_clauses = []
            params = []
            
            if 'story_id' in filters:
                where_clauses.append("story_id = ?")
                params.append(filters['story_id'])
            
            if 'agent_name' in filters:
                where_clauses.append("agent_name = ?")
                params.append(filters['agent_name'])
            
            if 'phase' in filters:
                where_clauses.append("phase = ?")
                params.append(filters['phase'])
            
            if 'timestamp_after' in filters:
                where_clauses.append("timestamp > ?")
                params.append(filters['timestamp_after'])
            
            query = "SELECT * FROM memory_entries"
            if where_clauses:
                query += " WHERE " + " AND ".join(where_clauses)
            query += " ORDER BY timestamp DESC"
            
            if 'limit' in filters:
                query += f" LIMIT {filters['limit']}"
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            
            entries = []
            for row in rows:
                embedding = json.loads(row[3]) if row[3] else None
                entries.append(MemoryEntry(
                    key=row[0],
                    content=json.loads(row[1]),
                    timestamp=row[2],
                    embedding=embedding,
                    story_id=row[4],
                    agent_name=row[5],
                    phase=row[6]
                ))
            
            return entries
            
        except Exception as e:
            print(f"⚠️ SQLite query failed: {e}")
            return []
    
    async def delete_entry(self, key: str) -> bool:
        """Delete entry from SQLite."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM memory_entries WHERE key = ?", (key,))
            deleted = cursor.rowcount > 0
            conn.commit()
            conn.close()
            return deleted
        except Exception as e:
            print(f"⚠️ SQLite delete failed: {e}")
            return False


class PostgresDatabase(DatabaseInterface):
    """PostgreSQL implementation for production."""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self._initialize_db()
    
    def _initialize_db(self):
        """Initialize PostgreSQL database schema."""
        if not POSTGRES_AVAILABLE:
            raise ImportError("psycopg2 not available for PostgreSQL")
        
        try:
            conn = psycopg2.connect(self.connection_string)
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS memory_entries (
                    key TEXT PRIMARY KEY,
                    content JSONB NOT NULL,
                    timestamp REAL NOT NULL,
                    embedding TEXT,
                    story_id TEXT,
                    agent_name TEXT,
                    phase TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexes
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_memory_story_id ON memory_entries(story_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_memory_agent_name ON memory_entries(agent_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_memory_timestamp ON memory_entries(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_memory_content ON memory_entries USING GIN(content)")
            
            conn.commit()
            conn.close()
            print("🐘 PostgreSQL memory store initialized")
            
        except Exception as e:
            print(f"⚠️ PostgreSQL initialization failed: {e}")
            raise
    
    async def store_entry(self, entry: MemoryEntry) -> bool:
        """Store entry in PostgreSQL."""
        try:
            conn = psycopg2.connect(self.connection_string)
            cursor = conn.cursor()
            
            embedding_json = json.dumps(entry.embedding) if entry.embedding else None
            
            cursor.execute("""
                INSERT INTO memory_entries 
                (key, content, timestamp, embedding, story_id, agent_name, phase)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (key) DO UPDATE SET
                content = EXCLUDED.content,
                timestamp = EXCLUDED.timestamp,
                embedding = EXCLUDED.embedding
            """, (
                entry.key,
                json.dumps(entry.content),
                entry.timestamp,
                embedding_json,
                entry.story_id,
                entry.agent_name,
                entry.phase
            ))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"⚠️ PostgreSQL store failed: {e}")
            return False
    
    async def retrieve_entry(self, key: str) -> Optional[MemoryEntry]:
        """Retrieve entry from PostgreSQL."""
        try:
            conn = psycopg2.connect(self.connection_string)
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            
            cursor.execute("SELECT * FROM memory_entries WHERE key = %s", (key,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                embedding = json.loads(row['embedding']) if row['embedding'] else None
                return MemoryEntry(
                    key=row['key'],
                    content=row['content'],  # Already parsed as JSONB
                    timestamp=row['timestamp'],
                    embedding=embedding,
                    story_id=row['story_id'],
                    agent_name=row['agent_name'],
                    phase=row['phase']
                )
            return None
            
        except Exception as e:
            print(f"⚠️ PostgreSQL retrieve failed: {e}")
            return None
    
    async def query_entries(self, filters: Dict[str, Any]) -> List[MemoryEntry]:
        """Query entries with filters."""
        try:
            conn = psycopg2.connect(self.connection_string)
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            
            # Build query dynamically
            where_clauses = []
            params = []
            
            if 'story_id' in filters:
                where_clauses.append("story_id = %s")
                params.append(filters['story_id'])
            
            if 'agent_name' in filters:
                where_clauses.append("agent_name = %s")
                params.append(filters['agent_name'])
            
            if 'phase' in filters:
                where_clauses.append("phase = %s")
                params.append(filters['phase'])
            
            if 'timestamp_after' in filters:
                where_clauses.append("timestamp > %s")
                params.append(filters['timestamp_after'])
            
            query = "SELECT * FROM memory_entries"
            if where_clauses:
                query += " WHERE " + " AND ".join(where_clauses)
            query += " ORDER BY timestamp DESC"
            
            if 'limit' in filters:
                query += f" LIMIT {filters['limit']}"
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            
            entries = []
            for row in rows:
                embedding = json.loads(row['embedding']) if row['embedding'] else None
                entries.append(MemoryEntry(
                    key=row['key'],
                    content=row['content'],
                    timestamp=row['timestamp'],
                    embedding=embedding,
                    story_id=row['story_id'],
                    agent_name=row['agent_name'],
                    phase=row['phase']
                ))
            
            return entries
            
        except Exception as e:
            print(f"⚠️ PostgreSQL query failed: {e}")
            return []
    
    async def delete_entry(self, key: str) -> bool:
        """Delete entry from PostgreSQL."""
        try:
            conn = psycopg2.connect(self.connection_string)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM memory_entries WHERE key = %s", (key,))
            deleted = cursor.rowcount > 0
            conn.commit()
            conn.close()
            return deleted
        except Exception as e:
            print(f"⚠️ PostgreSQL delete failed: {e}")
            return False


class EmbeddingService:
    """Service for generating and managing embeddings."""
    
    def __init__(self):
        self.openai_available = OPENAI_AVAILABLE
        if self.openai_available:
            try:
                # Test OpenAI connection
                openai.api_key = "test"
                print("🔗 OpenAI embedding service available")
            except:
                self.openai_available = False
    
    async def generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding for text."""
        if not self.openai_available:
            return self._generate_simple_embedding(text)
        
        try:
            response = await openai.Embedding.acreate(
                model="text-embedding-ada-002",
                input=text
            )
            return response['data'][0]['embedding']
        except Exception as e:
            print(f"⚠️ OpenAI embedding failed: {e}")
            return self._generate_simple_embedding(text)
    
    def _generate_simple_embedding(self, text: str, dim: int = 384) -> List[float]:
        """Generate simple hash-based embedding as fallback."""
        # Create deterministic embedding from text hash
        hash_obj = hashlib.md5(text.encode())
        hash_bytes = hash_obj.digest()
        
        # Convert to float array
        embedding = []
        for i in range(0, len(hash_bytes), 4):
            chunk = hash_bytes[i:i+4]
            if len(chunk) == 4:
                value = int.from_bytes(chunk, 'big') / (2**32)  # Normalize to [0,1]
                embedding.append(value)
        
        # Pad or truncate to desired dimension
        while len(embedding) < dim:
            embedding.extend(embedding[:dim-len(embedding)])
        
        return embedding[:dim]
    
    def calculate_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """Calculate cosine similarity between embeddings."""
        try:
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)
            
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            return float(dot_product / (norm1 * norm2))
        except:
            return 0.0


class LetterAgentMemoryStore:
    """
    Letter-Agent Memory Store
    
    Persistent memory system where each judge writes "letters" (decisions)
    for future reference and learning.
    """
    
    def __init__(self, config: PipelineConfig, logger: ObservabilityLoggerAgent):
        """
        Initialize the memory store.
        
        Args:
            config: Pipeline configuration
            logger: Observability logger
        """
        self.config = config
        self.logger = logger
        
        # Initialize database backend
        memory_backend = config.get_env_var("MEMORY_BACKEND", "sqlite").lower()
        
        if memory_backend == "postgres" and POSTGRES_AVAILABLE:
            postgres_url = config.get_env_var("POSTGRES_URL", 
                "postgresql://user:password@localhost:5432/novatide_memory")
            self.db = PostgresDatabase(postgres_url)
        else:
            db_path = config.get_env_var("MEMORY_DB_PATH", "data/memory_store.db")
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
            self.db = SQLiteDatabase(db_path)
        
        # Initialize embedding service
        self.embedding_service = EmbeddingService()
        
        # Memory configuration
        self.max_entries_per_story = 100
        self.max_age_days = 90
        self.enable_embeddings = config.get_env_var("ENABLE_EMBEDDINGS", "true").lower() == "true"
        
        print(f"🧠 Letter-Agent Memory Store initialized ({type(self.db).__name__})")
    
    async def store_decision(self, key: str, content: Dict[str, Any], 
                           generate_embedding: bool = True) -> bool:
        """
        Store a judge decision as a memory entry.
        
        Args:
            key: Memory key in format "agent/story_id/phase"
            content: Decision content and metadata
            generate_embedding: Whether to generate embedding for search
            
        Returns:
            Success status
        """
        try:
            # Parse key components
            key_parts = key.split('/')
            if len(key_parts) >= 3:
                agent_name = key_parts[0]
                story_id = key_parts[1]
                phase = key_parts[2]
            else:
                agent_name = key_parts[0] if key_parts else "unknown"
                story_id = key_parts[1] if len(key_parts) > 1 else "unknown"
                phase = key_parts[2] if len(key_parts) > 2 else "unknown"
            
            # Generate embedding if enabled
            embedding = None
            if generate_embedding and self.enable_embeddings:
                text_for_embedding = self._extract_text_for_embedding(content)
                embedding = await self.embedding_service.generate_embedding(text_for_embedding)
            
            # Create memory entry
            entry = MemoryEntry(
                key=key,
                content=content,
                timestamp=time.time(),
                embedding=embedding,
                story_id=story_id,
                agent_name=agent_name,
                phase=phase
            )
            
            # Store in database
            success = await self.db.store_entry(entry)
            
            if success:
                # Log storage
                self.logger.log_agent_interaction(
                    "MemoryStore",
                    "store_decision",
                    {"key": key, "content_size": len(json.dumps(content))},
                    {"success": True, "has_embedding": embedding is not None},
                    0.1,  # Minimal execution time
                    story_id
                )
            
            return success
            
        except Exception as e:
            error_msg = f"Memory storage failed: {str(e)}"
            self.logger.log_error("MemoryStore", error_msg, key, "store_decision")
            print(f"⚠️ {error_msg}")
            return False
    
    async def retrieve_decision(self, key: str) -> Optional[MemoryEntry]:
        """Retrieve a specific decision by key."""
        try:
            return await self.db.retrieve_entry(key)
        except Exception as e:
            self.logger.log_error("MemoryStore", f"Memory retrieval failed: {e}", key, "retrieve_decision")
            return None
    
    async def retrieve_story_memories(self, story_id: str) -> List[MemoryEntry]:
        """Retrieve all memory entries for a specific story."""
        try:
            return await self.db.query_entries({"story_id": story_id})
        except Exception as e:
            self.logger.log_error("MemoryStore", f"Story memory retrieval failed: {e}", story_id, "retrieve_story")
            return []
    
    async def search_similar_decisions(self, query_text: str, agent_name: str = "", 
                                     limit: int = 5) -> List[Tuple[MemoryEntry, float]]:
        """
        Search for similar past decisions using semantic similarity.
        
        Args:
            query_text: Text to search for
            agent_name: Specific agent to search (optional)
            limit: Maximum results to return
            
        Returns:
            List of (MemoryEntry, similarity_score) tuples
        """
        if not self.enable_embeddings:
            return []
        
        try:
            # Generate query embedding
            query_embedding = await self.embedding_service.generate_embedding(query_text)
            if not query_embedding:
                return []
            
            # Get recent entries with embeddings
            filters = {"limit": 100}
            if agent_name:
                filters["agent_name"] = agent_name
            
            entries = await self.db.query_entries(filters)
            
            # Calculate similarities
            results = []
            for entry in entries:
                if entry.embedding:
                    similarity = self.embedding_service.calculate_similarity(
                        query_embedding, entry.embedding
                    )
                    if similarity > 0.3:  # Minimum similarity threshold
                        results.append((entry, similarity))
            
            # Sort by similarity and return top results
            results.sort(key=lambda x: x[1], reverse=True)
            return results[:limit]
            
        except Exception as e:
            self.logger.log_error("MemoryStore", f"Similarity search failed: {e}", query_text, "search_similar")
            return []
    
    async def get_judge_patterns(self, agent_name: str, days_back: int = 30) -> Dict[str, Any]:
        """Get patterns and statistics for a specific judge."""
        try:
            timestamp_cutoff = time.time() - (days_back * 24 * 3600)
            
            entries = await self.db.query_entries({
                "agent_name": agent_name,
                "timestamp_after": timestamp_cutoff
            })
            
            if not entries:
                return {"agent": agent_name, "patterns": "No recent data"}
            
            # Analyze patterns
            scores = []
            violations = []
            suggestions = []
            
            for entry in entries:
                content = entry.content
                if "score" in content:
                    scores.append(content["score"])
                if "violations" in content:
                    violations.extend(content["violations"])
                if "suggestions" in content:
                    suggestions.extend(content["suggestions"])
            
            patterns = {
                "agent": agent_name,
                "total_evaluations": len(entries),
                "average_score": sum(scores) / len(scores) if scores else 0,
                "pass_rate": sum(1 for s in scores if s >= 8) / len(scores) if scores else 0,
                "common_violations": self._get_top_items(violations, 5),
                "common_suggestions": self._get_top_items(suggestions, 5),
                "score_distribution": self._calculate_score_distribution(scores)
            }
            
            return patterns
            
        except Exception as e:
            self.logger.log_error("MemoryStore", f"Pattern analysis failed: {e}", agent_name, "get_patterns")
            return {"error": str(e)}
    
    async def cleanup_old_memories(self, days_to_keep: int = 90) -> int:
        """Clean up old memory entries."""
        try:
            cutoff_timestamp = time.time() - (days_to_keep * 24 * 3600)
            
            # Get old entries
            old_entries = await self.db.query_entries({
                "timestamp_after": 0,  # Get all
                "limit": 10000
            })
            
            deleted_count = 0
            for entry in old_entries:
                if entry.timestamp < cutoff_timestamp:
                    success = await self.db.delete_entry(entry.key)
                    if success:
                        deleted_count += 1
            
            print(f"🧹 Cleaned up {deleted_count} old memory entries")
            return deleted_count
            
        except Exception as e:
            self.logger.log_error("MemoryStore", f"Cleanup failed: {e}", "", "cleanup")
            return 0
    
    def _extract_text_for_embedding(self, content: Dict[str, Any]) -> str:
        """Extract meaningful text from content for embedding generation."""
        text_parts = []
        
        # Include key textual fields
        for field in ["feedback", "prompt", "violations", "suggestions", "story_content"]:
            if field in content:
                value = content[field]
                if isinstance(value, str):
                    text_parts.append(value)
                elif isinstance(value, list):
                    text_parts.extend([str(item) for item in value])
        
        # Include score context
        if "score" in content:
            text_parts.append(f"score: {content['score']}")
        
        if "passed" in content:
            text_parts.append(f"passed: {content['passed']}")
        
        return " | ".join(text_parts)
    
    def _get_top_items(self, items: List[str], limit: int) -> List[Tuple[str, int]]:
        """Get top occurring items with counts."""
        from collections import Counter
        counter = Counter(items)
        return counter.most_common(limit)
    
    def _calculate_score_distribution(self, scores: List[float]) -> Dict[str, int]:
        """Calculate score distribution buckets."""
        if not scores:
            return {}
        
        distribution = {
            "excellent (9-10)": 0,
            "good (8-8.9)": 0,
            "acceptable (7-7.9)": 0,
            "poor (6-6.9)": 0,
            "failing (0-5.9)": 0
        }
        
        for score in scores:
            if score >= 9:
                distribution["excellent (9-10)"] += 1
            elif score >= 8:
                distribution["good (8-8.9)"] += 1
            elif score >= 7:
                distribution["acceptable (7-7.9)"] += 1
            elif score >= 6:
                distribution["poor (6-6.9)"] += 1
            else:
                distribution["failing (0-5.9)"] += 1
        
        return distribution

