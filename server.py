"""Lightweight web server for the text-based Hangman game."""

import json
import os
import threading
import uuid
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import hangman

BASE_DIR = Path(__file__).resolve().parent
INDEX_FILE = BASE_DIR / "index.html"


class GameManager:
    """Manage active web game sessions in memory."""

    def __init__(self) -> None:
        self.sessions: dict[str, dict[str, object]] = {}
        self._lock = threading.Lock()

    def create_session(self) -> tuple[str, dict[str, object]]:
        """Create a new Hangman game session and return its ID and public state."""
        session_id = uuid.uuid4().hex
        state = {
            "secret_word": hangman.choose_word(),
            "guessed_letters": [],
            "incorrect_guesses": 0,
            "message": (
                "Guess the word one letter at a time. "
                f"You have {hangman.MAX_INCORRECT_GUESSES} incorrect guesses allowed."
            ),
        }
        with self._lock:
            self.sessions[session_id] = state
            return session_id, self.serialize_state(session_id, state)

    def guess(self, session_id: str, raw_guess: str) -> dict[str, object] | None:
        """Apply a letter guess to an existing session, returning updated public state."""
        with self._lock:
            state = self.sessions.get(session_id)
            if state is None:
                return None

            secret_word = str(state["secret_word"])
            guessed_letters = state["guessed_letters"]
            incorrect_guesses = int(state["incorrect_guesses"])

            won = hangman.is_word_guessed(secret_word, guessed_letters)
            lost = incorrect_guesses >= hangman.MAX_INCORRECT_GUESSES
            if not won and not lost:
                incorrect_guesses, message = hangman.apply_guess(
                    secret_word, guessed_letters, incorrect_guesses, raw_guess
                )
                state["incorrect_guesses"] = incorrect_guesses
                state["message"] = message

            return self.serialize_state(session_id, state)

    @staticmethod
    def serialize_state(session_id: str, state: dict[str, object]) -> dict[str, object]:
        """Build the JSON-safe game view sent to the browser."""
        secret_word = str(state["secret_word"])
        guessed_letters = list(state["guessed_letters"])
        incorrect_guesses = int(state["incorrect_guesses"])
        won = hangman.is_word_guessed(secret_word, guessed_letters)
        lost = incorrect_guesses >= hangman.MAX_INCORRECT_GUESSES
        game_over = won or lost

        message = str(state["message"])
        if won:
            message = f"Congratulations! You guessed the word: {secret_word}"
        elif lost:
            message = f"Game over! You ran out of guesses. The word was: {secret_word}"

        return {
            "session_id": session_id,
            "word_display": hangman.format_word_progress(secret_word, guessed_letters),
            "guessed_letters": guessed_letters,
            "incorrect_guesses": incorrect_guesses,
            "remaining_guesses": max(0, hangman.MAX_INCORRECT_GUESSES - incorrect_guesses),
            "max_incorrect_guesses": hangman.MAX_INCORRECT_GUESSES,
            "message": message,
            "game_over": game_over,
            "won": won,
        }


GAME_MANAGER = GameManager()


class HangmanHandler(BaseHTTPRequestHandler):
    """HTTP handler serving the Hangman UI and JSON API endpoints."""

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            body = INDEX_FILE.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if self.path == "/health":
            self._send_json(HTTPStatus.OK, {"status": "ok"})
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_POST(self) -> None:
        payload = self._read_json_body()
        if payload is None:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON body"})
            return

        if self.path == "/api/new":
            _, state = GAME_MANAGER.create_session()
            self._send_json(HTTPStatus.OK, state)
            return

        if self.path == "/api/guess":
            session_id = str(payload.get("session_id", ""))
            raw_guess = str(payload.get("letter", ""))
            state = GAME_MANAGER.guess(session_id, raw_guess)
            if state is None:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Session not found. Start a new game."})
                return
            self._send_json(HTTPStatus.OK, state)
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def _read_json_body(self) -> dict[str, object] | None:
        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None
        if content_length < 0:
            return None
        if content_length == 0:
            return {}
        raw = self.rfile.read(content_length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        return data if isinstance(data, dict) else None

    def _send_json(self, status: HTTPStatus, data: dict[str, object]) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        """Print concise server request logs."""
        print(f"[HangmanServer] {self.address_string()} - {format % args}")


def run_server(host: str | None = None, port: int | None = None) -> None:
    """Start the Hangman web server on the configured host and port."""
    bind_host = host or os.environ.get("HOST", "127.0.0.1")
    bind_port = port or int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer((bind_host, bind_port), HangmanHandler)
    print(f"Hangman web server running at http://localhost:{bind_port}/ (listening on {bind_host}:{bind_port})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
