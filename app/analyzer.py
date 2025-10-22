import hashlib
from typing import Dict
from collections import Counter


class StringAnalyzer:
    """Service for analyzing string properties"""

    @staticmethod
    def compute_sha256(text: str) -> str:
        """Compute SHA-256 hash of the string"""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()

    @staticmethod
    def is_palindrome(text: str) -> bool:
        """Check if string is a palindrome (case-insensitive)"""
        # Remove spaces and convert to lowercase for comparison
        cleaned = text.replace(" ", "").lower()
        return cleaned == cleaned[::-1]

    @staticmethod
    def count_unique_characters(text: str) -> int:
        """Count distinct characters in the string"""
        return len(set(text))

    @staticmethod
    def count_words(text: str) -> int:
        """Count words separated by whitespace"""
        return len(text.split())

    @staticmethod
    def character_frequency(text: str) -> Dict[str, int]:
        """Create a frequency map of characters"""
        return dict(Counter(text))

    @classmethod
    def analyze(cls, text: str) -> dict:
        """
        Analyze a string and return all computed properties
        
        Args:
            text: The string to analyze
            
        Returns:
            Dictionary containing all analyzed properties
        """
        sha256_hash = cls.compute_sha256(text)
        
        return {
            "id": sha256_hash,
            "value": text,
            "length": len(text),
            "is_palindrome": cls.is_palindrome(text),
            "unique_characters": cls.count_unique_characters(text),
            "word_count": cls.count_words(text),
            "sha256_hash": sha256_hash,
            "character_frequency_map": cls.character_frequency(text)
        }
