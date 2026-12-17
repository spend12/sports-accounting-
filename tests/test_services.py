import os
import pytest
from app.database import DatabaseManager
from app.services import WorkoutService
from app.validators import ValidationError


@pytest.fixture
def service(tmp_path):
    db_path = str(tmp_path / "test_workout.db")
    db = DatabaseManager(db_path)
    return WorkoutService(db)


def test_add_and_get_exercise(service):
    service.add_exercise("Жим лежа", "Грудь")
    exercises = service.get_exercises()
    assert len(exercises) == 1
    assert exercises[0].name == "Жим лежа"


def test_add_duplicate_exercise(service):
    service.add_exercise("Присед", "Ноги")
    with pytest.raises(ValidationError):
        service.add_exercise("Присед", "Ноги")


def test_search_exercise(service):
    service.add_exercise("Жим лежа", "Грудь")
    service.add_exercise("Присед", "Ноги")
    found = service.get_exercises(search="жим")
    assert len(found) == 1
    assert found[0].name == "Жим лежа"


def test_delete_exercise(service):
    ex_id = service.add_exercise("Тяга", "Спина")
    service.delete_exercise(ex_id)
    assert service.get_exercises() == []


def test_add_and_get_workout(service):
    service.add_workout("2026-12-01", 60, "Легкая тренировка")
    workouts = service.get_workouts()
    assert len(workouts) == 1
    assert workouts[0].duration_minutes == 60


def test_workouts_sorted_desc(service):
    service.add_workout("2026-12-01", 60)
    service.add_workout("2026-12-03", 45)
    workouts = service.get_workouts(sort_desc=True)
    assert workouts[0].date == "2026-12-03"


def test_add_result_and_tonnage(service):
    w_id = service.add_workout("2026-12-01", 60)
    ex_id = service.add_exercise("Жим лежа", "Грудь")
    service.add_result(w_id, ex_id, 50.0, 10, 3)
    data = service.get_exercise_dynamics(ex_id)
    assert data["total_sessions"] == 1
    assert data["records"][0]["tonnage"] == 1500.0


def test_dynamics_progress(service):
    ex_id = service.add_exercise("Жим лежа", "Грудь")
    w1 = service.add_workout("2026-12-01", 60)
    w2 = service.add_workout("2026-12-10", 60)
    service.add_result(w1, ex_id, 50.0, 10, 3)
    service.add_result(w2, ex_id, 55.0, 10, 3)
    data = service.get_exercise_dynamics(ex_id)
    assert data["first_weight"] == 50.0
    assert data["last_weight"] == 55.0
    assert data["weight_diff"] == 5.0
    assert data["max_weight"] == 55.0


def test_cascade_delete_workout(service):
    w_id = service.add_workout("2026-12-01", 60)
    ex_id = service.add_exercise("Присед", "Ноги")
    service.add_result(w_id, ex_id, 100.0, 5, 3)
    service.delete_workout(w_id)
    data = service.get_exercise_dynamics(ex_id)
    assert data["total_sessions"] == 0