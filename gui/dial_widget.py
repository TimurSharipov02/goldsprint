import customtkinter as ctk
from gui.styles import AppStyles
import math

class RaceDial(ctk.CTkCanvas):
    """Виджет циферблата для отображения заезда"""
    
    TRACK_LENGTH = 333.0  # метры на полный круг
    
    def __init__(self, master, width=400, height=400, **kwargs):
        super().__init__(master, width=width, height=height, 
                        bg=AppStyles.COLORS['dark_bg'], **kwargs)
        self.width = width
        self.height = height
        self.center_x = width // 2
        self.center_y = height // 2
        self.radius = min(width, height) // 2 - 20
        
        # Позиции гонщиков (в метрах, 0-333)
        self.rider1_pos = 0.0
        self.rider2_pos = 0.0
        
        # ID элементов canvas
        self.track_circle = None
        self.rider1_arrow = None
        self.rider2_arrow = None
        self.rider1_label = None
        self.rider2_label = None
        
        self.draw_track()
        self.draw_arrows()
        self.draw_labels()
    
    def draw_track(self):
        """Нарисовать трек"""
        # Внешний круг трека
        self.track_circle = self.create_oval(
            self.center_x - self.radius,
            self.center_y - self.radius,
            self.center_x + self.radius,
            self.center_y + self.radius,
            outline=AppStyles.COLORS['text_secondary'],
            width=3,
            fill=''
        )
        
        # Внутренний круг
        inner_radius = self.radius - 15
        self.create_oval(
            self.center_x - inner_radius,
            self.center_y - inner_radius,
            self.center_x + inner_radius,
            self.center_y + inner_radius,
            outline=AppStyles.COLORS['card_bg'],
            width=2,
            fill=''
        )
        
        # Разметка трека (секторы)
        for i in range(0, 360, 30):
            angle_rad = math.radians(i)
            x1 = self.center_x + (self.radius - 10) * math.cos(angle_rad)
            y1 = self.center_y + (self.radius - 10) * math.sin(angle_rad)
            x2 = self.center_x + self.radius * math.cos(angle_rad)
            y2 = self.center_y + self.radius * math.sin(angle_rad)
            
            self.create_line(x1, y1, x2, y2, 
                           fill=AppStyles.COLORS['text_secondary'], 
                           width=2)
        
        # Стартовая линия
        start_x1 = self.center_x
        start_y1 = self.center_y - self.radius
        start_x2 = self.center_x
        start_y2 = self.center_y - self.radius + 20
        
        self.create_line(start_x1, start_y1, start_x2, start_y2,
                        fill=AppStyles.COLORS['success'], 
                        width=4, capstyle="round")
        
        # Текст "СТАРТ"
        self.create_text(self.center_x, self.center_y - self.radius + 40,
                        text="СТАРТ", fill=AppStyles.COLORS['success'],
                        font=('Arial', 12, 'bold'))
    
    def meters_to_angle(self, meters: float) -> float:
        """Конвертировать метры в угол на циферблате"""
        # 0 метров = 90° (верх), по часовой стрелке
        progress = meters % self.TRACK_LENGTH
        angle_deg = 90 - (progress / self.TRACK_LENGTH) * 360
        return math.radians(angle_deg)
    
    def draw_arrows(self):
        """Нарисовать стрелки гонщиков"""
        # Стрелка гонщика 1 (красная)
        angle1 = self.meters_to_angle(self.rider1_pos)
        arrow_length = self.radius - 25
        
        x1 = self.center_x
        y1 = self.center_y
        x2 = self.center_x + arrow_length * math.cos(angle1)
        y2 = self.center_y - arrow_length * math.sin(angle1)
        
        if self.rider1_arrow:
            self.coords(self.rider1_arrow, x1, y1, x2, y2)
        else:
            self.rider1_arrow = self.create_line(
                x1, y1, x2, y2,
                fill=AppStyles.COLORS['red'],
                width=6,
                arrow="last",
                arrowshape=(15, 20, 8)
            )
        
        # Стрелка гонщика 2 (синяя)
        angle2 = self.meters_to_angle(self.rider2_pos)
        
        x2_2 = self.center_x + arrow_length * math.cos(angle2)
        y2_2 = self.center_y - arrow_length * math.sin(angle2)
        
        if self.rider2_arrow:
            self.coords(self.rider2_arrow, x1, y1, x2_2, y2_2)
        else:
            self.rider2_arrow = self.create_line(
                x1, y1, x2_2, y2_2,
                fill=AppStyles.COLORS['blue'],
                width=6,
                arrow="last",
                arrowshape=(15, 20, 8)
            )
    
    def draw_labels(self):
        """Нарисовать метки гонщиков"""
        # Метка гонщика 1
        angle1 = self.meters_to_angle(self.rider1_pos)
        label_radius = self.radius - 40
        x1 = self.center_x + label_radius * math.cos(angle1)
        y1 = self.center_y - label_radius * math.sin(angle1)
        
        if self.rider1_label:
            self.coords(self.rider1_label, x1, y1)
        else:
            self.rider1_label = self.create_text(
                x1, y1,
                text="R1",
                fill=AppStyles.COLORS['red'],
                font=('Arial', 14, 'bold')
            )
        
        # Метка гонщика 2
        angle2 = self.meters_to_angle(self.rider2_pos)
        x2 = self.center_x + label_radius * math.cos(angle2)
        y2 = self.center_y - label_radius * math.sin(angle2)
        
        if self.rider2_label:
            self.coords(self.rider2_label, x2, y2)
        else:
            self.rider2_label = self.create_text(
                x2, y2,
                text="R2",
                fill=AppStyles.COLORS['blue'],
                font=('Arial', 14, 'bold')
            )
    
    def update_positions(self, rider1_meters: float, rider2_meters: float):
        """Обновить позиции гонщиков"""
        self.rider1_pos = rider1_meters
        self.rider2_pos = rider2_meters
        self.draw_arrows()
        self.draw_labels()
        
        # Обновить метки дистанции
        self.itemconfig(self.rider1_label, text=f"{rider1_meters:.0f}m")
        self.itemconfig(self.rider2_label, text=f"{rider2_meters:.0f}m")
    
    def reset(self):
        """Сбросить позиции к старту"""
        self.update_positions(0.0, 0.0)