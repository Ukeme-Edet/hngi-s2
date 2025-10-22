from pydantic import BaseModel, Field
from typing import Dict, Optional, List, Any
from datetime import datetime


class StringCreate(BaseModel):
    """Request model for creating/analyzing a string"""

    value: str = Field(..., description="The string to analyze")


class StringProperties(BaseModel):
    """Model for computed string properties"""

    length: int
    is_palindrome: bool
    unique_characters: int
    word_count: int
    sha256_hash: str
    character_frequency_map: Dict[str, int]


class StringResponse(BaseModel):
    """Response model for a single string"""

    id: str
    value: str
    properties: StringProperties
    created_at: datetime

    class Config:
        from_attributes = True


class StringListResponse(BaseModel):
    """Response model for list of strings with filtering"""

    data: List[StringResponse]
    count: int
    filters_applied: Dict[str, Any]


class NaturalLanguageResponse(BaseModel):
    """Response model for natural language query"""

    data: List[StringResponse]
    count: int
    interpreted_query: Dict[str, Any]


class ErrorResponse(BaseModel):
    """Standard error response"""

    detail: str
