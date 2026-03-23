"""
Configuration module for Lesson Maker CLI.
Handles API keys, model selection, and lesson parameters.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================================================
# 🔐 OPENAI CONFIGURATION
# ============================================================================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", None)
OPENAI_MODEL = "gpt-4o"  # Primary model - highest quality
OPENAI_MODEL_FALLBACK = "gpt-4-turbo"  # Fallback if GPT-4o unavailable

# ============================================================================
# 👥 CHARACTER CONFIGURATION (30 confirmed characters)
# ============================================================================
VALID_CHARACTERS = [
    "aeris-greenbloom",
    "aerowraith",
    "astrokid",
    "auralune",
    "blazedrake",
    "bramblek",
    "eliya-starweaver",
    "emberpix",
    "fleevie",
    "gearfell",
    "glacerion",
    "ignistor",
    "ironbloom",
    "ironclad",
    "kora-flameheart",
    "mindraith",
    "nyra-moonveil",  # CORRECTED: NOT nyra-moonevil
    "obsidian-wrath",
    "pyraxa",
    "shadowflux",
    "solaria",
    "sparkwright",
    "terravore",
    "tidelorn",
    "tidelyn",
    "vexxin",
    "volt-vortex",
    "zappico",
    "zara-sunspark",
    "zephra",
]

# ============================================================================
# 📚 STEP TYPES (19 total - video removed per client requirement)
# ============================================================================
VALID_STEP_TYPES = [
    "affirmation",
    "choice",
    "completion",
    "drag_drop",
    "fill_blank",
    "intro",
    "match_pairs",
    "poll",
    "power_move",
    "quiz",
    "reflection",
    "scenario",
    "sequence",
    "slider",
    "sorting",
    "tap_targets",
    "teach",
    "true_false",
    "word_builder",
]

# ============================================================================
# 📊 LESSON CONFIGURATION
# ============================================================================
# XP Rewards
MIN_XP_REWARD = 80
MAX_XP_REWARD = 120

# Time Estimates
MIN_ESTIMATED_MINUTES = 8
MAX_ESTIMATED_MINUTES = 15

# Difficulty Levels
VALID_DIFFICULTIES = ["easy", "medium", "hard"]

# Lesson Types
VALID_LESSON_TYPES = ["lesson"]

# Step Structure (10 steps total: 1 intro + 8 interactive + 1 completion)
INTRO_STEP_NUMBER = 0
COMPLETION_STEP_NUMBER = 9
NUM_INTERACTIVE_STEPS = 8
TOTAL_STEPS_MIN = 10
TOTAL_STEPS_MAX = 10
