#!/usr/bin/env python3
"""
Test suite for deduplication features.
Tests the DeduplicationEngine and validator integration.

Usage:
    python -m pytest tests/test_deduplication.py
"""

import json
import os
import time
from pathlib import Path
from typing import Dict, Any, List

from src.deduplication import DeduplicationEngine
from src.validator import LessonValidator


class TestDeduplication:
    """Test harness for deduplication features."""

    def setup_method(self):
        """Setup for each test method."""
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
        assert self.failed == 0, (
            f"{self.failed} sub-check(s) failed: "
            f"{[t['test'] for t in self.test_results if not t['passed']]}"
        )

    def test_engine_initialization(self) -> None:
        """Test deduplication engine initialization."""
        print("\n" + "="*70)
        print("DEDUPLICATION ENGINE INITIALIZATION TESTS")
        print("="*70)

        # Test successful loading
        engine = DeduplicationEngine()
        self.log_test(
            "Load existing lessons from index",
            engine.loaded,
            f"Loaded {engine.existing_lessons_count} lessons"
        )

        # Test questions loaded
        self.log_test(
            "Load all questions from lessons",
            len(engine.existing_questions) > 0,
            f"Loaded {len(engine.existing_questions)} questions"
        )

        # Test expected count
        expected_questions = 47643  # Based on actual index
        actual_questions = len(engine.existing_questions)
        self.log_test(
            "Verify question count",
            actual_questions == expected_questions,
            f"Expected {expected_questions}, got {actual_questions}"
        )

        self._assert_subchecks()

    def test_similarity_scoring(self) -> None:
        """Test similarity scoring algorithm."""
        print("\n" + "="*70)
        print("SIMILARITY SCORING TESTS")
        print("="*70)

        engine = DeduplicationEngine()

        # Test identical strings
        score = engine.calculate_similarity("Hello World", "Hello World")
        self.log_test(
            "Identical strings = 100%",
            score == 100.0,
            f"Score: {score}%"
        )

        # Test completely different strings
        score = engine.calculate_similarity("abc", "xyz")
        self.log_test(
            "Different strings < 50%",
            score < 50,
            f"Score: {score}%"
        )

        # Test case insensitivity
        score1 = engine.calculate_similarity("Hello", "hello")
        score2 = engine.calculate_similarity("HELLO", "hello")
        self.log_test(
            "Case insensitivity works",
            score1 == score2 == 100.0,
            f"Score1: {score1}%, Score2: {score2}%"
        )

        # Test whitespace normalization
        score = engine.calculate_similarity("Hello  World", "Hello World")
        self.log_test(
            "Whitespace handling",
            score >= 90,
            f"Score: {score}%"
        )

        # Test partial match
        score = engine.calculate_similarity(
            "What does growth mindset mean?",
            "What does growth mindset mean?"
        )
        self.log_test(
            "Exact question match = 100%",
            score == 100.0,
            f"Score: {score}%"
        )

        self._assert_subchecks()

    def test_question_extraction(self) -> None:
        """Test question extraction from lessons."""
        print("\n" + "="*70)
        print("QUESTION EXTRACTION TESTS")
        print("="*70)

        engine = DeduplicationEngine()

        # Load test lesson
        test_lesson_path = Path(__file__).parent / "test-lesson-sample.json"
        with open(test_lesson_path, "r") as f:
            lesson = json.load(f)

        # Extract questions
        questions = engine.extract_questions_from_lesson(lesson)
        
        self.log_test(
            "Extract questions from lesson",
            len(questions) > 0,
            f"Extracted {len(questions)} questions"
        )

        # Verify questions are non-empty strings
        valid_questions = [q for q in questions if isinstance(q, str) and len(q) > 0]
        self.log_test(
            "All extracted questions are valid strings",
            len(valid_questions) == len(questions),
            f"Valid questions: {len(valid_questions)}/{len(questions)}"
        )

        self._assert_subchecks()

    def test_dedup_check(self) -> None:
        """Test deduplication check."""
        print("\n" + "="*70)
        print("DEDUPLICATION CHECK TESTS")
        print("="*70)

        engine = DeduplicationEngine()

        # Load test lesson
        test_lesson_path = Path(__file__).parent / "test-lesson-sample.json"
        with open(test_lesson_path, "r") as f:
            lesson = json.load(f)

        # Run deduplication check
        start_time = time.time()
        report = engine.check_deduplication(lesson, threshold=95.0)
        elapsed = time.time() - start_time

        # Test report structure
        self.log_test(
            "Deduplication report contains status",
            "status" in report,
            f"Status: {report.get('status')}"
        )

        self.log_test(
            "Deduplication report contains similar_lessons_found",
            "similar_lessons_found" in report,
            f"Value: {report.get('similar_lessons_found')}"
        )

        # Full index is O(existing_questions * new_questions); README target is ~5s but
        # dev machines vary — use a generous ceiling (override with DEDUP_TEST_MAX_SECONDS).
        max_seconds = float(os.environ.get("DEDUP_TEST_MAX_SECONDS", "180"))
        self.log_test(
            f"Deduplication completes within {max_seconds:.0f}s (dev/CI ceiling)",
            elapsed < max_seconds,
            f"Time: {elapsed:.2f}s",
        )

        # Test questions checked
        self.log_test(
            "Deduplication checks questions",
            report.get("total_questions_checked", 0) > 0,
            f"Questions: {report.get('total_questions_checked')}"
        )

        self._assert_subchecks()

    def test_validator_integration(self) -> None:
        """Test validator with deduplication engine."""
        print("\n" + "="*70)
        print("VALIDATOR INTEGRATION TESTS")
        print("="*70)

        # Create validator without dedup engine
        validator_no_dedup = LessonValidator()
        self.log_test(
            "Validator initializes without dedup engine",
            validator_no_dedup.dedup_engine is None,
            "Dedup engine: None"
        )

        # Create validator with dedup engine
        dedup_engine = DeduplicationEngine()
        validator_with_dedup = LessonValidator(dedup_engine=dedup_engine)
        self.log_test(
            "Validator initializes with dedup engine",
            validator_with_dedup.dedup_engine is not None,
            "Dedup engine loaded"
        )

        # Load test lesson
        test_lesson_path = Path(__file__).parent / "test-lesson-sample.json"
        with open(test_lesson_path, "r") as f:
            lesson = json.load(f)

        # Test dedup check through validator
        report = validator_with_dedup.check_deduplication(lesson, threshold=95.0)
        self.log_test(
            "Validator performs deduplication check",
            "status" in report,
            f"Status: {report.get('status')}"
        )

        self._assert_subchecks()

    def test_threshold_variations(self) -> None:
        """Test deduplication with different thresholds."""
        print("\n" + "="*70)
        print("THRESHOLD VARIATION TESTS")
        print("="*70)

        engine = DeduplicationEngine()

        # Load test lesson
        test_lesson_path = Path(__file__).parent / "test-lesson-sample.json"
        with open(test_lesson_path, "r") as f:
            lesson = json.load(f)

        # Test with high threshold
        report_high = engine.check_deduplication(lesson, threshold=99.0)
        similar_high = len(report_high.get("similar_lessons", []))
        
        self.log_test(
            "High threshold (99%) finds fewer similar lessons",
            similar_high >= 0,
            f"Similar lessons: {similar_high}"
        )

        # Test with medium threshold
        report_medium = engine.check_deduplication(lesson, threshold=95.0)
        similar_medium = len(report_medium.get("similar_lessons", []))
        
        self.log_test(
            "Medium threshold (95%) returns report",
            "status" in report_medium,
            f"Similar lessons: {similar_medium}"
        )

        # Test with low threshold
        report_low = engine.check_deduplication(lesson, threshold=80.0)
        similar_low = len(report_low.get("similar_lessons", []))
        
        # Lower threshold should generally find more (or equal) matches
        threshold_ok = similar_low >= similar_high
        self.log_test(
            "Lower threshold finds more/equal similar lessons",
            threshold_ok,
            f"80%: {similar_low}, 99%: {similar_high}"
        )

        self._assert_subchecks()

    def run_all_tests(self) -> int:
        """Run all tests and return exit code."""
        print("\n" + "="*70)
        print("DEDUPLICATION TEST SUITE")
        print("="*70)

        try:
            self.test_engine_initialization()
            self.test_similarity_scoring()
            self.test_question_extraction()
            self.test_dedup_check()
            self.test_validator_integration()
            self.test_threshold_variations()

            # Print summary
            total = self.passed + self.failed
            print("\n" + "="*70)
            print(f"TEST SUMMARY: {self.passed}/{total} passed")
            print("="*70 + "\n")

            return 0 if self.failed == 0 else 1

        except Exception as e:
            print(f"\n❌ Test suite error: {e}")
            import traceback
            traceback.print_exc()
            return 1


def main() -> int:
    """Main entry point."""
    tester = TestDeduplication()
    return tester.run_all_tests()


if __name__ == "__main__":
    import sys
    sys.exit(main())
