#!/bin/bash
echo "Starting Frontend Server..."
echo "Frontend will run on http://localhost:8000"
echo ""
cd frontend
python -m http.server 8000

