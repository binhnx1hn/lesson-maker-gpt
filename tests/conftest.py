"""
Pytest configuration and shared test fixtures.

This module provides common fixtures and configuration for the test suite.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any

import pytest # type: ignore


@pytest.fixture
def env_vars():
    """Load environment variables from .env.example for testing."""
    env_path = Path(__file__).parent.parent / ".env.example"
    env_vars = {}
    
    if env_path.exists():
        with open(env_path, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    key, value = line.split("=", 1)
                    env_vars[key.strip()] = value.strip()
    
    return env_vars


@pytest.fixture
def test_lesson_sample():
    """Load the test lesson sample JSON."""
    sample_path = Path(__file__).parent / "test-lesson-sample.json"
    
    with open(sample_path, "r") as f:
        lesson = json.load(f)
    
    return lesson


@pytest.fixture
def temp_output_dir(tmp_path):
    """Create a temporary output directory for test artifacts."""
    output_dir = tmp_path / "output"
    output_dir.mkdir(exist_ok=True)
    return output_dir


@pytest.fixture(scope="session")
def test_data_dir():
    """Return the path to the test data directory."""
    return Path(__file__).parent


def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )
