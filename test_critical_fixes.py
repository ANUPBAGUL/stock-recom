"""Test suite to verify all critical fixes."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, NewsRaw
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite:///:memory:"

@pytest.fixture
def test_db():
    """Create test database."""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    return override_get_db, engine

@pytest.fixture
def client(test_db):
    """Create test client."""
    from main import app
    from common.database import get_db
    
    override_get_db, engine = test_db
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as client:
        yield client
    
    app.dependency_overrides.clear()

def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert "status" in data

def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert "endpoints" in data

def test_prediction_invalid_symbol(client):
    """Test prediction with invalid symbol."""
    response = client.get("/api/predictions/")
    assert response.status_code == 404  # Empty symbol

def test_prediction_long_symbol(client):
    """Test prediction with too-long symbol."""
    response = client.get("/api/predictions/VERYLONGSYMBOLNAME")
    assert response.status_code == 400

def test_batch_predictions_empty(client):
    """Test batch predictions with empty list."""
    response = client.post("/api/predictions/batch", json=[])
    assert response.status_code == 400

def test_batch_predictions_too_many(client):
    """Test batch predictions with too many symbols."""
    symbols = [f"SYM{i}" for i in range(101)]
    response = client.post("/api/predictions/batch", json=symbols)
    assert response.status_code == 400

def test_news_all_endpoint(client, test_db):
    """Test news all endpoint."""
    override_get_db, engine = test_db
    
    # Add test data
    db = next(override_get_db())
    news = NewsRaw(
        symbol="TEST",
        title="Test News",
        published_at=datetime.utcnow(),
        source="Test Source"
    )
    db.add(news)
    db.commit()
    db.close()
    
    response = client.get("/api/news/all")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert "total" in data
    assert "news" in data

def test_news_pagination(client):
    """Test news pagination."""
    response = client.get("/api/news/all?limit=10&offset=0")
    assert response.status_code == 200
    data = response.json()
    assert "limit" in data
    assert "offset" in data

def test_news_invalid_limit(client):
    """Test news with invalid limit."""
    response = client.get("/api/news/all?limit=101")
    assert response.status_code == 400

def test_news_symbol_validation(client):
    """Test news symbol validation."""
    response = client.get("/api/news/symbol/VERYLONGSYMBOLNAME")
    assert response.status_code == 400

def test_status_endpoint(client):
    """Test status endpoint."""
    response = client.get("/status")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert "scheduler" in data
    assert "pipeline" in data

def test_response_format_consistency(client):
    """Test that all responses have consistent format."""
    endpoints = [
        "/",
        "/health",
        "/status",
        "/dashboards"
    ]
    
    for endpoint in endpoints:
        response = client.get(endpoint)
        assert response.status_code == 200
        data = response.json()
        assert "success" in data, f"Missing 'success' in {endpoint}"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
