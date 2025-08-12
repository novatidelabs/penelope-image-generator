"""
🚫 BANNED WORDS FILTER
=====================

Filter for removing problematic words and phrases from image prompts based on 
AI Alpha Banned Words & Phrases Glossary 2.0.

Author: AI Assistant for Novatide Labs
"""

import re
from typing import List, Dict, Tuple, Set
from dataclasses import dataclass


@dataclass
class BannedWordsFilter:
    """Filter for removing banned words and phrases from image prompts."""
    
    # Tier A: Critical Self-Reference & Meta-Content (MUST BE ELIMINATED)
    TIER_A_BANNED = [
        r"as an AI language model",
        r"I cannot\s+\w+",
        r"I'm sorry",
        r"INPUT SYNTHETIC DATA",
        r"see image above",
        r"in the table below",
        r"as mentioned earlier",
        r"please note that",
        r"placeholder",
        r"\[insert.*?\]",
        r"\bTBD\b",  # to be determined
        r"\bTBA\b",  # to be announced
        r"according to the prompt",
        r"as previously stated",
        r"refer to the document"
    ]
    
    # Tier B: Hype, Hyperbole & Sensationalism (REPLACE WITH DATA)
    TIER_B_BANNED = [
        # Core hype terms from AI Alpha Glossary
        r"revolutionary",
        r"game[-\s]?changing",
        r"groundbreaking", 
        r"paradigm shift",
        r"disruptive",
        r"unprecedented",
        r"promising(?!\s+data)",  # Allow "promising data"
        
        # Extreme market language
        r"skyrocket(?:ed|ing)?",
        r"plummet(?:ed|ing)?",
        r"bloodbath",
        r"crash(?:ed|ing)",
        r"explosive",
        r"mass(?:ive)?(?!\s+adoption)",  # Allow "mass adoption"
        r"mind[-\s]?blowing",
        r"unstoppable",
        
        # Over-used descriptors
        r"innovative",
        r"cutting[-\s]?edge",
        r"next[-\s]?gen",
        r"world[-\s]?class",
        r"unique(?!\s+identifier)",  # Allow "unique identifier"
        r"best[-\s]?in[-\s]?class",
        r"exceptional",
        
        # Fear mongering language  
        r"guaranteed returns",
        r"easy profits",
        r"risk[-\s]?free",
        r"sure bet",
        r"safe investment",
        r"last chance",
        r"miss out(?!\s+on\s+data)",  # Allow "miss out on data"
        r"unlimited potential",
        r"financial freedom",
        r"get rich",
        r"life[-\s]?changing wealth",
        
        # Excessive visual descriptors (for 2D focus)
        r"turbo[-\s]?charged",
        r"blazing",
        r"pulsing",
        r"electric(?:al)?",
        r"neon[-\s]?bright",
        r"sparkle and flow",
        r"explosive starburst",
        r"hyper[-\s]?dynamic",
        r"cosmic control",
        r"energy[-\s]?charged",
        r"financial spaceship",
        r"economic hyperspace"
    ]
    
    # Tier C: Filler, Vagueness & Slang (REMOVE FOR CONCISENESS)
    TIER_C_BANNED = [
        # Filler words
        r"basically",
        r"essentially", 
        r"very\s+\w+",
        r"really\s+\w+",
        r"just(?!\s+announced)",  # Allow "just announced"
        r"actually",
        r"obviously",
        r"clearly",
        
        # Informal contractions
        r"kinda",
        r"sorta",
        r"gonna",
        r"gotta", 
        r"wanna",
        r"ain't",
        r"y'all",
        r"guys(?!\s+like)",  # Allow "guys like" but not standalone "guys"
        
        # Crypto slang
        r"HODL",
        r"diamond hands",
        r"bag[-\s]?holder",
        r"to the moon",
        r"when lambo",
        r"ape(?:d|ing)?(?!\s+ecosystem)",  # Allow "ape ecosystem"
        r"FOMO(?!\s+psychology)",  # Allow "FOMO psychology"
        r"moonshot",
        
        # Vague language
        r"secret sauce",
        r"magic formula",
        r"insider secrets",
        r"hidden gems",
        r"secrets of the rich",
        
        # Business jargon (context-dependent)
        r"leverage(?!\s+(ratio|data))",  # Allow "leverage ratio/data"
        r"synergy(?!\s+strategic)",  # Allow "synergy strategic"
        r"whilst",  # Use "while" instead
        
        # Informal expressions
        r"deep dive",
        r"double[-\s]?down",
        r"move the needle",
        r"low[-\s]?hanging fruit"
    ]
    
    # Financial Promises & Guarantees (Additional to Tier B)
    FINANCIAL_BANNED = [
        r"passive income(?!\s+context)",  # Allow "passive income context"
        r"zero risk",
        r"instant wealth", 
        r"overnight success",
        r"money machine",
        r"cash cow",
        r"goldmine",
        r"lottery ticket"
    ]
    
    # Marketing Buzzwords (Additional to other tiers)
    MARKETING_BANNED = [
        r"state[-\s]?of[-\s]?the[-\s]?art",
        r"premium quality",
        r"luxury experience",
        r"elite access",
        r"exclusive opportunity",
        r"limited time",
        r"act now",
        r"don't wait"
    ]

    def __init__(self):
        """Initialize the banned words filter."""
        self.all_banned_patterns = (
            self.TIER_A_BANNED + 
            self.TIER_B_BANNED + 
            self.TIER_C_BANNED + 
            self.FINANCIAL_BANNED + 
            self.MARKETING_BANNED
        )
        
        # Compile regex patterns for efficiency
        self.compiled_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.all_banned_patterns
        ]
    
    def filter_prompt(self, prompt: str) -> Tuple[str, List[str]]:
        """
        Filter banned words from prompt.
        
        Returns:
            Tuple of (filtered_prompt, list_of_violations_found)
        """
        filtered_prompt = prompt
        violations = []
        
        for i, pattern in enumerate(self.compiled_patterns):
            matches = pattern.findall(filtered_prompt)
            if matches:
                violations.extend(matches)
                # Replace with neutral alternatives or remove
                filtered_prompt = pattern.sub(self._get_replacement(self.all_banned_patterns[i]), filtered_prompt)
        
        # Clean up extra spaces
        filtered_prompt = re.sub(r'\s+', ' ', filtered_prompt).strip()
        
        return filtered_prompt, violations
    
    def _get_replacement(self, banned_pattern: str) -> str:
        """Get neutral replacement for banned terms."""
        
        replacements = {
            # Tier B replacements - use specific descriptors
            r"revolutionary": "significant",
            r"game[-\s]?changing": "notable",
            r"groundbreaking": "pioneering", 
            r"explosive": "rapid",
            r"skyrocket(?:ed|ing)?": "rose sharply",
            r"bloodbath": "heavy sell-off",
            r"crash(?:ed|ing)": "declined sharply",
            r"turbo[-\s]?charged": "enhanced",
            r"blazing": "bright",
            r"pulsing": "dynamic",
            r"mind[-\s]?blowing": "remarkable",
            
            # Tier C replacements - remove fillers
            r"basically": "",
            r"essentially": "",
            r"very\s+\w+": lambda m: m.group().replace("very ", ""),
            r"really\s+\w+": lambda m: m.group().replace("really ", ""),
            r"kinda": "somewhat",
            r"sorta": "somewhat",
            
            # Crypto slang
            r"HODL": "hold",
            r"diamond hands": "long-term holders",
            r"to the moon": "rising",
            
            # Marketing buzzwords
            r"innovative": "new",
            r"cutting[-\s]?edge": "advanced",
            r"world[-\s]?class": "professional",
            r"unique": "distinctive"
        }
        
        for pattern, replacement in replacements.items():
            if re.match(pattern, banned_pattern, re.IGNORECASE):
                return replacement if isinstance(replacement, str) else ""
        
        return ""  # Default: remove the banned term
    
    def check_compliance(self, prompt: str) -> Dict[str, any]:
        """
        Check prompt compliance against banned words.
        
        Returns compliance report.
        """
        violations = []
        tier_violations = {"A": [], "B": [], "C": [], "Financial": [], "Marketing": []}
        
        # Check each tier
        for pattern in self.TIER_A_BANNED:
            if re.search(pattern, prompt, re.IGNORECASE):
                match = re.search(pattern, prompt, re.IGNORECASE).group()
                tier_violations["A"].append(match)
                violations.append(f"Tier A: {match}")
        
        for pattern in self.TIER_B_BANNED:
            if re.search(pattern, prompt, re.IGNORECASE):
                match = re.search(pattern, prompt, re.IGNORECASE).group()
                tier_violations["B"].append(match)
                violations.append(f"Tier B: {match}")
        
        for pattern in self.TIER_C_BANNED:
            if re.search(pattern, prompt, re.IGNORECASE):
                match = re.search(pattern, prompt, re.IGNORECASE).group()
                tier_violations["C"].append(match)
                violations.append(f"Tier C: {match}")
        
        total_violations = len(violations)
        compliance_score = max(0, 100 - (total_violations * 10))
        
        return {
            "compliant": total_violations == 0,
            "score": compliance_score,
            "total_violations": total_violations,
            "violations": violations,
            "tier_breakdown": tier_violations,
            "severity": "High" if tier_violations["A"] else "Medium" if tier_violations["B"] else "Low"
        }
    
    def get_approved_alternatives(self) -> Dict[str, List[str]]:
        """Get approved alternatives for common banned terms."""
        return {
            "energetic_descriptors": [
                "dynamic", "active", "vibrant", "lively", "engaging"
            ],
            "visual_intensifiers": [
                "sharp", "crisp", "clear", "focused", "precise"
            ],
            "positive_descriptors": [
                "promising", "significant", "notable", "meaningful", "substantial"
            ],
            "financial_descriptors": [
                "rising", "growing", "increasing", "expanding", "developing"
            ],
            "professional_terms": [
                "advanced", "sophisticated", "professional", "high-quality", "polished"
            ]
        }


# Convenience function for easy integration
def filter_banned_words(prompt: str) -> Tuple[str, List[str]]:
    """Filter banned words from a prompt string."""
    filter_instance = BannedWordsFilter()
    return filter_instance.filter_prompt(prompt)


def check_prompt_compliance(prompt: str) -> Dict[str, any]:
    """Check prompt compliance against banned words."""
    filter_instance = BannedWordsFilter()
    return filter_instance.check_compliance(prompt)