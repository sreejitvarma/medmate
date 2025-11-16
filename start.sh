#!/bin/bash

# MedMate API Startup Script

echo "🏥 Starting MedMate API..."
echo ""

# Check if PostgreSQL is running
if ! pg_isready -q; then
    echo "⚠️  Warning: PostgreSQL doesn't appear to be running."
    echo "Please start PostgreSQL before running the API."
    exit 1
fi

# Check if database exists
if ! psql -lqt | cut -d \| -f 1 | grep -qw medmate; then
    echo "⚠️  Warning: Database 'medmate' not found."
    echo "Please create it with: createdb medmate"
    echo "Then run: python3 init_db.py"
    exit 1
fi

# Start the server
echo "✅ Starting FastAPI server..."
echo ""
python3 -m uvicorn project:app --reload --host 0.0.0.0 --port 8000
