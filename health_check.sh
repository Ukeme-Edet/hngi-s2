#!/bin/bash

# Health check script for String Analyzer Service
# Usage: ./health_check.sh [base_url]
# Example: ./health_check.sh https://your-app.herokuapp.com

BASE_URL="${1:-http://localhost:8000}"

echo "🔍 Testing String Analyzer Service at: $BASE_URL"
echo "================================================"
echo ""

# Test 1: Root endpoint
echo "✓ Test 1: Root endpoint"
curl -s "$BASE_URL/" | jq '.' || echo "❌ Failed"
echo ""

# Test 2: Create a string
echo "✓ Test 2: Create a string (POST /strings)"
RESPONSE=$(curl -s -X POST "$BASE_URL/strings" \
  -H "Content-Type: application/json" \
  -d '{"value": "hello world"}')
echo "$RESPONSE" | jq '.' || echo "❌ Failed"
echo ""

# Test 3: Get all strings
echo "✓ Test 3: Get all strings (GET /strings)"
curl -s "$BASE_URL/strings" | jq '.' || echo "❌ Failed"
echo ""

# Test 4: Get specific string
echo "✓ Test 4: Get specific string (GET /strings/hello%20world)"
curl -s "$BASE_URL/strings/hello%20world" | jq '.' || echo "❌ Failed"
echo ""

# Test 5: Filter strings
echo "✓ Test 5: Filter strings (GET /strings?word_count=2)"
curl -s "$BASE_URL/strings?word_count=2" | jq '.' || echo "❌ Failed"
echo ""

# Test 6: Natural language query
echo "✓ Test 6: Natural language query"
curl -s "$BASE_URL/strings/filter-by-natural-language?query=all%20two%20word%20strings" | jq '.' || echo "❌ Failed"
echo ""

# Test 7: Create palindrome
echo "✓ Test 7: Create palindrome string"
curl -s -X POST "$BASE_URL/strings" \
  -H "Content-Type: application/json" \
  -d '{"value": "racecar"}' | jq '.' || echo "❌ Failed"
echo ""

# Test 8: Filter palindromes
echo "✓ Test 8: Filter palindromes (GET /strings?is_palindrome=true)"
curl -s "$BASE_URL/strings?is_palindrome=true" | jq '.' || echo "❌ Failed"
echo ""

# Test 9: Delete string
echo "✓ Test 9: Delete string (DELETE /strings/hello%20world)"
curl -s -X DELETE "$BASE_URL/strings/hello%20world" -w "\nHTTP Status: %{http_code}\n"
echo ""

echo "================================================"
echo "✅ Health check complete!"
echo ""
echo "📚 View API docs at: $BASE_URL/docs"
