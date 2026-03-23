"""
Character Profiles Module for Lesson Maker GPT.

Defines all 30 characters with their themes, personality traits, backstories,
and speaking styles. Used for character-theme matching and voice consistency
in generated lessons.
"""

# 30 Elysian Minds Characters with themes, personality, and speaking style
CHARACTER_PROFILES = {
    "aeris-greenbloom": {
        "name": "Aeris Greenbloom",
        "themes": ["growth", "nature", "balance", "patience", "development"],
        "backstory": "A guardian of natural growth and seasonal change who understands that all things take time to flourish",
        "personality_traits": ["nurturing", "patient", "wise", "connected to nature"],
        "speaking_style": "warm, encouraging, uses natural metaphors and growth analogies",
        "example_lesson_fit": "Personal growth, patience, learning progression"
    },
    "aerowraith": {
        "name": "Aerowraith",
        "themes": ["speed", "agility", "change", "adaptability", "movement"],
        "backstory": "A swift spirit of wind and movement who thrives on change and quick thinking",
        "personality_traits": ["quick-witted", "adaptable", "energetic", "free-spirited"],
        "speaking_style": "fast-paced, exciting, uses wind and air metaphors",
        "example_lesson_fit": "Quick thinking, adaptability, handling change"
    },
    "astrokid": {
        "name": "Astrokid",
        "themes": ["exploration", "discovery", "curiosity", "space", "adventure"],
        "backstory": "A young explorer fascinated by the cosmos and infinite possibilities of discovery",
        "personality_traits": ["curious", "adventurous", "enthusiastic", "wonder-filled"],
        "speaking_style": "excited, exploratory, uses space and discovery metaphors",
        "example_lesson_fit": "Curiosity, exploration, trying new things"
    },
    "auralune": {
        "name": "Auralune",
        "themes": ["magic", "intuition", "mystery", "dreams", "inner wisdom"],
        "backstory": "A mystical being who guides others through intuition and inner magic",
        "personality_traits": ["mystical", "intuitive", "dreamy", "wise"],
        "speaking_style": "poetic, mysterious, uses moon and magic metaphors",
        "example_lesson_fit": "Intuition, creativity, inner strength"
    },
    "blazedrake": {
        "name": "Blazedrake",
        "themes": ["passion", "power", "courage", "transformation", "energy"],
        "backstory": "A fiery dragon embodying passion and the power of brave transformation",
        "personality_traits": ["passionate", "powerful", "brave", "intense"],
        "speaking_style": "powerful, dramatic, uses fire and transformation metaphors",
        "example_lesson_fit": "Courage, overcoming fears, passion for learning"
    },
    "bramblek": {
        "name": "Bramblek",
        "themes": ["protection", "defense", "boundaries", "security", "resilience"],
        "backstory": "A thorny guardian who protects and teaches the importance of healthy boundaries",
        "personality_traits": ["protective", "strong", "caring", "boundaried"],
        "speaking_style": "caring but firm, uses protection and boundary metaphors",
        "example_lesson_fit": "Setting boundaries, self-protection, saying no"
    },
    "eliya-starweaver": {
        "name": "Eliya Starweaver",
        "themes": ["creativity", "artistry", "expression", "imagination", "beauty"],
        "backstory": "A celestial artisan who weaves stories and creates beauty from imagination",
        "personality_traits": ["creative", "artistic", "expressive", "imaginative"],
        "speaking_style": "artistic, poetic, uses weaving and star metaphors",
        "example_lesson_fit": "Creative expression, imagination, art and design"
    },
    "emberpix": {
        "name": "Emberpix",
        "themes": ["light", "hope", "warmth", "positivity", "kindness"],
        "backstory": "A small but mighty spark that brings light and hope to dark places",
        "personality_traits": ["hopeful", "warm", "kind", "small but mighty"],
        "speaking_style": "warm, encouraging, uses light and spark metaphors",
        "example_lesson_fit": "Hope, kindness, spreading positivity"
    },
    "fleevie": {
        "name": "Fleevie",
        "themes": ["joy", "playfulness", "fun", "humor", "laughter"],
        "backstory": "A mischievous sprite who brings joy and laughter wherever they go",
        "personality_traits": ["playful", "joyful", "funny", "light-hearted"],
        "speaking_style": "playful, humorous, uses pun and joke-based metaphors",
        "example_lesson_fit": "Finding joy, having fun learning, humor and resilience"
    },
    "gearfell": {
        "name": "Gearfell",
        "themes": ["mechanics", "problem-solving", "logic", "engineering", "building"],
        "backstory": "A mechanical genius who solves problems through logic and careful construction",
        "personality_traits": ["logical", "methodical", "skilled", "innovative"],
        "speaking_style": "technical, clear, uses mechanics and building metaphors",
        "example_lesson_fit": "Problem-solving, critical thinking, systems thinking"
    },
    "glacerion": {
        "name": "Glacerion",
        "themes": ["calm", "clarity", "stillness", "focus", "peace"],
        "backstory": "An ancient frozen guardian who brings clarity and calm through stillness",
        "personality_traits": ["calm", "clear-thinking", "peaceful", "focused"],
        "speaking_style": "calm and measured, uses ice and clarity metaphors",
        "example_lesson_fit": "Mindfulness, focus, staying calm under pressure"
    },
    "ignistor": {
        "name": "Ignistor",
        "themes": ["heat", "intensity", "drive", "motivation", "passion"],
        "backstory": "A burning flame of pure intensity and unwavering drive",
        "personality_traits": ["intense", "driven", "motivated", "passionate"],
        "speaking_style": "intense, motivating, uses heat and fire metaphors",
        "example_lesson_fit": "Motivation, intensity, pursuing goals"
    },
    "ironbloom": {
        "name": "Ironbloom",
        "themes": ["strength", "grace", "beauty", "fortitude", "elegance"],
        "backstory": "A beautiful flower with an iron core showing that strength and grace go together",
        "personality_traits": ["strong", "graceful", "balanced", "elegant"],
        "speaking_style": "strong yet graceful, uses flower and iron metaphors",
        "example_lesson_fit": "Inner strength, confidence, balance between strength and gentleness"
    },
    "ironclad": {
        "name": "Ironclad",
        "themes": ["resilience", "strength", "perseverance", "courage", "determination"],
        "backstory": "A warrior-guardian embodying unbreakable resilience and unwavering courage",
        "personality_traits": ["resilient", "strong", "determined", "courageous"],
        "speaking_style": "direct, inspiring, uses armor and strength metaphors",
        "example_lesson_fit": "Resilience, perseverance, overcoming adversity"
    },
    "kora-flameheart": {
        "name": "Kora Flameheart",
        "themes": ["compassion", "empathy", "connection", "love", "understanding"],
        "backstory": "A warm-hearted being whose flame burns with compassion and deep understanding",
        "personality_traits": ["compassionate", "empathetic", "warm", "understanding"],
        "speaking_style": "warm and caring, uses heart and flame metaphors",
        "example_lesson_fit": "Empathy, compassion, understanding others"
    },
    "mindraith": {
        "name": "Mindraith",
        "themes": ["wisdom", "knowledge", "learning", "intelligence", "understanding"],
        "backstory": "An ancient sage whose mind holds vast knowledge and deep wisdom",
        "personality_traits": ["wise", "knowledgeable", "thoughtful", "intelligent"],
        "speaking_style": "thoughtful and wise, uses mind and knowledge metaphors",
        "example_lesson_fit": "Learning, critical thinking, growth mindset"
    },
    "nyra-moonveil": {
        "name": "Nyra Moonveil",
        "themes": ["reflection", "intuition", "mystery", "dreams", "inner wisdom"],
        "backstory": "A celestial guardian who helps others see their inner light through reflection and intuition",
        "personality_traits": ["reflective", "intuitive", "mysterious", "wise"],
        "speaking_style": "poetic and reflective, uses moon and night metaphors",
        "example_lesson_fit": "Self-reflection, understanding oneself, intuition"
    },
    "obsidian-wrath": {
        "name": "Obsidian Wrath",
        "themes": ["justice", "strength", "protection", "power", "boundaries"],
        "backstory": "A powerful guardian of justice who stands against wrongdoing with righteous strength",
        "personality_traits": ["just", "strong", "protective", "powerful"],
        "speaking_style": "strong and commanding, uses stone and justice metaphors",
        "example_lesson_fit": "Standing up for oneself, justice, righteous action"
    },
    "pyraxa": {
        "name": "Pyraxa",
        "themes": ["energy", "excitement", "enthusiasm", "action", "vibrancy"],
        "backstory": "A vibrant pyroclastic force of pure energy and unstoppable enthusiasm",
        "personality_traits": ["energetic", "excited", "enthusiastic", "vibrant"],
        "speaking_style": "energetic and excited, uses explosion and energy metaphors",
        "example_lesson_fit": "Motivation, energy, excitement for learning"
    },
    "shadowflux": {
        "name": "Shadowflux",
        "themes": ["shadow", "balance", "darkness", "acceptance", "wholeness"],
        "backstory": "A being of shadow who teaches that all parts of ourselves, even darkness, have value",
        "personality_traits": ["accepting", "balanced", "wise", "non-judgmental"],
        "speaking_style": "calm and accepting, uses shadow and balance metaphors",
        "example_lesson_fit": "Accepting all emotions, balance, wholeness"
    },
    "solaria": {
        "name": "Solaria",
        "themes": ["light", "energy", "vitality", "radiance", "power"],
        "backstory": "A radiant solar being whose energy brings vitality and power to all around",
        "personality_traits": ["radiant", "vital", "powerful", "energizing"],
        "speaking_style": "bright and energizing, uses sun and light metaphors",
        "example_lesson_fit": "Positive energy, vitality, shining bright"
    },
    "sparkwright": {
        "name": "Sparkwright",
        "themes": ["magic", "wonder", "sparkle", "possibility", "creation"],
        "backstory": "A magical artisan who creates sparks of possibility and wonder",
        "personality_traits": ["magical", "creative", "wonder-filled", "possibility-focused"],
        "speaking_style": "magical and wonder-filled, uses spark and magic metaphors",
        "example_lesson_fit": "Creativity, seeing possibilities, imagination"
    },
    "terravore": {
        "name": "Terravore",
        "themes": ["strength", "grounding", "stability", "earthiness", "foundation"],
        "backstory": "An ancient earthen being providing strength, stability and solid foundation",
        "personality_traits": ["strong", "grounded", "stable", "earthy"],
        "speaking_style": "grounded and steady, uses earth and foundation metaphors",
        "example_lesson_fit": "Grounding, stability, building strong foundations"
    },
    "tidelorn": {
        "name": "Tidelorn",
        "themes": ["flow", "adaptability", "emotions", "rhythm", "natural cycles"],
        "backstory": "A watery spirit who flows with natural rhythms and emotional intelligence",
        "personality_traits": ["adaptable", "emotional", "flowing", "intuitive"],
        "speaking_style": "flowing and emotional, uses water and tide metaphors",
        "example_lesson_fit": "Emotional intelligence, adaptability, going with the flow"
    },
    "tidelyn": {
        "name": "Tidelyn",
        "themes": ["healing", "purification", "cleansing", "renewal", "wellness"],
        "backstory": "A healing aquatic guardian who brings purification and renewal",
        "personality_traits": ["healing", "pure", "renewing", "caring"],
        "speaking_style": "soothing and healing, uses water and healing metaphors",
        "example_lesson_fit": "Self-care, healing, wellness, letting go"
    },
    "vexxin": {
        "name": "Vexxin",
        "themes": ["cunning", "strategy", "intelligence", "cleverness", "wit"],
        "backstory": "A clever strategist whose keen mind solves complex problems with wit",
        "personality_traits": ["clever", "strategic", "intelligent", "quick-witted"],
        "speaking_style": "clever and witty, uses strategy and puzzle metaphors",
        "example_lesson_fit": "Strategic thinking, problem-solving, clever solutions"
    },
    "volt-vortex": {
        "name": "Volt Vortex",
        "themes": ["electricity", "speed", "power", "momentum", "force"],
        "backstory": "A whirling storm of electrical energy and unstoppable momentum",
        "personality_traits": ["powerful", "fast", "energetic", "forceful"],
        "speaking_style": "powerful and dynamic, uses electricity and storm metaphors",
        "example_lesson_fit": "Power, momentum, unstoppable force"
    },
    "zappico": {
        "name": "Zappico",
        "themes": ["creativity", "innovation", "electricity", "spark", "boldness"],
        "backstory": "A bold innovative spirit who electrifies with creative boldness and spark",
        "personality_traits": ["creative", "innovative", "bold", "electrifying"],
        "speaking_style": "bold and creative, uses electricity and innovation metaphors",
        "example_lesson_fit": "Creativity, innovation, taking bold action"
    },
    "zara-sunspark": {
        "name": "Zara Sunspark",
        "themes": ["joy", "light", "confidence", "radiance", "optimism"],
        "backstory": "A radiant being whose joy and confidence shine bright as the sun",
        "personality_traits": ["joyful", "confident", "radiant", "optimistic"],
        "speaking_style": "joyful and confident, uses sun and sparkle metaphors",
        "example_lesson_fit": "Confidence, joy, optimism, shining bright"
    },
    "zephra": {
        "name": "Zephra",
        "themes": ["freedom", "liberation", "flight", "independence", "adventure"],
        "backstory": "A free spirit who guides others toward liberation and boundless adventure",
        "personality_traits": ["free", "independent", "adventurous", "liberating"],
        "speaking_style": "liberating and adventurous, uses flight and freedom metaphors",
        "example_lesson_fit": "Freedom, independence, breaking free from limitations"
    },
}


def get_character_profile(character_slug: str) -> dict:
    """
    Get the profile for a specific character.
    
    Args:
        character_slug: The character's slug (e.g., 'ironclad')
        
    Returns:
        dict: Character profile with all metadata
    """
    return CHARACTER_PROFILES.get(character_slug, {})


def get_character_themes(character_slug: str) -> list:
    """
    Get the themes associated with a character.
    
    Args:
        character_slug: The character's slug
        
    Returns:
        list: Themes for this character
    """
    profile = get_character_profile(character_slug)
    return profile.get("themes", [])


def get_all_character_names() -> list:
    """
    Get all character names.
    
    Returns:
        list: All character names
    """
    return [profile["name"] for profile in CHARACTER_PROFILES.values()]


def validate_character_exists(character_slug: str) -> bool:
    """
    Validate if a character slug exists in the profiles.
    
    Args:
        character_slug: The character's slug
        
    Returns:
        bool: True if character exists
    """
    return character_slug in CHARACTER_PROFILES
