"""
Окно тестового заезда.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import logging
import time

from gui.widgets.race_display import RaceDisplay

logger = logging.getLogger(__name__)


class TestRaceWindow:
    """Окно тестового заезда."""
    
    def __init__(self, parent, sensor_manager, tournament):
        self.parent = parent
        self.sensor_manager = sensor_manager
        self.tournament = tournament
        
        self.parent.title("Тестовый заезд")
        self.parent.geometry("1000x700")
        
        # Состояние заезда
        self.is_racing = False
        self.rider1_sensor = None
        self.rider2_sensor = None
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
        
        self.create_widgets()
        self.refresh()
        
        # Запускаем обновление данных
        self.update_sensor_data()
        
        logger.info("Окно тестового заезда открыто")
    
    def create_widgets(self):
        """Создание виджетов окна."""
        # Основной контейнер
        main_frame = ttk.Frame(self.parent, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Верхняя панель - настройки
        settings_frame = ttk.LabelFrame(main_frame, text="Настройки тестового заезда", padding="10")
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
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
        
        # Кнопки управления
        button_frame = ttk.Frame(settings_frame)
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
        
        self.reset_btn = ttk.Button(
            button_frame,
            text="Сбросить",
            command=self.reset_race,
            width=15
        )
        self.reset_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(
            button_frame,
            text="Закрыть",
            command=self.parent.destroy,
            width=15
        ).pack(side=tk.RIGHT)
        
        # Виджет заезда
        self.race_display = RaceDisplay(main_frame, race_duration_sec=40)
        self.race_display.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        self.race_display.set_race_finished_callback(self.on_race_finished)
        
        # Статусная строка
        self.status_label = ttk.Label(main_frame, text="Готов к тестовому заезду", relief=tk.SUNKEN)
        self.status_label.pack(fill=tk.X, pady=(5, 0))
    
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
    
    def update_sensor_data(self):
        """Обновление данных с датчиков в реальном времени."""
        if self.is_racing and self.rider1_sensor and self.rider2_sensor:
            try:
                # Получаем данные с датчиков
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
        
        # Повторяем через 100 мс
        self.parent.after(100, self.update_sensor_data)
    
    def start_race(self):
        """Старт тестового заезда."""
        logger.info("Начало тестового заезда")
        
        # Проверяем условия
        if not self._validate_race_start():
            return
        
        # Получаем выбранные датчики
        sensor1_name = self.sensor1_combo.get()
        sensor2_name = self.sensor2_combo.get()
        
        # Находим датчики по именам
        sensors = self.sensor_manager.get_all_sensors()
        self.rider1_sensor = next((s for s in sensors if s.name == sensor1_name), None)
        self.rider2_sensor = next((s for s in sensors if s.name == sensor2_name), None)
        
        if not self.rider1_sensor or not self.rider2_sensor:
            messagebox.showerror("Ошибка", "Не удалось найти выбранные датчики")
            return
        
        # Проверяем подключение датчиков
        if self.rider1_sensor.status.value != "connected":
            messagebox.showerror("Ошибка", f"Датчик '{sensor1_name}' не подключен")
            return
        
        if self.rider2_sensor.status.value != "connected":
            messagebox.showerror("Ошибка", f"Датчик '{sensor2_name}' не подключен")
            return
        
        # Получаем имена гонщиков
        rider1_name = self.rider1_entry.get().strip() or "Тест 1"
        rider2_name = self.rider2_entry.get().strip() or "Тест 2"
        
        # Обновляем длительность заезда
        try:
            duration = int(self.duration_spinbox.get())
            if 5 <= duration <= 120:
                self.race_display.race_duration_sec = duration
        except ValueError:
            duration = 40
        
        # Сбрасываем данные заезда на датчиках
        self.sensor_manager.reset_all_race_data()
        
        # Устанавливаем имена гонщиков
        self.race_display.set_riders(rider1_name, rider2_name)
        
        # Запускаем обратный отсчет
        self.is_racing = True
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
        
        self.start_btn.config(state=tk.DISABLED)
        self.cancel_btn.config(state=tk.NORMAL)
        self.reset_btn.config(state=tk.DISABLED)
        
        self.status_label.config(text="Обратный отсчет...", foreground="orange")
        
        logger.info(f"Тестовый заезд: {rider1_name} vs {rider2_name}, {duration} сек")
        self.race_display.start_countdown(3)
    
    def _validate_race_start(self):
        """Проверка условий для старта заезда."""
        # Проверяем, что выбраны датчики
        if not self.sensor1_combo.get():
            messagebox.showerror("Ошибка", "Выберите датчик для гонщика 1")
            return False
        
        if not self.sensor2_combo.get():
            messagebox.showerror("Ошибка", "Выберите датчик для гонщика 2")
            return False
        
        # Проверяем, что выбраны разные датчики
        if self.sensor1_combo.get() == self.sensor2_combo.get():
            messagebox.showerror("Ошибка", "Выберите разные датчики для гонщиков")
            return False
        
        # Проверяем длительность заезда
        try:
            duration = int(self.duration_spinbox.get())
            if duration < 5 or duration > 120:
                messagebox.showerror("Ошибка", "Длительность заезда должна быть от 5 до 120 секунд")
                return False
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную длительность заезда")
            return False
        
        return True
    
    def on_race_finished(self):
        """Обработчик завершения заезда."""
        logger.info("Тестовый заезд завершен")
        self.is_racing = False
        
        # Определяем победителя
        if self.rider1_distance > self.rider2_distance:
            self.race_display.set_winner(1, self.rider1_distance)
            logger.info(f"Победитель: гонщик 1 ({self.rider1_distance:.2f} м)")
        elif self.rider2_distance > self.rider1_distance:
            self.race_display.set_winner(2, self.rider2_distance)
            logger.info(f"Победитель: гонщик 2 ({self.rider2_distance:.2f} м)")
        else:
            self.race_display.set_tie(self.rider1_distance)
            logger.info(f"Ничья ({self.rider1_distance:.2f} м)")
        
        # Обновляем UI
        self.start_btn.config(state=tk.NORMAL)
        self.cancel_btn.config(state=tk.DISABLED)
        self.reset_btn.config(state=tk.NORMAL)
        
        self.status_label.config(text="Тестовый заезд завершен", foreground="green")
    
    def cancel_race(self):
        """Отмена заезда."""
        logger.info("Отмена тестового заезда")
        self.is_racing = False
        self.race_display.reset_display()
        
        self.start_btn.config(state=tk.NORMAL)
        self.cancel_btn.config(state=tk.DISABLED)
        self.reset_btn.config(state=tk.NORMAL)
        
        self.status_label.config(text="Заезд отменен", foreground="red")
    
    def reset_race(self):
        """Сброс заезда."""
        logger.info("Сброс тестового заезда")
        self.is_racing = False
        self.race_display.reset_display()
        self.sensor_manager.reset_all_race_data()
        
        self.start_btn.config(state=tk.NORMAL)
        self.cancel_btn.config(state=tk.DISABLED)
        self.reset_btn.config(state=tk.NORMAL)
        
        self.status_label.config(text="Готов к новому заезду", foreground="black")