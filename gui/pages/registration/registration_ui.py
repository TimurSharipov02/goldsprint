"""
Пользовательский интерфейс для страницы регистрации.
"""
import tkinter as tk
from tkinter import ttk


class RegistrationUI:
    """Управление пользовательским интерфейсом регистрации."""
    
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        self.create_widgets()
    
    def create_widgets(self):
        """Создание виджетов страницы."""
        # Основной фрейм с прокруткой
        self.main_frame = ttk.Frame(self.parent)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Левая панель - регистрация
        self.create_left_panel()
        
        # Правая панель - список участников
        self.create_right_panel()
    
    def create_left_panel(self):
        """Создание левой панели (регистрация)."""
        left_frame = ttk.LabelFrame(self.main_frame, text="Регистрация нового участника", padding="10")
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        
        
        # Кнопка массовой регистрации
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ttk.Label(left_frame, text="Регистрация:").pack(anchor=tk.W, pady=(0, 5))
        
        self.bulk_names_text = tk.Text(left_frame, height=5, width=30)
        self.bulk_names_text.pack(fill=tk.X, pady=(0, 10))
        self._add_context_menu_to_text_widget(self.bulk_names_text)
        
        ttk.Button(
            left_frame,
            text="Зарегистрировать всех",
            command=self.controller.register_bulk_participants
        ).pack()

    def create_right_panel(self):
        """Создание правой панели (список участников)."""
        right_frame = ttk.LabelFrame(self.main_frame, text="Зарегистрированные участники", padding="10")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Панель управления списком
        self.create_list_controls(right_frame)
        
        # Таблица участников
        self.create_participants_tree(right_frame)
        
        # Кнопка начала отбора
        ttk.Separator(right_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        self.start_qualifying_btn = ttk.Button(
            right_frame,
            text="Начать отборочный этап",
            command=self.controller.start_qualifying
        )
        self.start_qualifying_btn.pack()
        
        # Статус
        self.status_label = ttk.Label(right_frame, text="")
        self.status_label.pack(pady=(10, 0))
    
    def create_list_controls(self, parent):
        """Создание панели управления списком."""
        list_controls = ttk.Frame(parent)
        list_controls.pack(fill=tk.X, pady=(0, 10))
        
        self.count_label = ttk.Label(list_controls, text=f"Всего: 0")
        self.count_label.pack(side=tk.LEFT)
        
        ttk.Button(
            list_controls,
            text="Удалить выбранного",
            command=self.controller.remove_selected_participant
        ).pack(side=tk.RIGHT)
        
        ttk.Button(
            list_controls,
            text="Очистить список",
            command=self.controller.clear_participants
        ).pack(side=tk.RIGHT, padx=(0, 5))
    
    def create_participants_tree(self, parent):
        """Создание таблицы участников."""
        columns = ("ID", "Имя")
        self.participants_tree = ttk.Treeview(
            parent, 
            columns=columns,
            show="headings",
            height=15
        )
        
        # Настройка колонок
        self.participants_tree.heading("ID", text="ID")
        self.participants_tree.heading("Имя", text="Имя")
        
        self.participants_tree.column("ID", width=50, anchor=tk.CENTER)
        self.participants_tree.column("Имя", width=200, anchor=tk.W)
        
        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.participants_tree.yview)
        self.participants_tree.configure(yscrollcommand=scrollbar.set)
        
        self.participants_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # Методы доступа к данным UI
    
    def get_name_entry_value(self):
        """Получить значение из поля ввода имени."""
        return self.name_entry.get().strip()
    
    def clear_name_entry(self):
        """Очистить поле ввода имени."""
        self.name_entry.delete(0, tk.END)
    
    def focus_name_entry(self):
        """Установить фокус на поле ввода имени."""
        self.name_entry.focus_set()
    
    def get_bulk_names_text(self):
        """Получить текст из поля массовой регистрации."""
        return self.bulk_names_text.get("1.0", tk.END).strip()
    
    def clear_bulk_names_text(self):
        """Очистить поле массовой регистрации."""
        self.bulk_names_text.delete("1.0", tk.END)
    
    def get_selected_participant(self):
        """Получить выбранного участника."""
        selection = self.participants_tree.selection()
        if not selection:
            return None
        
        item = self.participants_tree.item(selection[0])
        return {
            "id": item['values'][0],
            "name": item['values'][1]
        }
    
    def show_success_status(self, text):
        """Показать статус успеха."""
        self.status_label.config(text=text)
        # Если есть стиль Success.TLabel:
        # self.status_label.config(text=text, style="Success.TLabel")
    
    def show_warning_status(self, text):
        """Показать предупреждающий статус."""
        self.status_label.config(text=text)
        # Если есть стиль Warning.TLabel:
        # self.status_label.config(text=text, style="Warning.TLabel")
    
    def refresh(self, participants, current_stage):
        """Обновить отображение."""
        # Очищаем дерево
        for item in self.participants_tree.get_children():
            self.participants_tree.delete(item)
        
        # Заполняем данными
        for participant in participants:
            self.participants_tree.insert(
                "", 
                tk.END, 
                values=(participant.id, participant.name)
            )
        
        # Обновляем счетчик
        count = len(participants)
        self.count_label.config(text=f"Всего: {count}")
        
        # Обновляем состояние кнопки начала отбора
        self.start_qualifying_btn.config(
            state=tk.NORMAL if current_stage == "registration" else tk.DISABLED
        )
        
        # Обновляем статус
        if current_stage != "registration":
            self.status_label.config(
                text=f"Отборочный этап уже начат"
            )
        else:
            self.status_label.config(text="")

    def _add_context_menu_to_text_widget(self, text_widget):
        """Добавить контекстное меню для текстового поля."""
        # Создаем контекстное меню
        context_menu = tk.Menu(text_widget, tearoff=0)
        context_menu.add_command(label="Вырезать", 
                                command=lambda: text_widget.event_generate('<<Cut>>'))
        context_menu.add_command(label="Копировать", 
                                command=lambda: text_widget.event_generate('<<Copy>>'))
        context_menu.add_command(label="Вставить", 
                                command=lambda: text_widget.event_generate('<<Paste>>'))
        context_menu.add_separator()
        context_menu.add_command(label="Выделить все", 
                                command=lambda: text_widget.tag_add('sel', '1.0', 'end'))
        
        def show_context_menu(event):
            """Показать контекстное меню."""
            try:
                context_menu.tk_popup(event.x_root, event.y_root)
            finally:
                context_menu.grab_release()
        
        # Привязываем правую кнопку мыши
        text_widget.bind("<Button-3>", show_context_menu)  # Для Windows/Linux
        text_widget.bind("<Button-2>", show_context_menu)  # Для Mac (второй вариант)
        
        # Также добавляем биндинги для клавиш (на всякий случай)
        text_widget.bind('<Control-v>', lambda e: text_widget.event_generate('<<Paste>>'))
        text_widget.bind('<Command-v>', lambda e: text_widget.event_generate('<<Paste>>'))
        text_widget.bind('<Control-c>', lambda e: text_widget.event_generate('<<Copy>>'))
        text_widget.bind('<Command-c>', lambda e: text_widget.event_generate('<<Copy>>'))
        text_widget.bind('<Control-x>', lambda e: text_widget.event_generate('<<Cut>>'))
        text_widget.bind('<Command-x>', lambda e: text_widget.event_generate('<<Cut>>'))
        text_widget.bind('<Control-a>', lambda e: text_widget.tag_add('sel', '1.0', 'end'))
        text_widget.bind('<Command-a>', lambda e: text_widget.tag_add('sel', '1.0', 'end'))

