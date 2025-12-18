"""
Базовый контроллер управления заездом.
"""
import tkinter as tk
from tkinter import ttk
import logging
from typing import Optional, Callable, Any

logger = logging.getLogger(__name__)


class BaseRaceController:
    """Базовый контроллер управления заездом."""
    
    def __init__(self, sensor_manager, race_display):
        self.sensor_manager = sensor_manager
        self.race_display = race_display
        
        # Состояние заезда
        self._is_racing = False
        self._rider1_sensor = None
        self._rider2_sensor = None
        self._rider1_distance = 0.0
        self._rider2_distance = 0.0
        
        # UI элементы
        self.start_btn: Optional[ttk.Button] = None
        self.cancel_btn: Optional[ttk.Button] = None
        self.reset_btn: Optional[ttk.Button] = None
        self.status_label: Optional[ttk.Label] = None
        
        # Колбэки
        self.on_race_finished_callback: Optional[Callable] = None
        self.on_race_started_callback: Optional[Callable] = None
        self.on_race_cancelled_callback: Optional[Callable] = None
        
        # Таймер обновления
        self._update_timer_id = None
    
    # --- Свойства состояния ---
    @property
    def is_racing(self):
        """Флаг активного заезда."""
        return self._is_racing
    
    @is_racing.setter
    def is_racing(self, value):
        self._is_racing = value
    
    @property
    def rider1_sensor(self):
        """Датчик гонщика 1."""
        return self._rider1_sensor
    
    @rider1_sensor.setter
    def rider1_sensor(self, sensor):
        self._rider1_sensor = sensor
    
    @property
    def rider2_sensor(self):
        """Датчик гонщика 2."""
        return self._rider2_sensor
    
    @rider2_sensor.setter
    def rider2_sensor(self, sensor):
        self._rider2_sensor = sensor
    
    @property
    def rider1_distance(self):
        """Дистанция гонщика 1."""
        return self._rider1_distance
    
    @rider1_distance.setter
    def rider1_distance(self, distance):
        self._rider1_distance = distance
    
    @property
    def rider2_distance(self):
        """Дистанция гонщика 2."""
        return self._rider2_distance
    
    @rider2_distance.setter
    def rider2_distance(self, distance):
        self._rider2_distance = distance
    
    # --- Абстрактные методы (должны быть реализованы) ---
    def start_race(self, **kwargs):
        """Старт заезда."""
        raise NotImplementedError("Метод должен быть реализован в адаптере")
    
    def cancel_race(self):
        """Отмена заезда."""
        raise NotImplementedError("Метод должен быть реализован в адаптере")
    
    def reset_race(self):
        """Сброс заезда."""
        raise NotImplementedError("Метод должен быть реализован в адаптере")
    
    def on_race_finished(self):
        """Обработчик завершения заезда."""
        raise NotImplementedError("Метод должен быть реализован в адаптере")
    
    def validate_race_start(self) -> tuple[bool, str]:
        """Проверка условий для старта заезда."""
        raise NotImplementedError("Метод должен быть реализован в адаптере")
    
    # --- Общие методы для всех контроллеров ---
    def update_sensor_data(self):
        """Обновление данных с датчиков в реальном времени."""
        if self.is_racing and self.rider1_sensor and self.rider2_sensor:
            try:
                data1 = self.rider1_sensor.data
                data2 = self.rider2_sensor.data
                
                # Обновляем отображение
                self.race_display.update_rider_data(1, data1.distance_m, data1.speed_kmh)
                self.race_display.update_rider_data(2, data2.distance_m, data2.speed_kmh)
                
                # Сохраняем финальные дистанции
                self.rider1_distance = data1.distance_m
                self.rider2_distance = data2.distance_m
                
            except Exception as e:
                logger.error(f"Ошибка обновления данных датчиков: {e}")
        
        # Запускаем следующий цикл обновления (если окно еще существует)
        if self.race_display and self.race_display.winfo_exists():
            self._update_timer_id = self.race_display.after(100, self.update_sensor_data)
        else:
            self.stop_sensor_updates()
    
    def stop_sensor_updates(self):
        """Остановка обновления данных с датчиков."""
        if self._update_timer_id and self.race_display:
            self.race_display.after_cancel(self._update_timer_id)
            self._update_timer_id = None
    
    def create_control_panel(self, parent_frame, include_reset=True):
        """
        Создание панели управления.
        
        Args:
            parent_frame: Родительский фрейм
            include_reset: Включать ли кнопку "Сбросить"
        """
        button_frame = ttk.Frame(parent_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.start_btn = ttk.Button(
            button_frame,
            text="Старт заезда",
            command=self.start_race,
            width=15
        )
        self.start_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.cancel_btn = ttk.Button(
            button_frame,
            text="Отмена",
            command=self.cancel_race,
            width=15,
            state=tk.DISABLED
        )
        self.cancel_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        if include_reset:
            self.reset_btn = ttk.Button(
                button_frame,
                text="Сбросить",
                command=self.reset_race,
                width=15
            )
            self.reset_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # Статусная строка
        self.status_label = ttk.Label(parent_frame, text="Готов", relief=tk.SUNKEN)
        self.status_label.pack(fill=tk.X, pady=(5, 0))
    
    def update_status(self, text, color="black"):
        """Обновление статусной строки."""
        if self.status_label:
            self.status_label.config(text=text, foreground=color)
    
    def update_buttons_state(self, racing=False):
        """Обновление состояния кнопок."""
        if self.start_btn:
            self.start_btn.config(state=tk.DISABLED if racing else tk.NORMAL)
        if self.cancel_btn:
            self.cancel_btn.config(state=tk.NORMAL if racing else tk.DISABLED)
    
    def set_riders(self, rider1_name: str, rider2_name: str):
        """Установка имен гонщиков."""
        if self.race_display:
            self.race_display.set_riders(rider1_name, rider2_name)
    
    def start_countdown(self, seconds=3):
        """Запуск обратного отсчета."""
        if self.race_display:
            self.race_display.start_countdown(seconds)
    
    def cleanup(self):
        """Очистка ресурсов."""
        self.stop_sensor_updates()
        logger.debug("Контроллер заезда очищен")