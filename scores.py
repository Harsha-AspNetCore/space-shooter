"""Saving and loading the high score, in a small JSON file."""

import json
from pathlib import Path

HIGH_SCORE_FILE = Path(__file__).parent / "highscore.json"


def load_high_score() -> int:
    """Returns the saved high score, or 0 before the first game ends."""
    if not HIGH_SCORE_FILE.exists():
        return 0
    data = json.loads(HIGH_SCORE_FILE.read_text(encoding="utf-8"))
    return data["high_score"]


def save_high_score(score: int) -> None:
    """Saves a new high score."""
    data = {"high_score": score}
    HIGH_SCORE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
