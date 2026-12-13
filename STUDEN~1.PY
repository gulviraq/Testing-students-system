import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime

APP_TITLE = "Система тестирования студентов"
QUESTIONS_FILE = "questions.csv"
RESULTS_FILE = "results.csv"
TEACHER_PASSWORD = "1234"
QUESTION_FIELDS = ["question", "a", "b", "c", "d", "correct", "points"]
RESULT_FIELDS = ["name", "group", "discipline", "correct", "total", "percent", "grade", "date"]

DEFAULT_QUESTIONS = [
    {"question": "Какой язык программирования используется для создания этого приложения?",
     "a": "Java", "b": "Python", "c": "C++", "d": "Pascal", "correct": "b", "points": "2"},
    {"question": "Какая библиотека Python используется для создания графического интерфейса?",
     "a": "Tkinter", "b": "NumPy", "c": "Pandas", "d": "Requests", "correct": "a", "points": "2"},
    {"question": "Какой тип данных хранит упорядоченную изменяемую коллекцию?",
     "a": "Кортеж", "b": "Строка", "c": "Список", "d": "Число", "correct": "c", "points": "2"},
    {"question": "Как обозначается оператор ветвления в Python?",
     "a": "for", "b": "if", "c": "def", "d": "while", "correct": "b", "points": "2"},
    {"question": "Какой метод используется для добавления элемента в список?",
     "a": "add()", "b": "inserted()", "c": "append()", "d": "push()", "correct": "c", "points": "2"},
]

