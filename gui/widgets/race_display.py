"""
Виджет отображения заезда.
"""
import tkinter as tk
from tkinter import ttk, font
import logging
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class RaceDisplay(ttk.Frame):
    """Виджет для отображения текущего заезда."""
    
    def __init__(self, parent, race_duration_sec: int = 40, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.race_duration_sec = race_duration_sec
        self.current_time_sec = race_duration_sec
        self.is_racing = False
        self.countdown_active = False
        self.countdown_value = 3
        self.on_race_finished: Optional[Callable] = None
        
        self.create_widgets()
        self.reset_display()
        
        logger.info("Виджет заезда инициализирован")
    
    def create_widgets(self):
        """Создание виджетов отображения."""
        # Основной контейнер
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Верхняя часть - таймер
        timer_frame = ttk.LabelFrame(main_frame, text="Таймер заезда", padding="10")
        timer_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.timer_label = ttk.Label(
            timer_frame,
            text="40.0",
            font=("Courier", 48, "bold"),
            foreground="black"
        )
        self.timer_label.pack()
        
        # Обратный отсчет (3-2-1-GO!)
        self.countdown_label = ttk.Label(
            timer_frame,
            text="",
            font=("Arial", 72, "bold"),
            foreground="red"
        )
        self.countdown_label.pack()
        
        # Средняя часть - данные гонщиков
        data_frame = ttk.Frame(main_frame)
        data_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Гонщик 1 (левый)
        self.rider1_frame = ttk.LabelFrame(data_frame, text="Гонщик 1", padding="15")
        self.rider1_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.rider1_name_label = ttk.Label(
            self.rider1_frame,
            text="Не назначен",
            font=("Arial", 16, "bold")
        )
        self.rider1_name_label.pack(pady=(0, 15))
        
        # Дистанция гонщика 1
        ttk.Label(self.rider1_frame, text="Дистанция:").pack(anchor=tk.W)
        self.rider1_distance_label = ttk.Label(
            self.rider1_frame,
            text="0.00 м",
            font=("Courier", 24),
            foreground="blue"
        )
        self.rider1_distance_label.pack(anchor=tk.W, pady=(0, 10))
        
        # Скорость гонщика 1
        ttk.Label(self.rider1_frame, text="Скорость:").pack(anchor=tk.W)
        self.rider1_speed_label = ttk.Label(
            self.rider1_frame,
            text="0.00 км/ч",
            font=("Courier", 18)
        )
        self.rider1_speed_label.pack(anchor=tk.W)
        
        # Гонщик 2 (правый)
        self.rider2_frame = ttk.LabelFrame(data_frame, text="Гонщик 2", padding="15")
        self.rider2_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        self.rider2_name_label = ttk.Label(
            self.rider2_frame,
            text="Не назначен",
            font=("Arial", 16, "bold")
        )
        self.rider2_name_label.pack(pady=(0, 15))
        
        # Дистанция гонщика 2
        ttk.Label(self.rider2_frame, text="Дистанция:").pack(anchor=tk.W)
        self.rider2_distance_label = ttk.Label(
            self.rider2_frame,
            text="0.00 м",
            font=("Courier", 24),
            foreground="red"
        )
        self.rider2_distance_label.pack(anchor=tk.W, pady=(0, 10))
        
        # Скорость гонщика 2
        ttk.Label(self.rider2_frame, text="Скорость:").pack(anchor=tk.W)
        self.rider2_speed_label = ttk.Label(
            self.rider2_frame,
            text="0.00 км/ч",
            font=("Courier", 18)
        )
        self.rider2_speed_label.pack(anchor=tk.W)
        
        # Нижняя часть - результат
        result_frame = ttk.LabelFrame(main_frame, text="Результат", padding="10")
        result_frame.pack(fill=tk.X)
        
        self.result_label = ttk.Label(
            result_frame,
            text="Готов к старту",
            font=("Arial", 14),
            foreground="gray"
        )
        self.result_label.pack()
        
        # Индикатор победителя
        self.winner_indicator = ttk.Label(
            result_frame,
            text="",
            font=("Arial", 18, "bold")
        )
        self.winner_indicator.pack(pady=(10, 0))
    
    def set_riders(self, rider1_name: str, rider2_name: str):
        """Установка имен гонщиков."""
        self.rider1_name_label.config(text=rider1_name)
        self.rider2_name_label.config(text=rider2_name)
        logger.info(f"Установлены гонщики: {rider1_name} vs {rider2_name}")
    
    def update_rider_data(self, rider_num: int, distance_m: float, speed_kmh: float):
        """Обновление данных гонщика."""
        if rider_num == 1:
            self.rider1_distance_label.config(text=f"{distance_m:.2f} м")
            self.rider1_speed_label.config(text=f"{speed_kmh:.2f} км/ч")
        elif rider_num == 2:
            self.rider2_distance_label.config(text=f"{distance_m:.2f} м")
            self.rider2_speed_label.config(text=f"{speed_kmh:.2f} км/ч")
    
    def start_countdown(self, countdown_sec: int = 3):
        """Запуск обратного отсчета перед стартом."""
        if self.is_racing or self.countdown_active:
            return
        
        self.countdown_active = True
        self.countdown_value = countdown_sec
        self.timer_label.pack_forget()  # Скрываем основной таймер
        
        logger.info(f"Начат обратный отсчет: {countdown_sec} сек")
        self._update_countdown()
    
    def _update_countdown(self):
        """Обновление обратного отсчета."""
        if not self.countdown_active:
            return
        
        if self.countdown_value > 0:
            self.countdown_label.config(
                text=str(self.countdown_value),
                foreground="red"
            )
            self.countdown_value -= 1
            self.after(1000, self._update_countdown)
        elif self.countdown_value == 0:
            self.countdown_label.config(text="GO!", foreground="green")
            self.countdown_value -= 1
            self.after(500, self._finish_countdown)
    
    def _finish_countdown(self):
        """Завершение обратного отсчета и старт заезда."""
        self.countdown_active = False
        self.countdown_label.config(text="")
        self.timer_label.pack()  # Показываем основной таймер
        
        # Запускаем заезд
        self.start_race()
    
    def start_race(self):
        """Старт заезда."""
        if self.is_racing:
            return
        
        self.is_racing = True
        self.current_time_sec = self.race_duration_sec
        self.result_label.config(text="Заезд начался!", foreground="green")
        self.winner_indicator.config(text="")
        
        logger.info(f"Старт заезда! Длительность: {self.race_duration_sec} сек")
        self._update_timer()
    
    def _update_timer(self):
        """Обновление таймера заезда."""
        if not self.is_racing:
            return
        
        if self.current_time_sec > 0:
            # Отображаем время с десятыми секундами
            time_display = f"{self.current_time_sec}.0"
            self.timer_label.config(text=time_display)
            
            # Меняем цвет при малом времени
            if self.current_time_sec <= 10:
                self.timer_label.config(foreground="red")
            elif self.current_time_sec <= 20:
                self.timer_label.config(foreground="orange")
            
            self.current_time_sec -= 1
            self.after(1000, self._update_timer)
        else:
            # Заезд завершен
            self.finish_race()
    
    def finish_race(self):
        """Завершение заезда."""
        self.is_racing = False
        self.timer_label.config(text="0.0", foreground="red")
        self.result_label.config(text="Заезд завершен!", foreground="blue")
        
        logger.info("Заезд завершен")
        
        # Вызываем callback если есть
        if self.on_race_finished:
            self.on_race_finished()
    
    def set_winner(self, rider_num: int, distance_m: float):
        """Установка победителя."""
        if rider_num == 1:
            winner_name = self.rider1_name_label.cget("text")
            self.winner_indicator.config(
                text=f"🏆 Победитель: {winner_name} ({distance_m:.2f} м)",
                foreground="blue"
            )
            logger.info(f"Победитель: {winner_name} (дистанция: {distance_m:.2f} м)")
        elif rider_num == 2:
            winner_name = self.rider2_name_label.cget("text")
            self.winner_indicator.config(
                text=f"🏆 Победитель: {winner_name} ({distance_m:.2f} м)",
                foreground="red"
            )
            logger.info(f"Победитель: {winner_name} (дистанция: {distance_m:.2f} м)")
    
    def set_tie(self, distance_m: float):
        """Установка ничьей."""
        self.winner_indicator.config(
            text=f"🤝 Ничья! Оба проехали {distance_m:.2f} м",
            foreground="purple"
        )
        logger.info(f"Ничья! Дистанция: {distance_m:.2f} м")
    
    def reset_display(self):
        """Сброс отображения к начальному состоянию."""
        self.is_racing = False
        self.countdown_active = False
        self.current_time_sec = self.race_duration_sec
        
        # Сброс таймера
        self.timer_label.config(
            text=f"{self.race_duration_sec}.0",
            foreground="black"
        )
        self.countdown_label.config(text="")
        
        # Сброс данных гонщиков
        self.rider1_distance_label.config(text="0.00 м")
        self.rider1_speed_label.config(text="0.00 км/ч")
        self.rider2_distance_label.config(text="0.00 м")
        self.rider2_speed_label.config(text="0.00 км/ч")
        
        # Сброс результата
        self.result_label.config(text="Готов к старту", foreground="gray")
        self.winner_indicator.config(text="")
        
        logger.info("Отображение заезда сброшено")
    
    def set_race_finished_callback(self, callback: Callable):
        """Установка callback'а для завершения заезда."""
        self.on_race_finished = callback