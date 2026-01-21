#!/bin/bash
echo "Starting Bug Detection Framework..."
echo ""
echo "Starting Backend Server (Port 5000)..."
cd backend
python app.py &
BACKEND_PID=$!
cd ..

sleep 3

echo "Starting Frontend Server (Port 8000)..."
cd frontend
python -m http.server 8000 &
FRONTEND_PID=$!
cd ..

echo ""
echo "========================================"
echo "Framework is starting..."
echo "Backend: http://localhost:5000"
echo "Frontend: http://localhost:8000"
echo "========================================"
echo ""
echo "Press Ctrl+C to stop all servers"
wait

