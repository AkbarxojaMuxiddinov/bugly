import json
from pathlib import Path


EXERCISES_FILE = (
    Path(__file__).resolve().parent.parent
    / "exercises"
    / "line_errors.json"
)

def load_line_exercises():
    with EXERCISES_FILE.open(encoding="utf-8") as file:
        return json.load(file)


def get_line_exercise(exercise_id):
    exercises = load_line_exercises()

    for exercise in exercises:
        if exercise["id"] == exercise_id:
            return exercise

    return None
