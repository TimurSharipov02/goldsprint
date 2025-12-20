"""
Окно для отображения на втором экране (зрители).
"""
import tkinter as tk
from tkinter import ttk
import logging
from gui.widgets.audience_display import AudienceDisplay

logger = logging.getLogger(__name__)


class AudienceWindow:
    """Окно для зрительского экрана."""
    
    def __init__(self, parent, tournament):
        self.window = tk.Toplevel(parent)
        self.tournament = tournament
        
        # Настройки окна (на весь экран)
        self.window.title("Goldsprint - Экран для зрителей")
        self.window.attributes('-fullscreen', True)
        self.window.configure(bg='black')
        
        # Стили
        self.setup_styles()
        
        # Создаем виджет отображения
        self.audience_display = AudienceDisplay(self.window, race_duration_sec=20)
        self.audience_display.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Инструкция для выхода
        exit_label = tk.Label(
            self.window,
            text="ESC для выхода из полноэкранного режима",
            font=('Arial', 12),
            fg='#666666',
            bg='black'
        )
        exit_label.place(relx=0.99, rely=0.98, anchor='se')
        
        # Привязка клавиши ESC
        self.window.bind('<Escape>', lambda e: self.window.attributes('-fullscreen', False))
        
        logger.info("Зрительский экран открыт в полноэкранном режиме")
    
    def setup_styles(self):
        """Настройка стилей."""
        style = ttk.Style()
        
        # Темная тема для AudienceDisplay
        style.configure(
            'Audience.TFrame',
            background='black'
        )
        
        style.configure(
            'Audience.TLabelframe',
            background='black',
            foreground='white'
        )
        
        style.configure(
            'Audience.TLabelframe.Label',
            background='black',
            foreground='white',
            font=('Arial', 20, 'bold')
        )
        
        style.configure(
            'AudienceTitle.TLabel',
            background='black',
            foreground='white',
            font=('Arial', 28, 'bold')
        )
    
    def on_race_started(self, rider1_name: str, rider2_name: str, duration: int):
        """Обработчик старта заезда."""
        if self.audience_display:
            self.audience_display.set_riders(rider1_name, rider2_name)
            self.audience_display.start_countdown(3)
            logger.info(f"✅ AUDIENCE: Старт заезда: {rider1_name} vs {rider2_name}")
    
    def update_race_data(self, rider1_data: dict, rider2_data: dict):
        """Обновление данных заезда."""
        logger.info(f"✅ AUDIENCE WINDOW: update_race_data вызван")
        logger.info(f"✅ AUDIENCE WINDOW: Данные: r1={rider1_data.get('distance_m', 0):.1f}m, r2={rider2_data.get('distance_m', 0):.1f}m")
        
        if self.audience_display:
            # Используем метод update_from_data из AudienceDisplay
            self.audience_display.update_from_data(rider1_data, rider2_data)
            logger.info("✅ AUDIENCE WINDOW: Данные переданы в AudienceDisplay")
        else:
            logger.warning("❌ AUDIENCE WINDOW: audience_display не существует")
    
    def on_race_finished(self, winner_info=None):
        """Обработчик завершения заезда."""
        if self.audience_display:
            logger.info("✅ AUDIENCE WINDOW: Заезд завершен")
            # Можно добавить отображение победителя
            if winner_info:
                logger.info(f"✅ AUDIENCE WINDOW: Победитель: {winner_info}")
    
    def destroy(self):
        """Закрытие окна."""
        self.window.destroy()
        logger.info("Зрительский экран закрыт")