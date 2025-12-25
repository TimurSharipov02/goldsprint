import customtkinter as ctk
from typing import Optional, Callable
from gui.styles import AppStyles

class ConnectionFrame(ctk.CTkFrame):
    """Фрейм для подключения и настройки датчиков"""
    
    def __init__(self, master, sensor_manager, tournament=None, 
                 state_manager=None, show_race_callback=None, **kwargs):
        # Убираем дополнительные аргументы из kwargs перед передачей в super()
        frame_kwargs = {}
        for key, value in kwargs.items():
            if key not in ['tournament', 'state_manager', 'show_race_callback']:
                frame_kwargs[key] = value
        
        super().__init__(master, **frame_kwargs)
        
        self.sensor_manager = sensor_manager
        self.tournament = tournament
        self.state_manager = state_manager
        self.show_race_callback = show_race_callback
        
        # Инициализируем словари
        self.status_indicators = {}
        self.sensor_buttons = {}
        
        self.setup_ui()
        self.update_status_indicators()
    
    def setup_ui(self):
        """Настройка интерфейса"""
        # Заголовок
        title = AppStyles.create_label(
            self, "🔧 ПОДКЛЮЧЕНИЕ ДАТЧИКОВ", 'title'
        )
        title.pack(pady=(20, 30))
        
        # Основной контейнер
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Левая колонка - управление датчиками
        left_frame = AppStyles.create_card(main_container)
        left_frame.grid(row=0, column=0, padx=(0, 10), pady=10, sticky="nsew")
        
        # Правая колонка - данные и настройки
        right_frame = AppStyles.create_card(main_container)
        right_frame.grid(row=0, column=1, padx=(10, 0), pady=10, sticky="nsew")
        
        main_container.grid_columnconfigure(0, weight=1)
        main_container.grid_columnconfigure(1, weight=1)
        main_container.grid_rowconfigure(0, weight=1)
        
        # Настройка левой колонки
        self.setup_sensor_control(left_frame)
        
        # Настройка правой колонки
        self.setup_sensor_data(right_frame)
        
        # Разделитель
        separator = ctk.CTkFrame(self, height=2, fg_color=AppStyles.COLORS['card_bg'])
        separator.pack(fill="x", padx=20, pady=20)
        
        # Кнопки навигации
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(pady=(0, 20))
        
        self.next_btn = AppStyles.create_button(
            nav_frame, "Далее → Экран заезда", 
            command=self.go_to_race, color='accent', width=200
        )
        self.next_btn.pack()
        
        # Начинаем обновление данных
        self.after(100, self.update_sensor_data)
    
    def setup_sensor_control(self, parent):
        """Настройка управления датчиками"""
        # Заголовок
        AppStyles.create_label(
            parent, "Управление датчиками", 'heading'
        ).pack(pady=(15, 20))
        
        # Кнопки подключения
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(pady=10)
        
        self.connect_all_btn = AppStyles.create_button(
            btn_frame, "Подключить все датчики",
            command=self.connect_all_sensors,
            color='success'
        )
        self.connect_all_btn.pack(pady=5)
        
        self.disconnect_all_btn = AppStyles.create_button(
            btn_frame, "Отключить все датчики",
            command=self.disconnect_all_sensors,
            color='error'
        )
        self.disconnect_all_btn.pack(pady=5)
        
        # Статус датчиков
        status_frame = ctk.CTkFrame(parent, fg_color="transparent")
        status_frame.pack(pady=20)
        
        # Датчик 1
        self.sensor1_status = self.create_sensor_status(
            status_frame, "Датчик 1", 0
        )
        self.sensor1_status.pack(pady=5)
        
        # Датчик 2
        self.sensor2_status = self.create_sensor_status(
            status_frame, "Датчик 2", 1
        )
        self.sensor2_status.pack(pady=5)
    
    def create_sensor_status(self, parent, name: str, sensor_id: int):
        """Создание виджета статуса датчика"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        
        # Иконка статуса
        self.status_indicators[sensor_id] = ctk.CTkLabel(
            frame, text="●", font=("Arial", 16),
            text_color=AppStyles.COLORS['error']
        )
        self.status_indicators[sensor_id].pack(side="left", padx=(0, 10))
        
        # Название
        AppStyles.create_label(
            frame, name, 'body'
        ).pack(side="left", padx=(0, 10))
        
        # Кнопка подключения
        btn = AppStyles.create_button(
            frame, "Подключить", 
            command=lambda: self.toggle_sensor(sensor_id),
            width=100
        )
        btn.pack(side="left")
        
        self.sensor_buttons[sensor_id] = btn
        return frame
    
    def setup_sensor_data(self, parent):
        """Настройка отображения данных датчиков"""
        # Заголовок
        AppStyles.create_label(
            parent, "Данные и настройки", 'heading'
        ).pack(pady=(15, 20))
        
        # Данные скорости
        data_frame = ctk.CTkFrame(parent, fg_color="transparent")
        data_frame.pack(pady=10)
        
        # Датчик 1
        AppStyles.create_label(
            data_frame, "Датчик 1:", 'subheading',
            text_color=AppStyles.COLORS['red']
        ).grid(row=0, column=0, sticky="w", padx=(0, 10))
        
        self.sensor1_speed = AppStyles.create_label(
            data_frame, "0.0 км/ч", 'digital',
            text_color=AppStyles.COLORS['text_primary']
        )
        self.sensor1_speed.grid(row=0, column=1, sticky="w")
        
        # Датчик 2
        AppStyles.create_label(
            data_frame, "Датчик 2:", 'subheading',
            text_color=AppStyles.COLORS['blue']
        ).grid(row=1, column=0, sticky="w", padx=(0, 10), pady=(15, 0))
        
        self.sensor2_speed = AppStyles.create_label(
            data_frame, "0.0 км/ч", 'digital',
            text_color=AppStyles.COLORS['text_primary']
        )
        self.sensor2_speed.grid(row=1, column=1, sticky="w")
        
        # Настройка диаметра колеса
        wheel_frame = ctk.CTkFrame(parent, fg_color="transparent")
        wheel_frame.pack(pady=30)
        
        AppStyles.create_label(
            wheel_frame, "Диаметр колеса (мм):", 'body'
        ).pack(anchor="w", pady=(0, 5))
        
        wheel_input_frame = ctk.CTkFrame(wheel_frame, fg_color="transparent")
        wheel_input_frame.pack()
        
        self.wheel_diameter = ctk.CTkEntry(
            wheel_input_frame,
            placeholder_text="622 (стандарт)",
            width=120,
            height=35
        )
        self.wheel_diameter.pack(side="left", padx=(0, 10))
        
        self.apply_wheel_btn = AppStyles.create_button(
            wheel_input_frame, "Применить",
            command=self.apply_wheel_diameter,
            width=100
        )
        self.apply_wheel_btn.pack(side="left")
    
    def connect_all_sensors(self):
        """Подключить все датчики"""
        try:
            self.sensor_manager.connect_all()
            self.update_status_indicators()
        except Exception as e:
            self.show_error(f"Ошибка подключения: {str(e)}")
    
    def disconnect_all_sensors(self):
        """Отключить все датчики"""
        self.sensor_manager.disconnect_all()
        self.update_status_indicators()
    
    def toggle_sensor(self, sensor_id: int):
        """Переключить состояние датчика"""
        try:
            if self.sensor_manager.is_connected(sensor_id):
                self.sensor_manager.disconnect(sensor_id)
            else:
                self.sensor_manager.connect(sensor_id)
            self.update_status_indicators()
        except Exception as e:
            self.show_error(f"Ошибка датчика {sensor_id}: {str(e)}")
    
    def apply_wheel_diameter(self):
        """Применить диаметр колеса"""
        try:
            diameter = float(self.wheel_diameter.get())
            if 100 <= diameter <= 1000:
                self.sensor_manager.set_wheel_diameter(diameter)
                self.show_info(f"Диаметр установлен: {diameter} мм")
            else:
                self.show_error("Диаметр должен быть от 100 до 1000 мм")
        except ValueError:
            self.show_error("Введите число")
    
    def update_sensor_data(self):
        """Обновление данных с датчиков"""
        if hasattr(self, 'sensor1_speed'):
            # Получаем данные из sensor_manager
            speed1 = self.sensor_manager.get_speed(0)  # km/h
            speed2 = self.sensor_manager.get_speed(1)
            
            self.sensor1_speed.configure(text=f"{speed1:.1f} км/ч")
            self.sensor2_speed.configure(text=f"{speed2:.1f} км/ч")
        
        # Планируем следующее обновление
        self.after(100, self.update_sensor_data)
    
    def update_status_indicators(self):
        """Обновить индикаторы статуса датчиков"""
        for i in range(2):
            if hasattr(self, 'status_indicators') and i in self.status_indicators:
                is_connected = self.sensor_manager.is_connected(i)
                self.status_indicators[i].configure(
                    text_color=AppStyles.COLORS['success'] if is_connected 
                    else AppStyles.COLORS['error']
                )
                
                if i in self.sensor_buttons:
                    self.sensor_buttons[i].configure(
                        text="Отключить" if is_connected else "Подключить",
                        fg_color=AppStyles.COLORS['warning'] if is_connected 
                        else AppStyles.COLORS['accent']
                    )
    
    def go_to_race(self):
        """Переход к экрану заезда"""
        if self.show_race_callback:
            self.show_race_callback()
    
    def show_error(self, message: str):
        """Показать сообщение об ошибке"""
        # Для простоты используем print, можно добавить всплывающее окно
        print(f"ERROR: {message}")
    
    def show_info(self, message: str):
        """Показать информационное сообщение"""
        print(f"INFO: {message}")