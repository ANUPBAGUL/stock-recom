#!/bin/bash

# Stock Prediction System - Automated Setup Script
# Usage: bash setup.sh

set -e  # Exit on error

echo "🚀 Stock Prediction System - Setup"
echo "=================================="

# ============================================================================
# Check Prerequisites
# ============================================================================

echo "✓ Checking prerequisites..."

if ! command -v python3.10 &> /dev/null; then
    echo "❌ Python 3.10+ not found. Please install Python 3.10+"
    exit 1
fi

if ! command -v psql &> /dev/null; then
    echo "❌ PostgreSQL not found. Please install PostgreSQL 15+"
    exit 1
fi

if ! command -v redis-cli &> /dev/null; then
    echo "❌ Redis not found. Please install Redis 7+"
    exit 1
fi

echo "✓ All prerequisites found"

# ============================================================================
# Create Virtual Environment
# ============================================================================

echo ""
echo "📦 Setting up Python virtual environment..."

if [ -d "venv" ]; then
    echo "✓ Virtual environment already exists"
else
    python3.10 -m venv venv
    echo "✓ Virtual environment created"
fi

source venv/bin/activate
echo "✓ Virtual environment activated"

# ============================================================================
# Install Dependencies
# ============================================================================

echo ""
echo "📚 Installing Python dependencies..."

pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

echo "✓ Dependencies installed"

# ============================================================================
# Setup Database
# ============================================================================

echo ""
echo "🗄️  Setting up PostgreSQL database..."

# Check if database exists
if psql -U postgres -lqt | cut -d \| -f 1 | grep -qw stock_predictions; then
    echo "✓ Database 'stock_predictions' already exists"
else
    echo "Creating database and user..."
    psql -U postgres <<EOF
CREATE DATABASE stock_predictions;
CREATE USER stock_user WITH PASSWORD 'stock_password_123';
ALTER ROLE stock_user SET client_encoding TO 'utf8';
ALTER ROLE stock_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE stock_user SET default_transaction_deferrable TO on;
ALTER ROLE stock_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE stock_predictions TO stock_user;
EOF
    echo "✓ Database and user created"
fi

# ============================================================================
# Run Database Migrations
# ============================================================================

echo ""
echo "🔄 Running database migrations..."

alembic upgrade head
echo "✓ Migrations applied"

# ============================================================================
# Setup Environment Variables
# ============================================================================

echo ""
echo "🔐 Setting up environment variables..."

if [ -f ".env" ]; then
    echo "✓ .env file already exists"
else
    cp .env.example .env
    echo "✓ .env file created from template"
    echo "⚠️  Please edit .env and add your API keys:"
    echo "   - ALPHA_VANTAGE_API_KEY"
    echo "   - POLYGON_API_KEY"
    echo "   - NEWS_API_KEY"
    echo "   - FINNHUB_API_KEY"
fi

# ============================================================================
# Create Directories
# ============================================================================

echo ""
echo "📁 Creating necessary directories..."

mkdir -p logs
mkdir -p data
mkdir -p tests/unit
mkdir -p tests/integration

echo "✓ Directories created"

# ============================================================================
# Run Tests
# ============================================================================

echo ""
echo "🧪 Running tests..."

pytest tests/ -v --tb=short || {
    echo "⚠️  Some tests failed. This might be expected if services aren't fully implemented yet."
}

# ============================================================================
# Verify Setup
# ============================================================================

echo ""
echo "✅ Verifying setup..."

python -c "import pandas; import sqlalchemy; print('✓ Python dependencies OK')"
python -c "from common.database import Database; db = Database(); print('✓ Database connection OK')"
python -c "import redis; r = redis.Redis(); r.ping(); print('✓ Redis connection OK')"

# ============================================================================
# Summary
# ============================================================================

echo ""
echo "=================================="
echo "✅ Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Edit .env and add your API keys"
echo "2. Start PostgreSQL: brew services start postgresql@15"
echo "3. Start Redis: brew services start redis"
echo "4. Activate venv: source venv/bin/activate"
echo "5. Start app: python -m uvicorn api.main:app --reload"
echo "6. View docs: http://localhost:8000/docs"
echo ""
echo "For more info, see DEVELOPMENT_WORKFLOW.md"
