from django.urls import reverse
from unittest.mock import patch


def test_line_exercise_hides_answer(client):
    response = client.get(reverse("line-exercise"))

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["code"], str)
    assert data["code"].strip()
    assert "correct_line" not in data
    assert "explanation" not in data
    assert "hint" not in data



def test_line_exercise_returns_404_for_unknown_id(client):
    response = client.get(
        reverse("line-exercise"),
        {"exercise_id": "not-existing-exercise"},
    )

    assert response.status_code == 404



def test_line_answer_rejects_zero_line(client):
    with patch("analyzer.views.evaluate_line_explanation") as evaluate:
        response = client.post(
            reverse("line-exercise-answer"),
            data={
                "exercise_id": "missing-email",
                "selected_line": 0,
                "explanation": "Lug‘atda email kaliti mavjud emas.",
                "language": "uz",
            },
            content_type="application/json",
        )

    assert response.status_code == 400
    assert "selected_line" in response.json()
    evaluate.assert_not_called()



def test_correct_line_can_have_incorrect_explanation(client):
    ai_result = {
        "verdict": "incorrect",
        "feedback": "Xato internetga bog‘liq emas.",
    }

    with patch(
        "analyzer.views.evaluate_line_explanation",
        return_value=ai_result,
    ) as evaluate:
        response = client.post(
            reverse("line-exercise-answer"),
            data={
                "exercise_id": "missing-email",
                "selected_line": 2,
                "explanation": "Internet ishlamayapti.",
                "language": "uz",
            },
            content_type="application/json",
        )

    assert response.status_code == 200

    data = response.json()

    assert data["correct"] is True
    assert data["evaluation"]["verdict"] == "incorrect"
    assert data["evaluation_status"] == "completed"
    evaluate.assert_called_once()



def test_line_answer_still_works_when_ai_is_unavailable(client):
    with patch(
        "analyzer.views.evaluate_line_explanation",
        side_effect=ValueError("Invalid AI response"),
    ):
        response = client.post(
            reverse("line-exercise-answer"),
            data={
                "exercise_id": "missing-email",
                "selected_line": 2,
                "explanation": "Lug‘atda email kaliti mavjud emas.",
                "language": "uz",
            },
            content_type="application/json",
        )

    assert response.status_code == 200

    data = response.json()

    assert data["correct"] is True
    assert data["evaluation"] is None
    assert data["evaluation_status"] == "unavailable"
