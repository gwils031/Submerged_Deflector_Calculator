#!/bin/bash
# Start the Submerged Deflector Design Calculator Web Application

echo "🌊 Starting Submerged Deflector Design Calculator Web Application..."
echo ""
echo "Opening web browser..."
echo "The application will be available at: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

cd "$(dirname "$0")"
python app.py
