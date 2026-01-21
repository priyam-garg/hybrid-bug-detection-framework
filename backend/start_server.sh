#!/bin/bash
cd "$(dirname "$0")"
echo "Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "Starting Flask backend server..."
echo "Backend will run on http://localhost:5000"
echo ""
python app.py


