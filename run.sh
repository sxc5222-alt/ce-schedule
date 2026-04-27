#!/bin/bash
set -e

cd "$(dirname "$0")"

echo "=== CE Course Schedule ==="

# Install dependencies if needed
if ! python3 -c "import requests, bs4" 2>/dev/null; then
  echo "Installing dependencies..."
  pip3 install -r requirements.txt
fi

# Scrape fresh data
echo "Fetching latest course data..."
python3 scraper.py

# Start server and open browser
PORT=8080
echo ""
echo "Starting server at http://localhost:$PORT"
echo "Press Ctrl+C to stop."
echo ""

# Open browser after 1 second
(sleep 1 && open "http://localhost:$PORT") &

python3 -m http.server $PORT
