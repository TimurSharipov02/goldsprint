
"""
Компонент статусбара.
"""
import tkinter as tk
from tkinter import ttk
import logging

logger = logging.getLogger(__name__)

class StatusBar:
    def __init__(self, parent, tournament, sensor_manager):
        self.tournament = tournament
        self.sensor_manager = sensor_manager
        
        self.frame = ttk.Frame(parent, relief=tk.SUNKEN)
        
        # Статус турнира
        self.tournament_status_label = ttk.Label(
            self.frame, 
            text="Турнир: Регистрация"
        )
        self.tournament_status_label.pack(side=tk.LEFT, padx=5)
        
        # Статус датчиков
        self.sensor_status_label = ttk.Label(
            self.frame,
            text="Датчики: Проверяем..."
        )
        self.sensor_status_label.pack(side=tk.LEFT, padx=5)
        
        # Количество участников
        self.participants_label = ttk.Label(
            self.frame,
            text="Участников: 0"
        )
        self.participants_label.pack(side=tk.LEFT, padx=5)
        
        # Информация о сохранении (добавляем, т.к. используется в save_tournament)
        self.save_status_label = ttk.Label(
            self.frame,
            text=""
        )
        self.save_status_label.pack(side=tk.RIGHT, padx=5)
        
        self.update()
    
    def update(self):
        """Обновление статусбара."""
        # Переносим логику из update_status_bar
        stage = self.tournament.state.current_stage.value
        stage_display = {
            "registration": "Регистрация",
            "qualifying": "Отборочный этап",
            "playoff": "Плей-офф",
            "finished": "Завершен"
        }
        self.tournament_status_label.config(
            text=f"Турнир: {stage_display.get(stage, stage)}"
        )
        
        count = len(self.tournament.state.participants)
        self.participants_label.config(text=f"Участников: {count}")
        
        sensor_summary = self.sensor_manager.get_sensor_status_summary()
        connected_count = sum(1 for s in sensor_summary.values() if s["connected"])
        total_count = len(sensor_summary)
        
        sensor_text = f"Датчики: {connected_count}/{total_count}"
        if connected_count == total_count:
            self.sensor_status_label.config(foreground="green", text=sensor_text + " ✓")
        elif connected_count == 0:
            self.sensor_status_label.config(foreground="red", text=sensor_text + " ✗")
        else:
            self.sensor_status_label.config(text=sensor_text)