"""
Страница отборочного этапа.
"""
import tkinter as tk
import logging

from .qualifying_logic import QualifyingLogic
from .qualifying_ui import QualifyingUI
from .qualifying_state import QualifyingState

logger = logging.getLogger(__name__)


class QualifyingPage:
    """Страница отборочного этапа."""
    
    def __init__(self, parent, tournament, sensor_manager):
        self.parent = parent
        self.tournament = tournament
        self.sensor_manager = sensor_manager
        
        # Инициализация компонентов
        self.state = QualifyingState()
        self.logic = QualifyingLogic(tournament, sensor_manager)
        self.ui = QualifyingUI(parent, self)
        
        # Привязываем события выбора гонщиков
        if hasattr(self.ui, 'rider1_combo'):
            self.ui.rider1_combo.bind('<<ComboboxSelected>>', self.on_rider_selected)
        
        if hasattr(self.ui, 'rider2_combo'):
            self.ui.rider2_combo.bind('<<ComboboxSelected>>', self.on_rider_selected)
        
        self.refresh()
        
        # Запускаем обновление данных
        self.update_sensor_data()
        
        logger.info("Страница отборочного этапа инициализирована")

    def refresh(self):
        """Обновление всех данных на странице."""
        # Получаем информацию о турнире
        stage = self.tournament.state.current_stage.value
        stage_display = self._get_stage_display(stage)
        
        # Обновляем информацию о турнире
        participants_count = len(self.tournament.state.participants)
        completed = len(self.tournament.state.qualifying_results)
        
        self.ui.update_info(stage_display, participants_count, completed, participants_count)
        
        # Обновляем список датчиков
        sensors = self.sensor_manager.get_all_sensors()
        sensor_names = [s.name for s in sensors]
        self.ui.update_sensor_list(sensor_names)
        
        # Если отбор начат, обновляем список гонщиков
        if stage == "qualifying":
            # Получаем список доступных гонщиков
            participant_names = self.logic.get_participant_names()
            self.ui.update_riders_list(participant_names)
            
            # Показываем выбранных гонщиков
            self._show_selected_riders()
        else:
            self.ui.update_pair_status("Отбор не начат")
        
        # Обновляем рейтинг отбора
        self._update_qualifying_results()
        
        # Обновляем состояние кнопок
        self._update_controls_state()
        
        logger.info("Страница отборочного этапа обновлена")
    
    def on_rider_selected(self, event=None):
        """Обработчик выбора гонщиков из combobox."""
        # Получаем выбранных гонщиков
        rider1_name, rider2_name = self.ui.get_selected_riders()
        
        if rider1_name and rider2_name:
            # Проверяем, что выбраны разные гонщики
            if rider1_name == rider2_name:
                # Если выбраны одинаковые гонщики, очищаем второй combobox
                if event and hasattr(event, 'widget'):
                    if event.widget == self.ui.rider1_combo:
                        self.ui.rider2_combo.set('')
                    else:
                        self.ui.rider1_combo.set('')
                
                self.ui.update_pair_status("Ошибка: выберите разных гонщиков")
                return
            
            # Сохраняем выбранных гонщиков
            self.state.set_selected_riders(rider1_name, rider2_name)
            
            # Показываем выбранных гонщиков
            self._show_selected_riders()
            self.ui.reset_race_display()
            self._update_controls_state()
    
    def _show_selected_riders(self):
        """Отображение выбранных гонщиков."""
        rider1_name, rider2_name = self.ui.get_selected_riders()
        
        if rider1_name and rider2_name:
            # Обновляем состояние
            self.state.set_selected_riders(rider1_name, rider2_name)
            
            # Устанавливаем имена в виджете заезда
            self.ui.set_race_display_riders(rider1_name, rider2_name)
            
            # Проверяем, есть ли уже результаты у этих гонщиков
            rider1 = self.logic._get_participant_by_name(rider1_name)
            rider2 = self.logic._get_participant_by_name(rider2_name)
            
            if rider1 and rider1.id in self.tournament.state.qualifying_results:
                status = f"⚠️ У {rider1_name} уже есть результат"
            elif rider2 and rider2.id in self.tournament.state.qualifying_results:
                status = f"⚠️ У {rider2_name} уже есть результат"
            else:
                status = f"Выбраны: {rider1_name} vs {rider2_name}"
            
            self.ui.update_pair_status(status)
        else:
            self.ui.update_pair_status("Выберите гонщиков")

    def update_sensor_data(self):
        """Обновление данных с датчиков в реальном времени."""
        if self.state.is_racing and self.state.rider1_sensor and self.state.rider2_sensor:
            try:
                # Получаем данные с датчиков
                data1 = self.state.rider1_sensor.data
                data2 = self.state.rider2_sensor.data
                
                # Обновляем отображение
                self.ui.update_rider_data(1, data1.distance_m, data1.speed_kmh)
                self.ui.update_rider_data(2, data2.distance_m, data2.speed_kmh)
                
                # Сохраняем финальные дистанции
                self.state.rider1_distance = data1.distance_m
                self.state.rider2_distance = data2.distance_m
                
            except Exception as e:
                logger.error(f"Ошибка обновления данных датчиков: {e}")
        
        # Повторяем через 100 мс
        self.parent.after(100, self.update_sensor_data)

    def start_race(self):
        """Старт заезда."""
        logger.info("Нажата кнопка 'Старт заезда'")
        
        # Получаем выбранных гонщиков и датчики
        rider1_name, rider2_name = self.ui.get_selected_riders()
        sensor1_name, sensor2_name = self.ui.get_selected_sensors()
        
        # Проверяем условия для старта
        validation = self.logic.can_start_race(
            self.state, rider1_name, rider2_name, sensor1_name, sensor2_name
        )
        
        if not validation["can_start"]:
            tk.messagebox.showerror("Ошибка", validation["message"])
            return
        
        # Получаем участников
        rider1, rider2 = self.logic.get_participants_by_names(rider1_name, rider2_name)
        if not rider1 or not rider2:
            tk.messagebox.showerror("Ошибка", "Не удалось найти участников")
            return
        
        # Находим датчики
        self.state.rider1_sensor = self._get_sensor_by_name(sensor1_name)
        self.state.rider2_sensor = self._get_sensor_by_name(sensor2_name)
        self.state.selected_sensor1_name = sensor1_name
        self.state.selected_sensor2_name = sensor2_name
        
        # Сохраняем выбранных гонщиков
        self.state.set_selected_riders(rider1_name, rider2_name)
        
        # Сбрасываем данные заезда на датчиках
        self.sensor_manager.reset_all_race_data()
        
        # Устанавливаем имена гонщиков
        self.ui.set_race_display_riders(rider1_name, rider2_name)
        
        # Запускаем обратный отсчет
        self.state.start_race()
        self.ui.update_status("Обратный отсчет...", "orange")
        
        logger.info(f"Старт заезда: {rider1_name} vs {rider2_name}")
        self.ui.start_countdown(3)
    
    def on_race_finished(self):
        """Обработчик завершения заезда."""
        logger.info("Заезд завершен, обработка результатов")
        
        # Получаем выбранных гонщиков
        rider1_name, rider2_name = self.ui.get_selected_riders()
        rider1, rider2 = self.logic.get_participants_by_names(rider1_name, rider2_name)
        
        if not rider1 or not rider2:
            logger.error("Не удалось найти участников для сохранения результатов")
            return
        
        # Определяем победителя
        if self.state.rider1_distance > self.state.rider2_distance:
            self.ui.set_race_winner(1, self.state.rider1_distance)
            logger.info(f"Победитель: {rider1_name}")
        elif self.state.rider2_distance > self.state.rider1_distance:
            self.ui.set_race_winner(2, self.state.rider2_distance)
            logger.info(f"Победитель: {rider2_name}")
        else:
            self.ui.set_race_tie(self.state.rider1_distance)
            logger.info("Ничья")
        
        # Сохраняем результаты
        self.logic.save_race_results(
            self.tournament,
            rider1.id,
            rider2.id,
            self.state.rider1_distance,
            self.state.rider2_distance
        )
        
        # Обновляем UI
        self.state.finish_race()
        self._update_qualifying_results()
        self.ui.update_status("Заезд завершен. Результаты сохранены.", "green")
        
        # Автоматически выбираем новых случайных гонщиков
        participant_names = self.logic.get_participant_names()
        if len(participant_names) >= 2:
            rider1_name, rider2_name = self.logic.select_random_riders(participant_names)
            if rider1_name and rider2_name:
                self.ui.set_selected_riders(rider1_name, rider2_name)
                self._show_selected_riders()  # ← Используем новый метод
                self.ui.reset_race_display()
        
        self._update_controls_state()

    def cancel_race(self):
        """Отмена текущего заезда."""
        logger.info("Отмена заезда")
        self.state.cancel_race()
        self.ui.reset_race_display()
        self.ui.update_status("Заезд отменен", "red")
        self._update_controls_state()
    
    def finish_qualifying(self):
        """Завершение отборочного этапа."""
        result = self.logic.can_finish_qualifying(self.tournament)
        
        if not result["can_finish"]:
            tk.messagebox.showwarning(
                "Не все заезды завершены", 
                f"Завершено заездов для {result['completed']} из {result['total']} участников."
            )
            return
        
        if tk.messagebox.askyesno(
            "Завершение отбора", 
            "Завершить отборочный этап и перейти к плей-офф?\n"
            "Будут отобраны 16 лучших участников."
        ):
            success = self.tournament.finish_qualifying()
            if success:
                tk.messagebox.showinfo(
                    "Успех", 
                    "Отборочный этап завершен! Сетка плей-офф сформирована."
                )
                self.refresh()
                logger.info("Отборочный этап завершен")
            else:
                tk.messagebox.showerror("Ошибка", "Не удалось завершить отборочный этап")
    
    def set_tournament(self, tournament):
        """Обновление ссылки на турнир."""
        self.tournament = tournament
        self.refresh()
    
    # Вспомогательные методы
    
    def _get_stage_display(self, stage: str) -> str:
        """Получить отображаемое название этапа."""
        stage_display = {
            "registration": "Регистрация",
            "qualifying": "Отборочный этап",
            "playoff": "Плей-офф",
            "finished": "Завершен"
        }
        return stage_display.get(stage, stage)
    
    def _update_qualifying_results(self):
        """Обновление таблицы результатов отбора."""
        ranking = self.tournament.get_qualifying_ranking()
        self.ui.update_results_table(ranking)
    
    def _update_controls_state(self):
        """Обновление состояния элементов управления."""
        stage = self.tournament.state.current_stage.value
        
        if stage != "qualifying":
            controls_state = {
                "start_btn_state": tk.DISABLED,
                "cancel_btn_state": tk.DISABLED,
                "finish_btn_state": tk.DISABLED
            }
            self.ui.update_controls_state(controls_state)
            return
        
        # Получаем выбранных гонщиков и датчики
        rider1_name, rider2_name = self.ui.get_selected_riders()
        sensor1_name, sensor2_name = self.ui.get_selected_sensors()
        
        # Проверяем условия для старта с ВСЕМИ 5 аргументами
        validation = self.logic.can_start_race(
            self.state,          # 1. состояние
            rider1_name,         # 2. гонщик 1
            rider2_name,         # 3. гонщик 2  
            sensor1_name,        # 4. датчик 1
            sensor2_name         # 5. датчик 2
        )
        
        can_start = validation["can_start"] and not self.state.is_racing
        
        controls_state = {
            "start_btn_state": tk.NORMAL if can_start else tk.DISABLED,
            "cancel_btn_state": tk.NORMAL if self.state.is_racing else tk.DISABLED,
            "finish_btn_state": tk.NORMAL if self.logic.can_finish_qualifying(self.tournament)["can_finish"] else tk.DISABLED
        }
        
        self.ui.update_controls_state(controls_state)

    def _get_sensor_by_name(self, name: str):
        """Найти датчик по имени."""
        sensors = self.sensor_manager.get_all_sensors()
        for sensor in sensors:
            if sensor.name == name:
                return sensor
        return None


