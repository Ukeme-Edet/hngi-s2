from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from app.database import get_db
from app.models import StringModel
from app.schemas import (
    StringCreate,
    StringResponse,
    StringProperties,
    StringListResponse,
    NaturalLanguageResponse
)
from app.analyzer import StringAnalyzer
from app.nlp_parser import NaturalLanguageParser

router = APIRouter()


@router.post("/strings", response_model=StringResponse, status_code=status.HTTP_201_CREATED)
async def create_string(string_data: StringCreate, db: Session = Depends(get_db)):
    """
    Analyze and store a new string
    
    Returns 201 on success, 409 if string already exists, 
    400 for invalid request, 422 for invalid data type
    """
    # Validate that value is a string
    if not isinstance(string_data.value, str):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid data type for 'value' (must be string)"
        )
    
    # Analyze the string
    analysis = StringAnalyzer.analyze(string_data.value)
    
    # Check if string already exists
    existing = db.query(StringModel).filter(
        StringModel.sha256_hash == analysis["sha256_hash"]
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="String already exists in the system"
        )
    
    # Create new string record
    db_string = StringModel(
        id=analysis["id"],
        value=analysis["value"],
        length=analysis["length"],
        is_palindrome=analysis["is_palindrome"],
        unique_characters=analysis["unique_characters"],
        word_count=analysis["word_count"],
        sha256_hash=analysis["sha256_hash"],
        character_frequency_map=analysis["character_frequency_map"]
    )
    
    db.add(db_string)
    db.commit()
    db.refresh(db_string)
    
    # Build response
    return StringResponse(
        id=db_string.id,
        value=db_string.value,
        properties=StringProperties(
            length=db_string.length,
            is_palindrome=db_string.is_palindrome,
            unique_characters=db_string.unique_characters,
            word_count=db_string.word_count,
            sha256_hash=db_string.sha256_hash,
            character_frequency_map=db_string.character_frequency_map
        ),
        created_at=db_string.created_at
    )


@router.get("/strings/filter-by-natural-language", response_model=NaturalLanguageResponse)
async def filter_by_natural_language(
    query: str = Query(..., description="Natural language query"),
    db: Session = Depends(get_db)
):
    """
    Filter strings using natural language queries
    
    Returns 200 on success, 400 if unable to parse, 422 for conflicting filters
    """
    parser = NaturalLanguageParser()
    
    try:
        # Parse the natural language query
        parsed_filters = parser.parse_query(query)
        
        # Validate filters don't conflict
        parser.validate_filters(parsed_filters)
        
    except ValueError as e:
        if "conflicting" in str(e):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=str(e)
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to parse natural language query"
            )
    
    # Build database query
    db_query = db.query(StringModel)
    
    # Apply parsed filters
    if "is_palindrome" in parsed_filters:
        db_query = db_query.filter(StringModel.is_palindrome == parsed_filters["is_palindrome"])
    
    if "min_length" in parsed_filters:
        db_query = db_query.filter(StringModel.length >= parsed_filters["min_length"])
    
    if "max_length" in parsed_filters:
        db_query = db_query.filter(StringModel.length <= parsed_filters["max_length"])
    
    if "word_count" in parsed_filters:
        db_query = db_query.filter(StringModel.word_count == parsed_filters["word_count"])
    
    if "contains_character" in parsed_filters:
        db_query = db_query.filter(StringModel.value.contains(parsed_filters["contains_character"]))
    
    # Execute query
    results = db_query.all()
    
    # Build response
    data = [
        StringResponse(
            id=s.id,
            value=s.value,
            properties=StringProperties(
                length=s.length,
                is_palindrome=s.is_palindrome,
                unique_characters=s.unique_characters,
                word_count=s.word_count,
                sha256_hash=s.sha256_hash,
                character_frequency_map=s.character_frequency_map
            ),
            created_at=s.created_at
        )
        for s in results
    ]
    
    return NaturalLanguageResponse(
        data=data,
        count=len(data),
        interpreted_query={
            "original": query,
            "parsed_filters": parsed_filters
        }
    )


@router.get("/strings/{string_value}", response_model=StringResponse)
async def get_string(string_value: str, db: Session = Depends(get_db)):
    """
    Retrieve a specific string by its value
    
    Returns 200 on success, 404 if not found
    """
    db_string = db.query(StringModel).filter(StringModel.value == string_value).first()
    
    if not db_string:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="String does not exist in the system"
        )
    
    return StringResponse(
        id=db_string.id,
        value=db_string.value,
        properties=StringProperties(
            length=db_string.length,
            is_palindrome=db_string.is_palindrome,
            unique_characters=db_string.unique_characters,
            word_count=db_string.word_count,
            sha256_hash=db_string.sha256_hash,
            character_frequency_map=db_string.character_frequency_map
        ),
        created_at=db_string.created_at
    )


@router.get("/strings", response_model=StringListResponse)
async def get_all_strings(
    is_palindrome: Optional[bool] = Query(None, description="Filter by palindrome status"),
    min_length: Optional[int] = Query(None, ge=0, description="Minimum string length"),
    max_length: Optional[int] = Query(None, ge=0, description="Maximum string length"),
    word_count: Optional[int] = Query(None, ge=0, description="Exact word count"),
    contains_character: Optional[str] = Query(None, max_length=1, description="Character to search for"),
    db: Session = Depends(get_db)
):
    """
    Get all strings with optional filtering
    
    Returns 200 on success, 400 for invalid parameters
    """
    # Validate parameters
    if min_length is not None and max_length is not None:
        if min_length > max_length:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid query parameter values: min_length cannot be greater than max_length"
            )
    
    # Build query
    query = db.query(StringModel)
    
    # Collect applied filters
    filters_applied = {}
    
    # Apply filters
    if is_palindrome is not None:
        query = query.filter(StringModel.is_palindrome == is_palindrome)
        filters_applied["is_palindrome"] = is_palindrome
    
    if min_length is not None:
        query = query.filter(StringModel.length >= min_length)
        filters_applied["min_length"] = min_length
    
    if max_length is not None:
        query = query.filter(StringModel.length <= max_length)
        filters_applied["max_length"] = max_length
    
    if word_count is not None:
        query = query.filter(StringModel.word_count == word_count)
        filters_applied["word_count"] = word_count
    
    if contains_character is not None:
        # Filter strings that contain the specified character
        query = query.filter(StringModel.value.contains(contains_character))
        filters_applied["contains_character"] = contains_character
    
    # Execute query
    results = query.all()
    
    # Build response
    data = [
        StringResponse(
            id=s.id,
            value=s.value,
            properties=StringProperties(
                length=s.length,
                is_palindrome=s.is_palindrome,
                unique_characters=s.unique_characters,
                word_count=s.word_count,
                sha256_hash=s.sha256_hash,
                character_frequency_map=s.character_frequency_map
            ),
            created_at=s.created_at
        )
        for s in results
    ]
    
    return StringListResponse(
        data=data,
        count=len(data),
        filters_applied=filters_applied
    )


@router.delete("/strings/{string_value}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_string(string_value: str, db: Session = Depends(get_db)):
    """
    Delete a string from the system
    
    Returns 204 on success, 404 if not found
    """
    db_string = db.query(StringModel).filter(StringModel.value == string_value).first()
    
    if not db_string:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="String does not exist in the system"
        )
    
    db.delete(db_string)
    db.commit()
    
    return None
