"""Simple text-based Hangman game."""

import random

WORDS = ["python", "planet", "guitar", "castle", "bridge"]
MAX_INCORRECT_GUESSES = 6


def choose_word(words: list[str] = WORDS) -> str:
    """Return a randomly selected word from the predefined list."""
    return random.choice(words)


def format_word_progress(secret_word: str, guessed_letters: list[str]) -> str:
    """Return the secret word with unguessed letters masked as underscores."""
    display_chars = []
    for letter in secret_word:
        if letter in guessed_letters:
            display_chars.append(letter)
        else:
            display_chars.append("_")
    return " ".join(display_chars)


def is_word_guessed(secret_word: str, guessed_letters: list[str]) -> bool:
    """Return True when every letter in secret_word has been guessed."""
    for letter in secret_word:
        if letter not in guessed_letters:
            return False
    return True


def apply_guess(
    secret_word: str,
    guessed_letters: list[str],
    incorrect_guesses: int,
    raw_guess: str,
) -> tuple[int, str]:
    """Validate and apply a single-letter guess, returning updated incorrect count and message."""
    guess = raw_guess.strip().lower()

    if len(guess) != 1 or not guess.isalpha():
        return incorrect_guesses, "Please enter a single alphabetical letter."

    if guess in guessed_letters:
        return incorrect_guesses, f"You already guessed '{guess}'. Try a different letter."

    guessed_letters.append(guess)

    if guess in secret_word:
        return incorrect_guesses, f"Good guess! '{guess}' is in the word."

    return incorrect_guesses + 1, f"Sorry, '{guess}' is not in the word."


def play_game() -> None:
    """Run one console session of the Hangman game."""
    secret_word = choose_word()
    guessed_letters: list[str] = []
    incorrect_guesses = 0

    print("Welcome to Hangman!")
    print(f"Guess the word one letter at a time. You have {MAX_INCORRECT_GUESSES} incorrect guesses allowed.")

    while incorrect_guesses < MAX_INCORRECT_GUESSES and not is_word_guessed(secret_word, guessed_letters):
        print("\nWord:", format_word_progress(secret_word, guessed_letters))
        print(f"Guessed letters: {', '.join(guessed_letters) if guessed_letters else 'None'}")
        print(f"Incorrect guesses remaining: {MAX_INCORRECT_GUESSES - incorrect_guesses}")

        try:
            raw_guess = input("Enter a letter: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGame exited.")
            return

        incorrect_guesses, message = apply_guess(
            secret_word, guessed_letters, incorrect_guesses, raw_guess
        )
        print(message)

    if is_word_guessed(secret_word, guessed_letters):
        print(f"\nCongratulations! You guessed the word: {secret_word}")
    else:
        print(f"\nGame over! You ran out of guesses. The word was: {secret_word}")


if __name__ == "__main__":
    play_game()
