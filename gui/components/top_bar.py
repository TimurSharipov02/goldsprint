"""
Верхняя панель с кнопками управления.
"""
import tkinter as tk
from tkinter import ttk

class TopBar:
    def __init__(self, parent, on_save, on_load, on_reset, on_test_race, on_quit):
        self.frame = ttk.Frame(parent)
        
        # Заголовок
        title_label = ttk.Label(
            self.frame, 
            text="🏁 Gold Sprint Race Manager", 
            style="Title.TLabel"
        )
        title_label.pack(side=tk.LEFT, padx=(0, 20))
        
        # Кнопки управления
        button_frame = ttk.Frame(self.frame)
        button_frame.pack(side=tk.RIGHT)
        
        buttons = [
            ("Сохранить турнир", on_save),
            ("Загрузить турнир", on_load),
            ("Сбросить турнир", on_reset),
            ("Тестовый заезд", on_test_race),
            ("Выход", on_quit),
        ]
        
        for text, command in buttons:
            ttk.Button(
                button_frame, 
                text=text,
                command=command
            ).pack(side=tk.LEFT, padx=2)
        