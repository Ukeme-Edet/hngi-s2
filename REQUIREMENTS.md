# String Analyzer Service - Requirements Specification

## Project Overview
Build a RESTful API service that analyzes strings and stores their computed properties.

## Core Functionality

### String Analysis Properties
For each analyzed string, the system must compute and store:

1. **length**: Number of characters in the string
2. **is_palindrome**: Boolean indicating if the string reads the same forwards and backwards (case-insensitive)
3. **unique_characters**: Count of distinct characters in the string
4. **word_count**: Number of words separated by whitespace
5. **sha256_hash**: SHA-256 hash of the string for unique identification
6. **character_frequency_map**: Object/dictionary mapping each character to its occurrence count

---

## API Endpoints

### 1. Create/Analyze String

**Endpoint**: `POST /strings`

**Headers**:
- Content-Type: application/json

**Request Body**:
```json
{
  "value": "string to analyze"
}
```

**Success Response** (201 Created):
```json
{
  "id": "sha256_hash_value",
  "value": "string to analyze",
  "properties": {
    "length": 17,
    "is_palindrome": false,
    "unique_characters": 12,
    "word_count": 3,
    "sha256_hash": "abc123...",
    "character_frequency_map": {
      "s": 2,
      "t": 3,
      "r": 2
    }
  },
  "created_at": "2025-08-27T10:00:00Z"
}
```

**Error Responses**:
- **409 Conflict**: String already exists in the system
- **400 Bad Request**: Invalid request body or missing "value" field
- **422 Unprocessable Entity**: Invalid data type for "value" (must be string)

---

### 2. Get Specific String

**Endpoint**: `GET /strings/{string_value}`

**Success Response** (200 OK):
```json
{
  "id": "sha256_hash_value",
  "value": "requested string",
  "properties": {
    "length": 16,
    "is_palindrome": false,
    "unique_characters": 10,
    "word_count": 2,
    "sha256_hash": "abc123...",
    "character_frequency_map": {
      "r": 3,
      "e": 3,
      "q": 1
    }
  },
  "created_at": "2025-08-27T10:00:00Z"
}
```

**Error Responses**:
- **404 Not Found**: String does not exist in the system

---

### 3. Get All Strings with Filtering

**Endpoint**: `GET /strings`

**Query Parameters**:
- `is_palindrome`: boolean (true/false)
- `min_length`: integer (minimum string length)
- `max_length`: integer (maximum string length)
- `word_count`: integer (exact word count)
- `contains_character`: string (single character to search for)

**Example Request**:
```
GET /strings?is_palindrome=true&min_length=5&max_length=20&word_count=2&contains_character=a
```

**Success Response** (200 OK):
```json
{
  "data": [
    {
      "id": "hash1",
      "value": "string1",
      "properties": {
        "length": 7,
        "is_palindrome": true,
        "unique_characters": 5,
        "word_count": 2,
        "sha256_hash": "hash1",
        "character_frequency_map": {
          "s": 1,
          "t": 1
        }
      },
      "created_at": "2025-08-27T10:00:00Z"
    }
  ],
  "count": 15,
  "filters_applied": {
    "is_palindrome": true,
    "min_length": 5,
    "max_length": 20,
    "word_count": 2,
    "contains_character": "a"
  }
}
```

**Error Responses**:
- **400 Bad Request**: Invalid query parameter values or types

---

### 4. Natural Language Filtering

**Endpoint**: `GET /strings/filter-by-natural-language`

**Query Parameters**:
- `query`: URL-encoded natural language query string

**Example Request**:
```
GET /strings/filter-by-natural-language?query=all%20single%20word%20palindromic%20strings
```

**Success Response** (200 OK):
```json
{
  "data": [
    {
      "id": "hash1",
      "value": "racecar",
      "properties": {
        "length": 7,
        "is_palindrome": true,
        "unique_characters": 4,
        "word_count": 1,
        "sha256_hash": "hash1",
        "character_frequency_map": {
          "r": 2,
          "a": 2,
          "c": 2,
          "e": 1
        }
      },
      "created_at": "2025-08-27T10:00:00Z"
    }
  ],
  "count": 3,
  "interpreted_query": {
    "original": "all single word palindromic strings",
    "parsed_filters": {
      "word_count": 1,
      "is_palindrome": true
    }
  }
}
```

