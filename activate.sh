#!/bin/bash
# Virtual Environment Activation Script for Deals Monitor

echo "Activating virtual environment for Deals Monitor..."
source venv/bin/activate

echo "Virtual environment activated!"
echo "You can now run:"
echo "  python main.py --once    # Run monitoring once"
echo "  python main.py           # Run scheduled monitoring"
echo "  python view_results.py   # View results"
echo ""
echo "To deactivate, run: deactivate"
