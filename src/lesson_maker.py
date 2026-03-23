"""
Lesson Maker GPT - Main CLI Entry Point

Three-mode operation:
1. Mode: fix - Load existing lesson, apply fixes via OpenAI, validate
2. Mode: generate-single - Generate single lesson from topic/chapter/title
3. Mode: generate-batch - Generate 5 lessons for chapter

All modes run full validation before returning results.
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime

from src.lesson_validator import LessonValidator, validate_lesson
from src.validators.character_validator import CharacterThemeMatcher
from src.openai_client import LessonMakerClient


class LessonMaker:
    """Main lesson generation and validation orchestrator."""
    
    def __init__(self):
        self.validator = LessonValidator()
        self.character_matcher = CharacterThemeMatcher()
        self.openai_client = LessonMakerClient()
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
    
    # =========================================================================
    # MODE 1: FIX
    # =========================================================================
    
    def fix_lesson(self, lesson_path, fix_instructions):
        """
        Mode 1: Fix Mode - Apply fixes to existing lesson via OpenAI
        
        Input:
            lesson_path: path to existing lesson.json
            fix_instructions: string describing what to fix
        
        Process:
            1. Load lesson.json
            2. Send to OpenAI with fix instructions
            3. Validate fixed lesson against all 13 gates
            4. Return fixed lesson or error report
        
        Output:
            {
                "status": "APPROVED" | "FAILED" | "REVIEW_REQUIRED",
                "lesson": lesson_json (if APPROVED),
                "errors": [...] if failed,
                "output_file": "path/to/lesson.json" if approved,
                "validation_report": dict
            }
        """
        result = {
            "mode": "fix",
            "status": "FAILED",
            "lesson": None,
            "errors": [],
            "output_file": None,
            "validation_report": None
        }
        
        # 1. Load and parse lesson
        try:
            with open(lesson_path, 'r') as f:
                lesson_data = json.load(f)
        except FileNotFoundError:
            result["errors"].append(f"Lesson file not found: {lesson_path}")
            return result
        except json.JSONDecodeError:
            result["errors"].append(f"Invalid JSON in lesson file: {lesson_path}")
            return result
        
        try:
            # 2. Call OpenAI to fix lesson
            fixed_lesson = self.openai_client.fix_existing_lesson(
                existing_lesson_json=lesson_data,
                fix_instructions=fix_instructions,
                topic=None
            )
            
            # 3. Validate against all 13 gates
            validation_result = self.validator.validate_lesson(fixed_lesson)
            result["validation_report"] = validation_result
            
            if validation_result["lesson_approved"]:
                # 4. Save to output/
                output_file = self._save_lesson(fixed_lesson)
                result["status"] = "APPROVED"
                result["lesson"] = fixed_lesson
                result["output_file"] = output_file
            else:
                result["status"] = validation_result["approval_status"]
                result["errors"] = validation_result.get("all_errors", [])
        
        except Exception as e:
            result["status"] = "FAILED"
            result["errors"].append(f"OpenAI API error: {str(e)}")
        
        return result
    
    # =========================================================================
    # MODE 2: GENERATE-SINGLE
    # =========================================================================
    
    def generate_single(self, topic, chapter, lesson_title, lesson_description, 
                       difficulty_level, character_slug=None, max_retries=3):
        """
        Mode 2: Generate Single Lesson with full validation
        
        Input:
            topic: topic slug (e.g., "digital-future")
            chapter: chapter description
            lesson_title: title of lesson
            lesson_description: description of lesson
            difficulty_level: "easy" | "medium" | "hard"
            character_slug: (optional) specific character to use
            max_retries: max attempts to generate valid lesson
        
        Process:
            1. Auto-select character using theme matching
            2. Generate lesson structure (10 steps) via OpenAI
            3. Validate against all 13 gates
            4. Retry up to 3 times on validation failure
            5. Save to output/ if APPROVED
        
        Output:
            {
                "status": "APPROVED" | "FAILED",
                "lesson": lesson_json (if approved),
                "character": character_slug,
                "validation_report": dict,
                "attempts": number of generation attempts,
                "errors": [str] (if failed),
                "output_file": "path/to/lesson.json" if approved
            }
        """
        result = {
            "mode": "generate-single",
            "status": "FAILED",
            "lesson": None,
            "character": character_slug,
            "validation_report": None,
            "attempts": 0,
            "errors": [],
            "output_file": None
        }
        
        for attempt in range(1, max_retries + 1):
            result["attempts"] = attempt
            
            try:
                # 1. Auto-select character if not specified
                if not character_slug:
                    character_slug = self.character_matcher.select_best_character(
                        lesson_title, lesson_description
                    )
                result["character"] = character_slug
                
                # 2. Generate lesson via OpenAI
                lesson = self.openai_client.generate_lesson(
                    topic=topic,
                    title=lesson_title,
                    description=lesson_description,
                    difficulty=difficulty_level,
                    character=character_slug,
                    order=1
                )
                
                # 3. Validate against all 13 gates
                validation_result = self.validator.validate_lesson(lesson)
                result["validation_report"] = validation_result
                
                if validation_result["lesson_approved"]:
                    # 4. Save to output/
                    output_file = self._save_lesson(lesson)
                    result["status"] = "APPROVED"
                    result["lesson"] = lesson
                    result["output_file"] = output_file
                    return result
                else:
                    # If not approved and not last attempt, retry
                    if attempt < max_retries:
                        continue
                    else:
                        result["status"] = validation_result["approval_status"]
                        result["errors"] = validation_result.get("all_errors", [])
                        return result
            
            except json.JSONDecodeError as e:
                if attempt < max_retries:
                    continue
                result["status"] = "FAILED"
                result["errors"].append(f"Invalid JSON from OpenAI: {str(e)}")
                return result
            except Exception as e:
                if attempt < max_retries:
                    continue
                result["status"] = "FAILED"
                result["errors"].append(f"OpenAI API error: {str(e)}")
                return result
        
        result["status"] = "FAILED"
        result["errors"].append("Failed after maximum retries")
        return result
    
    # =========================================================================
    # MODE 3: GENERATE-BATCH
    # =========================================================================
    
    def generate_batch(self, topic, chapter_title, chapter_description, 
                       num_lessons=5, max_retries=3):
        """
        Mode 3: Generate Batch (multiple lessons)
        
        Input:
            topic: topic slug
            chapter_title: title of chapter
            chapter_description: description of chapter
            num_lessons: number of lessons to generate (default 5)
            max_retries: max attempts per lesson
        
        Process:
            1. Generate N lesson titles for chapter (via OpenAI)
            2. For each title: call generate_single
            3. Ensure different characters for each lesson (character variety)
            4. Save all lesson.json files to output/batch_<timestamp>/
            5. Return all lessons or partial success + error report
        
        Output:
            {
                "status": "APPROVED" | "PARTIAL" | "FAILED",
                "chapter": chapter_dict,
                "lessons": [lesson_json, ...],
                "lesson_files": [path, ...],
                "successful": int,
                "failed": int,
                "errors": [str],
                "character_variety": [character1, character2, ...],
                "output_dir": "output/batch_<timestamp>/"
            }
        """
        result = {
            "mode": "generate-batch",
            "status": "FAILED",
            "chapter": {
                "title": chapter_title,
                "description": chapter_description,
                "topic": topic
            },
            "lessons": [],
            "lesson_files": [],
            "successful": 0,
            "failed": 0,
            "errors": [],
            "character_variety": [],
            "output_dir": None
        }
        
        try:
            # 1. Generate lesson titles for this chapter
            try:
                titles_result = self.openai_client.propose_lesson_titles(
                    topic=topic,
                    chapter_description=chapter_description,
                    difficulty="medium",
                    num_lessons=num_lessons
                )
                titles = [t["title"] for t in titles_result]
            except Exception as e:
                result["errors"].append(f"Failed to generate lesson titles: {str(e)}")
                return result
            
            # Create batch output directory
            batch_dir = self._create_batch_output_dir()
            result["output_dir"] = batch_dir
            
            # 2. Generate each lesson
            used_characters = set()
            
            for i, title in enumerate(titles[:num_lessons], 1):
                try:
                    # Call generate_single
                    single_result = self.generate_single(
                        topic=topic,
                        chapter=chapter_title,
                        lesson_title=title,
                        lesson_description=chapter_description,
                        difficulty_level="medium"
                    )
                    
                    if single_result["status"] == "APPROVED":
                        lesson = single_result["lesson"]
                        character = lesson.get("lesson", {}).get("character", "unknown")
                        
                        # 3. Track character variety
                        used_characters.add(character)
                        
                        # Save to batch directory
                        batch_file = self._save_lesson_to_batch(lesson, batch_dir)
                        result["lessons"].append(lesson)
                        result["lesson_files"].append(batch_file)
                        result["successful"] += 1
                    else:
                        result["failed"] += 1
                        result["errors"].append(
                            f"Lesson '{title}': {', '.join(single_result.get('errors', ['Unknown error']))}"
                        )
                
                except Exception as e:
                    result["failed"] += 1
                    result["errors"].append(f"Lesson '{title}': {str(e)}")
            
            result["character_variety"] = list(used_characters)
            
            # Determine overall status
            if result["successful"] == num_lessons:
                result["status"] = "APPROVED"
            elif result["successful"] > 0:
                result["status"] = "PARTIAL"
            else:
                result["status"] = "FAILED"
        
        except Exception as e:
            result["status"] = "FAILED"
            result["errors"].append(f"Batch generation error: {str(e)}")
        
        return result
    
    # =========================================================================
    # HELPER METHODS
    # =========================================================================
    
    def _load_system_prompt(self) -> str:
        """Load enhanced system prompt from docs/SYSTEM-PROMPT-v2.md"""
        return self.openai_client.load_system_prompt()
    
    def _save_lesson(self, lesson: dict) -> str:
        """
        Save lesson to output/ folder with timestamp.
        
        Returns: output_file path
        """
        try:
            title = lesson.get("lesson", {}).get("title", "lesson")
            title_slug = title.lower().replace(" ", "_").replace("/", "_")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"lesson_{title_slug}_{timestamp}.json"
            file_path = self.output_dir / filename
            
            with open(file_path, 'w') as f:
                json.dump(lesson, f, indent=2)
            
            return str(file_path)
        except Exception as e:
            raise Exception(f"Failed to save lesson: {str(e)}")
    
    def _create_batch_output_dir(self) -> str:
        """Create batch output directory."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        batch_dir = self.output_dir / f"batch_{timestamp}"
        batch_dir.mkdir(exist_ok=True, parents=True)
        return str(batch_dir)
    
    def _save_lesson_to_batch(self, lesson: dict, batch_dir: str) -> str:
        """Save lesson to batch directory."""
        try:
            title = lesson.get("lesson", {}).get("title", "lesson")
            title_slug = title.lower().replace(" ", "_").replace("/", "_")
            filename = f"{title_slug}.json"
            file_path = Path(batch_dir) / filename
            
            with open(file_path, 'w') as f:
                json.dump(lesson, f, indent=2)
            
            return str(file_path)
        except Exception as e:
            raise Exception(f"Failed to save lesson to batch: {str(e)}")
    
    def validate_and_save(self, lesson_json, output_filename=None):
        """
        Validate lesson and save if approved.
        
        Returns:
            {
                "approved": bool,
                "status": "APPROVED" | "FAILED",
                "file_path": str | None,
                "validation": dict
            }
        """
        validation_report = self.validator.validate_lesson(lesson_json)
        
        result = {
            "approved": validation_report["lesson_approved"],
            "status": validation_report["approval_status"],
            "file_path": None,
            "validation": validation_report
        }
        
        # Save if approved
        if validation_report["lesson_approved"]:
            if output_filename is None:
                # Generate filename from lesson title
                title = lesson_json.get("lesson", {}).get("title", "lesson")
                title_slug = title.lower().replace(" ", "-")
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_filename = f"{title_slug}_{timestamp}.json"
            
            file_path = self.output_dir / output_filename
            with open(file_path, 'w') as f:
                json.dump(lesson_json, f, indent=2)
            
            result["file_path"] = str(file_path)
        
        return result
    
    def get_approval_status(self, lesson_json):
        """Get approval status without saving."""
        validation = self.validator.validate_lesson(lesson_json)
        return validation["approval_status"]


