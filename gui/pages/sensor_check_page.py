"""
Страница проверки и настройки датчиков.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import logging

logger = logging.getLogger(__name__)


class SensorCheckPage:
    """Страница проверки датчиков."""
    
    def __init__(self, parent, sensor_manager):
        self.parent = parent
        self.sensor_manager = sensor_manager
        
        self.create_widgets()
        self.refresh()
        
        # Запускаем обновление данных
        self.update_sensor_data()
        
        logger.info("Страница проверки датчиков инициализирована")
    
    def create_widgets(self):
        """Создание виджетов страницы."""
        # Основной фрейм
        main_frame = ttk.Frame(self.parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Заголовок
        header = ttk.Label(
            main_frame, 
            text="Проверка и настройка датчиков Magene S3+", 
            font=("Arial", 14, "bold")
        )
        header.pack(pady=(0, 20))
        
        # Фрейм с датчиками
        sensors_frame = ttk.Frame(main_frame)
        sensors_frame.pack(fill=tk.BOTH, expand=True)
        
        # Датчик 1 (слева)
        self.sensor1_frame = ttk.LabelFrame(sensors_frame, text="Датчик 1 - Левая дорожка", padding="15")
        self.sensor1_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Датчик 2 (справа)
        self.sensor2_frame = ttk.LabelFrame(sensors_frame, text="Датчик 2 - Правая дорожка", padding="15")
        self.sensor2_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        # Создаем виджеты для датчиков
        self.create_sensor_widgets(self.sensor1_frame, "sensor_1")
        self.create_sensor_widgets(self.sensor2_frame, "sensor_2")
        
        # Панель управления
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(20, 0))
        
        ttk.Button(
            control_frame,
            text="Подключить все датчики",
            command=self.connect_all_sensors
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            control_frame,
            text="Отключить все датчики",
            command=self.disconnect_all_sensors
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            control_frame,
            text="Обновить",
            command=self.refresh
        ).pack(side=tk.RIGHT, padx=5)
        
        # Информационная панель
        info_frame = ttk.LabelFrame(main_frame, text="Информация", padding="10")
        info_frame.pack(fill=tk.X, pady=(20, 0))
        
        info_text = (
            "Инструкция:\n"
            "1. Убедитесь, что датчики Magene S3+ включены и находятся в зоне действия Bluetooth\n"
            "2. Нажмите 'Подключить все датчики'\n"
            "3. Проверьте, что статус 'Подключен' и отображается скорость\n"
            "4. Покрутите колесо велосипеда для проверки работы датчика\n"
            "5. Скорость автоматически сбрасывается до 0 через 1.5 секунды без движения"
        )
        
        info_label = ttk.Label(info_frame, text=info_text, justify=tk.LEFT)
        info_label.pack(anchor=tk.W)
    
    def create_sensor_widgets(self, parent_frame, sensor_id):
        """Создание виджетов для одного датчика."""
        # Статус подключения
        status_frame = ttk.Frame(parent_frame)
        status_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(status_frame, text="Статус:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        
        self.status_label = ttk.Label(status_frame, text="Не подключен", style="Warning.TLabel")
        self.status_label.pack(side=tk.LEFT, padx=(10, 0))
        setattr(self, f"{sensor_id}_status", self.status_label)
        
        # MAC-адрес
        ttk.Label(parent_frame, text="MAC-адрес:").pack(anchor=tk.W)
        self.mac_label = ttk.Label(parent_frame, text="", font=("Courier", 9))
        self.mac_label.pack(anchor=tk.W, pady=(0, 10))
        setattr(self, f"{sensor_id}_mac", self.mac_label)
        
        # Длина окружности колеса
        wheel_frame = ttk.Frame(parent_frame)
        wheel_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(wheel_frame, text="Длина окружности колеса:").pack(side=tk.LEFT)
        
        self.wheel_entry = ttk.Entry(wheel_frame, width=8)
        self.wheel_entry.pack(side=tk.LEFT, padx=(10, 5))
        self.wheel_entry.insert(0, "2.10")
        setattr(self, f"{sensor_id}_wheel_entry", self.wheel_entry)
        
        ttk.Label(wheel_frame, text="м").pack(side=tk.LEFT)
        
        ttk.Button(
            wheel_frame,
            text="Применить",
            command=lambda: self.update_wheel_circumference(sensor_id),
            width=10
        ).pack(side=tk.RIGHT)
        
        # Данные в реальном времени
        data_frame = ttk.LabelFrame(parent_frame, text="Данные в реальном времени", padding="10")
        data_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Скорость (крупно)
        ttk.Label(data_frame, text="Скорость:").pack(anchor=tk.W)
        self.speed_label = ttk.Label(data_frame, text="0.0", style="RaceSpeed.TLabel")
        self.speed_label.pack(anchor=tk.W, pady=(0, 10))
        setattr(self, f"{sensor_id}_speed", self.speed_label)
        
        # Дистанция
        ttk.Label(data_frame, text="Дистанция (за сеанс):").pack(anchor=tk.W)
        self.distance_label = ttk.Label(data_frame, text="0.0 м", font=("Arial", 10))
        self.distance_label.pack(anchor=tk.W)
        setattr(self, f"{sensor_id}_distance", self.distance_label)
        
        # Кнопки управления
        button_frame = ttk.Frame(parent_frame)
        button_frame.pack(fill=tk.X)
        
        self.connect_btn = ttk.Button(
            button_frame,
            text="Подключить",
            command=lambda: self.toggle_sensor_connection(sensor_id),
            width=15
        )
        self.connect_btn.pack(side=tk.LEFT, padx=(0, 5))
        setattr(self, f"{sensor_id}_connect_btn", self.connect_btn)
        
        self.reset_btn = ttk.Button(
            button_frame,
            text="Сбросить дистанцию",
            command=lambda: self.reset_sensor_distance(sensor_id),
            width=15
        )
        self.reset_btn.pack(side=tk.RIGHT)
        setattr(self, f"{sensor_id}_reset_btn", self.reset_btn)
    
    def toggle_sensor_connection(self, sensor_id):
        """Подключение/отключение датчика."""
        sensor = self.sensor_manager.get_sensor(sensor_id)
        if not sensor:
            messagebox.showerror("Ошибка", f"Датчик {sensor_id} не найден")
            return
        
        if sensor.status.value in ["disconnected", "error"]:
            # Подключаем
            success = self.sensor_manager.connect_sensor(sensor_id)
            if success:
                messagebox.showinfo("Успех", f"Датчик {sensor.name} подключен")
            else:
                messagebox.showerror("Ошибка", f"Не удалось подключить датчик {sensor.name}")
        else:
            # Отключаем
            success = self.sensor_manager.disconnect_sensor(sensor_id)
            if success:
                messagebox.showinfo("Отключен", f"Датчик {sensor.name} отключен")
        
        self.refresh()
    
    def connect_all_sensors(self):
        """Подключение всех датчиков."""
        results = self.sensor_manager.connect_all_sensors()
        
        connected = sum(1 for v in results.values() if v)
        total = len(results)
        
        if connected == total:
            messagebox.showinfo("Успех", f"Все датчики ({connected}/{total}) подключены")
        elif connected > 0:
            messagebox.showinfo("Частично", f"Подключено {connected}/{total} датчиков")
        else:
            messagebox.showerror("Ошибка", "Не удалось подключить ни одного датчика")
        
        self.refresh()
    
    def disconnect_all_sensors(self):
        """Отключение всех датчиков."""
        self.sensor_manager.disconnect_all_sensors()
        messagebox.showinfo("Отключены", "Все датчики отключены")
        self.refresh()
    
    def update_wheel_circumference(self, sensor_id):
        """Обновление длины окружности колеса для датчика."""
        sensor = self.sensor_manager.get_sensor(sensor_id)
        if not sensor:
            return
        
        entry = getattr(self, f"{sensor_id}_wheel_entry")
        try:
            value = float(entry.get().replace(',', '.'))
            if 0.5 <= value <= 3.0:  # Проверка разумных значений
                sensor.wheel_circumference_m = value
                messagebox.showinfo("Успех", f"Длина окружности обновлена: {value} м")
                logger.info(f"Датчик {sensor_id}: длина окружности установлена {value} м")
            else:
                messagebox.showerror("Ошибка", "Введите значение от 0.5 до 3.0 метров")
        except ValueError:
            messagebox.showerror("Ошибка", "Введите числовое значение")
    
    def reset_sensor_distance(self, sensor_id):
        """Сброс дистанции датчика."""
        sensor = self.sensor_manager.get_sensor(sensor_id)
        if sensor:
            sensor.reset_race_data()
            logger.info(f"Сброшена дистанция датчика {sensor_id}")
    
    def update_sensor_data(self):
        """Обновление данных датчиков в реальном времени."""
        for sensor_id in ["sensor_1", "sensor_2"]:
            sensor = self.sensor_manager.get_sensor(sensor_id)
            if sensor:
                # Статус
                status_label = getattr(self, f"{sensor_id}_status")
                status_text = {
                    "disconnected": "Не подключен",
                    "connecting": "Подключение...",
                    "connected": "Подключен",
                    "error": "Ошибка"
                }
                status = status_text.get(sensor.status.value, sensor.status.value)
                
                if sensor.status.value == "connected":
                    status_label.config(text=status, style="Success.TLabel")
                elif sensor.status.value == "error":
                    status_label.config(text=status, style="Warning.TLabel")
                else:
                    status_label.config(text=status)
                
                # MAC-адрес
                mac_label = getattr(self, f"{sensor_id}_mac")
                if hasattr(sensor, 'mac_address'):
                    mac_label.config(text=sensor.mac_address)
                else:
                    mac_label.config(text="Эмулированный датчик")
                
                # Скорость с порогом (показываем 0 если меньше 0.1 км/ч)
                speed_label = getattr(self, f"{sensor_id}_speed")
                speed_value = sensor.data.speed_kmh
                # Показываем реальную скорость, но форматируем
                if speed_value < 0.1:
                    speed_display = "0.0"
                else:
                    speed_display = f"{speed_value:.1f}"
                speed_label.config(text=f"{speed_display} км/ч")
                
                # Дистанция
                distance_label = getattr(self, f"{sensor_id}_distance")
                distance_label.config(text=f"{sensor.data.cumulative_distance_m:.1f} м")
                
                # Кнопка подключения
                connect_btn = getattr(self, f"{sensor_id}_connect_btn")
                if sensor.status.value in ["disconnected", "error"]:
                    connect_btn.config(text="Подключить")
                else:
                    connect_btn.config(text="Отключить")
        
        # Повторяем через 100 мс
        self.parent.after(100, self.update_sensor_data)
    
    def refresh(self):
        """Обновление всей страницы."""
        # Обновляем значения длины окружности колеса
        for sensor_id in ["sensor_1", "sensor_2"]:
            sensor = self.sensor_manager.get_sensor(sensor_id)
            if sensor:
                entry = getattr(self, f"{sensor_id}_wheel_entry")
                entry.delete(0, tk.END)
                entry.insert(0, f"{sensor.wheel_circumference_m:.2f}")
        
        logger.debug("Страница проверки датчиков обновлена")