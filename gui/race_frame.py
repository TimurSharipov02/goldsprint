import customtkinter as ctk
from gui.styles import AppStyles
from gui.dial_widget import RaceDial
import threading
import time

class RaceFrame(ctk.CTkFrame):
    """Фрейм для проведения заезда"""
    
    def __init__(self, master, sensor_manager, **kwargs):
        super().__init__(master, **kwargs)
        self.sensor_manager = sensor_manager
        self.race_active = False
        self.countdown_active = False
        self.race_time = 30  # секунд по умолчанию
        
        self.setup_ui()
        self.setup_bindings()
    
    def setup_ui(self):
        """Настройка интерфейса экрана заезда"""
        # Заголовок
        title = AppStyles.create_label(
            self, "🏁 ЗАЕЗД", 'title'
        )
        title.pack(pady=(20, 30))
        
        # Основной контейнер (2 колонки)
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Левая колонка - управление
        left_frame = AppStyles.create_card(main_container)
        left_frame.grid(row=0, column=0, padx=(0, 10), pady=10, sticky="nsew")
        
        # Правая колонка - визуализация
        right_frame = AppStyles.create_card(main_container)
        right_frame.grid(row=0, column=1, padx=(10, 0), pady=10, sticky="nsew")
        
        main_container.grid_columnconfigure(0, weight=1)
        main_container.grid_columnconfigure(1, weight=2)
        main_container.grid_rowconfigure(0, weight=1)
        
        # Настройка левой колонки
        self.setup_control_panel(left_frame)
        
        # Настройка правой колонки
        self.setup_visualization(right_frame)
        
        # Кнопки навигации
        self.setup_navigation()
    
    def setup_control_panel(self, parent):
        """Настройка панели управления заездом"""
        # TODO: Реализовать
        pass
    
    def setup_visualization(self, parent):
        """Настройка визуализации заезда"""
        # Циферблат
        self.dial = RaceDial(parent, width=500, height=500)
        self.dial.pack(pady=20)
        
        # Панель результатов
        results_frame = ctk.CTkFrame(parent, fg_color="transparent")
        results_frame.pack(pady=10)
        
        # Гонщик 1
        rider1_frame = ctk.CTkFrame(results_frame, fg_color="transparent")
        rider1_frame.grid(row=0, column=0, padx=20)
        
        AppStyles.create_label(
            rider1_frame, "КРАСНЫЙ", 'subheading',
            text_color=AppStyles.COLORS['red']
        ).pack()
        
        self.rider1_distance = AppStyles.create_label(
            rider1_frame, "0 м", 'digital',
            text_color=AppStyles.COLORS['red']
        )
        self.rider1_distance.pack()
        
        # Гонщик 2
        rider2_frame = ctk.CTkFrame(results_frame, fg_color="transparent")
        rider2_frame.grid(row=0, column=1, padx=20)
        
        AppStyles.create_label(
            rider2_frame, "СИНИЙ", 'subheading',
            text_color=AppStyles.COLORS['blue']
        ).pack()
        
        self.rider2_distance = AppStyles.create_label(
            rider2_frame, "0 м", 'digital',
            text_color=AppStyles.COLORS['blue']
        )
        self.rider2_distance.pack()
    
    def setup_navigation(self):
        """Настройка навигации"""
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(pady=20)
        
        self.back_btn = AppStyles.create_button(
            nav_frame, "← Назад к подключению",
            command=self.go_back, color='accent', width=200
        )
        self.back_btn.pack(pady=5)
        
        self.start_btn = AppStyles.create_button(
            nav_frame, "СТАРТ ЗАЕЗДА",
            command=self.start_race, color='success', width=200
        )
        self.start_btn.pack(pady=5)
        
        self.cancel_btn = AppStyles.create_button(
            nav_frame, "Отменить заезд",
            command=self.cancel_race, color='error', width=200
        )
        self.cancel_btn.pack(pady=5)
    
    def setup_bindings(self):
        """Настройка привязок клавиш"""
        self.bind('<Return>', lambda e: self.start_race())
        self.bind('<Escape>', lambda e: self.cancel_race())
        self.focus_set()
    
    def start_race(self):
        """Начать заезд с обратным отсчетом"""
        if not self.countdown_active:
            self.countdown_active = True
            threading.Thread(target=self.countdown_sequence, daemon=True).start()
    
    def countdown_sequence(self):
        """Обратный отсчет перед стартом"""
        for i in range(3, 0, -1):
            if not self.countdown_active:
                return
            print(f"{i}...")
            time.sleep(1)
        
        if self.countdown_active:
            self.begin_race()
    
    def begin_race(self):
        """Начать основной заезд"""
        self.race_active = True
        self.start_time = time.time()
        
        # Запуск обновления данных
        self.update_race_data()
    
    def update_race_data(self):
        """Обновление данных заезда"""
        if self.race_active:
            elapsed = time.time() - self.start_time
            
            if elapsed < self.race_time:
                # Получаем данные с датчиков
                # TODO: Интегрировать с sensor_manager
                rider1_dist = elapsed * 10  # Пример
                rider2_dist = elapsed * 9.5  # Пример
                
                # Обновляем UI
                self.dial.update_positions(rider1_dist, rider2_dist)
                self.rider1_distance.configure(text=f"{rider1_dist:.1f} м")
                self.rider2_distance.configure(text=f"{rider2_dist:.1f} м")
                
                # Следующее обновление
                self.after(50, self.update_race_data)
            else:
                self.finish_race()
    
    def finish_race(self):
        """Завершить заезд"""
        self.race_active = False
        # TODO: Показать результаты
    
    def cancel_race(self):
        """Отменить заезд"""
        self.countdown_active = False
        self.race_active = False
        self.dial.reset()
        self.rider1_distance.configure(text="0 м")
        self.rider2_distance.configure(text="0 м")
    
    def go_back(self):
        """Вернуться к экрану подключения"""
        self.cancel_race()
        if self.master and hasattr(self.master, 'show_connection_frame'):
            self.master.show_connection_frame()