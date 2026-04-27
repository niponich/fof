import tkinter as tk
from tkinter import ttk, messagebox
import json
import random
from datetime import datetime
import os


class QuoteGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Quote Generator")
        self.root.geometry("700x600")
        self.root.resizable(True, True)

        # Файлы данных
        self.quotes_file = "quotes.json"
        self.history_file = "history.json"

        # Загрузка данных
        self.quotes = self.load_quotes()
        self.history = self.load_history()

        self.setup_ui()
        self.update_author_filter()
        self.update_theme_filter()

    def load_quotes(self):
        """Загрузка цитат из JSON или создание стандартных"""
        default_quotes = [
            {"text": "Будь изменением, которое ты хочешь видеть в мире.", "author": "Махатма Ганди",
             "theme": "мотивация"},
            {"text": "Я мыслю, следовательно, существую.", "author": "Рене Декарт", "theme": "философия"},
            {"text": "Единственный способ делать великую работу — любить то, что ты делаешь.", "author": "Стив Джобс",
             "theme": "работа"},
            {"text": "Жизнь — это то, что с тобой происходит, пока ты строишь планы.", "author": "Джон Леннон",
             "theme": "жизнь"},
            {"text": "Не судите о каждом дне по собранному урожаю, а по посеянным семенам.",
             "author": "Роберт Льюис Стивенсон", "theme": "мотивация"},
            {"text": "Человек, который никогда не ошибался, никогда не пробовал ничего нового.",
             "author": "Альберт Эйнштейн", "theme": "наука"},
            {"text": "Победа — это ещё не всё, главное — желание побеждать.", "author": "Винс Ломбарди",
             "theme": "спорт"},
            {"text": "Счастье — это когда то, что ты думаешь, говоришь и делаешь, находится в гармонии.",
             "author": "Махатма Ганди", "theme": "жизнь"},
            {"text": "Воображение важнее знания.", "author": "Альберт Эйнштейн", "theme": "наука"},
            {"text": "Тьма не может изгнать тьму: только свет может это сделать.", "author": "Мартин Лютер Кинг",
             "theme": "мотивация"}
        ]

        if os.path.exists(self.quotes_file):
            try:
                with open(self.quotes_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return default_quotes
        else:
            # Сохраняем стандартные цитаты
            with open(self.quotes_file, 'w', encoding='utf-8') as f:
                json.dump(default_quotes, f, ensure_ascii=False, indent=2)
            return default_quotes

    def load_history(self):
        """Загрузка истории из JSON"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []

    def save_history(self):
        """Сохранение истории в JSON"""
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)

    def save_quotes(self):
        """Сохранение цитат в JSON"""
        with open(self.quotes_file, 'w', encoding='utf-8') as f:
            json.dump(self.quotes, f, ensure_ascii=False, indent=2)

    def setup_ui(self):
        """Настройка интерфейса"""
        # Верхняя панель - отображение цитаты
        display_frame = tk.LabelFrame(self.root, text="Текущая цитата", padx=10, pady=10, font=('Arial', 12, 'bold'))
        display_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.quote_text_label = tk.Label(display_frame, text="Нажмите 'Сгенерировать'", wraplength=600,
                                         font=('Arial', 14, 'italic'), justify="center", fg="#333")
        self.quote_text_label.pack(pady=10)

        self.quote_author_label = tk.Label(display_frame, text="", font=('Arial', 11), fg="#666")
        self.quote_author_label.pack()

        self.quote_theme_label = tk.Label(display_frame, text="", font=('Arial', 10), fg="#888")
        self.quote_theme_label.pack()

        # Кнопка генерации
        tk.Button(self.root, text="🎲 Сгенерировать цитату", command=self.generate_random_quote,
                  bg="#4CAF50", fg="white", font=('Arial', 12), pady=5).pack(pady=10)

        # Панель фильтрации
        filter_frame = tk.LabelFrame(self.root, text="Фильтрация", padx=10, pady=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        # Фильтр по автору
        filter_author_frame = tk.Frame(filter_frame)
        filter_author_frame.pack(fill="x", pady=5)
        tk.Label(filter_author_frame, text="По автору:").pack(side="left", padx=5)
        self.author_filter_var = tk.StringVar(value="Все")
        self.author_filter_combo = ttk.Combobox(filter_author_frame, textvariable=self.author_filter_var, width=30)
        self.author_filter_combo.pack(side="left", padx=5)
        self.author_filter_combo.bind('<<ComboboxSelected>>', lambda e: self.filter_quotes())

        # Фильтр по теме
        filter_theme_frame = tk.Frame(filter_frame)
        filter_theme_frame.pack(fill="x", pady=5)
        tk.Label(filter_theme_frame, text="По теме:").pack(side="left", padx=5)
        self.theme_filter_var = tk.StringVar(value="Все")
        self.theme_filter_combo = ttk.Combobox(filter_theme_frame, textvariable=self.theme_filter_var, width=30)
        self.theme_filter_combo.pack(side="left", padx=5)
        self.theme_filter_combo.bind('<<ComboboxSelected>>', lambda e: self.filter_quotes())

        tk.Button(filter_frame, text="Сбросить фильтры", command=self.reset_filters,
                  bg="#2196F3", fg="white").pack(pady=5)

        # Панель добавления новой цитаты
        add_frame = tk.LabelFrame(self.root, text="Добавить новую цитату", padx=10, pady=10)
        add_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(add_frame, text="Текст цитаты:*").grid(row=0, column=0, sticky="w", pady=2)
        self.new_quote_text = tk.Text(add_frame, height=3, width=50)
        self.new_quote_text.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(add_frame, text="Автор:*").grid(row=1, column=0, sticky="w", pady=2)
        self.new_author = tk.Entry(add_frame, width=30)
        self.new_author.grid(row=1, column=1, padx=5, pady=2, sticky="w")

        tk.Label(add_frame, text="Тема:*").grid(row=2, column=0, sticky="w", pady=2)
        self.new_theme = tk.Entry(add_frame, width=20)
        self.new_theme.grid(row=2, column=1, padx=5, pady=2, sticky="w")

        tk.Button(add_frame, text="➕ Добавить цитату", command=self.add_quote,
                  bg="#FF9800", fg="white").grid(row=3, column=0, columnspan=2, pady=5)

        # История цитат
        history_frame = tk.LabelFrame(self.root, text="История цитат (последние 20)", padx=10, pady=10)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)

        scrollbar = tk.Scrollbar(history_frame)
        scrollbar.pack(side="right", fill="y")

        self.history_listbox = tk.Listbox(history_frame, yscrollcommand=scrollbar.set, height=8, font=('Arial', 9))
        self.history_listbox.pack(fill="both", expand=True)
        scrollbar.config(command=self.history_listbox.yview)

        # Кнопка очистки истории
        tk.Button(self.root, text="🗑 Очистить историю", command=self.clear_history,
                  bg="#f44336", fg="white").pack(pady=5)

    def update_author_filter(self):
        """Обновление списка авторов в фильтре"""
        authors = sorted(set(q["author"] for q in self.quotes))
        self.author_filter_combo['values'] = ["Все"] + authors

    def update_theme_filter(self):
        """Обновление списка тем в фильтре"""
        themes = sorted(set(q["theme"] for q in self.quotes))
        self.theme_filter_combo['values'] = ["Все"] + themes

    def get_filtered_quotes(self):
        """Получение отфильтрованных цитат"""
        filtered = self.quotes.copy()

        author_filter = self.author_filter_var.get()
        if author_filter != "Все":
            filtered = [q for q in filtered if q["author"] == author_filter]

        theme_filter = self.theme_filter_var.get()
        if theme_filter != "Все":
            filtered = [q for q in filtered if q["theme"] == theme_filter]

        return filtered

    def generate_random_quote(self):
        """Генерация случайной цитаты из отфильтрованного списка"""
        filtered_quotes = self.get_filtered_quotes()

        if not filtered_quotes:
            messagebox.showwarning("Нет цитат", "Нет цитат, соответствующих фильтрам!")
            return

        quote = random.choice(filtered_quotes)

        # Обновление отображения
        self.quote_text_label.config(text=f"«{quote['text']}»")
        self.quote_author_label.config(text=f"— {quote['author']}")
        self.quote_theme_label.config(text=f"Тема: {quote['theme']}")

        # Сохранение в историю
        history_entry = {
            "text": quote['text'],
            "author": quote['author'],
            "theme": quote['theme'],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.history.insert(0, history_entry)  # Добавляем в начало
        # Ограничиваем историю 20 записями
        if len(self.history) > 20:
            self.history = self.history[:20]

        self.save_history()
        self.update_history_display()

    def filter_quotes(self):
        """Применение фильтров (обновляет список доступных цитат)"""
        # Просто обновляем информацию - новая генерация покажет отфильтрованную
        filtered_count = len(self.get_filtered_quotes())
        if filtered_count > 0:
            self.quote_text_label.config(text=f"Фильтр активен. Найдено: {filtered_count} цитат. Нажмите генерацию.")
        else:
            self.quote_text_label.config(text="Нет цитат по выбранным фильтрам!")

    def reset_filters(self):
        """Сброс всех фильтров"""
        self.author_filter_var.set("Все")
        self.theme_filter_var.set("Все")
        self.quote_text_label.config(text="Фильтры сброшены. Нажмите 'Сгенерировать'.")
        self.quote_author_label.config(text="")
        self.quote_theme_label.config(text="")

    def add_quote(self):
        """Добавление новой цитаты с валидацией"""
        text = self.new_quote_text.get("1.0", tk.END).strip()
        author = self.new_author.get().strip()
        theme = self.new_theme.get().strip()

        # Валидация
        if not text:
            messagebox.showerror("Ошибка", "Текст цитаты не может быть пустым!")
            return
        if len(text) > 500:
            messagebox.showerror("Ошибка", "Текст цитаты не должен превышать 500 символов!")
            return
        if not author:
            messagebox.showerror("Ошибка", "Автор не может быть пустым!")
            return
        if not theme:
            messagebox.showerror("Ошибка", "Тема не может быть пустой!")
            return

        # Добавление
        new_quote = {"text": text, "author": author, "theme": theme.lower()}
        self.quotes.append(new_quote)
        self.save_quotes()

        # Обновление фильтров
        self.update_author_filter()
        self.update_theme_filter()

        # Очистка полей
        self.new_quote_text.delete("1.0", tk.END)
        self.new_author.delete(0, tk.END)
        self.new_theme.delete(0, tk.END)

        messagebox.showinfo("Успех", "Цитата успешно добавлена!")

    def update_history_display(self):
        """Обновление отображения истории"""
        self.history_listbox.delete(0, tk.END)
        for entry in self.history[:20]:
            display_text = f"[{entry['timestamp']}] {entry['author']}: {entry['text'][:60]}..."
            self.history_listbox.insert(tk.END, display_text)

    def clear_history(self):
        """Очистка истории"""
        self.history = []
        self.save_history()
        self.update_history_display()
        messagebox.showinfo("История очищена", "История цитат успешно очищена!")


if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteGenerator(root)
    root.mainloop()