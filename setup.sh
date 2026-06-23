#!/bin/bash
# ============================================================
# RetailPulse - One-Time Setup Script
# Run this once to set up your full project environment
# Usage: bash setup.sh
# ============================================================

echo "=========================================="
echo "  RetailPulse Project Setup"
echo "=========================================="

# Step 1: Create virtual environment
echo ""
echo "[1/4] Creating virtual environment..."
python -m venv venv

# Step 2: Activate it
echo "[2/4] Activating virtual environment..."
source venv/bin/activate 2>/dev/null || venv\Scripts\activate

# Step 3: Upgrade pip
echo "[3/4] Upgrading pip..."
pip install --upgrade pip

# Step 4: Install all packages
echo "[4/4] Installing all required packages..."
pip install -r requirements.txt

echo ""
echo "=========================================="
echo "  Setup Complete!"
echo ""
echo "  Next steps:"
echo "  1. Activate env:  source venv/bin/activate"
echo "  2. Start Jupyter: jupyter notebook"
echo "  3. Open:          notebooks/01_EDA.ipynb"
echo "=========================================="
