"""
Constants and configuration for lesson validation and generation.
Defines all magic numbers, enums, and validation thresholds.
"""

# Step Type Constants
STEP_TYPES_NO_ANSWER = ["intro", "completion", "teach", "affirmation"]
STEP_TYPES_OPTION_CORRECT = ["choice", "scenario", "tap_targets"]
STEP_TYPES_OPTION_ANY = ["poll", "power_move"]
STEP_TYPES_CATEGORY = ["drag_drop", "sorting"]
STEP_TYPES_OTHER = ["quiz", "true_false", "fill_blank", "match_pairs", "sequence", "word_builder", "slider", "reflection"]

ALL_STEP_TYPES = (
    STEP_TYPES_NO_ANSWER + STEP_TYPES_OPTION_CORRECT + 
    STEP_TYPES_OPTION_ANY + STEP_TYPES_CATEGORY + STEP_TYPES_OTHER
)

# Step Position Rules
STEP_POSITION_INTRO = 0
STEP_POSITION_TEACH = 1
STEP_POSITION_COMPLETION = 9
STEP_POSITIONS_INTERACTIVE = list(range(2, 9))  # 2-8 inclusive

# XP Reward Constants
XP_INTRO_COMPLETION = 0
XP_TEACH_BY_DIFFICULTY = {
    "easy": 10,
    "medium": 12,
    "hard": 15
}
XP_INTERACTIVE_MIN = 10
XP_INTERACTIVE_MAX = 25
XP_LESSON_MIN = 80
XP_LESSON_MAX = 120

# Difficulty Levels
DIFFICULTY_EASY = "easy"
DIFFICULTY_MEDIUM = "medium"
DIFFICULTY_HARD = "hard"
DIFFICULTY_LEVELS = [DIFFICULTY_EASY, DIFFICULTY_MEDIUM, DIFFICULTY_HARD]

# Difficulty Progression Rules
DIFFICULTY_PROGRESSION = {
    "steps_2_3": DIFFICULTY_EASY,
    "steps_4_6": DIFFICULTY_MEDIUM,
    "steps_7_8": DIFFICULTY_HARD
}

# Step Count and Structure
TOTAL_STEPS = 10
INTERACTIVE_STEPS_COUNT = 7  # Steps 2-8

# Content Field Requirements by Step Type
STEP_CONTENT_FIELDS = {
    "intro": ["correct_feedback"],
    "completion": ["correct_feedback"],
    "teach": ["teaching_points"],
    "affirmation": ["text", "instruction", "correct_feedback"],
    "choice": ["question", "options", "correct_feedback"],
    "quiz": ["text", "options", "answer", "correct_feedback"],
    "scenario": ["situation", "text", "options", "correct_feedback"],
    "tap_targets": ["text", "options", "correct_feedback"],
    "true_false": ["question", "answer", "correct_feedback"],
    "poll": ["text", "options", "correct_feedback"],
    "power_move": ["options", "correct_feedback"],
    "drag_drop": ["instruction", "categories", "items", "correct_feedback"],
    "sorting": ["instruction", "categories", "items", "correct_feedback"],
    "fill_blank": ["question", "answers", "correct_feedback"],
    "match_pairs": ["instruction", "pairs", "correct_feedback"],
    "sequence": ["instruction", "items", "correct_feedback"],
    "word_builder": ["instruction", "letters", "word", "correct_feedback"],
    "slider": ["question", "min", "max", "default", "labels", "correct_feedback"],
    "reflection": ["prompt", "correct_feedback"],
}

# Validation Thresholds
MIN_TEACHING_POINTS = 3
MIN_TEACHING_POINT_WORDS = 5
MIN_LESSON_KEYWORDS = 2
CHARACTER_THEME_MATCH_THRESHOLD = 0.5  # 50% of character themes

# Cross-Step Reference Patterns (Forbidden)
CROSS_STEP_FORBIDDEN_PATTERNS = [
    r"previous step",
    r"last step",
    r"earlier",
    r"before you",
    r"you just",
    r"step \d+",
    r"in step",
    r"like in",
    r"remember from",
    r"from the step",
    r"as we learned",
    r"like you did",
    r"back in"
]

# Allowed Lesson References (OK in intro/completion)
ALLOWED_LESSON_REFERENCES = [
    r"lesson theme",
    r"lesson topic",
    r"this lesson",
    r"today's lesson",
    r"lesson"
]

# Stopwords for Keyword Extraction
STOPWORDS = {
    "the", "a", "an", "and", "or", "is", "are", "be", "been",
    "of", "in", "to", "for", "with", "from", "by", "at", "as",
    "have", "has", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "must", "can", "on", "about", "into",
    "this", "that", "these", "those", "i", "you", "he", "she", "it",
    "we", "they", "what", "which", "who", "when", "where", "why", "how"
}

# Quality Gate IDs and Names
QUALITY_GATES = [
    ("10-step-structure", "Exactly 10 steps with correct positions"),
    ("step-positions", "Steps 0=intro, 1=teach, 9=completion"),
    ("unique-types", "Steps 2-8 have unique types"),
    ("xp-range", "XP total between 80-120"),
    ("difficulty-progression", "Difficulty increases 2-3→4-6→7-8"),
    ("intro-quality", "Intro mentions character, theme, [greeting]"),
    ("teach-quality", "Teach has 3+ points with examples"),
    ("completion-quality", "Completion summarizes and reflects"),
    ("step-independence", "No cross-step references"),
    ("character-exists", "Character in CHARACTER_PROFILES"),
    ("character-theme-match", "Character themes match lesson"),
    ("json-schema", "Valid JSON structure"),
    ("step-schemas", "Each step valid per type"),
]

# Approval Status Values
APPROVAL_APPROVED = "APPROVED"
APPROVAL_FAILED = "FAILED"
APPROVAL_REVIEW_REQUIRED = "REVIEW_REQUIRED"

# Severity Levels
SEVERITY_CRITICAL = "CRITICAL"
SEVERITY_WARNING = "WARNING"
SEVERITY_INFO = "INFO"
