"""
Адаптер контроллера для тестового заезда.
"""
from .base_controller import BaseRaceController
import logging
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class TestRaceController(BaseRaceController):
    """Контроллер для тестового заезда."""
    
    def __init__(self, sensor_manager, race_display, parent_window,
                 get_sensor1_name: Optional[Callable] = None,
                 get_sensor2_name: Optional[Callable] = None,
                 get_rider1_name: Optional[Callable] = None,
                 get_rider2_name: Optional[Callable] = None,
                 get_duration: Optional[Callable] = None):
        """
        Инициализация контроллера тестового заезда.
        
        Args:
            sensor_manager: Менеджер датчиков
            race_display: Виджет отображения заезда
            parent_window: Родительское окно
            get_sensor1_name: Функция получения имени датчика 1
            get_sensor2_name: Функция получения имени датчика 2
            get_rider1_name: Функция получения имени гонщика 1
            get_rider2_name: Функция получения имени гонщика 2
            get_duration: Функция получения длительности заезда
        """
        super().__init__(sensor_manager, race_display)
        self.parent_window = parent_window
        self.get_sensor1_name = get_sensor1_name
        self.get_sensor2_name = get_sensor2_name
        self.get_rider1_name = get_rider1_name
        self.get_rider2_name = get_rider2_name
        self.get_duration = get_duration
        
        # Привязываем колбэк завершения заезда
        self.race_display.set_race_finished_callback(self.on_race_finished)
        
        logger.info("Контроллер тестового заезда инициализирован")
    
    def start_race(self):
        """Старт тестового заезда."""
        logger.info("Попытка старта тестового заезда")
        
        # Валидация
        can_start, message = self.validate_race_start()
        if not can_start:
            import tkinter.messagebox as mb
            mb.showerror("Ошибка", message)
            return
        
        # Получаем параметры
        sensor1_name = self.get_sensor1_name() if self.get_sensor1_name else ""
        sensor2_name = self.get_sensor2_name() if self.get_sensor2_name else ""
        rider1_name = self.get_rider1_name() if self.get_rider1_name else "Тест 1"
        rider2_name = self.get_rider2_name() if self.get_rider2_name else "Тест 2"
        duration = self.get_duration() if self.get_duration else 40
        
        # Находим датчики
        sensors = self.sensor_manager.get_all_sensors()
        self.rider1_sensor = next((s for s in sensors if s.name == sensor1_name), None)
        self.rider2_sensor = next((s for s in sensors if s.name == sensor2_name), None)
        
        if not self.rider1_sensor or not self.rider2_sensor:
            import tkinter.messagebox as mb
            mb.showerror("Ошибка", "Не удалось найти выбранные датчики")
            return
        
        # Проверяем подключение датчиков
        if self.rider1_sensor.status.value != "connected":
            import tkinter.messagebox as mb
            mb.showerror("Ошибка", f"Датчик '{sensor1_name}' не подключен")
            return
        
        if self.rider2_sensor.status.value != "connected":
            import tkinter.messagebox as mb
            mb.showerror("Ошибка", f"Датчик '{sensor2_name}' не подключен")
            return
        
        # Устанавливаем длительность заезда
        if 5 <= duration <= 120:
            self.race_display.race_duration_sec = duration
        
        # Сбрасываем данные
        self.sensor_manager.reset_all_race_data()
        
        # Устанавливаем имена гонщиков
        self.set_riders(rider1_name, rider2_name)
        
        # Запускаем заезд
        self.is_racing = True
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
        
        self.update_status("Обратный отсчет...", "orange")
        self.update_buttons_state(racing=True)
        
        logger.info(f"Тестовый заезд: {rider1_name} vs {rider2_name}, {duration} сек")
        
        # Запускаем обновление данных и обратный отсчет
        self.update_sensor_data()
        self.start_countdown(3)
    
    def cancel_race(self):
        """Отмена тестового заезда."""
        logger.info("Отмена тестового заезда")
        
        self.is_racing = False
        self.race_display.reset_display()
        
        self.update_status("Заезд отменен", "red")
        self.update_buttons_state(racing=False)
        self.stop_sensor_updates()
        
        if self.on_race_cancelled_callback:
            self.on_race_cancelled_callback()
    
    def reset_race(self):
        """Сброс тестового заезда."""
        logger.info("Сброс тестового заезда")
        
        self.is_racing = False
        self.race_display.reset_display()
        self.sensor_manager.reset_all_race_data()
        
        self.update_status("Готов к новому заезду", "black")
        self.update_buttons_state(racing=False)
        self.stop_sensor_updates()
    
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
        
        self.update_status("Тестовый заезд завершен", "green")
        self.update_buttons_state(racing=False)
        self.stop_sensor_updates()
        
        # Вызываем внешний колбэк
        if self.on_race_finished_callback:
            self.on_race_finished_callback()
    
    def validate_race_start(self) -> tuple[bool, str]:
        """Проверка условий для старта тестового заезда."""
        if not self.get_sensor1_name or not self.get_sensor2_name:
            return False, "Функции получения датчиков не установлены"
        
        sensor1_name = self.get_sensor1_name()
        sensor2_name = self.get_sensor2_name()
        
        # Проверяем, что выбраны датчики
        if not sensor1_name:
            return False, "Выберите датчик для гонщика 1"
        
        if not sensor2_name:
            return False, "Выберите датчик для гонщика 2"
        
        # Проверяем, что выбраны разные датчики
        if sensor1_name == sensor2_name:
            return False, "Выберите разные датчики для гонщиков"
        
        # Проверяем длительность заезда
        if self.get_duration:
            try:
                duration = self.get_duration()
                if duration < 5 or duration > 120:
                    return False, "Длительность заезда должна быть от 5 до 120 секунд"
            except (ValueError, TypeError):
                return False, "Введите корректную длительность заезда"
        
        return True, ""