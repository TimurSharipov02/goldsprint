"""
Логика управления турниром Gold Sprint.
"""
import logging
from typing import List, Optional, Tuple, Dict
import random
from ..models import (
    TournamentState, Participant, QualifyingResult, 
    RacePair, TournamentBracket, RaceStage
)

logger = logging.getLogger(__name__)


class Tournament:
    """Класс управления турниром."""
    
    def __init__(self, state: Optional[TournamentState] = None):
        self.state = state or TournamentState()
        logger.info("Турнир инициализирован")
    
    # === Управление участниками ===
    def register_participant(self, name: str) -> str:
        """Регистрация нового участника."""
        participant_id = str(len(self.state.participants) + 1)
        participant = Participant(id=participant_id, name=name)
        self.state.participants.append(participant)
        self.state.update_modified()
        logger.info(f"Зарегистрирован участник: {name} (ID: {participant_id})")
        return participant_id
    
    def remove_participant(self, participant_id: str) -> bool:
        """Удаление участника (только на этапе регистрации)."""
        if self.state.current_stage != RaceStage.REGISTRATION:
            logger.warning("Нельзя удалять участников после начала отбора")
            return False
        
        for i, p in enumerate(self.state.participants):
            if p.id == participant_id:
                removed = self.state.participants.pop(i)
                self.state.update_modified()
                logger.info(f"Удален участник: {removed.name} (ID: {participant_id})")
                return True
        return False
    
    # === Отборочный этап ===
    def start_qualifying(self) -> bool:
        """Начало отборочного этапа."""
        if len(self.state.participants) < 2:
            logger.error("Недостаточно участников для начала отбора")
            return False
        
        if self.state.current_stage != RaceStage.REGISTRATION:
            logger.error("Отбор уже начат или завершен")
            return False
        
        self.state.current_stage = RaceStage.QUALIFYING
        self.state.qualifying_results = []  # Очищаем предыдущие результаты
        self.state.update_modified()
        logger.info("Начат отборочный этап")
        return True
    
    def add_qualifying_result(self, participant_id: str, distance_m: float) -> bool:
        """Добавление результата отборочного заезда."""
        if self.state.current_stage != RaceStage.QUALIFYING:
            logger.error("Нельзя добавлять результаты отбора на текущем этапе")
            return False
        
        # Проверяем, есть ли уже результат для этого участника
        for result in self.state.qualifying_results:
            if result.participant_id == participant_id:
                logger.warning(f"Участник {participant_id} уже имеет результат. Обновляем.")
                result.distance_m = distance_m
                self.state.update_modified()
                return True
        
        # Добавляем новый результат
        result = QualifyingResult(participant_id=participant_id, distance_m=distance_m)
        self.state.qualifying_results.append(result)
        self.state.update_modified()
        logger.info(f"Добавлен результат отбора: участник {participant_id}, дистанция {distance_m:.2f}м")
        return True
    
    def finish_qualifying(self) -> bool:
        """Завершение отборочного этапа и формирование сетки плей-офф."""
        if self.state.current_stage != RaceStage.QUALIFYING:
            logger.error("Отбор еще не начат или уже завершен")
            return False
        
        if len(self.state.qualifying_results) < len(self.state.participants):
            logger.warning("Не все участники имеют результаты отбора")
            # Можно продолжить или выдать предупреждение
        
        # Сортируем результаты по дистанции (по убыванию)
        sorted_results = sorted(
            self.state.qualifying_results, 
            key=lambda x: x.distance_m, 
            reverse=True
        )
        
        # Берем топ-16 (или меньше, если участников меньше)
        top_n = min(16, len(sorted_results))
        top_participants = sorted_results[:top_n]
        
        # Формируем сетку 1/8 финала
        self.state.bracket = TournamentBracket()
        
        # Случайным образом разбиваем на пары
        participant_ids = [r.participant_id for r in top_participants]
        random.shuffle(participant_ids)
        
        # Создаем пары для 1/8 финала
        pairs = []
        for i in range(0, len(participant_ids), 2):
            if i + 1 < len(participant_ids):
                pair = RacePair(
                    id=str(len(pairs) + 1),
                    participant1_id=participant_ids[i],
                    participant2_id=participant_ids[i + 1]
                )
                pairs.append(pair)
        
        self.state.bracket.round_of_16 = pairs
        self.state.current_stage = RaceStage.PLAYOFF
        self.state.update_modified()
        
        logger.info(f"Отбор завершен. Сформирована сетка 1/8 финала из {len(pairs)} пар.")
        return True
    
    # === Плей-офф ===
    def get_current_playoff_pairs(self) -> List[RacePair]:
        """Возвращает пары текущего раунда плей-офф."""
        if self.state.current_stage != RaceStage.PLAYOFF:
            return []
        
        if self.state.bracket.final and not self.state.bracket.final.is_completed():
            return [self.state.bracket.final]
        elif self.state.bracket.semifinals and any(not p.is_completed() for p in self.state.bracket.semifinals):
            return [p for p in self.state.bracket.semifinals if not p.is_completed()]
        elif self.state.bracket.quarterfinals and any(not p.is_completed() for p in self.state.bracket.quarterfinals):
            return [p for p in self.state.bracket.quarterfinals if not p.is_completed()]
        else:
            return [p for p in self.state.bracket.round_of_16 if not p.is_completed()]
    
    def add_playoff_result(self, pair_id: str, winner_id: str, distance1: float, distance2: float) -> bool:
        """Добавление результата заезда плей-офф."""
        # Находим пару в текущем раунде
        pair = None
        round_pairs = []
        
        if self.state.bracket.final and self.state.bracket.final.id == pair_id:
            pair = self.state.bracket.final
            round_pairs = [self.state.bracket.final]
        elif any(p.id == pair_id for p in self.state.bracket.semifinals):
            pair = next(p for p in self.state.bracket.semifinals if p.id == pair_id)
            round_pairs = self.state.bracket.semifinals
        elif any(p.id == pair_id for p in self.state.bracket.quarterfinals):
            pair = next(p for p in self.state.bracket.quarterfinals if p.id == pair_id)
            round_pairs = self.state.bracket.quarterfinals
        elif any(p.id == pair_id for p in self.state.bracket.round_of_16):
            pair = next(p for p in self.state.bracket.round_of_16 if p.id == pair_id)
            round_pairs = self.state.bracket.round_of_16
        
        if not pair:
            logger.error(f"Пара с ID {pair_id} не найдена")
            return False
        
        # Обновляем результат
        pair.winner_id = winner_id
        pair.distance1 = distance1
        pair.distance2 = distance2
        
        # Проверяем, все ли пары в текущем раунде завершены
        all_completed = all(p.is_completed() for p in round_pairs)
        
        if all_completed:
            # Переходим к следующему раунду или завершаем
            if round_pairs == self.state.bracket.round_of_16:
                # 1/8 завершены, формируем 1/4
                self._advance_to_quarterfinals()
            elif round_pairs == self.state.bracket.quarterfinals:
                # 1/4 завершены, формируем 1/2
                self._advance_to_semifinals()
            elif round_pairs == self.state.bracket.semifinals:
                # 1/2 завершены, формируем финал
                self._advance_to_final()
            elif round_pairs == [self.state.bracket.final]:
                # Финал завершен
                self.state.current_stage = RaceStage.FINISHED
                logger.info("Турнир завершен!")
        
        self.state.update_modified()
        logger.info(f"Обновлен результат пары {pair_id}. Победитель: {winner_id}")
        return True
    
    def _advance_to_quarterfinals(self):
        """Формирование сетки 1/4 финала из победителей 1/8."""
        winners = []
        for pair in self.state.bracket.round_of_16:
            if pair.winner_id:
                winners.append(pair.winner_id)
        
        # Разбиваем на пары
        self.state.bracket.quarterfinals = []
        for i in range(0, len(winners), 2):
            if i + 1 < len(winners):
                pair = RacePair(
                    id=f"QF{len(self.state.bracket.quarterfinals) + 1}",
                    participant1_id=winners[i],
                    participant2_id=winners[i + 1]
                )
                self.state.bracket.quarterfinals.append(pair)
        
        logger.info(f"Сформирована сетка 1/4 финала: {len(self.state.bracket.quarterfinals)} пар")
    
    def _advance_to_semifinals(self):
        """Формирование сетки 1/2 финала из победителей 1/4."""
        winners = []
        for pair in self.state.bracket.quarterfinals:
            if pair.winner_id:
                winners.append(pair.winner_id)
        
        # Разбиваем на пары
        self.state.bracket.semifinals = []
        for i in range(0, len(winners), 2):
            if i + 1 < len(winners):
                pair = RacePair(
                    id=f"SF{len(self.state.bracket.semifinals) + 1}",
                    participant1_id=winners[i],
                    participant2_id=winners[i + 1]
                )
                self.state.bracket.semifinals.append(pair)
        
        logger.info(f"Сформирована сетка 1/2 финала: {len(self.state.bracket.semifinals)} пар")
    
    def _advance_to_final(self):
        """Формирование финала из победителей 1/2."""
        winners = []
        for pair in self.state.bracket.semifinals:
            if pair.winner_id:
                winners.append(pair.winner_id)
        
        if len(winners) == 2:
            self.state.bracket.final = RacePair(
                id="FINAL",
                participant1_id=winners[0],
                participant2_id=winners[1]
            )
            logger.info("Сформирован финал")
    
    # === Вспомогательные методы ===
    def get_participant_by_id(self, participant_id: str) -> Optional[Participant]:
        """Возвращает участника по ID."""
        for p in self.state.participants:
            if p.id == participant_id:
                return p
        return None
    
    def get_participant_name(self, participant_id: str) -> str:
        """Возвращает имя участника по ID."""
        participant = self.get_participant_by_id(participant_id)
        return participant.name if participant else f"Участник {participant_id}"
    
    def get_qualifying_ranking(self) -> List[Tuple[Participant, float]]:
        """Возвращает отсортированный рейтинг отборочного этапа."""
        results = []
        for qr in self.state.qualifying_results:
            participant = self.get_participant_by_id(qr.participant_id)
            if participant:
                results.append((participant, qr.distance_m))
        
        # Сортируем по дистанции (по убыванию)
        results.sort(key=lambda x: x[1], reverse=True)
        return results
    
    def reset_tournament(self):
        """Полный сброс турнира."""
        self.state = TournamentState()
        logger.info("Турнир сброшен")