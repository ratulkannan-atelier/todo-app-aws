#!/bin/bash

# Todo API Test Script using curl
#
# This script tests all endpoints of the Todo REST API.
# It can be run locally or against a deployed instance.
#
# Usage:
#   bash tests/test_curl.sh              # Test against http://localhost:8080
#   BASE_URL=http://example.com bash tests/test_curl.sh  # Test against custom URL
#
# Prerequisites:
#   - curl command available
#   - API server running
#   - Database configured

# Configuration
BASE_URL=${BASE_URL:-http://localhost:8080}
CONTENT_TYPE="Content-Type: application/json"

# Color codes for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Counter for test results
TESTS_PASSED=0
TESTS_FAILED=0

# Helper function to print test results
print_test() {
    local test_name=$1
    local status=$2
    local response=$3

    if [ "$status" -eq 0 ]; then
        echo -e "${GREEN}✓ PASS${NC}: $test_name"
        TESTS_PASSED=$((TESTS_PASSED + 1))
    else
        echo -e "${RED}✗ FAIL${NC}: $test_name"
        echo "  Response: $response"
        TESTS_FAILED=$((TESTS_FAILED + 1))
    fi
}

# Helper function to make API requests
make_request() {
    local method=$1
    local endpoint=$2
    local data=$3
    local expected_status=$4

    if [ -z "$data" ]; then
        response=$(curl -s -w "\n%{http_code}" -X "$method" "$BASE_URL$endpoint")
    else
        response=$(curl -s -w "\n%{http_code}" -X "$method" "$BASE_URL$endpoint" \
            -H "$CONTENT_TYPE" \
            -d "$data")
    fi

    http_code=$(echo "$response" | tail -n 1)
    body=$(echo "$response" | head -n -1)

    if [ "$http_code" -eq "$expected_status" ]; then
        echo "$body"
        return 0
    else
        echo "$body"
        return 1
    fi
}

echo "=========================================="
echo "Todo API Test Suite"
echo "=========================================="
echo "Testing against: $BASE_URL"
echo ""

# Test 1: Health Check
echo "${YELLOW}[Test 1] Health Check${NC}"
response=$(make_request "GET" "/health" "" 200)
print_test "GET /health" $?
echo "Response: $response"
echo ""

# Test 2: Get todos (empty at start)
echo "${YELLOW}[Test 2] Get Empty Todos List${NC}"
response=$(make_request "GET" "/todos" "" 200)
print_test "GET /todos (empty)" $?
echo "Response: $response"
echo ""

# Test 3: Create first todo
echo "${YELLOW}[Test 3] Create First Todo${NC}"
create_data='{"title":"Buy groceries","description":"Milk, bread, and eggs","completed":false}'
response=$(make_request "POST" "/todos" "$create_data" 201)
status=$?
print_test "POST /todos (create)" $status
echo "Response: $response"

# Extract ID from response for later tests
TODO_ID=$(echo "$response" | grep -o '"id":[0-9]*' | head -1 | cut -d: -f2)
if [ -z "$TODO_ID" ]; then
    echo -e "${RED}Warning: Could not extract TODO_ID from response${NC}"
else
    echo "Created todo with ID: $TODO_ID"
fi
echo ""

# Test 4: Create second todo
echo "${YELLOW}[Test 4] Create Second Todo${NC}"
create_data2='{"title":"Complete project","description":"Finish the REST API","completed":false}'
response=$(make_request "POST" "/todos" "$create_data2" 201)
print_test "POST /todos (create second)" $?
echo "Response: $response"
echo ""

# Test 5: Get all todos
echo "${YELLOW}[Test 5] Get All Todos${NC}"
response=$(make_request "GET" "/todos" "" 200)
print_test "GET /todos" $?
echo "Response: $response"
echo ""

# Test 6: Get single todo (if we have an ID)
if [ -n "$TODO_ID" ]; then
    echo "${YELLOW}[Test 6] Get Single Todo by ID${NC}"
    response=$(make_request "GET" "/todos/$TODO_ID" "" 200)
    print_test "GET /todos/$TODO_ID" $?
    echo "Response: $response"
    echo ""

    # Test 7: Update todo
    echo "${YELLOW}[Test 7] Update Todo${NC}"
    update_data='{"completed":true}'
    response=$(make_request "PUT" "/todos/$TODO_ID" "$update_data" 200)
    print_test "PUT /todos/$TODO_ID" $?
    echo "Response: $response"
    echo ""

    # Test 8: Delete todo
    echo "${YELLOW}[Test 8] Delete Todo${NC}"
    response=$(make_request "DELETE" "/todos/$TODO_ID" "" 204)
    print_test "DELETE /todos/$TODO_ID" $?
    echo ""

    # Test 9: Get deleted todo (should fail)
    echo "${YELLOW}[Test 9] Get Deleted Todo (404 Expected)${NC}"
    response=$(make_request "GET" "/todos/$TODO_ID" "" 404)
    print_test "GET /todos/$TODO_ID (404)" $?
    echo "Response: $response"
    echo ""
fi

# Test 10: Create todo with missing title (should fail)
echo "${YELLOW}[Test 10] Create Todo Without Title (400 Expected)${NC}"
invalid_data='{"description":"No title provided"}'
response=$(make_request "POST" "/todos" "$invalid_data" 400)
print_test "POST /todos (validation error)" $?
echo "Response: $response"
echo ""

# Test 11: Update non-existent todo (should fail)
echo "${YELLOW}[Test 11] Update Non-existent Todo (404 Expected)${NC}"
response=$(make_request "PUT" "/todos/99999" '{"title":"Test"}' 404)
print_test "PUT /todos/99999 (404)" $?
echo "Response: $response"
echo ""

# Print summary
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo -e "${GREEN}Passed: $TESTS_PASSED${NC}"
echo -e "${RED}Failed: $TESTS_FAILED${NC}"
TOTAL=$((TESTS_PASSED + TESTS_FAILED))
echo "Total: $TOTAL"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}Some tests failed!${NC}"
    exit 1
fi
