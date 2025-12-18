"""
Окно тестового заезда.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import logging
import time

from gui.widgets.race_display import RaceDisplay
from gui.widgets.race_controller import TestRaceController

logger = logging.getLogger(__name__)


class TestRaceWindow:
    """Окно тестового заезда."""
    
    def __init__(self, parent, sensor_manager, tournament):
        self.parent = parent
        self.sensor_manager = sensor_manager
        self.tournament = tournament
        
        self.parent.title("Тестовый заезд")
        self.parent.geometry("1000x700")

        self.race_controller = TestRaceController(
            sensor_manager=self.sensor_manager,
            race_display=self.race_display,
            parent_window=self.parent
        )  
        
        self.create_widgets()
        self.refresh()
        
        logger.info("Окно тестового заезда открыто")
    
    def create_widgets(self):
        """Создание виджетов окна."""
        # Основной контейнер
        main_frame = ttk.Frame(self.parent, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Верхняя панель - настройки
        settings_frame = ttk.LabelFrame(main_frame, text="Настройки тестового заезда", padding="10")
        settings_frame.pack(fill=tk.X, pady=(0, 10))

        self.race_controller.create_control_panel(settings_frame)
        
        # Выбор датчиков
        sensor_frame = ttk.Frame(settings_frame)
        sensor_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(sensor_frame, text="Датчик 1 (левый):").pack(side=tk.LEFT)
        self.sensor1_combo = ttk.Combobox(sensor_frame, values=[], width=25, state="readonly")
        self.sensor1_combo.pack(side=tk.LEFT, padx=(5, 20))
        
        ttk.Label(sensor_frame, text="Датчик 2 (правый):").pack(side=tk.LEFT)
        self.sensor2_combo = ttk.Combobox(sensor_frame, values=[], width=25, state="readonly")
        self.sensor2_combo.pack(side=tk.LEFT, padx=(5, 0))
        
        # Имена гонщиков
        name_frame = ttk.Frame(settings_frame)
        name_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(name_frame, text="Имя гонщика 1:").pack(side=tk.LEFT)
        self.rider1_entry = ttk.Entry(name_frame, width=20)
        self.rider1_entry.pack(side=tk.LEFT, padx=(5, 20))
        self.rider1_entry.insert(0, "Тест 1")
        
        ttk.Label(name_frame, text="Имя гонщика 2:").pack(side=tk.LEFT)
        self.rider2_entry = ttk.Entry(name_frame, width=20)
        self.rider2_entry.pack(side=tk.LEFT, padx=(5, 0))
        self.rider2_entry.insert(0, "Тест 2")
        
        # Длительность заезда
        duration_frame = ttk.Frame(settings_frame)
        duration_frame.pack(fill=tk.X)
        
        ttk.Label(duration_frame, text="Длительность заезда:").pack(side=tk.LEFT)
        self.duration_spinbox = ttk.Spinbox(
            duration_frame, 
            from_=5, 
            to=120, 
            width=5,
            validate='key',
            validatecommand=(self.parent.register(self._validate_number), '%P')
        )
        self.duration_spinbox.pack(side=tk.LEFT, padx=(5, 5))
        self.duration_spinbox.set("40")
        ttk.Label(duration_frame, text="сек").pack(side=tk.LEFT)
        
        # ttk.Button(
        #     button_frame,
        #     text="Закрыть",
        #     command=self.parent.destroy,
        #     width=15
        # ).pack(side=tk.RIGHT)

        self.race_controller.create_control_panel(settings_frame)
        self.race_controller.on_race_finished_callback = self.on_controller_race_finished
        
        # Виджет заезда
        self.race_display = RaceDisplay(main_frame, race_duration_sec=40)
        self.race_display.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        self.race_display.set_race_finished_callback(self.on_race_finished)
    
    def _validate_number(self, value):
        """Валидация числового значения."""
        if value == "":
            return True
        try:
            int(value)
            return True
        except ValueError:
            return False
    
    def refresh(self):
        """Обновление данных в окне."""
        # Обновляем комбобоксы датчиков
        sensors = self.sensor_manager.get_all_sensors()
        sensor_names = [s.name for s in sensors]
        self.sensor1_combo['values'] = sensor_names
        self.sensor2_combo['values'] = sensor_names
        
        # Выбираем датчики по умолчанию если не выбраны
        if not self.sensor1_combo.get() and sensor_names:
            self.sensor1_combo.set(sensor_names[0])
        if not self.sensor2_combo.get() and len(sensor_names) > 1:
            self.sensor2_combo.set(sensor_names[1])
        
        # Обновляем длительность в виджете заезда
        try:
            duration = int(self.duration_spinbox.get())
            if 5 <= duration <= 120:
                self.race_display.race_duration_sec = duration
                self.race_display.reset_display()
        except ValueError:
            pass
    
    def on_race_finished_callback(self):
        """Обработчик завершения заезда из RaceController."""
        # Логика, специфичная для тестового режима
        self.race_controller.on_race_finished()
        # Дополнительные действия для тестового режима, если нужны
    def on_controller_race_finished(self):
        """Обработчик завершения заезда из контроллера."""
        # Любая специфичная для окна логика
        pass
