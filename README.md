# String Analyzer Service

A RESTful API service built with FastAPI that analyzes strings and stores their computed properties.

## Features

- ✅ Analyze strings and compute properties (length, palindrome check, unique characters, word count, SHA-256 hash, character frequency)
- ✅ Store analyzed strings with persistent SQLite database
- ✅ RESTful API with 5 endpoints
- ✅ Advanced filtering with query parameters
- ✅ Natural language query support
- ✅ Comprehensive error handling
- ✅ Automatic duplicate prevention using SHA-256 hashing

## Project Structure

```
hngi-s2/
├── app/
│   ├── __init__.py          # Package initializer
│   ├── main.py              # FastAPI application entry point
│   ├── models.py            # SQLAlchemy database models
│   ├── schemas.py           # Pydantic schemas for request/response
│   ├── database.py          # Database configuration and session management
│   ├── routes.py            # API endpoint definitions
│   ├── analyzer.py          # String analysis service
│   └── nlp_parser.py        # Natural language query parser
├── requirements.txt         # Python dependencies
├── REQUIREMENTS.md          # Project requirements specification
├── README.md               # This file
└── .gitignore              # Git ignore file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone or navigate to the project directory**
   ```bash
   cd /home/ukeme/Desktop/hngi-s2
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Linux/Mac
   # or
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   The API will be available at `http://localhost:8000`

## API Documentation

Once the application is running, visit:
- **Interactive API Docs (Swagger UI)**: http://localhost:8000/docs
- **Alternative API Docs (ReDoc)**: http://localhost:8000/redoc

## API Endpoints

### 1. Create/Analyze String

**POST** `/strings`

Analyze and store a new string.

```bash
curl -X POST "http://localhost:8000/strings" \
  -H "Content-Type: application/json" \
  -d '{"value": "Hello World"}'
```

**Response (201 Created):**
```json
{
  "id": "a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e",
  "value": "Hello World",
  "properties": {
    "length": 11,
    "is_palindrome": false,
    "unique_characters": 8,
    "word_count": 2,
    "sha256_hash": "a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e",
    "character_frequency_map": {
      "H": 1,
      "e": 1,
      "l": 3,
      "o": 2,
      " ": 1,
      "W": 1,
      "r": 1,
      "d": 1
    }
  },
  "created_at": "2025-10-22T10:00:00Z"
}
```

### 2. Get Specific String

**GET** `/strings/{string_value}`

Retrieve a specific string by its value.

```bash
curl "http://localhost:8000/strings/Hello%20World"
```

**Response (200 OK):** Same as POST response

### 3. Get All Strings with Filtering

**GET** `/strings`

Get all strings with optional filtering.

**Query Parameters:**
- `is_palindrome`: boolean
- `min_length`: integer
- `max_length`: integer
- `word_count`: integer
- `contains_character`: single character

```bash
# Get all palindromes
curl "http://localhost:8000/strings?is_palindrome=true"

# Get strings with 2 words and length between 5-20
curl "http://localhost:8000/strings?word_count=2&min_length=5&max_length=20"

# Get strings containing the letter 'a'
curl "http://localhost:8000/strings?contains_character=a"
```

**Response (200 OK):**
```json
{
  "data": [
    {
      "id": "hash1",
      "value": "racecar",
      "properties": { ... },
      "created_at": "2025-10-22T10:00:00Z"
    }
  ],
  "count": 1,
  "filters_applied": {
    "is_palindrome": true
  }
}
```

### 4. Natural Language Filtering

**GET** `/strings/filter-by-natural-language`

Filter strings using natural language queries.

```bash
# Find all single-word palindromes
curl "http://localhost:8000/strings/filter-by-natural-language?query=all%20single%20word%20palindromic%20strings"

# Find strings longer than 10 characters
curl "http://localhost:8000/strings/filter-by-natural-language?query=strings%20longer%20than%2010%20characters"

# Find strings containing the letter z
curl "http://localhost:8000/strings/filter-by-natural-language?query=strings%20containing%20the%20letter%20z"
```

**Supported Query Patterns:**
- "all single word palindromic strings" → word_count=1, is_palindrome=true
- "strings longer than 10 characters" → min_length=11
- "palindromic strings that contain the first vowel" → is_palindrome=true, contains_character=a
- "strings containing the letter z" → contains_character=z

**Response (200 OK):**
```json
{
  "data": [ ... ],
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

### 5. Delete String

**DELETE** `/strings/{string_value}`

Delete a string from the system.

```bash
curl -X DELETE "http://localhost:8000/strings/Hello%20World"
```

**Response (204 No Content):** Empty response body

## Error Responses

The API returns appropriate HTTP status codes:

- **200 OK**: Successful GET request
- **201 Created**: String successfully created
- **204 No Content**: Successful DELETE
- **400 Bad Request**: Invalid request or query parameters
- **404 Not Found**: Resource not found
- **409 Conflict**: String already exists (duplicate)
- **422 Unprocessable Entity**: Invalid data type or conflicting filters

## Testing Examples

### Test the Complete Flow

```bash
# 1. Create some strings
curl -X POST "http://localhost:8000/strings" \
  -H "Content-Type: application/json" \
  -d '{"value": "racecar"}'

curl -X POST "http://localhost:8000/strings" \
  -H "Content-Type: application/json" \
  -d '{"value": "hello world"}'

curl -X POST "http://localhost:8000/strings" \
  -H "Content-Type: application/json" \
  -d '{"value": "A man a plan a canal Panama"}'

# 2. Get a specific string
curl "http://localhost:8000/strings/racecar"

# 3. Filter palindromes
curl "http://localhost:8000/strings?is_palindrome=true"

# 4. Use natural language
curl "http://localhost:8000/strings/filter-by-natural-language?query=single%20word%20palindromic%20strings"

# 5. Delete a string
curl -X DELETE "http://localhost:8000/strings/racecar"
```

## Development

### Running in Development Mode

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The `--reload` flag enables auto-reload on code changes.

### Database

The application uses SQLite for data persistence. The database file (`strings.db`) is automatically created in the project root on first run.

To reset the database, simply delete the `strings.db` file and restart the application.

## Technical Details

### String Analysis

For each string, the system computes:

1. **Length**: Total character count
2. **Is Palindrome**: Case-insensitive check if string reads same forwards/backwards
3. **Unique Characters**: Count of distinct characters
4. **Word Count**: Number of words (separated by whitespace)
5. **SHA-256 Hash**: Cryptographic hash for unique identification
6. **Character Frequency Map**: Dictionary mapping each character to its occurrence count

### Duplicate Prevention

The system uses SHA-256 hashing to prevent duplicate strings. If you try to add the same string twice, you'll receive a 409 Conflict error.

### Data Persistence

All analyzed strings are stored in a SQLite database with the following schema:

- `id`: SHA-256 hash (primary key)
- `value`: Original string
- `length`: Integer
- `is_palindrome`: Boolean
- `unique_characters`: Integer
- `word_count`: Integer
- `sha256_hash`: String
- `character_frequency_map`: JSON
- `created_at`: Timestamp

## Deployment

### Heroku Deployment

This application is ready to deploy on Heroku. See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions.

**Quick Deploy:**

```bash
# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Add PostgreSQL
heroku addons:create heroku-postgresql:essential-0

# Deploy
git push heroku main

# Open app
heroku open
```

For complete deployment guide, including troubleshooting and configuration, see [DEPLOYMENT.md](DEPLOYMENT.md).

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is part of the HNG Internship Stage 1 task.

## Support

For issues or questions, please refer to the project requirements in `REQUIREMENTS.md`.

---

**Built with FastAPI** 🚀
