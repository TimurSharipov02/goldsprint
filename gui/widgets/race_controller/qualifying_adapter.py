"""
Адаптер контроллера для отборочного этапа.
"""
from .base_controller import BaseRaceController
import logging
from typing import Optional, Callable, Any

logger = logging.getLogger(__name__)


class QualifyingController(BaseRaceController):
    """Контроллер для отборочного этапа."""
    
    def __init__(self, sensor_manager, race_display, tournament,
                 get_selected_riders: Callable,
                 get_selected_sensors: Callable,
                 update_ui_callback: Optional[Callable] = None):
        """
        Инициализация контроллера квалификации.
        
        Args:
            sensor_manager: Менеджер датчиков
            race_display: Виджет отображения заезда
            tournament: Турнир
            get_selected_riders: Функция получения выбранных гонщиков
            get_selected_sensors: Функция получения выбранных датчиков
            update_ui_callback: Колбэк для обновления UI
        """
        super().__init__(sensor_manager, race_display)
        self.tournament = tournament
        self.get_selected_riders = get_selected_riders
        self.get_selected_sensors = get_selected_sensors
        self.update_ui_callback = update_ui_callback
        
        # Привязываем колбэк завершения заезда
        self.race_display.set_race_finished_callback(self.on_race_finished)
        
        logger.info("Контроллер отборочного этапа инициализирован")
    
    def start_race(self, **kwargs):
        """Старт заезда квалификации."""
        logger.info("Старт заезда квалификации")
        
        # Получаем выбранных гонщиков и датчики
        rider1_name, rider2_name = self.get_selected_riders()
        sensor1_name, sensor2_name = self.get_selected_sensors()
        
        # Валидация
        can_start, message = self.validate_race_start()
        if not can_start:
            import tkinter.messagebox as mb
            mb.showerror("Ошибка", message)
            return
        
        # Получаем участников
        from qualifying_logic import QualifyingLogic
        logic = QualifyingLogic(self.tournament, self.sensor_manager)
        rider1, rider2 = logic.get_participants_by_names(rider1_name, rider2_name)
        
        if not rider1 or not rider2:
            import tkinter.messagebox as mb
            mb.showerror("Ошибка", "Не удалось найти участников")
            return
        
        # Находим датчики
        self.rider1_sensor = self._get_sensor_by_name(sensor1_name)
        self.rider2_sensor = self._get_sensor_by_name(sensor2_name)
        
        if not self.rider1_sensor or not self.rider2_sensor:
            import tkinter.messagebox as mb
            mb.showerror("Ошибка", "Не удалось найти датчики")
            return
        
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
        
        logger.info(f"Заезд квалификации: {rider1_name} vs {rider2_name}")
        
        # Запускаем обновление данных и обратный отсчет
        self.update_sensor_data()
        self.start_countdown(3)
    
    def cancel_race(self):
        """Отмена заезда квалификации."""
        logger.info("Отмена заезда квалификации")
        
        self.is_racing = False
        self.race_display.reset_display()
        
        self.update_status("Заезд отменен", "red")
        self.update_buttons_state(racing=False)
        self.stop_sensor_updates()
        
        if self.on_race_cancelled_callback:
            self.on_race_cancelled_callback()
    
    def reset_race(self):
        """Сброс заезда квалификации."""
        logger.info("Сброс заезда квалификации")
        
        self.is_racing = False
        self.race_display.reset_display()
        self.sensor_manager.reset_all_race_data()
        
        self.update_status("Готов к новому заезду", "black")
        self.update_buttons_state(racing=False)
        self.stop_sensor_updates()
    
    def on_race_finished(self):
        """Обработчик завершения заезда квалификации."""
        logger.info("Заезд квалификации завершен")
        
        self.is_racing = False
        
        # Определяем победителя
        if self.rider1_distance > self.rider2_distance:
            self.race_display.set_winner(1, self.rider1_distance)
        elif self.rider2_distance > self.rider1_distance:
            self.race_display.set_winner(2, self.rider2_distance)
        else:
            self.race_display.set_tie(self.rider1_distance)
        
        self.update_status("Заезд завершен. Результаты сохранены.", "green")
        self.update_buttons_state(racing=False)
        self.stop_sensor_updates()
        
        # Сохраняем результаты через логику квалификации
        self._save_results()
        
        # Вызываем внешний колбэк
        if self.on_race_finished_callback:
            self.on_race_finished_callback()
        
        # Обновляем UI через колбэк
        if self.update_ui_callback:
            self.update_ui_callback()
    
    def validate_race_start(self) -> tuple[bool, str]:
        """Проверка условий для старта заезда квалификации."""
        # Эта проверка делегируется логике квалификации
        # Здесь можно добавить базовые проверки
        
        rider1_name, rider2_name = self.get_selected_riders()
        sensor1_name, sensor2_name = self.get_selected_sensors()
        
        if not rider1_name or not rider2_name:
            return False, "Выберите обоих гонщиков"
        
        if rider1_name == rider2_name:
            return False, "Выберите разных гонщиков"
        
        if not sensor1_name or not sensor2_name:
            return False, "Выберите оба датчика"
        
        if sensor1_name == sensor2_name:
            return False, "Выберите разные датчики"
        
        return True, ""
    
    def _get_sensor_by_name(self, name: str):
        """Найти датчик по имени."""
        sensors = self.sensor_manager.get_all_sensors()
        for sensor in sensors:
            if sensor.name == name:
                return sensor
        return None
    
    def _save_results(self):
        """Сохранение результатов заезда."""
        try:
            rider1_name, rider2_name = self.get_selected_riders()
            
            from qualifying_logic import QualifyingLogic
            logic = QualifyingLogic(self.tournament, self.sensor_manager)
            rider1, rider2 = logic.get_participants_by_names(rider1_name, rider2_name)
            
            if rider1 and rider2:
                logic.save_race_results(
                    self.tournament,
                    rider1.id,
                    rider2.id,
                    self.rider1_distance,
                    self.rider2_distance
                )
                logger.info(f"Результаты сохранены: {rider1_name} vs {rider2_name}")
        except Exception as e:
            logger.error(f"Ошибка сохранения результатов: {e}")