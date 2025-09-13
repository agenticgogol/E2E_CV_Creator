#!/bin/bash

MODE=${1:-dev}

echo "Starting CV Creator Agent..."

# Load environment variables if .env file exists
if [ -f ".env" ]; then
    echo "Loading environment variables from .env file..."
    export $(grep -v '^#' .env | xargs)
fi

# Check required environment variables
if [ -z "$FIREWORKS_API_KEY" ]; then
    echo "Error: FIREWORKS_API_KEY environment variable is not set"
    echo "Please set it in your .env file or environment"
    exit 1
fi

# Set default values for optional variables
export HOST=${HOST:-0.0.0.0}
export PORT=${PORT:-8080}

if [ "$MODE" = "prod" ]; then
    echo "Starting CV Creator Agent in production mode..."
    export ENVIRONMENT=production
    python -m cv_agent.main
elif [ "$MODE" = "dev" ]; then
    echo "Starting CV Creator Agent in development mode..."
    export ENVIRONMENT=development
    python -m cv_agent.main
elif [ "$MODE" = "test" ]; then
    echo "Running tests..."
    python -m pytest tests/ -v
else
    echo "Invalid mode. Usage: $0 [dev|prod|test]"
    echo ""
    echo "Modes:"
    echo "  dev   - Development mode with auto-reload"
    echo "  prod  - Production mode"
    echo "  test  - Run tests"
    echo ""
    echo "Example: $0 dev"
    exit 1
fi