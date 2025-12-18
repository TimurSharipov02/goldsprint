"""
Пакет для страницы отборочного этапа.
"""

from .qualifying_page import QualifyingPage
from .qualifying_state import QualifyingState
from .qualifying_logic import QualifyingLogic
from .qualifying_ui import QualifyingUI

__all__ = ['QualifyingPage']

def __init__(self, parent, tournament, sensor_manager):
    self.parent = parent
    self.tournament = tournament
    self.sensor_manager = sensor_manager
    
    # Инициализация компонентов
    self.state = QualifyingState()
    self.logic = QualifyingLogic(tournament, sensor_manager)
    self.ui = QualifyingUI(parent, self)
    
    self.refresh()
    
    # Запускаем обновление данных
    self.update_sensor_data()
    