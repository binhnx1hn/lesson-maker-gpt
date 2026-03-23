"""
Configuration module for Lesson Maker CLI.
Handles API keys, model selection, and lesson parameters.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", None)
# Note: API key is required for lesson generation but optional for validation

# Model selection - using GPT-4o for highest quality
OPENAI_MODEL = "gpt-4o"

# Fallback to GPT-4 Turbo if GPT-4o unavailable
OPENAI_MODEL_FALLBACK = "gpt-4-turbo"

# 30 Valid Characters (CONFIRMED from Phase 2 Final Specification)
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
    "nyra-moonveil",  # CORRECTED from nyra-moonevil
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

# 19 Valid Step Types (video removed as per client requirement)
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

# Lesson Requirements
MIN_XP_REWARD = 80
MAX_XP_REWARD = 120
MIN_ESTIMATED_MINUTES = 8
MAX_ESTIMATED_MINUTES = 15

# Difficulty Levels
VALID_DIFFICULTIES = ["easy", "medium", "hard"]

# Lesson Types
VALID_LESSON_TYPES = ["lesson"]

# Step Content Schema Definitions (20 step types)
# These define the exact structure required for each step type's content field
STEP_CONTENT_SCHEMAS = {
    "intro": {
        "required": ["correct_feedback"],
        "schema": {
            "correct_feedback": "string"
        }
    },
    "completion": {
        "required": ["correct_feedback"],
        "schema": {
            "correct_feedback": "string"
        }
    },
    "teach": {
        "required": ["teaching_points"],
        "schema": {
            "teaching_points": ["array", "string"]
        }
    },
    "true_false": {
        "required": ["question", "answer", "correct_feedback", "wrong_feedback"],
        "schema": {
            "question": "string",
            "answer": "boolean",
            "correct_feedback": "string",
            "wrong_feedback": "string"
        }
    },
    "choice": {
        "required": ["question", "options", "correct_feedback", "wrong_feedback"],
        "schema": {
            "question": "string",
            "options": ["array", "object"],
            "correct_feedback": "string",
            "wrong_feedback": "object"
        }
    },
    "scenario": {
        "required": ["situation", "text", "options", "correct_feedback", "wrong_feedback"],
        "schema": {
            "situation": "string",
            "text": "string",
            "options": ["array", "object"],
            "correct_feedback": "string",
            "wrong_feedback": "object"
        }
    },
    "fill_blank": {
        "required": ["question", "answers", "correct_feedback", "wrong_feedback"],
        "schema": {
            "question": "string",
            "answers": ["array", "object"],
            "correct_feedback": "string",
            "wrong_feedback": "string"
        }
    },
    "match_pairs": {
        "required": ["instruction", "pairs", "correct_feedback", "wrong_feedback"],
        "schema": {
            "instruction": "string",
            "pairs": ["array", "object"],
            "correct_feedback": "string",
            "wrong_feedback": "string"
        }
    },
    "sorting": {
        "required": ["instruction", "categories", "items", "correct_feedback", "wrong_feedback"],
        "schema": {
            "instruction": "string",
            "categories": "object",
            "items": ["array", "string"],
            "correct_feedback": "string",
            "wrong_feedback": "string"
        }
    },
    "drag_drop": {
        "required": ["instruction", "categories", "items", "correct_feedback", "wrong_feedback"],
        "schema": {
            "instruction": "string",
            "categories": "object",
            "items": ["array", "string"],
            "correct_feedback": "string",
            "wrong_feedback": "string"
        }
    },
    "sequence": {
        "required": ["instruction", "items", "correct_feedback", "wrong_feedback"],
        "schema": {
            "instruction": "string",
            "items": ["array", "object"],
            "hint": "string",
            "correct_feedback": "string",
            "wrong_feedback": "string"
        }
    },
    "word_builder": {
        "required": ["instruction", "letters", "word", "correct_feedback", "wrong_feedback"],
        "schema": {
            "instruction": "string",
            "letters": ["array", "string"],
            "word": "string",
            "hint": "string",
            "correct_feedback": "string",
            "wrong_feedback": "string"
        }
    },
    "slider": {
        "required": ["question", "min", "max", "default", "labels", "correct_feedback"],
        "schema": {
            "question": "string",
            "min": "integer",
            "max": "integer",
            "default": "integer",
            "labels": ["array", "object"],
            "correct_feedback": "object"
        }
    },
    "poll": {
        "required": ["text", "options", "correct_feedback"],
        "schema": {
            "text": "string",
            "options": ["array", "object"],
            "correct_feedback": "string"
        }
    },
    "reflection": {
        "required": ["prompt", "correct_feedback"],
        "schema": {
            "prompt": "string",
            "correct_feedback": "string"
        }
    },
    "affirmation": {
        "required": ["text", "instruction", "correct_feedback"],
        "schema": {
            "text": "string",
            "instruction": "string",
            "correct_feedback": "string"
        }
    },
    "power_move": {
        "required": ["options", "correct_feedback"],
        "schema": {
            "options": ["array", "object"],
            "correct_feedback": "object"
        }
    },
    "tap_targets": {
        "required": ["text", "options", "correct_feedback", "wrong_feedback"],
        "schema": {
            "text": "string",
            "options": ["array", "object"],
            "correct_feedback": "string",
            "wrong_feedback": "object"
        }
    },
    "quiz": {
        "required": ["text", "options", "answer", "correct_feedback"],
        "schema": {
            "text": "string",
            "options": ["array", "object"],
            "answer": "string",
            "correct_feedback": "string"
        }
    },
    "video": {
        "required": ["video_url"],
        "schema": {
            "video_url": "string"
        }
    }
}

# Step positioning rules
INTRO_STEP_NUMBER = 0
COMPLETION_STEP_NUMBER = 9
NUM_INTERACTIVE_STEPS = 8
# Per requirement_client.md: exactly 10 steps (intro + 8 interactive + completion).
TOTAL_STEPS_MIN = 10
TOTAL_STEPS_MAX = 10
