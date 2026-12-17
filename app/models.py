from dataclasses import dataclass
from typing import Optional


@dataclass
class Exercise:
    name: str
    muscle_group: str
    id: Optional[int] = None

    def __str__(self) -> str:
        return f"[{self.id}] {self.name} ({self.muscle_group})"


@dataclass
class Workout:
    date: str  
    duration_minutes: int
    notes: str = ""
    id: Optional[int] = None

    def __str__(self) -> str:
        return f"Тренировка #{self.id} от {self.date} ({self.duration_minutes} мин.)"


@dataclass
class WorkoutResult:
    workout_id: int
    exercise_id: int
    weight: float     
    reps: int          
    sets: int         
    id: Optional[int] = None

    def calculate_tonnage(self) -> float:
        return self.weight * self.reps * self.sets
