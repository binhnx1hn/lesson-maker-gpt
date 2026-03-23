#!/usr/bin/env python3
"""
CLI entry point for Lesson Maker GPT

Convenience wrapper that imports and runs the main lesson_maker module.

Usage:
    python run_lesson_maker.py generate-single --topic "..." --title "..."
    python run_lesson_maker.py generate-batch --topic "..."
    python run_lesson_maker.py fix --input lesson.json --instructions "..."
    python run_lesson_maker.py --help
"""

import sys
from pathlib import Path

# Add src to path so imports work
sys.path.insert(0, str(Path(__file__).parent))

from src.lesson_maker import main

if __name__ == "__main__":
    main()
