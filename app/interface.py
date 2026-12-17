import customtkinter as ctk
from tkinter import messagebox
from app.services import WorkoutService
from app.validators import (
    ValidationError,
    validate_non_empty_string,
    validate_date,
    validate_positive_int,
    validate_non_negative_float,
)

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class WorkoutApp(ctk.CTk):
    def __init__(self, service: WorkoutService):
        super().__init__()
        self.service = service

        self.title("Система учета спортивных тренировок")
        self.geometry("820x580")
        self.resizable(False, False)

        # Создаем панель вкладок
        self.tabview = ctk.CTkTabview(self, width=780, height=540)
        self.tabview.pack(padx=20, pady=20)

        self.tab_ex = self.tabview.add("Упражнения")
        self.tab_work = self.tabview.add("Тренировки")
        self.tab_res = self.tabview.add("Запись результатов")
        self.tab_dyn = self.tabview.add("Динамика показателей")

        self._setup_exercises_tab()
        self._setup_workouts_tab()
        self._setup_results_tab()
        self._setup_dynamics_tab()

        self.refresh_all_data()

    def _setup_exercises_tab(self):
        left_frame = ctk.CTkFrame(self.tab_ex, width=260)
        left_frame.pack(side="left", fill="y", padx=10, pady=10)

        ctk.CTkLabel(left_frame, text="Новое упражнение", font=("Arial", 16, "bold")).pack(pady=10)

        self.ex_name_entry = ctk.CTkEntry(left_frame, placeholder_text="Название (напр. Жим лежа)", width=220)
        self.ex_name_entry.pack(pady=8, padx=15)

        self.ex_group_entry = ctk.CTkEntry(left_frame, placeholder_text="Группа мышц (напр. Грудь)", width=220)
        self.ex_group_entry.pack(pady=8, padx=15)

        ctk.CTkButton(left_frame, text="Добавить", command=self._add_exercise, width=220).pack(pady=12)

        ctk.CTkLabel(left_frame, text="Удаление по ID", font=("Arial", 14, "bold")).pack(pady=(25, 5))
        self.ex_del_entry = ctk.CTkEntry(left_frame, placeholder_text="Введите ID для удаления", width=220)
        self.ex_del_entry.pack(pady=5)
        ctk.CTkButton(left_frame, text="Удалить упражнение", fg_color="#c0392b", hover_color="#e74c3c",
                      command=self._delete_exercise, width=220).pack(pady=8)

        # Правая панель: поиск и список
        right_frame = ctk.CTkFrame(self.tab_ex)
        right_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        search_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        search_frame.pack(fill="x", padx=10, pady=10)

        self.ex_search_entry = ctk.CTkEntry(search_frame, placeholder_text="Поиск по названию...", width=280)
        self.ex_search_entry.pack(side="left", padx=(0, 10))
        ctk.CTkButton(search_frame, text="Найти / Сбросить", command=self._refresh_exercises, width=140).pack(side="left")

        self.ex_textbox = ctk.CTkTextbox(right_frame, font=("Consolas", 13))
        self.ex_textbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def _add_exercise(self):
        try:
            name = validate_non_empty_string(self.ex_name_entry.get(), "Название")
            group = validate_non_empty_string(self.ex_group_entry.get(), "Группа мышц")
            self.service.add_exercise(name, group)
            self.ex_name_entry.delete(0, "end")
            self.ex_group_entry.delete(0, "end")
            self.refresh_all_data()
            messagebox.showinfo("Успех", f"Упражнение '{name}' добавлено!")
        except ValidationError as e:
            messagebox.showerror("Ошибка ввода", str(e))

    def _delete_exercise(self):
        try:
            ex_id = validate_positive_int(self.ex_del_entry.get(), "ID упражнения")
            self.service.delete_exercise(ex_id)
            self.ex_del_entry.delete(0, "end")
            self.refresh_all_data()
            messagebox.showinfo("Успех", "Упражнение удалено.")
        except ValidationError as e:
            messagebox.showerror("Ошибка", str(e))

    def _refresh_exercises(self):
        search = self.ex_search_entry.get().strip()
        exercises = self.service.get_exercises(search=search)
        self.ex_textbox.configure(state="normal")
        self.ex_textbox.delete("1.0", "end")
        if not exercises:
            self.ex_textbox.insert("end", "Список упражнений пуст или ничего не найдено.")
        else:
            for ex in exercises:
                self.ex_textbox.insert("end", f"ID: {ex.id:<4} | {ex.name:<25} | Группа: {ex.muscle_group}\n")
        self.ex_textbox.configure(state="disabled")

    def _setup_workouts_tab(self):
        left_frame = ctk.CTkFrame(self.tab_work, width=260)
        left_frame.pack(side="left", fill="y", padx=10, pady=10)

        ctk.CTkLabel(left_frame, text="Новая тренировка", font=("Arial", 16, "bold")).pack(pady=10)

        self.w_date_entry = ctk.CTkEntry(left_frame, placeholder_text="Дата (ГГГГ-ММ-ДД)", width=220)
        self.w_date_entry.pack(pady=8, padx=15)

        self.w_dur_entry = ctk.CTkEntry(left_frame, placeholder_text="Длительность (мин)", width=220)
        self.w_dur_entry.pack(pady=8, padx=15)

        self.w_notes_entry = ctk.CTkEntry(left_frame, placeholder_text="Заметки (необязательно)", width=220)
        self.w_notes_entry.pack(pady=8, padx=15)

        ctk.CTkButton(left_frame, text="Сохранить тренировку", command=self._add_workout, width=220).pack(pady=12)

        ctk.CTkLabel(left_frame, text="Удаление тренировки", font=("Arial", 14, "bold")).pack(pady=(20, 5))
        self.w_del_entry = ctk.CTkEntry(left_frame, placeholder_text="Введите ID тренировки", width=220)
        self.w_del_entry.pack(pady=5)
        ctk.CTkButton(left_frame, text="Удалить", fg_color="#c0392b", hover_color="#e74c3c",
                      command=self._delete_workout, width=220).pack(pady=8)

        right_frame = ctk.CTkFrame(self.tab_work)
        right_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(right_frame, text="История тренировок (от новых к старым)", font=("Arial", 15, "bold")).pack(pady=10)
        self.w_textbox = ctk.CTkTextbox(right_frame, font=("Consolas", 13))
        self.w_textbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def _add_workout(self):
        try:
            date = validate_date(self.w_date_entry.get())
            dur = validate_positive_int(self.w_dur_entry.get(), "Длительность")
            notes = self.w_notes_entry.get().strip()
            self.service.add_workout(date, dur, notes)
            self.w_date_entry.delete(0, "end")
            self.w_dur_entry.delete(0, "end")
            self.w_notes_entry.delete(0, "end")
            self.refresh_all_data()
            messagebox.showinfo("Успех", "Тренировка добавлена!")
        except ValidationError as e:
            messagebox.showerror("Ошибка ввода", str(e))

    def _delete_workout(self):
        try:
            w_id = validate_positive_int(self.w_del_entry.get(), "ID тренировки")
            self.service.delete_workout(w_id)
            self.w_del_entry.delete(0, "end")
            self.refresh_all_data()
            messagebox.showinfo("Успех", "Тренировка удалена.")
        except ValidationError as e:
            messagebox.showerror("Ошибка", str(e))

    def _refresh_workouts(self):
        workouts = self.service.get_workouts(sort_desc=True)
        self.w_textbox.configure(state="normal")
        self.w_textbox.delete("1.0", "end")
        if not workouts:
            self.w_textbox.insert("end", "Тренировок пока нет.")
        else:
            for w in workouts:
                note = f" | {w.notes}" if w.notes else ""
                self.w_textbox.insert("end", f"ID: {w.id:<4} | Дата: {w.date} | {w.duration_minutes} мин.{note}\n")
        self.w_textbox.configure(state="disabled")

    def _setup_results_tab(self):
        frame = ctk.CTkFrame(self.tab_res)
        frame.pack(fill="both", expand=True, padx=40, pady=20)

        ctk.CTkLabel(frame, text="Добавить результат упражнения в тренировку", font=("Arial", 17, "bold")).pack(pady=15)

        ctk.CTkLabel(frame, text="Выберите тренировку:").pack(anchor="w", padx=120)
        self.res_workout_menu = ctk.CTkOptionMenu(frame, values=["Нет тренировок"], width=440)
        self.res_workout_menu.pack(pady=(2, 12))

        ctk.CTkLabel(frame, text="Выберите упражнение:").pack(anchor="w", padx=120)
        self.res_exercise_menu = ctk.CTkOptionMenu(frame, values=["Нет упражнений"], width=440)
        self.res_exercise_menu.pack(pady=(2, 12))

        inputs_frame = ctk.CTkFrame(frame, fg_color="transparent")
        inputs_frame.pack(pady=10)

        self.res_weight_entry = ctk.CTkEntry(inputs_frame, placeholder_text="Вес (кг)", width=135)
        self.res_weight_entry.pack(side="left", padx=8)

        self.res_reps_entry = ctk.CTkEntry(inputs_frame, placeholder_text="Повторения", width=135)
        self.res_reps_entry.pack(side="left", padx=8)

        self.res_sets_entry = ctk.CTkEntry(inputs_frame, placeholder_text="Подходы", width=135)
        self.res_sets_entry.pack(side="left", padx=8)

        ctk.CTkButton(frame, text="Записать результат", command=self._add_result, width=250, height=38).pack(pady=20)

    def _add_result(self):
        try:
            w_str = self.res_workout_menu.get()
            ex_str = self.res_exercise_menu.get()
            if "Нет" in w_str or "Нет" in ex_str:
                raise ValidationError("Сначала создайте хотя бы одну тренировку и одно упражнение.")

            w_id = int(w_str.split(" | ")[0].replace("ID:", "").strip())
            ex_id = int(ex_str.split(" | ")[0].replace("ID:", "").strip())

            weight = validate_non_negative_float(self.res_weight_entry.get(), "Вес")
            reps = validate_positive_int(self.res_reps_entry.get(), "Повторения")
            sets = validate_positive_int(self.res_sets_entry.get(), "Подходы")

            self.service.add_result(w_id, ex_id, weight, reps, sets)
            self.res_weight_entry.delete(0, "end")
            self.res_reps_entry.delete(0, "end")
            self.res_sets_entry.delete(0, "end")
            messagebox.showinfo("Успех", "Результат записан в базу данных!")
        except ValidationError as e:
            messagebox.showerror("Ошибка ввода", str(e))

    def _setup_dynamics_tab(self):
        top_frame = ctk.CTkFrame(self.tab_dyn, fg_color="transparent")
        top_frame.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(top_frame, text="Упражнение:", font=("Arial", 14, "bold")).pack(side="left", padx=(0, 10))
        self.dyn_exercise_menu = ctk.CTkOptionMenu(top_frame, values=["Нет упражнений"], width=360)
        self.dyn_exercise_menu.pack(side="left", padx=10)

        ctk.CTkButton(top_frame, text="Рассчитать прогресс", command=self._show_dynamics, width=180).pack(side="left", padx=10)

        self.dyn_textbox = ctk.CTkTextbox(self.tab_dyn, font=("Consolas", 14))
        self.dyn_textbox.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def _show_dynamics(self):
        ex_str = self.dyn_exercise_menu.get()
        if "Нет" in ex_str:
            messagebox.showwarning("Внимание", "Добавьте упражнения в справочник.")
            return

        ex_id = int(ex_str.split(" | ")[0].replace("ID:", "").strip())
        data = self.service.get_exercise_dynamics(ex_id)

        self.dyn_textbox.configure(state="normal")
        self.dyn_textbox.delete("1.0", "end")

        if not data["records"]:
            self.dyn_textbox.insert("end", data["summary"])
        else:
            self.dyn_textbox.insert("end", f"АНАЛИЗ ДИНАМИКИ: {ex_str}\n")
            self.dyn_textbox.insert("end", "=" * 62 + "\n")
            for rec in data["records"]:
                line = (
                    f"Дата: {rec['date']} | Вес: {rec['weight']:>6} кг | "
                    f"Подходы/повт: {rec['sets']}x{rec['reps']:<3} | Тоннаж: {rec['tonnage']} кг\n"
                )
                self.dyn_textbox.insert("end", line)
            self.dyn_textbox.insert("end", "=" * 62 + "\n\n")
            self.dyn_textbox.insert("end", f"• Всего тренировок с упражнением: {data['total_sessions']}\n")
            self.dyn_textbox.insert("end", f"• Начальный рабочий вес:        {data['first_weight']} кг\n")
            self.dyn_textbox.insert("end", f"• Текущий рабочий вес:          {data['last_weight']} кг\n")
            self.dyn_textbox.insert("end", f"• Прирост рабочего веса:         {data['weight_diff']:+} кг\n")
            self.dyn_textbox.insert("end", f"• Рекордный (максимальный) вес: {data['max_weight']} кг\n")

        self.dyn_textbox.configure(state="disabled")

    def refresh_all_data(self):
        self._refresh_exercises()
        self._refresh_workouts()

        exercises = self.service.get_exercises()
        ex_values = [f"ID: {e.id} | {e.name} ({e.muscle_group})" for e in exercises] or ["Нет упражнений"]
        self.res_exercise_menu.configure(values=ex_values)
        self.res_exercise_menu.set(ex_values[0])
        self.dyn_exercise_menu.configure(values=ex_values)
        self.dyn_exercise_menu.set(ex_values[0])

        workouts = self.service.get_workouts(sort_desc=True)
        w_values = [f"ID: {w.id} | {w.date} ({w.duration_minutes} мин.)" for w in workouts] or ["Нет тренировок"]
        self.res_workout_menu.configure(values=w_values)
        self.res_workout_menu.set(w_values[0])
