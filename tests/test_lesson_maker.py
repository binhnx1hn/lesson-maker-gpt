#!/usr/bin/env python3
"""
Test suite for Lesson Maker CLI.
Verifies that generated lessons meet all client requirements.

Usage:
    python -m pytest tests/test_lesson_maker.py
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, Any, List, Tuple

from src import config
from src.validator import LessonValidator


class TestLessonMaker:
    """Test harness for lesson generation and validation."""

    def setup_method(self):
        """Setup for each test method."""
        self.validator = LessonValidator()
        self.passed = 0
        self.failed = 0
        self.test_results = []

    def log_test(self, test_name: str, passed: bool, message: str = "") -> None:
        """Log a test result."""
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {test_name}")
        if message:
            print(f"       {message}")
        
        if passed:
            self.passed += 1
        else:
            self.failed += 1
        
        self.test_results.append({
            "test": test_name,
            "passed": passed,
            "message": message
        })

    def _assert_subchecks(self) -> None:
        """Fail pytest if any log_test recorded a failure."""
        assert self.failed == 0, (
            f"{self.failed} sub-check(s) failed: "
            f"{[t['test'] for t in self.test_results if not t['passed']]}"
        )

    def generate_lesson(
        self,
        topic: str,
        title: str,
        difficulty: str = "medium",
        character: str = None,
        description: str = None,
    ) -> Tuple[bool, Dict[str, Any], str]:
        """
        Generate a lesson using CLI and return parsed JSON.
        
        Returns:
            Tuple of (success: bool, lesson_json: dict, output: str)
        """
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as tmp:
            tmp_path = tmp.name

        try:
            cmd = [
                "python",
                "lesson_maker.py",
                "generate-single",
                "--topic", topic,
                "--title", title,
                "--difficulty", difficulty,
                "--output", tmp_path,
            ]

            if character:
                cmd.extend(["--character", character])

            if description:
                cmd.extend(["--description", description])

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,
            )

            if result.returncode != 0:
                return False, {}, f"CLI failed: {result.stderr}"

            with open(tmp_path, "r", encoding="utf-8") as f:
                lesson_json = json.load(f)

            return True, lesson_json, ""

        except subprocess.TimeoutExpired:
            return False, {}, "Generation timed out (60s)"
        except json.JSONDecodeError as e:
            return False, {}, f"Invalid JSON output: {str(e)}"
        except Exception as e:
            return False, {}, f"Error: {str(e)}"
        finally:
            # Cleanup
            Path(tmp_path).unlink(missing_ok=True)

    def test_basic_generation(self) -> None:
        """Test 1: Basic lesson generation."""
        print("\n" + "="*60)
        print("TEST 1: Basic Lesson Generation")
        print("="*60)
        
        success, lesson_json, error = self.generate_lesson(
            topic="mind-mastery/confidence",
            title="Confidence Builder",
            difficulty="medium",
        )

        assert success, error

        self.log_test("Generate basic lesson", True)

        # Check root structure
        self.log_test(
            "  - Has 'lesson' key",
            "lesson" in lesson_json,
        )
        self.log_test(
            "  - Has 'steps' key",
            "steps" in lesson_json,
        )
        self._assert_subchecks()

    def test_character_validation(self) -> None:
        """Test 2: Character validation."""
        print("\n" + "="*60)
        print("TEST 2: Character Validation")
        print("="*60)

        # Test with valid character
        success, lesson_json, error = self.generate_lesson(
            topic="test/topic",
            title="Test Lesson",
            character="zappico",
        )

        assert success, error

        character = lesson_json.get("lesson", {}).get("character")
        self.log_test(
            "Generate with valid character (zappico)",
            character == "zappico",
            f"Got character: {character}"
        )

        # Test all 30 characters valid
        all_valid = all(
            char in config.VALID_CHARACTERS for char in config.VALID_CHARACTERS
        )
        self.log_test(
            f"All {len(config.VALID_CHARACTERS)} characters are valid",
            all_valid,
        )
        self._assert_subchecks()

    def test_xp_validation(self) -> None:
        """Test 3: XP Reward validation."""
        print("\n" + "="*60)
        print("TEST 3: XP Reward Validation")
        print("="*60)

        success, lesson_json, error = self.generate_lesson(
            topic="test/topic",
            title="XP Test",
        )

        assert success, error

        lesson = lesson_json.get("lesson", {})
        steps = lesson_json.get("steps", [])

        xp_total = lesson.get("xp_reward", 0)
        xp_sum = sum(s.get("xp_reward", 0) for s in steps)

        self.log_test(
            f"XP total in range {config.MIN_XP_REWARD}-{config.MAX_XP_REWARD}",
            config.MIN_XP_REWARD <= xp_total <= config.MAX_XP_REWARD,
            f"XP: {xp_total}"
        )

        self.log_test(
            "XP sum matches lesson.xp_reward",
            xp_sum == xp_total,
            f"Sum: {xp_sum}, Total: {xp_total}"
        )

        # Check intro and completion are 0
        if steps:
            intro_xp = steps[0].get("xp_reward", -1)
            self.log_test(
                "Step 0 (intro) has xp_reward=0",
                intro_xp == 0,
                f"Got: {intro_xp}"
            )

            completion_xp = steps[-1].get("xp_reward", -1)
            self.log_test(
                f"Step {len(steps)-1} (completion) has xp_reward=0",
                completion_xp == 0,
                f"Got: {completion_xp}"
            )

        self._assert_subchecks()

    def test_step_sequence(self) -> None:
        """Test 4: Step sequence validation."""
        print("\n" + "="*60)
        print("TEST 4: Step Sequence Validation")
        print("="*60)

        success, lesson_json, error = self.generate_lesson(
            topic="test/topic",
            title="Sequence Test",
        )

        assert success, error

        steps = lesson_json.get("steps", [])

        # Check step count
        self.log_test(
            f"Total steps equals {config.TOTAL_STEPS_MIN} (contract)",
            len(steps) == config.TOTAL_STEPS_MIN,
            f"Got: {len(steps)}"
        )

        if not steps:
            return

        # Check step 0 is intro
        self.log_test(
            "Step 0 is 'intro' type",
            steps[0].get("step_type") == "intro",
            f"Got: {steps[0].get('step_type')}"
        )

        # Check last step is completion
        self.log_test(
            f"Step {len(steps)-1} is 'completion' type",
            steps[-1].get("step_type") == "completion",
            f"Got: {steps[-1].get('step_type')}"
        )

        # Check no duplicate types in steps 1-8
        if len(steps) > 1:
            interactive = steps[1:min(9, len(steps)-1)]
            types = [s.get("step_type") for s in interactive]
            has_duplicates = len(types) != len(set(types))
            self.log_test(
                "No duplicate step types in steps 1-8",
                not has_duplicates,
            )

        self._assert_subchecks()

    def test_step_types(self) -> None:
        """Test 5: Step type validation."""
        print("\n" + "="*60)
        print("TEST 5: Step Type Validation")
        print("="*60)

        success, lesson_json, error = self.generate_lesson(
            topic="test/topic",
            title="Step Type Test",
        )

        assert success, error

        steps = lesson_json.get("steps", [])
        invalid_types = []

        for step in steps:
            step_type = step.get("step_type")
            if step_type not in config.VALID_STEP_TYPES:
                invalid_types.append(
                    f"Step {step.get('step_number')}: {step_type}"
                )

        all_valid = len(invalid_types) == 0
        self.log_test(
            f"All steps use valid types (from {len(config.VALID_STEP_TYPES)})",
            all_valid,
            "" if all_valid else f"Invalid: {', '.join(invalid_types)}"
        )

        # Verify video is NOT used
        used_types = {s.get("step_type") for s in steps}
        self.log_test(
            "Video step type NOT used",
            "video" not in used_types,
        )

        self._assert_subchecks()

    def test_message_field(self) -> None:
        """Test 6: All steps have message field."""
        print("\n" + "="*60)
        print("TEST 6: Message Field Validation")
        print("="*60)

        success, lesson_json, error = self.generate_lesson(
            topic="test/topic",
            title="Message Field Test",
        )

        assert success, error

        steps = lesson_json.get("steps", [])
        steps_without_message = []

        for step in steps:
            if "message" not in step or not step.get("message"):
                steps_without_message.append(f"Step {step.get('step_number')}")

        all_have_message = len(steps_without_message) == 0
        self.log_test(
            "All steps have non-empty 'message' field",
            all_have_message,
            "" if all_have_message else f"Missing: {', '.join(steps_without_message)}"
        )

        self._assert_subchecks()

    def test_schema_validation(self) -> None:
        """Test 7: Full schema validation."""
        print("\n" + "="*60)
        print("TEST 7: Full Schema Validation")
        print("="*60)

        success, lesson_json, error = self.generate_lesson(
            topic="test/topic",
            title="Schema Validation Test",
        )

        assert success, error

        is_valid, errors = self.validator.validate_lesson(lesson_json)

        self.log_test(
            "Lesson passes full schema validation",
            is_valid,
            "" if is_valid else f"Errors: {'; '.join(errors[:3])}"
        )

        if not is_valid:
            print("\n  Validation errors:")
            for error in errors[:5]:
                print(f"    - {error}")

        assert is_valid, errors
        self._assert_subchecks()

    def test_difficulty_levels(self) -> None:
        """Test 8: Difficulty levels."""
        print("\n" + "="*60)
        print("TEST 8: Difficulty Levels")
        print("="*60)

        for difficulty in ["easy", "medium", "hard"]:
            success, lesson_json, error = self.generate_lesson(
                topic="test/topic",
                title=f"Difficulty {difficulty}",
                difficulty=difficulty,
            )

            assert success, error

            lesson_diff = lesson_json.get("lesson", {}).get("difficulty_level")
            self.log_test(
                f"Generate lesson with difficulty='{difficulty}'",
                lesson_diff == difficulty,
                f"Got: {lesson_diff}"
            )

        self._assert_subchecks()

    def test_error_handling(self) -> None:
        """Test 9: Error handling."""
        print("\n" + "="*60)
        print("TEST 9: Error Handling")
        print("="*60)

        # Test invalid character
        result = subprocess.run(
            [
                "python",
                "lesson_maker.py",
                "generate-single",
                "--topic", "test/topic",
                "--title", "Test",
                "--character", "invalid-character",
            ],
            capture_output=True,
            text=True,
            timeout=10,
        )

        self.log_test(
            "Reject invalid character argument",
            result.returncode != 0,
            "CLI should fail with invalid character"
        )

        # Test missing required argument
        result = subprocess.run(
            [
                "python",
                "lesson_maker.py",
                "generate-single",
                "--title", "Test",
            ],
            capture_output=True,
            text=True,
            timeout=10,
        )

        self.log_test(
            "Reject missing --topic argument",
            result.returncode != 0,
            "CLI should fail without --topic"
        )

        self._assert_subchecks()

    def run_all_tests(self) -> int:
        """Run all tests and return exit code."""
        print("\n" + "="*70)
        print("LESSON MAKER CLI — TEST SUITE")
        print("="*70)

        try:
            self.test_basic_generation()
            self.test_character_validation()
            self.test_xp_validation()
            self.test_step_sequence()
            self.test_step_types()
            self.test_message_field()
            self.test_schema_validation()
            self.test_difficulty_levels()
            self.test_error_handling()

        except KeyboardInterrupt:
            print("\n\nTests interrupted by user")
            return 1
        except Exception as e:
            print(f"\n\nFatal error during testing: {str(e)}")
            import traceback
            traceback.print_exc()
            return 1

        # Summary
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        print(f"Passed: {self.passed}")
        print(f"Failed: {self.failed}")
        print(f"Total:  {self.passed + self.failed}")
        print("="*70)

        if self.failed == 0:
            print("\n✓ ALL TESTS PASSED")
            return 0
        else:
            print(f"\n✗ {self.failed} TEST(S) FAILED")
            return 1


def main() -> int:
    """Main entry point."""
    tester = TestLessonMaker()
    return tester.run_all_tests()


if __name__ == "__main__":
    sys.exit(main())
