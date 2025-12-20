"""
Виджет отображения заезда для зрителей.
Упрощенная версия с крупными элементами.
"""
import tkinter as tk
from tkinter import ttk, font
import logging
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class AudienceDisplay(ttk.Frame):
    """Виджет для отображения текущего заезда для зрителей."""
    
    def __init__(self, parent, race_duration_sec: int = 40, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.race_duration_sec = race_duration_sec
        self.current_time_sec = race_duration_sec
        self.is_racing = False
        self.countdown_active = False
        self.countdown_value = 3
        self.on_race_finished: Optional[Callable] = None
        
        # Данные гонщиков
        self.rider1_name = "Гонщик 1"
        self.rider2_name = "Гонщик 2"
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
        self.rider1_speed = 0.0
        self.rider2_speed = 0.0
        
        # Темная тема
        self.configure(style='Audience.TFrame')
        
        self.create_widgets()
        self.reset_display()
        
        logger.info("Виджет заезда для зрителей инициализирован")
    
    def create_widgets(self):
        """Создание виджетов отображения для зрителей."""
        # Основной контейнер с темным фоном
        main_frame = ttk.Frame(self, padding="30", style='Audience.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 1. ЗАГОЛОВОК ТУРНИРА
        title_frame = ttk.Frame(main_frame, style='Audience.TFrame')
        title_frame.pack(fill=tk.X, pady=(0, 30))
        
        self.title_label = ttk.Label(
            title_frame,
            text="🏆 GOLDSPRINT TOURNAMENT 🏆",
            style='AudienceTitle.TLabel'
        )
        self.title_label.pack()
        
        # 2. ТАЙМЕР ЗАЕЗДА (КРУПНЫЙ)
        timer_frame = ttk.LabelFrame(
            main_frame, 
            text="Время до финиша",
            padding="20",
            style='Audience.TLabelframe'
        )
        timer_frame.pack(fill=tk.X, pady=(0, 40))
        
        self.timer_label = ttk.Label(
            timer_frame,
            text="40.0",
            font=("Courier", 96, "bold"),  # ОЧЕНЬ КРУПНЫЙ
            foreground="#00FF00",  # Зеленый
            background="#000000"
        )
        self.timer_label.pack()
        
        # 3. ДАННЫЕ ГОНЩИКОВ (СИММЕТРИЧНО)
        data_frame = ttk.Frame(main_frame, style='Audience.TFrame')
        data_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 30))
        
        # Гонщик 1 (левый)
        rider1_frame = ttk.LabelFrame(
            data_frame, 
            text="ГОНЩИК 1",
            padding="25",
            style='Audience.TLabelframe'
        )
        rider1_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        # Имя гонщика 1
        self.rider1_name_label = ttk.Label(
            rider1_frame,
            text=self.rider1_name,
            font=("Arial", 32, "bold"),  # Крупный
            foreground="#00BFFF",  # Голубой
            background="#000000"
        )
        self.rider1_name_label.pack(pady=(0, 25))
        
        # Дистанция гонщика 1 (ОЧЕНЬ КРУПНО)
        dist1_frame = ttk.Frame(rider1_frame, style='Audience.TFrame')
        dist1_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(dist1_frame, text="ДИСТАНЦИЯ:", 
                 font=("Arial", 18),
                 foreground="#FFFFFF",
                 background="#000000").pack(anchor=tk.W)
        
        self.rider1_distance_label = ttk.Label(
            dist1_frame,
            text="0.00 м",
            font=("Courier", 42, "bold"),  # Очень крупный
            foreground="#00BFFF",
            background="#000000"
        )
        self.rider1_distance_label.pack(anchor=tk.W)
        
        # Скорость гонщика 1
        speed1_frame = ttk.Frame(rider1_frame, style='Audience.TFrame')
        speed1_frame.pack(fill=tk.X)
        
        ttk.Label(speed1_frame, text="СКОРОСТЬ:", 
                 font=("Arial", 18),
                 foreground="#FFFFFF",
                 background="#000000").pack(anchor=tk.W)
        
        self.rider1_speed_label = ttk.Label(
            speed1_frame,
            text="0.00 км/ч",
            font=("Courier", 36),
            foreground="#00BFFF",
            background="#000000"
        )
        self.rider1_speed_label.pack(anchor=tk.W)
        
        # ЦЕНТРАЛЬНЫЙ РАЗДЕЛИТЕЛЬ
        center_frame = ttk.Frame(data_frame, style='Audience.TFrame', width=100)
        center_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        # Индикатор лидера в центре
        self.leader_label = ttk.Label(
            center_frame,
            text="🏁",
            font=("Arial", 48, "bold"),
            foreground="#FFD700",  # Золотой
            background="#000000"
        )
        self.leader_label.pack(expand=True)
        
        # Гонщик 2 (правый)
        rider2_frame = ttk.LabelFrame(
            data_frame, 
            text="ГОНЩИК 2",
            padding="25",
            style='Audience.TLabelframe'
        )
        rider2_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(15, 0))
        
        # Имя гонщика 2
        self.rider2_name_label = ttk.Label(
            rider2_frame,
            text=self.rider2_name,
            font=("Arial", 32, "bold"),
            foreground="#FF4500",  # Оранжево-красный
            background="#000000"
        )
        self.rider2_name_label.pack(pady=(0, 25))
        
        # Дистанция гонщика 2
        dist2_frame = ttk.Frame(rider2_frame, style='Audience.TFrame')
        dist2_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(dist2_frame, text="ДИСТАНЦИЯ:", 
                 font=("Arial", 18),
                 foreground="#FFFFFF",
                 background="#000000").pack(anchor=tk.W)
        
        self.rider2_distance_label = ttk.Label(
            dist2_frame,
            text="0.00 м",
            font=("Courier", 42, "bold"),
            foreground="#FF4500",
            background="#000000"
        )
        self.rider2_distance_label.pack(anchor=tk.W)
        
        # Скорость гонщика 2
        speed2_frame = ttk.Frame(rider2_frame, style='Audience.TFrame')
        speed2_frame.pack(fill=tk.X)
        
        ttk.Label(speed2_frame, text="СКОРОСТЬ:", 
                 font=("Arial", 18),
                 foreground="#FFFFFF",
                 background="#000000").pack(anchor=tk.W)
        
        self.rider2_speed_label = ttk.Label(
            speed2_frame,
            text="0.00 км/ч",
            font=("Courier", 36),
            foreground="#FF4500",
            background="#000000"
        )
        self.rider2_speed_label.pack(anchor=tk.W)
        
        # 4. СТАТУС ЗАЕЗДА (внизу)
        status_frame = ttk.LabelFrame(
            main_frame,
            text="СТАТУС",
            padding="15",
            style='Audience.TLabelframe'
        )
        status_frame.pack(fill=tk.X)
        
        self.status_label = ttk.Label(
            status_frame,
            text="ГОТОВ К СТАРТУ",
            font=("Arial", 24, "bold"),
            foreground="#808080",  # Серый
            background="#000000"
        )
        self.status_label.pack()
        
        # 5. ОБРАТНЫЙ ОТСЧЕТ (перекрывающий)
        self.countdown_label = ttk.Label(
            self,
            text="",
            font=("Arial", 144, "bold"),  # ОГРОМНЫЙ
            foreground="#FF0000",
            background="#000000"
        )
    
    def set_riders(self, rider1_name: str, rider2_name: str):
        """Установка имен гонщиков."""
        self.rider1_name = rider1_name
        self.rider2_name = rider2_name
        self.rider1_name_label.config(text=rider1_name)
        self.rider2_name_label.config(text=rider2_name)
        logger.info(f"Установлены гонщики: {rider1_name} vs {rider2_name}")
    
    def update_rider_data(self, rider_num: int, distance_m: float, speed_kmh: float):
        """Обновление данных гонщика."""
        if rider_num == 1:
            self.rider1_distance = distance_m
            self.rider1_speed = speed_kmh
            self.rider1_distance_label.config(text=f"{distance_m:.1f} м")
            self.rider1_speed_label.config(text=f"{speed_kmh:.1f} км/ч")
        elif rider_num == 2:
            self.rider2_distance = distance_m
            self.rider2_speed = speed_kmh
            self.rider2_distance_label.config(text=f"{distance_m:.1f} м")
            self.rider2_speed_label.config(text=f"{speed_kmh:.1f} км/ч")
        
        # Обновляем индикатор лидера
        self._update_leader_indicator()
    
    def _update_leader_indicator(self):
        """Обновление индикатора лидера."""
        if self.rider1_distance > self.rider2_distance:
            diff = self.rider1_distance - self.rider2_distance
            self.leader_label.config(
                text=f"🏁\n{self.rider1_name}\n+{diff:.1f} м",
                foreground="#00BFFF"  # Цвет гонщика 1
            )
        elif self.rider2_distance > self.rider1_distance:
            diff = self.rider2_distance - self.rider1_distance
            self.leader_label.config(
                text=f"🏁\n{self.rider2_name}\n+{diff:.1f} м",
                foreground="#FF4500"  # Цвет гонщика 2
            )
        else:
            self.leader_label.config(
                text="🤝\nНИЧЬЯ",
                foreground="#FFFFFF"
            )
    
    def start_countdown(self, countdown_sec: int = 3):
        """Запуск обратного отсчета перед стартом."""
        if self.is_racing or self.countdown_active:
            return
        
        self.countdown_active = True
        self.countdown_value = countdown_sec
        
        # Показываем обратный отсчет по центру
        self.countdown_label.place(relx=0.5, rely=0.5, anchor='center')
        
        logger.info(f"Начат обратный отсчет: {countdown_sec} сек")
        self._update_countdown()
    
    def _update_countdown(self):
        """Обновление обратного отсчета."""
        if not self.countdown_active:
            return
        
        if self.countdown_value > 0:
            # Меняем цвет: 3,2 - оранжевый, 1 - красный
            color = "#FFA500" if self.countdown_value > 1 else "#FF0000"
            self.countdown_label.config(
                text=str(self.countdown_value),
                foreground=color
            )
            self.countdown_value -= 1
            self.after(1000, self._update_countdown)
        elif self.countdown_value == 0:
            self.countdown_label.config(text="GO!", foreground="#00FF00")
            self.countdown_value -= 1
            self.after(500, self._finish_countdown)
    
    def _finish_countdown(self):
        """Завершение обратного отсчета и старт заезда."""
        self.countdown_active = False
        self.countdown_label.place_forget()  # Скрываем
        
        # Запускаем заезд
        self.start_race()
    
    def start_race(self):
        """Старт заезда."""
        if self.is_racing:
            return
        
        self.is_racing = True
        self.current_time_sec = self.race_duration_sec
        self.status_label.config(text="ЗАЕЗД ИДЁТ!", foreground="#00FF00")
        
        logger.info(f"Старт заезда! Длительность: {self.race_duration_sec} сек")
        self._update_timer()
    
    def _update_timer(self):
        """Обновление таймера заезда."""
        if not self.is_racing:
            return
        
        if self.current_time_sec > 0:
            # Отображаем время
            time_display = f"{self.current_time_sec}.0"
            self.timer_label.config(text=time_display)
            
            # Меняем цвет при малом времени
            if self.current_time_sec <= 10:
                self.timer_label.config(foreground="#FF0000")  # Красный
            elif self.current_time_sec <= 20:
                self.timer_label.config(foreground="#FFA500")  # Оранжевый
            
            self.current_time_sec -= 1
            self.after(1000, self._update_timer)
        else:
            # Заезд завершен
            self.finish_race()
    
    def finish_race(self):
        """Завершение заезда."""
        self.is_racing = False
        self.timer_label.config(text="0.0", foreground="#FF0000")
        self.status_label.config(text="ФИНИШ!", foreground="#0000FF")
        
        logger.info("Заезд завершен")
        
        # Вызываем callback если есть
        if self.on_race_finished:
            self.on_race_finished()
    
    def reset_display(self):
        """Сброс отображения к начальному состоянию."""
        self.is_racing = False
        self.countdown_active = False
        self.current_time_sec = self.race_duration_sec
        
        # Сброс таймера
        self.timer_label.config(
            text=f"{self.race_duration_sec}.0",
            foreground="#00FF00"
        )
        
        # Сброс данных гонщиков
        self.rider1_distance = 0.0
        self.rider1_speed = 0.0
        self.rider2_distance = 0.0
        self.rider2_speed = 0.0
        
        self.rider1_distance_label.config(text="0.0 м")
        self.rider1_speed_label.config(text="0.0 км/ч")
        self.rider2_distance_label.config(text="0.0 м")
        self.rider2_speed_label.config(text="0.0 км/ч")
        
        # Сброс статуса
        self.status_label.config(text="ГОТОВ К СТАРТУ", foreground="#808080")
        self.leader_label.config(text="🏁", foreground="#FFD700")
        
        logger.info("Отображение заезда сброшено")
    
    def set_race_finished_callback(self, callback: Callable):
        """Установка callback'а для завершения заезда."""
        self.on_race_finished = callback
    
    def update_from_data(self, rider1_data: dict, rider2_data: dict):
        """Обновление данных из словарей."""
        # Обновляем гонщика 1
        if 'name' in rider1_data:
            self.rider1_name = rider1_data['name']
            self.rider1_name_label.config(text=self.rider1_name)
        
        if 'speed_kmh' in rider1_data:
            self.rider1_speed = rider1_data['speed_kmh']
            self.rider1_speed_label.config(text=f"{self.rider1_speed:.1f} км/ч")
        
        if 'distance_m' in rider1_data:
            self.rider1_distance = rider1_data['distance_m']
            self.rider1_distance_label.config(text=f"{self.rider1_distance:.1f} м")
        
        # Обновляем гонщика 2
        if 'name' in rider2_data:
            self.rider2_name = rider2_data['name']
            self.rider2_name_label.config(text=self.rider2_name)
        
        if 'speed_kmh' in rider2_data:
            self.rider2_speed = rider2_data['speed_kmh']
            self.rider2_speed_label.config(text=f"{self.rider2_speed:.1f} км/ч")
        
        if 'distance_m' in rider2_data:
            self.rider2_distance = rider2_data['distance_m']
            self.rider2_distance_label.config(text=f"{self.rider2_distance:.1f} м")
        
        # Обновляем индикатор лидера
        self._update_leader_indicator()