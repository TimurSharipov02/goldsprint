"""
Настройка стилей Tkinter.
Отделяем визуальное оформление от логики.
"""
from tkinter import ttk

def setup_styles():
    """Настройка стилей Tkinter."""
    style = ttk.Style()
    
    # Используем тему 'clam' если доступна
    available_themes = style.theme_names()
    if "clam" in available_themes:  # Можно вынести в config
        style.theme_use("clam")
    
    # Кастомные стили
    style.configure("Title.TLabel", font=("Arial", 16, "bold"))
    style.configure("Header.TLabel", font=("Arial", 12, "bold"))
    style.configure("Warning.TLabel", foreground="red")
    style.configure("Success.TLabel", foreground="green")
    
    style.configure("RaceTimer.TLabel", font=("Courier", 24, "bold"))
    style.configure("RaceDistance.TLabel", font=("Courier", 18))
    style.configure("RaceSpeed.TLabel", font=("Courier", 14))
    
    return style