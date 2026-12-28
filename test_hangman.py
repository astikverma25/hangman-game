"""Tests for the text-based Hangman game and web server."""

import io
import unittest
from unittest.mock import patch

import hangman
import server


class TestHangman(unittest.TestCase):
    def test_predefined_words_count(self) -> None:
        self.assertEqual(len(hangman.WORDS), 5)

    def test_format_word_progress(self) -> None:
        self.assertEqual(hangman.format_word_progress("python", []), "_ _ _ _ _ _")
        self.assertEqual(hangman.format_word_progress("python", ["p", "o"]), "p _ _ _ o _")

    def test_win_game_flow(self) -> None:
        inputs = ["p", "P", "1", "ab", "x", "y", "t", "h", "o", "n"]
        with patch("hangman.choose_word", return_value="python"), \
             patch("builtins.input", side_effect=inputs), \
             patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
            hangman.play_game()

        output = mock_stdout.getvalue()
        self.assertIn("Please enter a single alphabetical letter.", output)
        self.assertIn("You already guessed 'p'.", output)
        self.assertIn("Congratulations! You guessed the word: python", output)

    def test_lose_after_six_incorrect_guesses(self) -> None:
        inputs = ["a", "b", "c", "d", "e", "f"]
        with patch("hangman.choose_word", return_value="python"), \
             patch("builtins.input", side_effect=inputs), \
             patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
            hangman.play_game()

        output = mock_stdout.getvalue()
        self.assertIn("Game over! You ran out of guesses. The word was: python", output)

    def test_web_game_manager_win_and_lose(self) -> None:
        manager = server.GameManager()
        with patch("hangman.choose_word", return_value="castle"):
            session_id, initial = manager.create_session()

        self.assertEqual(initial["word_display"], "_ _ _ _ _ _")
        self.assertEqual(initial["remaining_guesses"], 6)
        self.assertFalse(initial["game_over"])

        for ch in ["c", "a", "s", "t", "l", "e"]:
            state = manager.guess(session_id, ch)

        self.assertTrue(state["game_over"])
        self.assertTrue(state["won"])
        self.assertEqual(state["word_display"], "c a s t l e")

        with patch("hangman.choose_word", return_value="bridge"):
            lose_id, _ = manager.create_session()

        for ch in ["a", "c", "f", "h", "j", "k"]:
            lose_state = manager.guess(lose_id, ch)

        self.assertTrue(lose_state["game_over"])
        self.assertFalse(lose_state["won"])
        self.assertEqual(lose_state["remaining_guesses"], 0)
        self.assertIn("bridge", lose_state["message"])

    def test_web_game_manager_missing_session(self) -> None:
        manager = server.GameManager()
        self.assertIsNone(manager.guess("nonexistent", "a"))

    def test_handler_read_json_body_validation(self) -> None:
        handler = server.HangmanHandler.__new__(server.HangmanHandler)
        handler.headers = {"Content-Length": "abc"}
        handler.rfile = io.BytesIO(b"")
        self.assertIsNone(handler._read_json_body())

        handler.headers = {"Content-Length": "-5"}
        self.assertIsNone(handler._read_json_body())

        handler.headers = {"Content-Length": "14"}
        handler.rfile = io.BytesIO(b'{"letter":"a"}')
        self.assertEqual(handler._read_json_body(), {"letter": "a"})


if __name__ == "__main__":
    unittest.main()
