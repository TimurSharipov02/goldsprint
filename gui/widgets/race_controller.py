class RaceController:
    """Контроллер управления заездом (общий для всех режимов)."""
    
    def __init__(self, parent, sensor_manager, race_display):
        self.parent = parent
        self.sensor_manager = sensor_manager
        self.race_display = race_display
        
        # Состояние заезда
        self.is_racing = False
        self.rider1_sensor = None
        self.rider2_sensor = None
        self.rider1_distance = 0.0
        self.rider2_distance = 0.0
        
        # UI элементы
        self.start_btn = None
        self.cancel_btn = None
        self.reset_btn = None
        self.status_label = None