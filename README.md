# Text-Based Hangman Game (CLI & Web)

A lightweight Python Hangman game where players guess a secret word one letter at a time with up to **6 incorrect guesses**. It includes both a console version and a zero-dependency web interface powered by Python's standard library `http.server`.

## Features

- Predefined list of 5 words (`python`, `planet`, `guitar`, `castle`, `bridge`) — no external files or APIs required
- Maximum of 6 incorrect guesses per round
- Input validation for single alphabetical letters and repeated guesses
- Shared game logic across both the CLI and web server
- Built-in unit test suite using `unittest`

## Project Structure

- `hangman.py` — Core game rules (`choose_word`, `format_word_progress`, `is_word_guessed`, `apply_guess`) and console game (`play_game`)
- `server.py` — Lightweight `ThreadingHTTPServer` web backend (`/` UI, `POST /api/new`, `POST /api/guess`, `GET /health`)
- `index.html` — Minimal dark-themed text interface for playing in the browser
- `test_hangman.py` — Unit tests for CLI game flow, session state, and request validation

## Requirements

- Python 3.10+ (no third-party packages required)

## Usage

### 1. Run the Console Game

```bash
python hangman.py
```

### 2. Run the Web Server

```bash
python server.py
```

Then open [http://localhost:8000/](http://localhost:8000/) in your browser.

To bind to a custom host or port (for example, when hosting on a server or container):

```bash
# PowerShell
$env:HOST = "0.0.0.0"
$env:PORT = "8000"
python server.py
```

```bash
# Linux / macOS
HOST=0.0.0.0 PORT=8000 python server.py
```

### 3. Run Tests

```bash
python -m unittest -v test_hangman.py
```
