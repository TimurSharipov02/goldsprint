"""
Пользовательский интерфейс отборочного этапа.
"""
import tkinter as tk
from tkinter import ttk

from gui.widgets.race_display import RaceDisplay


class QualifyingUI:
    """Управление пользовательским интерфейсом отборочного этапа."""
    
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        self.create_widgets()
    
    def create_widgets(self):
        """Создание виджетов страницы."""
        # Основной контейнер
        self.main_frame = ttk.Frame(self.parent)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Верхняя панель - управление
        self.create_control_panel()
        
        # Основной виджет заезда
        self.create_race_display()
        
        # Статусная строка
        self.create_status_bar()
    
    def create_control_panel(self):
        """Создание панели управления."""
        control_frame = ttk.Frame(self.main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Информация о турнире
        self.create_info_frame(control_frame)
        
        # Управление заездом
        self.create_race_control_frame(control_frame)
        
        # Панель результатов отбора
        self.create_results_frame(control_frame)
    
    def create_info_frame(self, parent):
        """Создание фрейма информации."""
        info_frame = ttk.LabelFrame(parent, text="Информация", padding="10")
        info_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        
        self.stage_label = ttk.Label(info_frame, text="Этап: Отбор не начат")
        self.stage_label.pack(anchor=tk.W)
        
        self.participants_label = ttk.Label(info_frame, text="Участников: 0")
        self.participants_label.pack(anchor=tk.W)
        
        self.completed_label = ttk.Label(info_frame, text="Завершено заездов: 0/0")
        self.completed_label.pack(anchor=tk.W)
    
    def create_race_control_frame(self, parent):
        """Создание фрейма управления заездом."""
        race_control_frame = ttk.LabelFrame(parent, text="Управление заездом", padding="10")
        race_control_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        # Выбор датчиков
        self.create_sensor_selection(race_control_frame)
        
        # Текущая пара
        self.create_current_pair_display(race_control_frame)
        
        # Кнопки управления
        self.create_control_buttons(race_control_frame)
    
    def create_sensor_selection(self, parent):
        """Создание выбора датчиков."""
        sensor_frame = ttk.Frame(parent)
        sensor_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(sensor_frame, text="Датчик 1 (левый):").pack(side=tk.LEFT)
        self.sensor1_combo = ttk.Combobox(sensor_frame, values=[], width=25, state="readonly")
        self.sensor1_combo.pack(side=tk.LEFT, padx=(5, 20))
        
        ttk.Label(sensor_frame, text="Датчик 2 (правый):").pack(side=tk.LEFT)
        self.sensor2_combo = ttk.Combobox(sensor_frame, values=[], width=25, state="readonly")
        self.sensor2_combo.pack(side=tk.LEFT, padx=(5, 0))
    
    def create_current_pair_display(self, parent):
        """Создание выбора гонщиков."""
        pair_frame = ttk.Frame(parent)
        pair_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Левый гонщик
        rider1_frame = ttk.Frame(pair_frame)
        rider1_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(rider1_frame, text="Гонщик 1 (левый):").pack(side=tk.LEFT)
        
        self.rider1_combo = ttk.Combobox(rider1_frame, values=[], width=30, state="readonly")
        self.rider1_combo.pack(side=tk.LEFT, padx=(5, 20))
        
        # Правый гонщик
        rider2_frame = ttk.Frame(pair_frame)
        rider2_frame.pack(fill=tk.X)
        
        ttk.Label(rider2_frame, text="Гонщик 2 (правый):").pack(side=tk.LEFT)
        
        self.rider2_combo = ttk.Combobox(rider2_frame, values=[], width=30, state="readonly")
        self.rider2_combo.pack(side=tk.LEFT, padx=(5, 0))
        
        # Статус выбранной пары
        self.pair_status_label = ttk.Label(
            pair_frame,
            text="Выберите гонщиков",
            font=("Arial", 9)
        )
        self.pair_status_label.pack(anchor=tk.W, pady=(10, 0))

    def create_control_buttons(self, parent):
        """Создание кнопок управления."""
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill=tk.X)
        
        self.start_btn = ttk.Button(
            button_frame,
            text="Старт заезда",
            command=self.controller.start_race,
            width=15
        )
        self.start_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.cancel_btn = ttk.Button(
            button_frame,
            text="Отмена",
            command=self.controller.cancel_race,
            width=15,
            state=tk.DISABLED
        )
        self.cancel_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        
    
    def create_results_frame(self, parent):
        """Создание фрейма результатов."""
        results_frame = ttk.LabelFrame(parent, text="Рейтинг отбора", padding="10")
        results_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Таблица результатов
        self.create_results_table(results_frame)
        
        # Кнопка завершения отбора
        self.finish_qualifying_btn = ttk.Button(
            results_frame,
            text="Завершить отбор",
            command=self.controller.finish_qualifying,
            state=tk.DISABLED
        )
        self.finish_qualifying_btn.pack(pady=(10, 0))
    
    def create_results_table(self, parent):
        """Создание таблицы результатов."""
        columns = ("Место", "Участник", "Дистанция (м)")
        self.results_tree = ttk.Treeview(
            parent,
            columns=columns,
            show="headings",
            height=8
        )
        
        # Настройка колонок
        self.results_tree.heading("Место", text="Место")
        self.results_tree.heading("Участник", text="Участник")
        self.results_tree.heading("Дистанция (м)", text="Дистанция (м)")
        
        self.results_tree.column("Место", width=60, anchor=tk.CENTER)
        self.results_tree.column("Участник", width=150, anchor=tk.W)
        self.results_tree.column("Дистанция (м)", width=100, anchor=tk.CENTER)
        
        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar.set)
        
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_race_display(self):
        """Создание виджета заезда."""
        self.race_display = RaceDisplay(self.main_frame, race_duration_sec=20)
        self.race_display.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        self.race_display.set_race_finished_callback(self.controller.on_race_finished)
    
    def create_status_bar(self):
        """Создание статусной строки."""
        self.status_label = ttk.Label(self.main_frame, text="Готов к работе", relief=tk.SUNKEN)
        self.status_label.pack(fill=tk.X, pady=(5, 0))
    
    # Методы обновления UI
    
    def update_info(self, stage_text: str, participants_count: int, completed: int, total: int):
        """Обновление информации о турнире."""
        self.stage_label.config(text=f"Этап: {stage_text}")
        self.participants_label.config(text=f"Участников: {participants_count}")
        self.completed_label.config(text=f"Завершено заездов: {completed}/{total}")
    
    def update_sensor_list(self, sensor_names: list):
        """Обновление списка датчиков."""
        self.sensor1_combo['values'] = sensor_names
        self.sensor2_combo['values'] = sensor_names
        
        if sensor_names:
            if not self.sensor1_combo.get():
                self.sensor1_combo.set(sensor_names[0])
            if not self.sensor2_combo.get() and len(sensor_names) > 1:
                self.sensor2_combo.set(sensor_names[1])
    
    def update_current_pair(self, pair_text: str):
        """Обновление отображения текущей пары."""
        self.current_pair_label.config(text=pair_text)
    
    def update_results_table(self, ranking: list):
        """Обновление таблицы результатов."""
        # Очищаем таблицу
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Заполняем таблицу
        for i, (participant, distance) in enumerate(ranking, 1):
            self.results_tree.insert(
                "", 
                tk.END, 
                values=(i, participant.name, f"{distance:.2f}")
            )
    
    def update_controls_state(self, controls_state: dict):
        """Обновление состояния элементов управления."""
        self.start_btn.config(state=controls_state.get("start_btn_state", tk.DISABLED))
        self.cancel_btn.config(state=controls_state.get("cancel_btn_state", tk.DISABLED))
        
        self.finish_qualifying_btn.config(
            state=controls_state.get("finish_btn_state", tk.DISABLED)
        )
    
    def update_status(self, text: str, color: str = "black"):
        """Обновление статусной строки."""
        self.status_label.config(text=text, foreground=color)
    
    def get_selected_sensors(self):
        """Получить выбранные датчики."""
        return self.sensor1_combo.get(), self.sensor2_combo.get()
    
    def set_race_display_riders(self, rider1_name: str, rider2_name: str):
        """Установить имена гонщиков в виджете заезда."""
        self.race_display.set_riders(rider1_name, rider2_name)
    
    def start_countdown(self, seconds: int = 3):
        """Запустить обратный отсчет."""
        self.race_display.start_countdown(seconds)
    
    def reset_race_display(self):
        """Сбросить отображение заезда."""
        self.race_display.reset_display()
    
    def update_rider_data(self, rider_num: int, distance: float, speed: float):
        """Обновить данные гонщика."""
        self.race_display.update_rider_data(rider_num, distance, speed)
    
    def set_race_winner(self, rider_num: int, distance: float):
        """Установить победителя заезда."""
        self.race_display.set_winner(rider_num, distance)
    
    def set_race_tie(self, distance: float):
        """Установить ничью в заезде."""
        self.race_display.set_tie(distance)

    def update_pair_status(self, text: str):
        """Обновить статус выбранной пары."""
        self.pair_status_label.config(text=text)

    def update_current_pair(self, pair_text: str):
        """Обновить combobox с парой."""
        self.pair_combo.set(pair_text)

    def get_selected_pair_text(self):
        """Получить выбранный текст пары из combobox."""
        return self.pair_combo.get()

    def update_controls_state(self, controls_state: dict):
        """Обновление состояния элементов управления."""
        self.start_btn.config(state=controls_state.get("start_btn_state", tk.DISABLED))
        self.cancel_btn.config(state=controls_state.get("cancel_btn_state", tk.DISABLED))
        
        # Просто игнорируем next_btn_state, так как кнопки нет
        # Можно также удалить ключ из словаря перед использованием
        
        
        self.finish_qualifying_btn.config(
            state=controls_state.get("finish_btn_state", tk.DISABLED)
        )

    def get_selected_pair_text(self):
        """Получить выбранный текст пары из combobox."""
        return self.pair_combo.get()
    def next_pair(self):
        """Переход к следующей паре (старый метод, можно оставить пустым)."""
        # Этот метод больше не используется, но можно оставить для совместимости
        pass
    def update_riders_list(self, participant_names: list):
        """Обновить список участников в combobox."""
        self.rider1_combo['values'] = participant_names
        self.rider2_combo['values'] = participant_names
        
        # Автоматически выбираем случайных гонщиков если комбобоксы пустые
        if participant_names and len(participant_names) >= 2:
            if not self.rider1_combo.get():
                # Выбираем случайного гонщика 1
                import random
                rider1 = random.choice(participant_names)
                self.rider1_combo.set(rider1)
                
                # Выбираем случайного гонщика 2 (отличного от первого)
                available_riders = [r for r in participant_names if r != rider1]
                if available_riders:
                    rider2 = random.choice(available_riders)
                    self.rider2_combo.set(rider2)

    def get_selected_riders(self):
        """Получить выбранных гонщиков."""
        return self.rider1_combo.get(), self.rider2_combo.get()

    def set_selected_riders(self, rider1_name: str, rider2_name: str):
        """Установить выбранных гонщиков."""
        self.rider1_combo.set(rider1_name)
        self.rider2_combo.set(rider2_name)

    def update_riders_list(self, participant_names: list):
        """Обновить список участников в combobox."""
        self.rider1_combo['values'] = participant_names
        self.rider2_combo['values'] = participant_names
        
        # Автоматически выбираем случайных гонщиков если комбобоксы пустые
        if participant_names and len(participant_names) >= 2:
            if not self.rider1_combo.get() or not self.rider2_combo.get():
                # Выбираем случайного гонщика 1
                import random
                rider1 = random.choice(participant_names)
                self.rider1_combo.set(rider1)
                
                # Выбираем случайного гонщика 2 (отличного от первого)
                available_riders = [r for r in participant_names if r != rider1]
                if available_riders:
                    rider2 = random.choice(available_riders)
                    self.rider2_combo.set(rider2)

    def update_pair_status(self, text: str):
        """Обновить статус выбранной пары."""
        self.pair_status_label.config(text=text)

    def set_race_display_riders(self, rider1_name: str, rider2_name: str):
        """Установить имена гонщиков в виджете заезда."""
        self.race_display.set_riders(rider1_name, rider2_name)

    def get_selected_riders(self):
        """Получить выбранных гонщиков."""
        return self.rider1_combo.get(), self.rider2_combo.get()

    def set_selected_riders(self, rider1_name: str, rider2_name: str):
        """Установить выбранных гонщиков."""
        self.rider1_combo.set(rider1_name)
        self.rider2_combo.set(rider2_name)

    def update_riders_list(self, participant_names: list):
        """Обновить список участников в combobox."""
        self.rider1_combo['values'] = participant_names
        self.rider2_combo['values'] = participant_names
        
        # Автоматически выбираем случайных гонщиков если комбобоксы пустые
        if participant_names and len(participant_names) >= 2:
            if not self.rider1_combo.get() or not self.rider2_combo.get():
                # Выбираем случайного гонщика 1
                import random
                rider1 = random.choice(participant_names)
                self.rider1_combo.set(rider1)
                
                # Выбираем случайного гонщика 2 (отличного от первого)
                available_riders = [r for r in participant_names if r != rider1]
                if available_riders:
                    rider2 = random.choice(available_riders)
                    self.rider2_combo.set(rider2)

    def update_pair_status(self, text: str):
        """Обновить статус выбранной пары."""
        self.pair_status_label.config(text=text)