import sqlite3
from typing import List, Dict, Any
from app.database import DatabaseManager
from app.models import Exercise, Workout, WorkoutResult
from app.validators import ValidationError


class WorkoutService:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def add_exercise(self, name: str, muscle_group: str) -> int:
        try:
            return self.db.execute_query(
                "INSERT INTO exercises (name, muscle_group) VALUES (?, ?)",
                (name, muscle_group)
            )
        except sqlite3.IntegrityError:
            raise ValidationError(f"Упражнение '{name}' уже есть в справочнике.")

    def get_exercises(self, search: str = "", muscle_group: str = "") -> List[Exercise]:
        query = "SELECT id, name, muscle_group FROM exercises WHERE 1=1"
        params = []
        if search:
            query += " AND name LIKE ?"
            params.append(f"%{search}%")
        if muscle_group:
            query += " AND LOWER(muscle_group) = ?"
            params.append(muscle_group.lower())
        query += " ORDER BY name ASC"  # Сортировка по алфавиту

        rows = self.db.fetch_all(query, tuple(params))
        return [Exercise(id=r[0], name=r[1], muscle_group=r[2]) for r in rows]

    def update_exercise(self, exercise_id: int, new_name: str, new_group: str) -> None:
        self.db.execute_query(
            "UPDATE exercises SET name = ?, muscle_group = ? WHERE id = ?",
            (new_name, new_group, exercise_id)
        )

    def delete_exercise(self, exercise_id: int) -> None:
        self.db.execute_query("DELETE FROM exercises WHERE id = ?", (exercise_id,))

    # --- 2. ТРЕНИРОВКИ ---

    def add_workout(self, date: str, duration_minutes: int, notes: str = "") -> int:
        return self.db.execute_query(
            "INSERT INTO workouts (date, duration_minutes, notes) VALUES (?, ?, ?)",
            (date, duration_minutes, notes)
        )

    def get_workouts(self, sort_desc: bool = True) -> List[Workout]:
        order = "DESC" if sort_desc else "ASC"
        rows = self.db.fetch_all(
            f"SELECT id, date, duration_minutes, notes FROM workouts ORDER BY date {order}"
        )
        return [Workout(id=r[0], date=r[1], duration_minutes=r[2], notes=r[3]) for r in rows]

    def delete_workout(self, workout_id: int) -> None:
        self.db.execute_query("DELETE FROM workouts WHERE id = ?", (workout_id,))

    def add_result(self, workout_id: int, exercise_id: int, weight: float, reps: int, sets: int) -> int:
        try:
            return self.db.execute_query(
                """INSERT INTO workout_results (workout_id, exercise_id, weight, reps, sets)
                   VALUES (?, ?, ?, ?, ?)""",
                (workout_id, exercise_id, weight, reps, sets)
            )
        except sqlite3.IntegrityError:
            raise ValidationError("Указанная тренировка или упражнение не существуют.")

    def get_exercise_dynamics(self, exercise_id: int) -> Dict[str, Any]:
        rows = self.db.fetch_all("""
            SELECT w.date, wr.weight, wr.reps, wr.sets
            FROM workout_results wr
            JOIN workouts w ON wr.workout_id = w.id
            WHERE wr.exercise_id = ?
            ORDER BY w.date ASC
        """, (exercise_id,))

        if not rows:
            return {
                "records": [],
                "summary": "Нет данных для расчета динамики.",
                "first_weight": 0,
                "last_weight": 0,
                "max_weight": 0,
                "weight_diff": 0,
                "total_sessions": 0,
            }
        history = []
        for date, weight, reps, sets in rows:
            res = WorkoutResult(workout_id=0, exercise_id=exercise_id, weight=weight, reps=reps, sets=sets)
            history.append({
                "date": date,
                "weight": weight,
                "reps": reps,
                "sets": sets,
                "tonnage": res.calculate_tonnage()
            })

        first_weight = history[0]["weight"]
        last_weight = history[-1]["weight"]
        max_weight = max(item["weight"] for item in history)
        weight_diff = last_weight - first_weight

        return {
            "records": history,
            "first_weight": first_weight,
            "last_weight": last_weight,
            "max_weight": max_weight,
            "weight_diff": round(weight_diff, 2),
            "total_sessions": len(history)
        }
