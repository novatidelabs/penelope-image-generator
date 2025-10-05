"""
Storage Infrastructure - File and data management for the image generation system

This module handles:
- Session directory creation and management
- File organization and naming conventions
- Data persistence and retrieval
- Storage cleanup and maintenance
"""

import json
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass
import logging


@dataclass
class SessionDirectory:
    """Represents an organized session directory structure"""
    
    path: Path
    session_id: str
    session_name: str
    created_at: str
    
    @property
    def prompts_dir(self) -> Path:
        """Directory for generated prompts"""
        return self.path / "prompts"
    
    @property
    def reve_images_dir(self) -> Path:
        """Directory for REVE AI generated images"""
        return self.path / "reve_images"
    
    @property
    def midjourney_images_dir(self) -> Path:
        """Directory for Midjourney downloaded images"""
        return self.path / "midjourney_images"
    
    @property
    def metadata_dir(self) -> Path:
        """Directory for metadata files"""
        return self.path / "metadata"
    
    @property
    def reports_dir(self) -> Path:
        """Directory for session reports"""
        return self.path / "reports"
    
    def create_structure(self):
        """Create the complete directory structure"""
        directories = [
            self.prompts_dir,
            self.reve_images_dir,
            self.midjourney_images_dir,
            self.metadata_dir,
            self.reports_dir
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def get_info(self) -> Dict[str, Any]:
        """Get directory information"""
        return {
            'session_id': self.session_id,
            'session_name': self.session_name,
            'path': str(self.path),
            'created_at': self.created_at,
            'exists': self.path.exists(),
            'structure': {
                'prompts': self.prompts_dir.exists(),
                'reve_images': self.reve_images_dir.exists(),
                'midjourney_images': self.midjourney_images_dir.exists(),
                'metadata': self.metadata_dir.exists(),
                'reports': self.reports_dir.exists()
            }
        }


class FileManager:
    """Manages file operations and storage organization"""
    
    def __init__(self, base_output_dir: str = "output"):
        self.base_output_dir = Path(base_output_dir)
        self.logger = logging.getLogger(__name__)
        
        # Ensure base directory exists
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        
        # File naming conventions
        self.max_filename_length = 100
        self.invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    
    def create_session_directory(self, session_name: str) -> SessionDirectory:
        """Create a new session directory with organized structure"""
        
        # Generate session ID
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        session_id = f"session_{timestamp}"
        
        # Clean session name for directory
        clean_name = self._clean_filename(session_name)
        directory_name = f"{session_id}_{clean_name}"
        
        # Create session directory
        session_path = self.base_output_dir / directory_name
        
        # Remove existing directory if it exists
        if session_path.exists():
            self.logger.warning(f"Session directory already exists, removing: {session_path}")
            shutil.rmtree(session_path)
        
        session_dir = SessionDirectory(
            path=session_path,
            session_id=session_id,
            session_name=session_name,
            created_at=datetime.now().isoformat()
        )
        
        # Create directory structure
        session_dir.create_structure()
        
        # Save session info
        self._save_session_info(session_dir)
        
        self.logger.info(f"📁 Created session directory: {directory_name}")
        
        return session_dir
    
    def _save_session_info(self, session_dir: SessionDirectory):
        """Save session information to file"""
        
        session_info = session_dir.get_info()
        info_file = session_dir.path / "session_info.json"
        
        with open(info_file, 'w', encoding='utf-8') as f:
            json.dump(session_info, f, indent=2, ensure_ascii=False)
    
    def list_sessions(self) -> List[Dict[str, Any]]:
        """List all existing session directories"""
        
        sessions = []
        
        if not self.base_output_dir.exists():
            return sessions
        
        for item in self.base_output_dir.iterdir():
            if item.is_dir() and item.name.startswith("session_"):
                info_file = item / "session_info.json"
                
                if info_file.exists():
                    try:
                        with open(info_file, 'r', encoding='utf-8') as f:
                            session_info = json.load(f)
                        sessions.append(session_info)
                    except Exception as e:
                        self.logger.warning(f"Failed to read session info for {item.name}: {e}")
                        # Create basic info
                        sessions.append({
                            'session_id': item.name,
                            'session_name': 'Unknown',
                            'path': str(item),
                            'created_at': 'Unknown',
                            'exists': True
                        })
        
        # Sort by creation time (newest first)
        sessions.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        
        return sessions
    
    def get_session_directory(self, session_id: str) -> Optional[SessionDirectory]:
        """Get existing session directory by ID"""
        
        sessions = self.list_sessions()
        
        for session_info in sessions:
            if session_info['session_id'] == session_id:
                session_path = Path(session_info['path'])
                
                if session_path.exists():
                    return SessionDirectory(
                        path=session_path,
                        session_id=session_info['session_id'],
                        session_name=session_info['session_name'],
                        created_at=session_info['created_at']
                    )
        
        return None
    
    def cleanup_old_sessions(self, keep_days: int = 30) -> Dict[str, Any]:
        """Clean up old session directories"""
        
        cutoff_date = datetime.now().timestamp() - (keep_days * 24 * 60 * 60)
        
        cleaned_sessions = []
        total_size_cleaned = 0
        
        sessions = self.list_sessions()
        
        for session_info in sessions:
            try:
                # Parse creation date
                created_at = datetime.fromisoformat(session_info['created_at'])
                
                if created_at.timestamp() < cutoff_date:
                    session_path = Path(session_info['path'])
                    
                    if session_path.exists():
                        # Calculate directory size
                        dir_size = self._get_directory_size(session_path)
                        
                        # Remove directory
                        shutil.rmtree(session_path)
                        
                        cleaned_sessions.append({
                            'session_id': session_info['session_id'],
                            'session_name': session_info['session_name'],
                            'size_mb': round(dir_size / (1024 * 1024), 2)
                        })
                        
                        total_size_cleaned += dir_size
                        
                        self.logger.info(f"🗑️  Cleaned up old session: {session_info['session_id']}")
                        
            except Exception as e:
                self.logger.error(f"Error cleaning session {session_info['session_id']}: {e}")
        
        cleanup_summary = {
            'sessions_cleaned': len(cleaned_sessions),
            'total_size_cleaned_mb': round(total_size_cleaned / (1024 * 1024), 2),
            'cutoff_days': keep_days,
            'cleaned_sessions': cleaned_sessions
        }
        
        self.logger.info(f"🧹 Cleanup complete: {len(cleaned_sessions)} sessions, {cleanup_summary['total_size_cleaned_mb']}MB")
        
        return cleanup_summary
    
    def _get_directory_size(self, directory: Path) -> int:
        """Calculate total size of directory in bytes"""
        
        total_size = 0
        
        try:
            for item in directory.rglob('*'):
                if item.is_file():
                    total_size += item.stat().st_size
        except Exception as e:
            self.logger.warning(f"Error calculating size for {directory}: {e}")
        
        return total_size
    
    def save_json_data(self, data: Any, file_path: Path, 
                      create_dirs: bool = True) -> bool:
        """Save data as JSON file"""
        
        try:
            if create_dirs:
                file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.debug(f"💾 Saved JSON: {file_path.name}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to save JSON {file_path}: {e}")
            return False
    
    def load_json_data(self, file_path: Path) -> Optional[Any]:
        """Load data from JSON file"""
        
        try:
            if not file_path.exists():
                self.logger.warning(f"JSON file not found: {file_path}")
                return None
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.logger.debug(f"📖 Loaded JSON: {file_path.name}")
            return data
            
        except Exception as e:
            self.logger.error(f"❌ Failed to load JSON {file_path}: {e}")
            return None
    
    def save_text_file(self, content: str, file_path: Path, 
                      create_dirs: bool = True) -> bool:
        """Save content as text file"""
        
        try:
            if create_dirs:
                file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.logger.debug(f"💾 Saved text: {file_path.name}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to save text {file_path}: {e}")
            return False
    
    def load_text_file(self, file_path: Path) -> Optional[str]:
        """Load content from text file"""
        
        try:
            if not file_path.exists():
                self.logger.warning(f"Text file not found: {file_path}")
                return None
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            self.logger.debug(f"📖 Loaded text: {file_path.name}")
            return content
            
        except Exception as e:
            self.logger.error(f"❌ Failed to load text {file_path}: {e}")
            return None
    
    def copy_file(self, source: Path, destination: Path, 
                 create_dirs: bool = True) -> bool:
        """Copy file from source to destination"""
        
        try:
            if create_dirs:
                destination.parent.mkdir(parents=True, exist_ok=True)
            
            shutil.copy2(source, destination)
            
            self.logger.debug(f"📋 Copied: {source.name} -> {destination.name}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to copy {source} to {destination}: {e}")
            return False
    
    def move_file(self, source: Path, destination: Path, 
                 create_dirs: bool = True) -> bool:
        """Move file from source to destination"""
        
        try:
            if create_dirs:
                destination.parent.mkdir(parents=True, exist_ok=True)
            
            shutil.move(str(source), str(destination))
            
            self.logger.debug(f"📦 Moved: {source.name} -> {destination.name}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to move {source} to {destination}: {e}")
            return False
    
    def delete_file(self, file_path: Path) -> bool:
        """Delete file"""
        
        try:
            if file_path.exists():
                file_path.unlink()
                self.logger.debug(f"🗑️  Deleted: {file_path.name}")
                return True
            else:
                self.logger.warning(f"File not found for deletion: {file_path}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Failed to delete {file_path}: {e}")
            return False
    
    def get_file_info(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """Get file information"""
        
        try:
            if not file_path.exists():
                return None
            
            stat = file_path.stat()
            
            return {
                'name': file_path.name,
                'path': str(file_path),
                'size_bytes': stat.st_size,
                'size_mb': round(stat.st_size / (1024 * 1024), 2),
                'created_at': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                'modified_at': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                'is_file': file_path.is_file(),
                'is_directory': file_path.is_dir(),
                'suffix': file_path.suffix,
                'stem': file_path.stem
            }
            
        except Exception as e:
            self.logger.error(f"❌ Failed to get info for {file_path}: {e}")
            return None
    
    def _clean_filename(self, filename: str) -> str:
        """Clean filename by removing invalid characters"""
        
        if not filename:
            return "untitled"
        
        # Remove invalid characters
        clean_name = filename
        for char in self.invalid_chars:
            clean_name = clean_name.replace(char, '_')
        
        # Replace multiple spaces/underscores with single underscore
        clean_name = '_'.join(clean_name.split())
        
        # Limit length
        if len(clean_name) > self.max_filename_length:
            clean_name = clean_name[:self.max_filename_length]
        
        # Ensure it's not empty
        return clean_name or "untitled"
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        
        try:
            # Calculate total size
            total_size = self._get_directory_size(self.base_output_dir)
            
            # Count sessions
            sessions = self.list_sessions()
            
            # Count files by type
            file_counts = {
                'prompts': 0,
                'images': 0,
                'metadata': 0,
                'reports': 0,
                'other': 0
            }
            
            for session_info in sessions:
                session_path = Path(session_info['path'])
                if session_path.exists():
                    for file_path in session_path.rglob('*'):
                        if file_path.is_file():
                            if 'prompts' in str(file_path):
                                file_counts['prompts'] += 1
                            elif file_path.suffix.lower() in ['.png', '.jpg', '.jpeg', '.webp']:
                                file_counts['images'] += 1
                            elif 'metadata' in str(file_path) or file_path.suffix == '.json':
                                file_counts['metadata'] += 1
                            elif 'reports' in str(file_path) or file_path.suffix == '.md':
                                file_counts['reports'] += 1
                            else:
                                file_counts['other'] += 1
            
            return {
                'base_directory': str(self.base_output_dir),
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'total_sessions': len(sessions),
                'file_counts': file_counts,
                'total_files': sum(file_counts.values()),
                'last_updated': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"❌ Failed to get storage stats: {e}")
            return {
                'error': str(e),
                'last_updated': datetime.now().isoformat()
            }


class DataPersistence:
    """Handles data persistence and retrieval operations"""
    
    def __init__(self, file_manager: FileManager):
        self.file_manager = file_manager
        self.logger = logging.getLogger(__name__)
    
    def save_stories_data(self, stories_data: Dict[str, Any], 
                         session_dir: SessionDirectory) -> bool:
        """Save stories data to session"""
        
        stories_file = session_dir.metadata_dir / "stories_data.json"
        return self.file_manager.save_json_data(stories_data, stories_file)
    
    def save_analyses_data(self, analyses_data: Dict[str, Any], 
                          session_dir: SessionDirectory) -> bool:
        """Save analyses data to session"""
        
        analyses_file = session_dir.metadata_dir / "analyses_data.json"
        return self.file_manager.save_json_data(analyses_data, analyses_file)
    
    def load_stories_data(self, session_dir: SessionDirectory) -> Optional[Dict[str, Any]]:
        """Load stories data from session"""
        
        stories_file = session_dir.metadata_dir / "stories_data.json"
        return self.file_manager.load_json_data(stories_file)
    
    def load_analyses_data(self, session_dir: SessionDirectory) -> Optional[Dict[str, Any]]:
        """Load analyses data from session"""
        
        analyses_file = session_dir.metadata_dir / "analyses_data.json"
        return self.file_manager.load_json_data(analyses_file)
    
    def save_generation_log(self, log_entry: Dict[str, Any], 
                           session_dir: SessionDirectory) -> bool:
        """Save generation log entry"""
        
        log_file = session_dir.metadata_dir / "generation_log.json"
        
        # Load existing log or create new
        existing_log = self.file_manager.load_json_data(log_file) or []
        
        # Add new entry
        existing_log.append({
            **log_entry,
            'timestamp': datetime.now().isoformat()
        })
        
        # Save updated log
        return self.file_manager.save_json_data(existing_log, log_file)
    
    def get_generation_history(self, session_dir: SessionDirectory) -> List[Dict[str, Any]]:
        """Get generation history from session"""
        
        log_file = session_dir.metadata_dir / "generation_log.json"
        return self.file_manager.load_json_data(log_file) or []