**Example Natural Language Queries**:
- "all single word palindromic strings" → `word_count=1`, `is_palindrome=true`
- "strings longer than 10 characters" → `min_length=11`
- "palindromic strings that contain the first vowel" → `is_palindrome=true`, `contains_character=a`
- "strings containing the letter z" → `contains_character=z`

**Error Responses**:
- **400 Bad Request**: Unable to parse natural language query
- **422 Unprocessable Entity**: Query parsed but resulted in conflicting filters

---

### 5. Delete String

**Endpoint**: `DELETE /strings/{string_value}`

**Success Response** (204 No Content):
- Empty response body

**Error Responses**:
- **404 Not Found**: String does not exist in the system

---

## Technical Requirements

### Data Storage
- Persistent storage of analyzed strings and their properties
- Use SHA-256 hash as unique identifier to prevent duplicates
- Store creation timestamp for each string

### Validation Rules
1. The "value" field is required for POST requests
2. The "value" field must be a string type
3. Duplicate strings (same SHA-256 hash) should return 409 Conflict
4. Query parameters must be validated for correct types
5. Natural language queries must be parseable

### Character Analysis
- **Palindrome check**: Case-insensitive comparison
- **Word count**: Words separated by whitespace
- **Unique characters**: Count of distinct characters
- **Character frequency**: Map of each character to occurrence count
- **SHA-256 hash**: Cryptographic hash for unique identification

### Response Formats
- All timestamps in ISO 8601 format (e.g., "2025-08-27T10:00:00Z")
- All responses in JSON format
- Appropriate HTTP status codes for all scenarios

### Filter Combinations
- All query parameters are optional
- Multiple filters can be combined
- Filters should be applied cumulatively (AND logic)
- Return empty array if no matches found

### Natural Language Processing
The system must interpret common natural language patterns:
- Number words and comparatives ("single", "longer than", "more than")
- Descriptive adjectives ("palindromic")
- Character references ("contain the letter", "first vowel")
- Multiple conditions in a single query

---

## HTTP Status Codes

- **200 OK**: Successful GET request
- **201 Created**: String successfully analyzed and created
- **204 No Content**: Successful DELETE request
- **400 Bad Request**: Invalid request format or query parameters
- **404 Not Found**: Resource not found
- **409 Conflict**: String already exists
- **422 Unprocessable Entity**: Invalid data type or conflicting filters

---

## Implementation Notes

1. **Idempotency**: The same string should always produce the same SHA-256 hash
2. **Case Sensitivity**: Palindrome checks are case-insensitive, but storage preserves original case
3. **Whitespace Handling**: Word count uses whitespace as delimiter
4. **Character Frequency**: Include all characters (letters, numbers, symbols, spaces)
5. **String Lookup**: Can be done by the original string value, not just the hash
6. **Duplicate Prevention**: Check SHA-256 hash before creating new entries

---

## Acceptance Criteria

✅ All 5 endpoints are functional and return correct responses  
✅ String properties are accurately computed  
✅ Duplicate strings are properly rejected with 409 status  
✅ All error cases return appropriate status codes and messages  
✅ Filtering works correctly with single and multiple parameters  
✅ Natural language queries are parsed and executed correctly  
✅ Data persists across application restarts  
✅ Timestamps are in ISO 8601 format  
✅ All responses follow the specified JSON structure  

---

## Optional Enhancements

- Pagination for large result sets
- Sorting options (by length, creation date, etc.)
- Bulk operations (analyze multiple strings at once)
- Export functionality (CSV, JSON)
- Statistics endpoint (total strings, most common characters, etc.)
- Rate limiting
- Authentication/Authorization
- API documentation (Swagger/OpenAPI)

---

**Version**: 1.0  
**Last Updated**: October 22, 2025
