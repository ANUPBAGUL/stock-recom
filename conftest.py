"""Pytest configuration."""

import pytest
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

@pytest.fixture
def test_db():
    """Fixture for test database."""
    # TODO: Set up test database
    return None

@pytest.fixture
def test_config():
    """Fixture for test configuration."""
    return {
        'environment': 'test',
        'debug': True,
        'nse': {'timeout': 10},
        'bse': {'timeout': 10},
        'yahoo': {'timeout': 10},
        'alpha_vantage': {'timeout': 10}
    }

def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers", "unit: mark test as unit test"
    )

@pytest.fixture(autouse=True)
def reset_modules():
    """Reset modules between tests."""
    yield
    # Cleanup after each test
