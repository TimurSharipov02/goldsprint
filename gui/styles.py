import customtkinter as ctk
from typing import Tuple, Dict

class AppStyles:
    """Класс для управления стилями приложения"""
    
    # Цветовая палитра
    COLORS = {
        'red': '#FF5252',      # Красный гонщик
        'blue': '#2196F3',     # Синий гонщик
        'dark_bg': '#1E1E2E',  # Темный фон
        'card_bg': '#2D2D3D',  # Фон карточек
        'accent': '#BB86FC',   # Акцентный цвет
        'success': '#4CAF50',  # Успех
        'warning': '#FF9800',  # Предупреждение
        'error': '#F44336',    # Ошибка
        'text_primary': '#FFFFFF',
        'text_secondary': '#B0B0B0',
    }
    
    # Шрифты
    FONTS = {
        'title': ('Arial', 28, 'bold'),
        'heading': ('Arial', 20, 'bold'),
        'subheading': ('Arial', 16, 'bold'),
        'body': ('Arial', 14),
        'small': ('Arial', 12),
        'digital': ('Courier New', 24, 'bold'),
    }
    
    @staticmethod
    def setup_theme():
        """Настройка темы CustomTkinter"""
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
    
    @staticmethod
    def create_label(master, text: str, font_type: str = 'body', 
                    text_color: str = None, **kwargs) -> ctk.CTkLabel:
        """Создание метки со стилем"""
        if text_color is None:
            text_color = AppStyles.COLORS['text_primary']
        
        return ctk.CTkLabel(
            master=master,
            text=text,
            font=AppStyles.FONTS[font_type],
            text_color=text_color,
            **kwargs
        )
    
    @staticmethod
    def create_button(master, text: str, command=None, 
                     color: str = 'accent', width: int = 120, **kwargs) -> ctk.CTkButton:
        """Создание кнопки со стилем"""
        return ctk.CTkButton(
            master=master,
            text=text,
            command=command,
            width=width,
            height=40,
            font=AppStyles.FONTS['body'],
            fg_color=AppStyles.COLORS.get(color, color),
            hover_color=AppStyles.adjust_brightness(AppStyles.COLORS.get(color, color), -20),
            **kwargs
        )
    
    @staticmethod
    def create_entry(master, placeholder: str = "", width: int = 200, **kwargs) -> ctk.CTkEntry:
        """Создание поля ввода со стилем"""
        return ctk.CTkEntry(
            master=master,
            placeholder_text=placeholder,
            width=width,
            height=40,
            font=AppStyles.FONTS['body'],
            border_width=1,
            border_color=AppStyles.COLORS['card_bg'],
            fg_color='transparent',
            **kwargs
        )
    
    @staticmethod
    def adjust_brightness(color: str, amount: int) -> str:
        """Корректировка яркости цвета"""
        if len(color) != 7 or not color.startswith('#'):
            return color
        
        r = max(0, min(255, int(color[1:3], 16) + amount))
        g = max(0, min(255, int(color[3:5], 16) + amount))
        b = max(0, min(255, int(color[5:7], 16) + amount))
        
        return f'#{r:02x}{g:02x}{b:02x}'
    
    @staticmethod
    def create_card(master, **kwargs) -> ctk.CTkFrame:
        """Создание карточки (фрейма) со стилем"""
        return ctk.CTkFrame(
            master=master,
            fg_color=AppStyles.COLORS['card_bg'],
            corner_radius=10,
            border_width=1,
            border_color=AppStyles.COLORS['dark_bg'],
            **kwargs
        )