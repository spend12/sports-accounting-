from app.database import DatabaseManager
from app.services import WorkoutService
from app.interface import WorkoutApp


def main() -> None:
    db = DatabaseManager("data/workout.db")
    service = WorkoutService(db)
    app = WorkoutApp(service)
    app.mainloop()


if __name__ == "__main__":
    main()