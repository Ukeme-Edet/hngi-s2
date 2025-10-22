import re
from typing import Dict, Optional


class NaturalLanguageParser:
    """Parser for natural language queries to filter strings"""

    @staticmethod
    def parse_query(query: str) -> Dict[str, any]:
        """
        Parse natural language query and extract filter parameters
        
        Args:
            query: Natural language query string
            
        Returns:
            Dictionary of parsed filters
            
        Raises:
            ValueError: If query cannot be parsed
        """
        query_lower = query.lower().strip()
        filters = {}

        # Parse palindrome queries
        if "palindrom" in query_lower:
            filters["is_palindrome"] = True

        # Parse word count
        # Patterns: "single word", "two words", "one word", etc.
        word_patterns = {
            r'\bsingle\s+word\b': 1,
            r'\bone\s+word\b': 1,
            r'\btwo\s+words?\b': 2,
            r'\bthree\s+words?\b': 3,
            r'\bfour\s+words?\b': 4,
            r'\bfive\s+words?\b': 5,
        }
        
        for pattern, count in word_patterns.items():
            if re.search(pattern, query_lower):
                filters["word_count"] = count
                break

        # Parse length constraints
        # Pattern: "longer than X", "more than X characters", "at least X"
        longer_match = re.search(r'longer\s+than\s+(\d+)', query_lower)
        more_than_match = re.search(r'more\s+than\s+(\d+)', query_lower)
        at_least_match = re.search(r'at\s+least\s+(\d+)', query_lower)
        
        if longer_match:
            filters["min_length"] = int(longer_match.group(1)) + 1
        elif more_than_match:
            filters["min_length"] = int(more_than_match.group(1)) + 1
        elif at_least_match:
            filters["min_length"] = int(at_least_match.group(1))

        # Pattern: "shorter than X", "less than X characters", "at most X"
        shorter_match = re.search(r'shorter\s+than\s+(\d+)', query_lower)
        less_than_match = re.search(r'less\s+than\s+(\d+)', query_lower)
        at_most_match = re.search(r'at\s+most\s+(\d+)', query_lower)
        
        if shorter_match:
            filters["max_length"] = int(shorter_match.group(1)) - 1
        elif less_than_match:
            filters["max_length"] = int(less_than_match.group(1)) - 1
        elif at_most_match:
            filters["max_length"] = int(at_most_match.group(1))

        # Parse character containment
        # Patterns: "contain the letter X", "containing X", "with character X"
        letter_match = re.search(r'contain(?:ing)?\s+(?:the\s+)?(?:letter|character)\s+([a-z])', query_lower)
        if letter_match:
            filters["contains_character"] = letter_match.group(1)

        # Special case: "first vowel" means 'a'
        if "first vowel" in query_lower:
            filters["contains_character"] = "a"

        # Check if we found any filters
        if not filters:
            raise ValueError("Unable to parse natural language query")

        return filters

    @staticmethod
    def validate_filters(filters: Dict[str, any]) -> None:
        """
        Validate that parsed filters don't conflict
        
        Args:
            filters: Dictionary of filters to validate
            
        Raises:
            ValueError: If filters conflict
        """
        # Check if min_length > max_length
        if "min_length" in filters and "max_length" in filters:
            if filters["min_length"] > filters["max_length"]:
                raise ValueError("Query parsed but resulted in conflicting filters: min_length > max_length")
