"""
Бизнес-логика отборочного этапа.
"""
import logging
import random
from typing import Dict, List, Tuple, Optional

logger = logging.getLogger(__name__)


class QualifyingLogic:
    """Обработка бизнес-логики отборочного этапа."""
    
    def __init__(self, tournament, sensor_manager):
        self.tournament = tournament
        self.sensor_manager = sensor_manager
    
    def can_start_race(self, state, rider1_name: str, rider2_name: str, 
                    sensor1_name: str, sensor2_name: str) -> Dict:
        """Проверка возможности старта заезда."""
        if state.is_racing:
            return {"can_start": False, "message": "Заезд уже идет"}
        
        if not rider1_name:
            return {"can_start": False, "message": "Выберите гонщика 1"}
        
        if not rider2_name:
            return {"can_start": False, "message": "Выберите гонщика 2"}
        
        if rider1_name == rider2_name:
            return {"can_start": False, "message": "Выберите разных гонщиков"}
        
        if not sensor1_name:
            return {"can_start": False, "message": "Выберите датчик для гонщика 1"}
        
        if not sensor2_name:
            return {"can_start": False, "message": "Выберите датчик для гонщика 2"}
        
        if sensor1_name == sensor2_name:
            return {"can_start": False, "message": "Выберите разные датчики для гонщиков"}
        
        # Проверяем доступность датчиков
        sensor1 = self._get_sensor_by_name(sensor1_name)
        sensor2 = self._get_sensor_by_name(sensor2_name)
        
        if not sensor1:
            return {"can_start": False, "message": f"Датчик '{sensor1_name}' не найден"}
        
        if not sensor2:
            return {"can_start": False, "message": f"Датчик '{sensor2_name}' не найден"}
        
        if sensor1.status.value != "connected":
            return {"can_start": False, "message": f"Датчик '{sensor1_name}' не подключен"}
        
        if sensor2.status.value != "connected":
            return {"can_start": False, "message": f"Датчик '{sensor2_name}' не подключен"}
        
        # Проверяем, что гонщики не имеют результатов
        rider1 = self._get_participant_by_name(rider1_name)
        rider2 = self._get_participant_by_name(rider2_name)

        if not rider1:
            return {"can_start": False, "message": f"Гонщик '{rider1_name}' не найден"}
        
        if not rider2:
            return {"can_start": False, "message": f"Гонщик '{rider2_name}' не найден"}
        
        # Проверяем, есть ли уже результаты у этих гонщиков
        if rider1.id in self.tournament.state.qualifying_results:
            return {"can_start": False, "message": f"У гонщика '{rider1_name}' уже есть результат"}
        
        if rider2.id in self.tournament.state.qualifying_results:
            return {"can_start": False, "message": f"У гонщика '{rider2_name}' уже есть результат"}
        
        return {"can_start": True}
    
    def get_available_participants(self):
        """Получить список участников без результатов."""
        participants = self.tournament.state.participants
        return [p for p in participants 
                if p.id not in self.tournament.state.qualifying_results]
    
    def get_participant_names(self):
        """Получить список имен участников без результатов."""
        available = self.get_available_participants()
        return [p.name for p in available]
    
    def select_random_riders(self, participant_names: list):
        """Выбрать случайных гонщиков из списка."""
        if len(participant_names) < 2:
            return None, None
        
        rider1 = random.choice(participant_names)
        
        # Ищем второго гонщика (отличного от первого)
        available_riders = [r for r in participant_names if r != rider1]
        if not available_riders:
            return rider1, None
        
        rider2 = random.choice(available_riders)
        return rider1, rider2
    
    def get_participants_by_names(self, rider1_name: str, rider2_name: str):
        """Получить участников по именам."""
        rider1 = self._get_participant_by_name(rider1_name)
        rider2 = self._get_participant_by_name(rider2_name)
        return rider1, rider2
    
    def _get_participant_by_name(self, name: str):
        """Найти участника по имени."""
        for participant in self.tournament.state.participants:
            if participant.name == name:
                return participant
        return None
    
    def save_race_results(self, tournament, participant1_id, participant2_id, 
                         distance1: float, distance2: float):
        """Сохранение результатов заезда."""
        tournament.add_qualifying_result(participant1_id, distance1)
        tournament.add_qualifying_result(participant2_id, distance2)
    
    def can_finish_qualifying(self, tournament):
        """Можно ли завершить отборочный этап."""
        participants_with_results = len(tournament.state.qualifying_results)
        total_participants = len(tournament.state.participants)
        
        return {
            "can_finish": participants_with_results >= total_participants,
            "completed": participants_with_results,
            "total": total_participants
        }
    
    def _get_sensor_by_name(self, name: str):
        """Найти датчик по имени."""
        sensors = self.sensor_manager.get_all_sensors()
        for sensor in sensors:
            if sensor.name == name:
                return sensor
        return None
    