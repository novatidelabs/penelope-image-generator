"""
📁 STORY DISCOVERY SERVICE
==========================

Service responsible for discovering new story files and determining
which stories need to be processed by the pipeline.

Author: AI Assistant for Novatide Labs
"""

import os
from pathlib import Path
from typing import List, Set
from utils.config_loader import PipelineConfig


class StoryDiscoveryService:
    """
    Service for discovering and managing story files.
    
    Handles file discovery, tracking processed stories, and determining
    which stories are ready for pipeline processing.
    """
    
    def __init__(self, config: PipelineConfig):
        """Initialize the story discovery service."""
        self.config = config
        self.stories_dir = Path(config.stories_dir)
        
        # Supported file extensions
        self.supported_extensions = ['.txt', '.md']
        
        print(f"📁 Story Discovery Service initialized: {self.stories_dir}")
    
    async def find_new_stories(self, processed_stories_file: Path) -> List[Path]:
        """
        Find new story files that haven't been processed yet.
        
        Args:
            processed_stories_file: Path to file containing processed story names
            
        Returns:
            List of Path objects for new stories to process
        """
        print(f"🔍 Scanning for new stories in: {self.stories_dir}")
        
        # Get list of already processed stories
        processed_stories = self._load_processed_stories(processed_stories_file)
        
        # Find all story files
        all_story_files = self._find_all_story_files()
        
        # Filter out already processed stories
        new_stories = []
        for story_file in all_story_files:
            if story_file.name not in processed_stories:
                new_stories.append(story_file)
        
        print(f"📚 Found {len(all_story_files)} total stories, {len(new_stories)} new")
        
        # OPTIMIZATION: Return only ONE story for testing
        if new_stories:
            selected_story = new_stories[0]  # Take the first (newest) story
            print(f"🎯 SINGLE STORY MODE: Selected '{selected_story.name}' for processing")
            return [selected_story]
        
        return []
    
    def _load_processed_stories(self, processed_stories_file: Path) -> Set[str]:
        """Load the list of already processed stories."""
        processed_stories = set()
        
        if processed_stories_file.exists():
            with open(processed_stories_file, 'r') as f:
                for line in f:
                    story_name = line.strip()
                    if story_name:
                        processed_stories.add(story_name)
        
        print(f"📋 Loaded {len(processed_stories)} previously processed stories")
        return processed_stories
    
    def _find_all_story_files(self) -> List[Path]:
        """Find all story files in the stories directory."""
        story_files = []
        
        if not self.stories_dir.exists():
            print(f"⚠️ Stories directory does not exist: {self.stories_dir}")
            return story_files
        
        # Search for files with supported extensions
        for extension in self.supported_extensions:
            pattern = f"*{extension}"
            files = list(self.stories_dir.glob(pattern))
            story_files.extend(files)
        
        # Sort by modification time (newest first)
        story_files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
        
        print(f"📄 Found {len(story_files)} story files")
        return story_files
    
    def validate_story_file(self, story_file: Path) -> bool:
        """
        Validate that a story file is ready for processing.
        
        Args:
            story_file: Path to the story file
            
        Returns:
            bool: True if file is valid for processing
        """
        try:
            # Check file exists and is readable
            if not story_file.exists():
                print(f"❌ Story file does not exist: {story_file}")
                return False
            
            if not story_file.is_file():
                print(f"❌ Path is not a file: {story_file}")
                return False
            
            # Check file size (minimum and maximum limits)
            file_size = story_file.stat().st_size
            if file_size < 100:  # Minimum 100 bytes
                print(f"❌ Story file too small: {story_file} ({file_size} bytes)")
                return False
            
            if file_size > 100000:  # Maximum 100KB
                print(f"❌ Story file too large: {story_file} ({file_size} bytes)")
                return False
            
            # Check file content is readable
            try:
                content = story_file.read_text(encoding='utf-8')
                if len(content.strip()) < 50:  # Minimum content length
                    print(f"❌ Story content too short: {story_file}")
                    return False
            except UnicodeDecodeError:
                print(f"❌ Story file not UTF-8 encoded: {story_file}")
                return False
            
            print(f"✅ Story file validated: {story_file.name}")
            return True
            
        except Exception as e:
            print(f"❌ Error validating story file {story_file}: {e}")
            return False
    
    def get_story_metadata(self, story_file: Path) -> dict:
        """
        Extract metadata from a story file.
        
        Args:
            story_file: Path to the story file
            
        Returns:
            dict: Story metadata
        """
        try:
            content = story_file.read_text(encoding='utf-8')
            
            metadata = {
                "filename": story_file.name,
                "filepath": str(story_file),
                "size_bytes": story_file.stat().st_size,
                "modified_time": story_file.stat().st_mtime,
                "content_length": len(content),
                "line_count": len(content.split('\n')),
                "word_count": len(content.split()),
                "character_count": len(content)
            }
            
            # Extract title from first line or filename
            lines = content.split('\n')
            first_line = lines[0].strip() if lines else ""
            
            # Remove markdown header symbols
            title = first_line.lstrip('#').strip() if first_line.startswith('#') else first_line
            if not title:
                title = story_file.stem.replace('_', ' ').replace('-', ' ').title()
            
            metadata["title"] = title
            
            return metadata
            
        except Exception as e:
            print(f"❌ Error extracting metadata from {story_file}: {e}")
            return {
                "filename": story_file.name,
                "filepath": str(story_file),
                "error": str(e)
            }
    
    def create_sample_stories(self):
        """Create sample story files for testing."""
        print("📝 Creating sample story files...")
        
        sample_stories = [
            {
                "filename": "bitcoin_price_surge.txt",
                "content": """# Bitcoin Reaches New All-Time High

Bitcoin has surged to a new all-time high of $75,000, driven by increased institutional adoption and strong demand from corporate treasuries. The cryptocurrency has gained over 15% in the past 24 hours.

Key factors driving the surge include:
- Corporate treasury adoption by major companies
- ETF inflows reaching record levels  
- Institutional investor demand
- Regulatory clarity improvements

Market analysts suggest this trend could continue as more companies add Bitcoin to their balance sheets as a hedge against inflation.

Trading volume has reached $45 billion, indicating strong market participation and liquidity."""
            },
            {
                "filename": "ethereum_upgrade_announcement.txt", 
                "content": """# Ethereum Network Prepares for Major Upgrade

The Ethereum network is preparing for its next major upgrade, which promises to improve scalability and reduce transaction costs by up to 50%. The upgrade is scheduled for implementation in Q2 2024.

Key improvements include:
- Enhanced transaction throughput
- Reduced gas fees
- Improved smart contract efficiency
- Better network security

Developers have been testing the upgrade on testnets for months, with positive results showing significant performance improvements. The upgrade is expected to boost DeFi activity and NFT adoption."""
            },
            {
                "filename": "defi_protocol_hack.txt",
                "content": """# Major DeFi Protocol Suffers $100M Hack

A major decentralized finance (DeFi) protocol has suffered a significant security breach, resulting in approximately $100 million in losses. The attack exploited a vulnerability in the protocol's smart contract code.

Impact details:
- $100 million in various cryptocurrencies drained
- Protocol operations temporarily suspended
- Investigation launched with security firms
- User funds in other pools remain safe

The protocol team has issued a statement acknowledging the breach and outlining steps to prevent future attacks. This incident highlights ongoing security challenges in the rapidly evolving DeFi ecosystem."""
            }
        ]
        
        # Create stories directory if it doesn't exist
        self.stories_dir.mkdir(parents=True, exist_ok=True)
        
        for story in sample_stories:
            story_file = self.stories_dir / story["filename"]
            if not story_file.exists():
                story_file.write_text(story["content"])
                print(f"   📄 Created: {story['filename']}")
            else:
                print(f"   ⚠️ Already exists: {story['filename']}")
        
        print("✅ Sample story creation complete")


if __name__ == "__main__":
    # Test the story discovery service
    from utils.config_loader import PipelineConfig
    
    # Create a test config
    config = PipelineConfig(
        openai_api_key="test",
        reve_email="test",
        reve_password="test",
        stories_dir="data/top_stories"
    )
    
    service = StoryDiscoveryService(config)
    service.create_sample_stories() 