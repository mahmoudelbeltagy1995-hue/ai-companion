#!/bin/bash
echo "Installing requirements..."
pip install -r requirements.txt
echo ""
echo "Starting AI Girlfriend..."
python app.py
