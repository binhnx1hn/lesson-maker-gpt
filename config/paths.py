"""
Path configuration for Lesson Maker
Centralized path management for all directories
"""
import os
from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).parent.parent

# Directories
SRC_DIR = PROJECT_ROOT / "src"
DOCS_DIR = PROJECT_ROOT / "docs"
CONFIG_DIR = PROJECT_ROOT / "config"
OUTPUT_DIR = PROJECT_ROOT / "output"
TOPICS_DIR = PROJECT_ROOT / "topics"
TESTS_DIR = PROJECT_ROOT / "tests"
ARCHIVE_DIR = PROJECT_ROOT / "_archive"

# Ensure output directory exists
OUTPUT_DIR.mkdir(exist_ok=True)

# Key files
SYSTEM_PROMPT_PATH = DOCS_DIR / "SYSTEM-PROMPT-v2.md"
LESSONS_INDEX_PATH = PROJECT_ROOT / "lessons-index.json"
ENV_PATH = PROJECT_ROOT / ".env"

def ensure_dirs():
    """Ensure all required directories exist"""
    for d in [SRC_DIR, DOCS_DIR, CONFIG_DIR, OUTPUT_DIR, TOPICS_DIR, TESTS_DIR, ARCHIVE_DIR]:
        d.mkdir(exist_ok=True)

ensure_dirs()