# =========================================================================
# CLI ENTRY POINT
# =========================================================================

def main():
    """CLI entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Lesson Maker GPT - Generate and validate lessons"
    )
    
    subparsers = parser.add_subparsers(dest="mode", help="Operation mode")
    
    # Mode 1: Fix
    fix_parser = subparsers.add_parser("fix", help="Fix existing lesson")
    fix_parser.add_argument("lesson_path", help="Path to lesson.json")
    fix_parser.add_argument("--instructions", required=True, help="Fix instructions")
    
    # Mode 2: Generate Single
    single_parser = subparsers.add_parser("generate-single", help="Generate single lesson")
    single_parser.add_argument("--topic", required=True, help="Topic slug")
    single_parser.add_argument("--chapter", required=True, help="Chapter name")
    single_parser.add_argument("--title", required=True, help="Lesson title")
    single_parser.add_argument("--description", required=True, help="Lesson description")
    single_parser.add_argument("--difficulty", required=True, 
                              choices=["easy", "medium", "hard"])
    single_parser.add_argument("--character", help="Character slug (optional)")
    
    # Mode 3: Generate Batch
    batch_parser = subparsers.add_parser("generate-batch", help="Generate 5 lessons")
    batch_parser.add_argument("--topic", required=True, help="Topic slug")
    batch_parser.add_argument("--chapter", required=True, help="Chapter name")
    batch_parser.add_argument("--description", required=True, help="Chapter description")
    batch_parser.add_argument("--count", type=int, default=5, help="Number of lessons")
    
    args = parser.parse_args()
    
    maker = LessonMaker()
    
    if args.mode == "fix":
        result = maker.fix_lesson(args.lesson_path, args.instructions)
    elif args.mode == "generate-single":
        result = maker.generate_single(
            topic=args.topic,
            chapter=args.chapter,
            lesson_title=args.title,
            lesson_description=args.description,
            difficulty_level=args.difficulty,
            character_slug=args.character
        )
    elif args.mode == "generate-batch":
        result = maker.generate_batch(
            topic=args.topic,
            chapter_title=args.chapter,
            chapter_description=args.description,
            num_lessons=args.count
        )
    else:
        parser.print_help()
        sys.exit(1)
    
    # Output result as JSON
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
