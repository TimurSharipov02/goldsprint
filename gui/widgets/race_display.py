"""
Виджет отображения заезда.
"""
import tkinter as tk
from tkinter import ttk, font
import math
import logging
from typing import Optional, Callable, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class Point:
    """Точка на холсте."""
    x: float
    y: float


class RaceDial:
    """Циферблат для визуализации гонки."""
    
    def __init__(self, canvas, width: int = 400, height: int = 400):
        self.canvas = canvas
        self.width = width
        self.height = height
        self.center = Point(width // 2, height // 2)
        self.radius = min(width, height) // 2 - 35  # Подобрал радиус
        
        
        # Максимальная дистанция (полный круг)
        self.max_distance_m = 333.0
        
        # Градиентные цвета
        self.colors = {
            'dial_bg': '#ffffff',
            'dial_outline': '#2c3e50',
            'center_circle': '#34495e',
            'track': 'linear-gradient(180deg, #ecf0f1 0%, #bdc3c7 100%)',
            'track_outline': '#7f8c8d',
            'scale_major': '#2c3e50',
            'scale_minor': '#95a5a6',
            'numbers': '#2c3e50',
            'rider1': '#3498db',  # Синий
            'rider2': '#e74c3c',  # Красный
            'rider1_glow': '#2980b9',
            'rider2_glow': '#c0392b',
            'start_line': '#27ae60',
            'finish_line': '#e74c3c',
            'lap_marker': '#f39c12'
        }
        
        # ID элементов на холсте
        self.track = None
        self.scale_lines = []
        self.number_texts = []
        self.rider1_line = None
        self.rider2_line = None
        self.rider1_marker = None
        self.rider2_marker = None
        self.rider1_glow = []
        self.rider2_glow = []
        
        self.create_dial()
    
    def create_dial(self):
        """Создание красивого циферблата."""
        # Фон с градиентом (имитация)
        self.canvas.create_rectangle(0, 0, self.width, self.height, 
                                fill='#f8f9fa', outline='')
        
        # Дорожка (кольцо с градиентным эффектом)
        track_width = 25
        track_radius = self.radius - 5
        
        # Внешняя обводка дорожки
        self.track = self.canvas.create_oval(
            self.center.x - track_radius,
            self.center.y - track_radius,
            self.center.x + track_radius,
            self.center.y + track_radius,
            fill='#ecf0f1',
            outline=self.colors['track_outline'],
            width=2
        )
        
        # Внутренняя обводка дорожки
        inner_track_radius = track_radius - track_width
        self.canvas.create_oval(
            self.center.x - inner_track_radius,
            self.center.y - inner_track_radius,
            self.center.x + inner_track_radius,
            self.center.y + inner_track_radius,
            fill='#ffffff',
            outline=self.colors['track_outline'],
            width=1
        )
        
        # Деления и цифры (как на спортивном таймере)

        # Центральный круг с градиентным эффектом
        center_size = 15
        self.canvas.create_oval(
            self.center.x - center_size,
            self.center.y - center_size,
            self.center.x + center_size,
            self.center.y + center_size,
            fill=self.colors['center_circle'],
            outline=self.colors['dial_outline'],
            width=2
        )
        
        # Более светлый внутренний круг
        self.canvas.create_oval(
            self.center.x - center_size + 3,
            self.center.y - center_size + 3,
            self.center.x + center_size - 3,
            self.center.y + center_size - 3,
            fill='#4a6572',
            outline=''
        )
        
        # Стартовая линия (зеленая, толстая)
        start_angle = math.radians(-90)
        start_x1 = self.center.x + (track_radius - track_width + 2) * math.cos(start_angle)
        start_y1 = self.center.y + (track_radius - track_width + 2) * math.sin(start_angle)
        start_x2 = self.center.x + (track_radius - 2) * math.cos(start_angle)
        start_y2 = self.center.y + (track_radius - 2) * math.sin(start_angle)
        
        self.canvas.create_line(
            start_x1, start_y1, start_x2, start_y2,
            fill=self.colors['start_line'],
            width=8,
            capstyle=tk.ROUND
        )
        
        
        # Текстовые метки старта и финиша
        self.canvas.create_text(
            self.center.x, self.center.y - track_radius + 40,
            text="333м",
            fill=self.colors['start_line'],
            font=("Arial", 20, "bold"),
            angle=0
        )
        
        
        
        # Текст в центре - ДОБАВЛЕН ПОСЛЕ ВСЕХ ЭЛЕМЕНТОВ И С ПРАВИЛЬНЫМ Z-ORDER
        # Создаем фон для текста для лучшей читаемости
        text_bg_radius = 40
        self.canvas.create_oval(
            self.center.x - text_bg_radius,
            self.center.y - text_bg_radius,
            self.center.x + text_bg_radius,
            self.center.y + text_bg_radius,
            fill='#ffffff',
            outline='#bdc3c7',
            width=1
        )
        
        # Создаем текстовые метки с правильными координатами
        # center_text_y_offset = -10  # Смещение для первой строки
        # self.canvas.create_text(
        #     self.center.x, self.center.y + center_text_y_offset,
        #     text="333 м",
        #     fill=self.colors['numbers'],
        #     font=("Arial", 12, "bold"),
        #     justify=tk.CENTER
        # )


    def update_riders(self, distance1_m: float, distance2_m: float):
        """Обновление позиций гонщиков на циферблате."""
        # Удаляем старые элементы
        if self.rider1_line:
            self.canvas.delete(self.rider1_line)
        if self.rider2_line:
            self.canvas.delete(self.rider2_line)
        if self.rider1_marker:
            self.canvas.delete(self.rider1_marker)
        if self.rider2_marker:
            self.canvas.delete(self.rider2_marker)
        
        for glow in self.rider1_glow:
            self.canvas.delete(glow)
        for glow in self.rider2_glow:
            self.canvas.delete(glow)
        
        self.rider1_glow.clear()
        self.rider2_glow.clear()
        
        # Рассчитываем углы для гонщиков
        angle1 = (distance1_m % self.max_distance_m) / self.max_distance_m * 360
        angle2 = (distance2_m % self.max_distance_m) / self.max_distance_m * 360
        
        rad1 = math.radians(angle1 - 90)
        rad2 = math.radians(angle2 - 90)
        
        # Длина линий (от центра до внешнего края дорожки)
        line_length = self.radius - 30
        marker_radius = self.radius - 15
        
        # Координаты концов линий
        x1 = self.center.x + line_length * math.cos(rad1)
        y1 = self.center.y + line_length * math.sin(rad1)
        x2 = self.center.x + line_length * math.cos(rad2)
        y2 = self.center.y + line_length * math.sin(rad2)
        
        # Рисуем свечение для линий
        for i in range(3, 0, -1):
            glow_width = 2 + i * 2
            alpha = 0.3 - i * 0.08
            
            # Свечение гонщика 1
            glow1 = self.canvas.create_line(
                self.center.x, self.center.y, x1, y1,
                fill=self._apply_alpha(self.colors['rider1'], alpha),
                width=glow_width,
                capstyle=tk.ROUND
            )
            self.rider1_glow.append(glow1)
            
            # Свечение гонщика 2
            glow2 = self.canvas.create_line(
                self.center.x, self.center.y, x2, y2,
                fill=self._apply_alpha(self.colors['rider2'], alpha),
                width=glow_width,
                capstyle=tk.ROUND
            )
            self.rider2_glow.append(glow2)
        
        # Основные линии гонщиков
        self.rider1_line = self.canvas.create_line(
            self.center.x, self.center.y, x1, y1,
            fill=self.colors['rider1'],
            width=8,
            capstyle=tk.ROUND
        )
        
        self.rider2_line = self.canvas.create_line(
            self.center.x, self.center.y, x2, y2,
            fill=self.colors['rider2'],
            width=8,
            capstyle=tk.ROUND
        )
        
        # Маркеры на внешней дорожке
        marker_size = 14
        
        # Маркер гонщика 1 с обводкой
        marker_x1 = self.center.x + marker_radius * math.cos(rad1) - marker_size/2
        marker_y1 = self.center.y + marker_radius * math.sin(rad1) - marker_size/2
        marker_x2 = marker_x1 + marker_size
        marker_y2 = marker_y1 + marker_size
        
        # Внешняя обводка маркера
        self.canvas.create_oval(
            marker_x1 - 2, marker_y1 - 2,
            marker_x2 + 2, marker_y2 + 2,
            fill='white',
            outline='white',
            width=0
        )
        
        self.rider1_marker = self.canvas.create_oval(
            marker_x1, marker_y1, marker_x2, marker_y2,
            fill=self.colors['rider1'],
            outline='white',
            width=2
        )
        
        # Маркер гонщика 2 с обводкой
        marker_x1 = self.center.x + marker_radius * math.cos(rad2) - marker_size/2
        marker_y1 = self.center.y + marker_radius * math.sin(rad2) - marker_size/2
        marker_x2 = marker_x1 + marker_size
        marker_y2 = marker_y1 + marker_size
        
        # Внешняя обводка маркера
        self.canvas.create_oval(
            marker_x1 - 2, marker_y1 - 2,
            marker_x2 + 2, marker_y2 + 2,
            fill='white',
            outline='white',
            width=0
        )
        
        self.rider2_marker = self.canvas.create_oval(
            marker_x1, marker_y1, marker_x2, marker_y2,
            fill=self.colors['rider2'],
            outline='white',
            width=2
        )
    
    def _apply_alpha(self, color: str, alpha: float) -> str:
        """Применяет альфа-канал к цвету (имитация)."""
        # Простая имитация прозрачности через смешивание с белым
        if color.startswith('#'):
            r = int(color[1:3], 16)
            g = int(color[3:5], 16)
            b = int(color[5:7], 16)
            
            r = int(r * alpha + 255 * (1 - alpha))
            g = int(g * alpha + 255 * (1 - alpha))
            b = int(b * alpha + 255 * (1 - alpha))
            
            return f'#{r:02x}{g:02x}{b:02x}'
        return color
    
    def reset(self):
        """Сброс циферблата к начальному состоянию."""
        self.update_riders(0, 0)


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
        
        # Данные гонщиков
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
        self.rider1_speed = 0.0
        self.rider2_speed = 0.0
        
        self.create_widgets()
        self.reset_display()
        
        logger.info("Виджет заезда инициализирован")

    def create_widgets(self):
        """Создание виджетов отображения."""
        # Настройка стиля для красивого отображения
        self._setup_styles()
        
        # Основной контейнер
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Сетка 3 колонки
        main_frame.columnconfigure(0, weight=1)  # Левая панель
        main_frame.columnconfigure(1, weight=2)  # Центральная панель
        main_frame.columnconfigure(2, weight=1)  # Правая панель
        main_frame.rowconfigure(0, weight=1)
        
        # ЛЕВАЯ ПАНЕЛЬ - ГОНЩИК 1
        left_panel = ttk.Frame(main_frame, style='Card.TFrame')
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=5)
        
        # Заголовок гонщика 1
        rider1_header = ttk.Frame(left_panel, style='Header.TFrame')
        rider1_header.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(rider1_header, text="ГОНЩИК 1", 
                style='RiderHeader.TLabel').pack(pady=10)
        
        self.rider1_name_label = ttk.Label(
            rider1_header,
            text="Не назначен",
            style='RiderName.TLabel'
        )
        self.rider1_name_label.pack()
        
        # Данные гонщика 1
        data_frame1 = ttk.Frame(left_panel)
        data_frame1.pack(fill=tk.BOTH, expand=True, padx=20)
        
        # Дистанция
        dist_card1 = ttk.Frame(data_frame1, style='MetricCard.TFrame')
        dist_card1.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(dist_card1, text="ДИСТАНЦИЯ", 
                style='MetricTitle.TLabel').pack(pady=(10, 5))
        
        self.rider1_distance_label = ttk.Label(
            dist_card1,
            text="0.00",
            style='MetricValue.TLabel'
        )
        self.rider1_distance_label.pack()
        
        ttk.Label(dist_card1, text="метров", 
                style='MetricUnit.TLabel').pack(pady=(0, 10))
        
        # Скорость
        speed_card1 = ttk.Frame(data_frame1, style='MetricCard.TFrame')
        speed_card1.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(speed_card1, text="СКОРОСТЬ", 
                style='MetricTitle.TLabel').pack(pady=(10, 5))
        
        self.rider1_speed_label = ttk.Label(
            speed_card1,
            text="0.00",
            style='MetricValue.TLabel'
        )
        self.rider1_speed_label.pack()
        
        ttk.Label(speed_card1, text="км/ч", 
                style='MetricUnit.TLabel').pack(pady=(0, 10))
        
        # Круги
        laps_card1 = ttk.Frame(data_frame1, style='MetricCard.TFrame')
        laps_card1.pack(fill=tk.X)
        
        ttk.Label(laps_card1, text="КРУГИ", 
                style='MetricTitle.TLabel').pack(pady=(10, 5))
        
        self.rider1_laps_label = ttk.Label(
            laps_card1,
            text="0",
            style='LapValue.TLabel'
        )
        self.rider1_laps_label.pack(pady=(0, 10))
        
        # ЦЕНТРАЛЬНАЯ ПАНЕЛЬ
        center_panel = ttk.Frame(main_frame, style='Card.TFrame')
        center_panel.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        
        # ВЕРХ: Таймер
        timer_frame = ttk.Frame(center_panel)
        timer_frame.pack(fill=tk.X, pady=(10, 0))  # Убрали отступ снизу
        
        timer_display = ttk.Frame(timer_frame, style='Timer.TFrame')
        timer_display.pack(pady=(0, 5))  # Отступ только снизу
        
        self.timer_label = ttk.Label(
            timer_display,
            text=f"{self.race_duration_sec}.0",
            style='TimerValue.TLabel'
        )
        self.timer_label.pack()
        
        # Обратный отсчет
        self.countdown_label = ttk.Label(
            timer_frame,
            text="",
            style='Countdown.TLabel'
        )
        self.countdown_label.pack()
        
        # ЦЕНТР: Циферблат (занимает всё оставшееся пространство)
        dial_frame = ttk.Frame(center_panel)
        dial_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 5))  # Убрали отступ сверху
        
        # Увеличиваем размер циферблата для лучшего использования пространства
        self.dial_canvas = tk.Canvas(
            dial_frame,
            width=420,  # Увеличили размер
            height=420,
            bg='white',
            highlightthickness=0
        )
        # Центрируем циферблат по горизонтали
        self.dial_canvas.pack(side=tk.TOP, pady=(0, 0))
        
        # Создаем циферблат
        self.race_dial = RaceDial(self.dial_canvas, width=420, height=420)
        
        # НИЗ: Результат
        result_frame = ttk.Frame(center_panel)
        result_frame.pack(fill=tk.X, pady=(0, 10), padx=10)
        
        self.result_label = ttk.Label(
            result_frame,
            text="ГОТОВ К СТАРТУ",
            style='Status.TLabel'
        )
        self.result_label.pack(side=tk.LEFT)
        
        self.winner_indicator = ttk.Label(
            result_frame,
            text="",
            style='Winner.TLabel'
        )
        self.winner_indicator.pack(side=tk.RIGHT)
        
        # ПРАВАЯ ПАНЕЛЬ - ГОНЩИК 2
        right_panel = ttk.Frame(main_frame, style='Card.TFrame')
        right_panel.grid(row=0, column=2, sticky="nsew", padx=(5, 0), pady=5)
        
        # Заголовок гонщика 2
        rider2_header = ttk.Frame(right_panel, style='Header.TFrame')
        rider2_header.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(rider2_header, text="ГОНЩИК 2", 
                style='RiderHeader.TLabel').pack(pady=10)
        
        self.rider2_name_label = ttk.Label(
            rider2_header,
            text="Не назначен",
            style='RiderName.TLabel'
        )
        self.rider2_name_label.pack()
        
        # Данные гонщика 2
        data_frame2 = ttk.Frame(right_panel)
        data_frame2.pack(fill=tk.BOTH, expand=True, padx=20)
        
        # Дистанция
        dist_card2 = ttk.Frame(data_frame2, style='MetricCard.TFrame')
        dist_card2.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(dist_card2, text="ДИСТАНЦИЯ", 
                style='MetricTitle.TLabel').pack(pady=(10, 5))
        
        self.rider2_distance_label = ttk.Label(
            dist_card2,
            text="0.00",
            style='MetricValue.TLabel'
        )
        self.rider2_distance_label.pack()
        
        ttk.Label(dist_card2, text="метров", 
                style='MetricUnit.TLabel').pack(pady=(0, 10))
        
        # Скорость
        speed_card2 = ttk.Frame(data_frame2, style='MetricCard.TFrame')
        speed_card2.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(speed_card2, text="СКОРОСТЬ", 
                style='MetricTitle.TLabel').pack(pady=(10, 5))
        
        self.rider2_speed_label = ttk.Label(
            speed_card2,
            text="0.00",
            style='MetricValue.TLabel'
        )
        self.rider2_speed_label.pack()
        
        ttk.Label(speed_card2, text="км/ч", 
                style='MetricUnit.TLabel').pack(pady=(0, 10))
        
        # Круги
        laps_card2 = ttk.Frame(data_frame2, style='MetricCard.TFrame')
        laps_card2.pack(fill=tk.X)
        
        ttk.Label(laps_card2, text="КРУГИ", 
                style='MetricTitle.TLabel').pack(pady=(10, 5))
        
        self.rider2_laps_label = ttk.Label(
            laps_card2,
            text="0",
            style='LapValue.TLabel'
        )
        self.rider2_laps_label.pack(pady=(0, 10))   

    def _setup_styles(self):
        """Настройка стилей для красивого отображения."""
        style = ttk.Style()
        
        # Основные цвета темы
        bg_color = '#f8f9fa'
        card_bg = '#ffffff'
        header_bg = '#2c3e50'
        accent_blue = '#3498db'
        accent_red = '#e74c3c'
        text_dark = '#2c3e50'
        text_light = '#7f8c8d'
        success_green = '#27ae60'
        warning_orange = '#f39c12'
        
        # Стиль для карточек
        style.configure('Card.TFrame', background=card_bg, relief='solid', borderwidth=1)
        style.map('Card.TFrame', 
                 background=[('active', '#f0f0f0'), ('!active', card_bg)])
        
        # Стиль для заголовков
        style.configure('Header.TFrame', background=header_bg)
        
        # Стиль для заголовков гонщиков
        style.configure('RiderHeader.TLabel', 
                       background=header_bg,
                       foreground='white',
                       font=('Arial', 14, 'bold'),
                       padding=5)
        
        # Стиль для имен гонщиков
        style.configure('RiderName.TLabel',
                       background=header_bg,
                       foreground='white',
                       font=('Arial', 18, 'bold'),
                       padding=(0, 5))
        
        # Стиль для метрических карточек
        style.configure('MetricCard.TFrame',
                       background=card_bg,
                       relief='raised',
                       borderwidth=1)
        
        # Стиль для заголовков метрик
        style.configure('MetricTitle.TLabel',
                       background=card_bg,
                       foreground=text_light,
                       font=('Arial', 11, 'bold'),
                       padding=5)
        
        # Стиль для значений метрик
        style.configure('MetricValue.TLabel',
                       background=card_bg,
                       foreground=text_dark,
                       font=('Segoe UI', 32, 'bold'),
                       padding=5)
        
        # Стиль для единиц измерения
        style.configure('MetricUnit.TLabel',
                       background=card_bg,
                       foreground=text_light,
                       font=('Arial', 11),
                       padding=5)
        
        # Стиль для количества кругов
        style.configure('LapValue.TLabel',
                       background=card_bg,
                       foreground=warning_orange,
                       font=('Segoe UI', 24, 'bold'),
                       padding=5)
        
        # Стиль для таймера
        style.configure('Timer.TFrame',
                       background='#2c3e50',
                       relief='flat')
        
        style.configure('TimerValue.TLabel',
                       background='#2c3e50',
                       foreground='white',
                       font=('Courier New', 48, 'bold'),
                       padding=10)
        
        # Стиль для обратного отсчета
        style.configure('Countdown.TLabel',
                       background=card_bg,
                       font=('Arial', 72, 'bold'),
                       padding=20)
        
        # Стиль для заголовков секций
        style.configure('SectionTitle.TLabel',
                       background=card_bg,
                       foreground=text_dark,
                       font=('Arial', 12, 'bold'),
                       padding=5)
        
        # Стиль для статуса
        style.configure('Status.TLabel',
                       background=card_bg,
                       foreground=text_light,
                       font=('Arial', 14),
                       padding=5)
        
        # Стиль для победителя
        style.configure('Winner.TLabel',
                       background=card_bg,
                       font=('Arial', 14, 'bold'),
                       padding=5)
    
    def set_riders(self, rider1_name: str, rider2_name: str):
        """Установка имен гонщиков."""
        self.rider1_name_label.config(text=rider1_name)
        self.rider2_name_label.config(text=rider2_name)
        logger.info(f"Установлены гонщики: {rider1_name} vs {rider2_name}")
    
    def update_rider_data(self, rider_num: int, distance_m: float, speed_kmh: float):
        """Обновление данных гонщика."""
        if rider_num == 1:
            self.rider1_distance = distance_m
            self.rider1_speed = speed_kmh
            self.rider1_distance_label.config(text=f"{distance_m:.2f}")
            self.rider1_speed_label.config(text=f"{speed_kmh:.2f}")
            
            # Обновляем количество кругов
            laps = int(distance_m // 333.0)
            self.rider1_laps_label.config(text=str(laps))
        elif rider_num == 2:
            self.rider2_distance = distance_m
            self.rider2_speed = speed_kmh
            self.rider2_distance_label.config(text=f"{distance_m:.2f}")
            self.rider2_speed_label.config(text=f"{speed_kmh:.2f}")
            
            # Обновляем количество кругов
            laps = int(distance_m // 333.0)
            self.rider2_laps_label.config(text=str(laps))
        
        # Обновляем визуализацию
        self.race_dial.update_riders(self.rider1_distance, self.rider2_distance)
    
    def start_countdown(self, countdown_sec: int = 3):
        """Запуск обратного отсчета перед стартом."""
        if self.is_racing or self.countdown_active:
            return
        
        self.countdown_active = True
        self.countdown_value = countdown_sec
        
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
            self.countdown_label.config(text="GO!", foreground="#27ae60")
            self.countdown_value -= 1
            self.after(500, self._finish_countdown)
    
    def _finish_countdown(self):
        """Завершение обратного отсчета и старт заезда."""
        self.countdown_active = False
        self.countdown_label.config(text="")
        
        # Запускаем заезд
        self.start_race()
    
    def start_race(self):
        """Старт заезда."""
        if self.is_racing:
            return
        
        self.is_racing = True
        self.current_time_sec = self.race_duration_sec
        self.result_label.config(text="ЗАЕЗД ИДЁТ", foreground="#27ae60")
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
                self.timer_label.config(foreground="#e74c3c")  # Красный
            elif self.current_time_sec <= 20:
                self.timer_label.config(foreground="#f39c12")  # Оранжевый
            
            self.current_time_sec -= 1
            self.after(1000, self._update_timer)
        else:
            # Заезд завершен
            self.finish_race()
    
    def finish_race(self):
        """Завершение заезда."""
        self.is_racing = False
        self.timer_label.config(text="0.0", foreground="#e74c3c")
        self.result_label.config(text="ЗАЕЗД ЗАВЕРШЕН", foreground="#3498db")
        
        logger.info("Заезд завершен")
        
        # Вызываем callback если есть
        if self.on_race_finished:
            self.on_race_finished()
    
    def set_winner(self, rider_num: int, distance_m: float):
        """Установка победителя."""
        if rider_num == 1:
            winner_name = self.rider1_name_label.cget("text")
            self.winner_indicator.config(
                text=f"🏆 {winner_name}",
                foreground="#3498db"
            )
            logger.info(f"Победитель: {winner_name} (дистанция: {distance_m:.2f} м)")
        elif rider_num == 2:
            winner_name = self.rider2_name_label.cget("text")
            self.winner_indicator.config(
                text=f"🏆 {winner_name}",
                foreground="#e74c3c"
            )
            logger.info(f"Победитель: {winner_name} (дистанция: {distance_m:.2f} м)")
    
    def set_tie(self, distance_m: float):
        """Установка ничьей."""
        self.winner_indicator.config(
            text=f"🤝 НИЧЬЯ",
            foreground="#9b59b6"
        )
        logger.info(f"Ничья! Дистанция: {distance_m:.2f} м")
    
    def reset_display(self):
        """Сброс отображения к начальному состоянию."""
        self.is_racing = False
        self.countdown_active = False
        self.current_time_sec = self.race_duration_sec
        
        # Сброс данных гонщиков
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
        self.rider1_speed = 0.0
        self.rider2_speed = 0.0
        
        # Сброс таймера
        self.timer_label.config(
            text=f"{self.race_duration_sec}.0",
            foreground="white"
        )
        self.countdown_label.config(text="")
        
        # Сброс данных гонщиков
        self.rider1_distance_label.config(text="0.00")
        self.rider1_speed_label.config(text="0.00")
        self.rider1_laps_label.config(text="0")
        
        self.rider2_distance_label.config(text="0.00")
        self.rider2_speed_label.config(text="0.00")
        self.rider2_laps_label.config(text="0")
        
        # Сброс циферблата
        self.race_dial.reset()
        
        # Сброс результата
        self.result_label.config(text="ГОТОВ К СТАРТУ", foreground="#7f8c8d")
        self.winner_indicator.config(text="")
        
        logger.info("Отображение заезда сброшено")
    
    def set_race_finished_callback(self, callback: Callable):
        """Установка callback'а для завершения заезда."""
        self.on_race_finished = callback