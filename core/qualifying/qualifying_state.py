"""
Состояние отборочного этапа.
"""
import time
from typing import Optional, List, Tuple

class QualifyingState:
    """Хранит состояние текущего заезда."""
    
    def __init__(self):
        self.selected_rider1_name = ""
        self.selected_rider2_name = ""
        self.is_racing = False
        self.race_start_time = 0
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
        self.rider1_sensor = None
        self.rider2_sensor = None
        self.selected_sensor1_name = ""
        self.selected_sensor2_name = ""
    
    def reset(self):
        """Сброс состояния к начальному."""
        self.selected_rider1_name = ""
        self.selected_rider2_name = ""
        self.is_racing = False
        self.race_start_time = 0
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
        self.rider1_sensor = None
        self.rider2_sensor = None
        self.selected_sensor1_name = ""
        self.selected_sensor2_name = ""
    
    def set_selected_riders(self, rider1_name: str, rider2_name: str):
        """Установить выбранных гонщиков."""
        self.selected_rider1_name = rider1_name
        self.selected_rider2_name = rider2_name
    
    def start_race(self):
        """Начало заезда."""
        self.is_racing = True
        self.race_start_time = time.time()
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
    
    def finish_race(self):
        """Завершение заезда."""
        self.is_racing = False
    
    def cancel_race(self):
        """Отмена заезда."""
        self.is_racing = False
              