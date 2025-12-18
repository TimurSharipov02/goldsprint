"""
Адаптер контроллера для плей-офф.
"""
from .base_controller import BaseRaceController
import logging
from typing import Optional, Callable

logger = logging.getLogger(__name__)


class PlayoffController(BaseRaceController):
    """Контроллер для плей-офф."""
    
    def __init__(self, sensor_manager, race_display, tournament,
                 get_selected_sensors: Callable,
                 get_current_pair_info: Callable):
        """
        Инициализация контроллера плей-офф.
        
        Args:
            sensor_manager: Менеджер датчиков
            race_display: Виджет отображения заезда
            tournament: Турнир
            get_selected_sensors: Функция получения выбранных датчиков
            get_current_pair_info: Функция получения информации о текущей паре
        """
        super().__init__(sensor_manager, race_display)
        self.tournament = tournament
        self.get_selected_sensors = get_selected_sensors
        self.get_current_pair_info = get_current_pair_info
        
        # Привязываем колбэк завершения заезда
        self.race_display.set_race_finished_callback(self.on_race_finished)
        
        logger.info("Контроллер плей-офф инициализирован")
    
    def start_race(self, **kwargs):
        """Старт заезда плей-офф."""
        logger.info("Старт заезда плей-офф")
        
        # Получаем текущую пару
        pair_info = self.get_current_pair_info()
        if not pair_info:
            import tkinter.messagebox as mb
            mb.showerror("Ошибка", "Нет активных пар для заезда")
            return
        
        # Получаем выбранные датчики
        sensor1_name, sensor2_name = self.get_selected_sensors()
        
        # Валидация
        can_start, message = self.validate_race_start()
        if not can_start:
            import tkinter.messagebox as mb
            mb.showerror("Ошибка", message)
            return
        
        # Находим датчики
        self.rider1_sensor = self._get_sensor_by_name(sensor1_name)
        self.rider2_sensor = self._get_sensor_by_name(sensor2_name)
        
        if not self.rider1_sensor or not self.rider2_sensor:
            import tkinter.messagebox as mb
            mb.showerror("Ошибка", "Не удалось найти датчики")
            return
        
        # Получаем участников
        participant1 = self.tournament.get_participant_by_id(pair_info["participant1_id"])
        participant2 = self.tournament.get_participant_by_id(pair_info["participant2_id"])
        
        if not participant1 or not participant2:
            import tkinter.messagebox as mb
            mb.showerror("Ошибка", "Не удалось найти участников")
            return
        
        # Сбрасываем данные
        self.sensor_manager.reset_all_race_data()
        
        # Устанавливаем имена гонщиков
        self.set_riders(participant1.name, participant2.name)
        
        # Сохраняем ID текущей пары
        self.current_pair_id = pair_info.get("id")
        
        # Запускаем заезд
        self.is_racing = True
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
        
        self.update_status("Обратный отсчет...", "orange")
        self.update_buttons_state(racing=True)
        
        logger.info(f"Заезд плей-офф: {participant1.name} vs {participant2.name}")
        
        # Запускаем обновление данных и обратный отсчет
        self.update_sensor_data()
        self.start_countdown(3)
    
    def cancel_race(self):
        """Отмена заезда плей-офф."""
        logger.info("Отмена заезда плей-офф")
        
        self.is_racing = False
        self.race_display.reset_display()
        
        self.update_status("Заезд отменен", "red")
        self.update_buttons_state(racing=False)
        self.stop_sensor_updates()
        
        if self.on_race_cancelled_callback:
            self.on_race_cancelled_callback()
    
    def reset_race(self):
        """Сброс заезда плей-офф."""
        logger.info("Сброс заезда плей-офф")
        
        self.is_racing = False
        self.race_display.reset_display()
        self.sensor_manager.reset_all_race_data()
        
        self.update_status("Готов к новому заезду", "black")
        self.update_buttons_state(racing=False)
        self.stop_sensor_updates()
    
    def on_race_finished(self):
        """Обработчик завершения заезда плей-офф."""
        logger.info("Заезд плей-офф завершен")
        
        self.is_racing = False
        
        # Определяем победителя
        if self.rider1_distance > self.rider2_distance:
            self.race_display.set_winner(1, self.rider1_distance)
            winner_id = self._get_current_participant_id(1)
        elif self.rider2_distance > self.rider1_distance:
            self.race_display.set_winner(2, self.rider2_distance)
            winner_id = self._get_current_participant_id(2)
        else:
            self.race_display.set_tie(self.rider1_distance)
            winner_id = None
        
        self.update_status("Заезд завершен", "green")
        self.update_buttons_state(racing=False)
        self.stop_sensor_updates()
        
        # Сохраняем результаты в сетку
        if hasattr(self, 'current_pair_id') and winner_id:
            self._save_playoff_results(winner_id)
        
        # Вызываем внешний колбэк
        if self.on_race_finished_callback:
            self.on_race_finished_callback()
    
    def validate_race_start(self) -> tuple[bool, str]:
        """Проверка условий для старта заезда плей-офф."""
        sensor1_name, sensor2_name = self.get_selected_sensors()
        
        if not sensor1_name or not sensor2_name:
            return False, "Выберите оба датчика"
        
        if sensor1_name == sensor2_name:
            return False, "Выберите разные датчики"
        
        # Проверяем, что есть текущая пара
        pair_info = self.get_current_pair_info()
        if not pair_info:
            return False, "Нет активных пар для заезда"
        
        return True, ""
    
    def _get_sensor_by_name(self, name: str):
        """Найти датчик по имени."""
        sensors = self.sensor_manager.get_all_sensors()
        for sensor in sensors:
            if sensor.name == name:
                return sensor
        return None
    
    def _get_current_participant_id(self, rider_num: int):
        """Получить ID участника по номеру гонщика."""
        pair_info = self.get_current_pair_info()
        if not pair_info:
            return None
        
        if rider_num == 1:
            return pair_info.get("participant1_id")
        elif rider_num == 2:
            return pair_info.get("participant2_id")
        return None
    
    def _save_playoff_results(self, winner_id: str):
        """Сохранение результатов заезда плей-офф."""
        try:
            if hasattr(self, 'current_pair_id'):
                # Здесь должна быть логика сохранения в tournament.state.bracket
                logger.info(f"Сохранение результатов плей-офф: пара {self.current_pair_id}, победитель {winner_id}")
                # Реализация зависит от вашей структуры tournament
        except Exception as e:
            logger.error(f"Ошибка сохранения результатов плей-офф: {e}")