def load_csv(path, fields):
    try:
        if not os.path.exists(path):
            return []
        with open(path, "r", newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
    except (OSError, csv.Error) as exc:
        messagebox.showerror("Ошибка чтения", f"Не удалось прочитать {path}:\n{exc}")
        return []

def save_csv(path, fields, rows):
    try:
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    except (OSError, csv.Error) as exc:
        messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить {path}:\n{exc}")

class TestingApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1050x720")
        self.root.minsize(900, 650)
        self.root.configure(bg="#eef5fb")
        self.questions = load_csv(QUESTIONS_FILE, QUESTION_FIELDS)
        if not self.questions:
            self.questions = [q.copy() for q in DEFAULT_QUESTIONS]
            save_csv(QUESTIONS_FILE, QUESTION_FIELDS, self.questions)
        self.results = load_csv(RESULTS_FILE, RESULT_FIELDS)
        self.timer_job = None
        self.remaining = 0
        self.current_index = 0
        self.answers = {}
        self.student = {}
        self.build_home()

    def clear(self):
        if self.timer_job:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None
        for widget in self.root.winfo_children():
            widget.destroy()

    def heading(self, parent, title, subtitle=None):
        tk.Label(parent, text=title, font=("Segoe UI", 22, "bold"),
                 bg="#eef5fb", fg="#173b5e").pack(pady=(18, 5))
        if subtitle:
            tk.Label(parent, text=subtitle, font=("Segoe UI", 10),
                     bg="#eef5fb", fg="#526b80").pack(pady=(0, 12))

    def build_home(self):
        self.clear()
        outer = tk.Frame(self.root, bg="#eef5fb")
        outer.pack(fill="both", expand=True)
        self.heading(outer, APP_TITLE, "Выберите режим работы приложения")
        card = tk.Frame(outer, bg="white", padx=35, pady=30,
                        highlightbackground="#c9dced", highlightthickness=1)
        card.pack(pady=35)
        tk.Label(card, text="Добро пожаловать!", font=("Segoe UI", 17, "bold"),
                 bg="white", fg="#173b5e").pack(pady=(0, 18))
        self.styled_button(card, "Режим студента", self.student_registration, width=28).pack(pady=8)
        self.styled_button(card, "Режим преподавателя", self.teacher_login, width=28).pack(pady=8)
        tk.Label(card, text="Демонстрационный пароль преподавателя: 1234",
                 font=("Segoe UI", 9), bg="white", fg="#71879a").pack(pady=(18, 0))
        tk.Label(outer, text="Данные приложения сохраняются в CSV-файлах рядом с программой.",
                 font=("Segoe UI", 9), bg="#eef5fb", fg="#71879a").pack(side="bottom", pady=18)

    def styled_button(self, parent, text, command, width=18):
        return tk.Button(parent, text=text, command=command, width=width,
                         font=("Segoe UI", 10, "bold"), bg="#3588cc", fg="white",
                         activebackground="#286699", activeforeground="white",
                         relief="flat", cursor="hand2", padx=10, pady=9)

    def teacher_login(self):
        password = simpledialog.askstring("Авторизация", "Введите пароль преподавателя:",
                                          show="*", parent=self.root)
        if password is None:
            return
        if password == TEACHER_PASSWORD:
            self.teacher_panel()
        else:
            messagebox.showerror("Ошибка доступа", "Неверный пароль.")

    def student_registration(self):
        self.clear()
        frame = tk.Frame(self.root, bg="#eef5fb")
        frame.pack(fill="both", expand=True)
        self.heading(frame, "Регистрация студента", "Заполните данные перед началом тестирования")
        form = tk.LabelFrame(frame, text="Данные студента", bg="white", fg="#173b5e",
                             font=("Segoe UI", 10, "bold"), padx=25, pady=20)
        form.pack(padx=70, pady=18, fill="x")
        self.reg_vars = {}
        fields = [("Ф.И.О.", "name"), ("Группа", "group"),
                  ("Дисциплина", "discipline")]
        for i, (label, key) in enumerate(fields):
            tk.Label(form, text=label, bg="white", font=("Segoe UI", 10)).grid(
                row=i, column=0, sticky="w", pady=10, padx=(0, 20))
            var = tk.StringVar()
            self.reg_vars[key] = var
            ttk.Entry(form, textvariable=var, width=48).grid(row=i, column=1, sticky="ew", pady=10)
        tk.Label(form, text="Дата тестирования", bg="white",
                 font=("Segoe UI", 10)).grid(row=3, column=0, sticky="w", pady=10)
        self.reg_vars["date"] = tk.StringVar(value=datetime.now().strftime("%d.%m.%Y"))
        ttk.Entry(form, textvariable=self.reg_vars["date"], width=48).grid(
            row=3, column=1, sticky="ew", pady=10)
        form.columnconfigure(1, weight=1)
        buttons = tk.Frame(frame, bg="#eef5fb")
        buttons.pack(pady=15)
        self.styled_button(buttons, "Начать тест", self.start_test, 20).pack(side="left", padx=7)
        self.styled_button(buttons, "Назад", self.build_home, 15).pack(side="left", padx=7)

    def start_test(self):
        data = {k: v.get().strip() for k, v in self.reg_vars.items()}
        if not all(data.values()):
            messagebox.showwarning("Не заполнены поля", "Заполните все обязательные поля.")
            return
        try:
            datetime.strptime(data["date"], "%d.%m.%Y")
        except ValueError:
            messagebox.showwarning("Неверная дата", "Введите дату в формате ДД.ММ.ГГГГ.")
            return
        if not self.questions:
            messagebox.showerror("Нет вопросов", "Преподаватель ещё не добавил вопросы.")
            return
        self.student = data
        self.answers = {}
        self.current_index = 0
        self.remaining = max(60, len(self.questions) * 60)
        self.test_screen()
        self.update_timer()

    def test_screen(self):
        self.clear()
        top = tk.Frame(self.root, bg="#eef5fb")
        top.pack(fill="x", padx=25, pady=(12, 0))
        tk.Label(top, text="Тестирование", font=("Segoe UI", 20, "bold"),
                 bg="#eef5fb", fg="#173b5e").pack(side="left")
        self.timer_label = tk.Label(top, text="", font=("Segoe UI", 12, "bold"),
                                    bg="#eef5fb", fg="#b33b3b")
        self.timer_label.pack(side="right")
        self.progress = ttk.Progressbar(self.root, maximum=len(self.questions), mode="determinate")
        self.progress.pack(fill="x", padx=28, pady=12)
        self.question_frame = tk.LabelFrame(self.root, text="Вопрос", bg="white",
                                             padx=25, pady=22, font=("Segoe UI", 11, "bold"),
                                             fg="#173b5e")
        self.question_frame.pack(fill="both", expand=True, padx=28, pady=8)
        self.number_label = tk.Label(self.question_frame, text="", bg="white",
                                     fg="#3588cc", font=("Segoe UI", 10, "bold"))
        self.number_label.pack(anchor="w")
        self.question_label = tk.Label(self.question_frame, text="", bg="white",
                                       fg="#20384c", font=("Segoe UI", 14),
                                       wraplength=850, justify="left")
        self.question_label.pack(anchor="w", pady=(18, 22))
        self.answer_var = tk.StringVar()
        self.options_frame = tk.Frame(self.question_frame, bg="white")
        self.options_frame.pack(fill="x", anchor="w")
        nav = tk.Frame(self.root, bg="#eef5fb")
        nav.pack(fill="x", padx=28, pady=15)
        self.styled_button(nav, "Предыдущий вопрос", self.previous_question, 21).pack(side="left")
        self.styled_button(nav, "Следующий вопрос", self.next_question, 21).pack(side="left", padx=10)
        self.styled_button(nav, "Завершить тест", self.finish_test, 18).pack(side="right")
        self.show_question()

    def show_question(self):
        q = self.questions[self.current_index]
        self.number_label.config(text=f"Вопрос {self.current_index + 1} из {len(self.questions)}")
        self.question_label.config(text=q["question"])
        self.answer_var.set(self.answers.get(self.current_index, ""))
        for w in self.options_frame.winfo_children():
            w.destroy()
        for key in ["a", "b", "c", "d"]:
            rb = tk.Radiobutton(self.options_frame, text=f"{key.upper()}) {q[key]}",
                                variable=self.answer_var, value=key, bg="white",
                                activebackground="white", font=("Segoe UI", 11),
                                anchor="w", justify="left", wraplength=800)
            rb.pack(fill="x", anchor="w", pady=8)
        self.progress["value"] = self.current_index + 1

    def store_answer(self):
        value = self.answer_var.get()
        if value:
            self.answers[self.current_index] = value

    def previous_question(self):
        self.store_answer()
        if self.current_index > 0:
            self.current_index -= 1
            self.show_question()

    def next_question(self):
        self.store_answer()
        if self.current_index < len(self.questions) - 1:
            self.current_index += 1
            self.show_question()

    def update_timer(self):
        if not self.root.winfo_exists():
            return
        mins, secs = divmod(self.remaining, 60)
        self.timer_label.config(text=f"Осталось времени: {mins:02d}:{secs:02d}")
        if self.remaining <= 0:
            self.timer_job = None
            messagebox.showwarning("Время вышло", "Время тестирования закончилось. Тест будет завершён.")
            self.finish_test(force=True)
            return
        self.remaining -= 1
        self.timer_job = self.root.after(1000, self.update_timer)

    def finish_test(self, force=False):
        self.store_answer()
        unanswered = len(self.questions) - len(self.answers)
        if unanswered and not force:
            if not messagebox.askyesno("Подтверждение",
                    f"Осталось вопросов без ответа: {unanswered}.\nЗавершить тест?"):
                return
        if self.timer_job:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None
        correct_count = 0
        earned = 0
        max_points = 0
        for i, q in enumerate(self.questions):
            points = int(q.get("points", 1))
            max_points += points
            if self.answers.get(i) == q["correct"]:
                correct_count += 1
                earned += points
        percent = round((earned / max_points) * 100) if max_points else 0
        grade = 5 if percent >= 90 else 4 if percent >= 75 else 3 if percent >= 50 else 2
        result = {
            "name": self.student["name"], "group": self.student["group"],
            "discipline": self.student["discipline"], "correct": str(correct_count),
            "total": str(earned), "percent": str(percent), "grade": str(grade),
            "date": self.student["date"]
        }
        self.results.append(result)
        save_csv(RESULTS_FILE, RESULT_FIELDS, self.results)
        self.show_result(result, len(self.questions) - correct_count)

    def show_result(self, result, wrong_count):
        self.clear()
        self.heading(self.root, "Результат тестирования", "Тест завершён. Результаты сохранены.")
        card = tk.LabelFrame(self.root, text="Итог", bg="white", padx=30, pady=20,
                             font=("Segoe UI", 11, "bold"), fg="#173b5e")
        card.pack(padx=90, pady=15, fill="x")
        lines = [
            ("Ф.И.О.", result["name"]), ("Группа", result["group"]),
            ("Дисциплина", result["discipline"]),
            ("Правильные ответы", f'{result["correct"]} из {len(self.questions)}'),
            ("Неправильные ответы", str(wrong_count)),
            ("Набранные баллы", result["total"]),
            ("Процент выполнения", result["percent"] + "%"),
            ("Оценка", result["grade"]), ("Дата", result["date"])
        ]
        for label, value in lines:
            row = tk.Frame(card, bg="white")
            row.pack(fill="x", pady=5)
            tk.Label(row, text=label + ":", width=25, anchor="w",
                     bg="white", font=("Segoe UI", 10)).pack(side="left")
            tk.Label(row, text=value, anchor="w", bg="white",
                     fg="#286699", font=("Segoe UI", 10, "bold")).pack(side="left")
        self.styled_button(self.root, "Вернуться на главную", self.build_home, 25).pack(pady=15)

    def teacher_panel(self):
        self.clear()
        top = tk.Frame(self.root, bg="#eef5fb")
        top.pack(fill="x", padx=20)
        self.heading(top, "Панель преподавателя", "Управление банком вопросов и результатами")
        tabs = ttk.Notebook(self.root)
        tabs.pack(fill="both", expand=True, padx=20, pady=10)
        qtab = tk.Frame(tabs, bg="#f7fbff")
        rtab = tk.Frame(tabs, bg="#f7fbff")
        tabs.add(qtab, text="Банк вопросов")
        tabs.add(rtab, text="Журнал результатов")
        self.build_questions_tab(qtab)
        self.build_results_tab(rtab)
        self.styled_button(self.root, "На главную", self.build_home, 18).pack(pady=(0, 12))

    def build_questions_tab(self, parent):
        columns = ("num", "question", "correct", "points")
        self.qtree = ttk.Treeview(parent, columns=columns, show="headings", height=12)
        for col, title, width in [
            ("num", "№", 45), ("question", "Текст вопроса", 650),
            ("correct", "Ответ", 90), ("points", "Баллы", 80)]:
            self.qtree.heading(col, text=title)
            self.qtree.column(col, width=width, anchor="w")
        self.qtree.pack(fill="both", expand=True, padx=10, pady=10)
        self.refresh_questions()
        bar = tk.Frame(parent, bg="#f7fbff")
        bar.pack(pady=8)
        self.styled_button(bar, "Добавить", self.add_question).pack(side="left", padx=4)
        self.styled_button(bar, "Редактировать", self.edit_question).pack(side="left", padx=4)
        self.styled_button(bar, "Удалить", self.delete_question).pack(side="left", padx=4)

    def refresh_questions(self):
        for item in self.qtree.get_children():
            self.qtree.delete(item)
        for i, q in enumerate(self.questions):
            self.qtree.insert("", "end", iid=str(i),
                              values=(i + 1, q["question"], q["correct"].upper(), q["points"]))

    def question_dialog(self, existing=None):
        win = tk.Toplevel(self.root)
        win.title("Вопрос")
        win.geometry("600x530")
        win.transient(self.root)
        win.grab_set()
        win.configure(bg="#eef5fb")
        tk.Label(win, text="Текст вопроса", bg="#eef5fb").pack(anchor="w", padx=18, pady=(15, 4))
        qvar = tk.StringVar(value=existing["question"] if existing else "")
        ttk.Entry(win, textvariable=qvar, width=78).pack(padx=18, fill="x")
        vars_ = {}
        for key in ["a", "b", "c", "d"]:
            tk.Label(win, text=f"Вариант {key.upper()}", bg="#eef5fb").pack(anchor="w", padx=18, pady=(9, 2))
            vars_[key] = tk.StringVar(value=existing[key] if existing else "")
            ttk.Entry(win, textvariable=vars_[key], width=78).pack(padx=18, fill="x")
        bottom = tk.Frame(win, bg="#eef5fb")
        bottom.pack(pady=12)
        tk.Label(bottom, text="Правильный ответ:", bg="#eef5fb").pack(side="left")
        correct = tk.StringVar(value=existing["correct"] if existing else "a")
        ttk.Combobox(bottom, textvariable=correct, values=["a", "b", "c", "d"],
                     state="readonly", width=5).pack(side="left", padx=8)
        tk.Label(bottom, text="Баллы:", bg="#eef5fb").pack(side="left")
        points = tk.StringVar(value=existing["points"] if existing else "1")
        ttk.Entry(bottom, textvariable=points, width=6).pack(side="left", padx=8)
        def save():
            question = qvar.get().strip()
            opts = {k: vars_[k].get().strip() for k in vars_}
            try:
                pts = int(points.get())
                if pts <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Ошибка", "Количество баллов должно быть положительным целым числом.", parent=win)
                return
            if not question or not all(opts.values()):
                messagebox.showwarning("Ошибка", "Заполните текст вопроса и все четыре варианта.", parent=win)
                return
            data = {"question": question, **opts, "correct": correct.get(), "points": str(pts)}
            win.destroy()
            if existing is None:
                self.questions.append(data)
            else:
                idx = self.qtree.selection()
                if idx:
                    self.questions[int(idx[0])] = data
            save_csv(QUESTIONS_FILE, QUESTION_FIELDS, self.questions)
            self.refresh_questions()
        self.styled_button(win, "Сохранить", save, 18).pack(pady=10)

    def add_question(self):
        self.question_dialog()

    def edit_question(self):
        selected = self.qtree.selection()
        if not selected:
            messagebox.showwarning("Выбор вопроса", "Сначала выберите вопрос.")
            return
        self.question_dialog(self.questions[int(selected[0])])

    def delete_question(self):
        selected = self.qtree.selection()
        if not selected:
            messagebox.showwarning("Выбор вопроса", "Сначала выберите вопрос.")
            return
        idx = int(selected[0])
        if messagebox.askyesno("Подтверждение удаления", "Удалить выбранный вопрос?"):
            del self.questions[idx]
            save_csv(QUESTIONS_FILE, QUESTION_FIELDS, self.questions)
            self.refresh_questions()

    def build_results_tab(self, parent):
        filters = tk.Frame(parent, bg="#f7fbff")
        filters.pack(fill="x", padx=10, pady=10)
        self.search_var = tk.StringVar()
        self.discipline_var = tk.StringVar(value="Все")
        self.grade_var = tk.StringVar(value="Все")
        tk.Label(filters, text="Поиск Ф.И.О./группа:", bg="#f7fbff").pack(side="left")
        ttk.Entry(filters, textvariable=self.search_var, width=22).pack(side="left", padx=5)
        tk.Label(filters, text="Дисциплина:", bg="#f7fbff").pack(side="left", padx=(10, 2))
        self.discipline_box = ttk.Combobox(filters, textvariable=self.discipline_var,
                                           width=16, state="readonly")
        self.discipline_box.pack(side="left", padx=4)
        tk.Label(filters, text="Оценка:", bg="#f7fbff").pack(side="left", padx=(8, 2))
        ttk.Combobox(filters, textvariable=self.grade_var, values=["Все", "2", "3", "4", "5"],
                     width=5, state="readonly").pack(side="left", padx=4)
        self.styled_button(filters, "Найти / применить", self.filter_results, 17).pack(side="left", padx=4)
        self.styled_button(filters, "Сброс", self.reset_filters, 9).pack(side="left", padx=4)
        cols = ("name", "group", "discipline", "correct", "percent", "grade", "date")
        self.rtree = ttk.Treeview(parent, columns=cols, show="headings", height=13)
        titles = ["Ф.И.О.", "Группа", "Дисциплина", "Правильные", "Процент", "Оценка", "Дата"]
        widths = [180, 90, 130, 90, 80, 65, 90]
        for c, title, width in zip(cols, titles, widths):
            self.rtree.heading(c, text=title, command=lambda col=c: self.sort_results(col))
            self.rtree.column(c, width=width, anchor="center")
        yscroll = ttk.Scrollbar(parent, orient="vertical", command=self.rtree.yview)
        self.rtree.configure(yscrollcommand=yscroll.set)
        self.rtree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=5)
        yscroll.pack(side="right", fill="y", padx=(0, 10), pady=5)
        self.visible_results = list(self.results)
        self.refresh_results()
        self.discipline_box["values"] = ["Все"] + sorted({r["discipline"] for r in self.results})

    def refresh_results(self):
        for item in self.rtree.get_children():
            self.rtree.delete(item)
        for i, r in enumerate(self.visible_results):
            self.rtree.insert("", "end", iid=str(i), values=(
                r.get("name", ""), r.get("group", ""), r.get("discipline", ""),
                r.get("correct", ""), r.get("percent", "") + "%",
                r.get("grade", ""), r.get("date", "")))

    def filter_results(self):
        query = self.search_var.get().strip().lower()
        discipline = self.discipline_var.get()
        grade = self.grade_var.get()
        self.visible_results = [r for r in self.results
            if (not query or query in r.get("name", "").lower() or query in r.get("group", "").lower())
            and (discipline == "Все" or r.get("discipline") == discipline)
            and (grade == "Все" or r.get("grade") == grade)]
        self.refresh_results()

    def reset_filters(self):
        self.search_var.set("")
        self.discipline_var.set("Все")
        self.grade_var.set("Все")
        self.visible_results = list(self.results)
        self.refresh_results()

    def sort_results(self, column):
        keymap = {"percent": "percent", "date": "date"}
        key = keymap.get(column)
        if not key:
            return
        try:
            self.visible_results.sort(
                key=lambda r: float(r.get(key, 0)) if key == "percent"
                else datetime.strptime(r.get(key, ""), "%d.%m.%Y"),
                reverse=True)
        except (ValueError, TypeError):
            self.visible_results.sort(key=lambda r: r.get(key, ""), reverse=True)
        self.refresh_results()

if __name__ == "__main__":
    root = tk.Tk()
    app = TestingApp(root)
    root.mainloop()
