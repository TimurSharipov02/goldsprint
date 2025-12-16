"""
Страница регистрации участников.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import logging

logger = logging.getLogger(__name__)


class RegistrationPage:
    """Страница регистрации участников."""
    
    def __init__(self, parent, tournament):
        self.parent = parent
        self.tournament = tournament
        
        self.create_widgets()
        self.refresh()
        
        logger.info("Страница регистрации инициализирована")
    
    def create_widgets(self):
        """Создание виджетов страницы."""
        # Основной фрейм с прокруткой
        main_frame = ttk.Frame(self.parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Левая панель - регистрация
        left_frame = ttk.LabelFrame(main_frame, text="Регистрация нового участника", padding="10")
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        ttk.Label(left_frame, text="Имя участника:").pack(anchor=tk.W, pady=(0, 5))
        
        self.name_entry = ttk.Entry(left_frame, width=30)
        self.name_entry.pack(fill=tk.X, pady=(0, 10))
        self.name_entry.bind("<Return>", lambda e: self.register_participant())
        
        ttk.Button(
            left_frame,
            text="Зарегистрировать",
            command=self.register_participant
        ).pack(pady=(0, 10))
        
        # Кнопка массовой регистрации
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ttk.Label(left_frame, text="Массовая регистрация:").pack(anchor=tk.W, pady=(0, 5))
        
        self.bulk_names_text = tk.Text(left_frame, height=5, width=30)
        self.bulk_names_text.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(
            left_frame,
            text="Зарегистрировать всех",
            command=self.register_bulk_participants
        ).pack()
        
        # Правая панель - список участников
        right_frame = ttk.LabelFrame(main_frame, text="Зарегистрированные участники", padding="10")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Панель управления списком
        list_controls = ttk.Frame(right_frame)
        list_controls.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(list_controls, text=f"Всего: 0").pack(side=tk.LEFT)
        
        ttk.Button(
            list_controls,
            text="Удалить выбранного",
            command=self.remove_selected_participant
        ).pack(side=tk.RIGHT)
        
        ttk.Button(
            list_controls,
            text="Очистить список",
            command=self.clear_participants
        ).pack(side=tk.RIGHT, padx=(0, 5))
        
        # Таблица участников
        columns = ("ID", "Имя")
        self.participants_tree = ttk.Treeview(
            right_frame, 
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
        scrollbar = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.participants_tree.yview)
        self.participants_tree.configure(yscrollcommand=scrollbar.set)
        
        self.participants_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Кнопка начала отбора
        ttk.Separator(right_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        self.start_qualifying_btn = ttk.Button(
            right_frame,
            text="Начать отборочный этап",
            command=self.start_qualifying
        )
        self.start_qualifying_btn.pack()
        
        # Статус
        self.status_label = ttk.Label(right_frame, text="")
        self.status_label.pack(pady=(10, 0))
    
    def register_participant(self):
        """Регистрация одного участника."""
        name = self.name_entry.get().strip()
        
        if not name:
            messagebox.showwarning("Внимание", "Введите имя участника")
            return
        
        if len(name) < 2:
            messagebox.showwarning("Внимание", "Имя должно содержать минимум 2 символа")
            return
        
        # Проверяем, нет ли уже участника с таким именем
        for participant in self.tournament.state.participants:
            if participant.name.lower() == name.lower():
                messagebox.showwarning("Внимание", f"Участник с именем '{name}' уже зарегистрирован")
                return
        
        try:
            participant_id = self.tournament.register_participant(name)
            logger.info(f"Зарегистрирован участник: {name} (ID: {participant_id})")
            
            self.name_entry.delete(0, tk.END)
            self.refresh()
            self.status_label.config(text=f"Зарегистрирован: {name}", style="Success.TLabel")
            
            # Фокус обратно на поле ввода
            self.name_entry.focus_set()
            
        except Exception as e:
            logger.error(f"Ошибка регистрации участника: {e}")
            messagebox.showerror("Ошибка", f"Не удалось зарегистрировать участника: {e}")
    
    def register_bulk_participants(self):
        """Массовая регистрация участников."""
        text = self.bulk_names_text.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Внимание", "Введите имена участников")
            return
        
        names = [name.strip() for name in text.split('\n') if name.strip()]
        
        if len(names) > 32:
            messagebox.showwarning("Внимание", f"Максимум 32 участника. Указано: {len(names)}")
            return
        
        registered_count = 0
        skipped_names = []
        
        for name in names:
            if len(name) < 2:
                skipped_names.append(f"{name} (слишком короткое)")
                continue
            
            # Проверяем дубликаты
            is_duplicate = any(
                p.name.lower() == name.lower() 
                for p in self.tournament.state.participants
            )
            
            if is_duplicate:
                skipped_names.append(f"{name} (уже зарегистрирован)")
                continue
            
            try:
                self.tournament.register_participant(name)
                registered_count += 1
            except Exception:
                skipped_names.append(f"{name} (ошибка регистрации)")
        
        self.bulk_names_text.delete("1.0", tk.END)
        self.refresh()
        
        message = f"Успешно зарегистрировано: {registered_count} участников"
        if skipped_names:
            message += f"\n\nПропущено ({len(skipped_names)}):\n" + "\n".join(skipped_names)
        
        if skipped_names:
            messagebox.showinfo("Результат массовой регистрации", message)
        else:
            self.status_label.config(
                text=f"Зарегистрировано {registered_count} участников", 
                style="Success.TLabel"
            )
        
        logger.info(f"Массовая регистрация: {registered_count} участников")
    
    def remove_selected_participant(self):
        """Удаление выбранного участника."""
        selection = self.participants_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите участника для удаления")
            return
        
        item = self.participants_tree.item(selection[0])
        participant_id = item['values'][0]
        
        if messagebox.askyesno("Подтверждение", f"Удалить участника {item['values'][1]}?"):
            success = self.tournament.remove_participant(participant_id)
            if success:
                self.refresh()
                self.status_label.config(text=f"Удален участник: {item['values'][1]}", style="Warning.TLabel")
                logger.info(f"Удален участник: {item['values'][1]} (ID: {participant_id})")
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить участника. Возможно, отбор уже начат.")
    
    def clear_participants(self):
        """Очистка списка участников."""
        if not self.tournament.state.participants:
            return
        
        count = len(self.tournament.state.participants)
        if messagebox.askyesno("Подтверждение", 
                              f"Удалить всех участников ({count} чел.)?\nЭто действие нельзя отменить."):
            # Сбрасываем весь турнир
            self.tournament.reset_tournament()
            self.refresh()
            self.status_label.config(text="Список участников очищен", style="Warning.TLabel")
            logger.info("Список участников очищен")
    
    def start_qualifying(self):
        """Начало отборочного этапа."""
        participants_count = len(self.tournament.state.participants)
        
        if participants_count < 2:
            messagebox.showerror("Ошибка", "Для начала отбора нужно минимум 2 участника")
            return
        
        # Проверяем четность
        if participants_count % 2 != 0:
            if not messagebox.askyesno("Нечетное количество", 
                                      f"Участников: {participants_count} (нечетное число).\n"
                                      "Для отбора нужно четное количество участников.\n"
                                      "Последний участник будет автоматически исключен из отбора.\n\n"
                                      "Продолжить?"):
                return
        
        if participants_count > 32:
            messagebox.showwarning("Внимание", 
                                 f"Максимум 32 участника. Зарегистрировано: {participants_count}\n"
                                 "Лишние участники не будут допущены к отбору.")
        
        if messagebox.askyesno("Начало отбора", 
                              f"Начать отборочный этап с {participants_count} участниками?\n"
                              f"Будет сформировано {participants_count // 2} пар."):
            success = self.tournament.start_qualifying()
            
            if success:
                messagebox.showinfo("Отбор начат", 
                                  "Отборочный этап начат! Перейдите на вкладку 'Отборочный этап'.")
                self.refresh()
                logger.info("Отборочный этап начат")
            else:
                messagebox.showerror("Ошибка", "Не удалось начать отборочный этап")
                              
    def refresh(self):
        """Обновление отображения списка участников."""
        # Очищаем дерево
        for item in self.participants_tree.get_children():
            self.participants_tree.delete(item)
        
        # Заполняем данными
        for participant in self.tournament.state.participants:
            self.participants_tree.insert(
                "", 
                tk.END, 
                values=(participant.id, participant.name)
            )
        
        # Обновляем счетчик
        count = len(self.tournament.state.participants)
        for child in self.parent.winfo_children():
            if isinstance(child, ttk.LabelFrame):
                for subchild in child.winfo_children():
                    if isinstance(subchild, ttk.Frame):
                        for widget in subchild.winfo_children():
                            if isinstance(widget, ttk.Label):
                                widget.config(text=f"Всего: {count}")
        
        # Обновляем состояние кнопки начала отбора
        stage = self.tournament.state.current_stage.value
        self.start_qualifying_btn.config(
            state=tk.NORMAL if stage == "registration" else tk.DISABLED
        )
        
        # Обновляем статус
        if stage != "registration":
            self.status_label.config(
                text=f"Отборочный этап уже начат. Текущий этап: {stage}",
                style="Warning.TLabel"
            )
        else:
            self.status_label.config(text="")
    
    def set_tournament(self, tournament):
        """Обновление ссылки на турнир."""
        self.tournament = tournament
        self.refresh()