"""
Управление парами в отборочном этапе.
"""
import random
import logging
from typing import List, Tuple, Optional

logger = logging.getLogger(__name__)


class PairManager:
    """Менеджер пар для отборочного этапа."""
    
    def __init__(self):
        self.pairs: List[Tuple[str, str]] = []  # (id1, id2)
        self.completed_pairs: List[Tuple[str, str]] = []
        self.current_index = 0
    
    def generate_random_pairs(self, participant_ids: List[str]) -> List[Tuple[str, str]]:
        """Генерация случайных пар."""
        if len(participant_ids) % 2 != 0:
            logger.warning(f"Нечетное количество участников: {len(participant_ids)}")
            # Убираем последнего участника
            participant_ids = participant_ids[:-1]
        
        if len(participant_ids) < 2:
            logger.error("Недостаточно участников для формирования пар")
            return []
        
        # Перемешиваем
        shuffled = participant_ids.copy()
        random.shuffle(shuffled)
        
        # Формируем пары
        pairs = []
        for i in range(0, len(shuffled), 2):
            if i + 1 < len(shuffled):
                pairs.append((shuffled[i], shuffled[i + 1]))
        
        self.pairs = pairs
        self.current_index = 0
        self.completed_pairs = []
        
        logger.info(f"Сгенерировано {len(pairs)} случайных пар")
        return pairs
    
    def get_current_pair(self) -> Optional[Tuple[str, str]]:
        """Получить текущую пару."""
        if self.current_index < len(self.pairs):
            return self.pairs[self.current_index]
        return None
    
    def complete_current_pair(self):
        """Отметить текущую пару как завершенную."""
        if self.current_index < len(self.pairs):
            pair = self.pairs[self.current_index]
            self.completed_pairs.append(pair)
            self.current_index += 1
            return True
        return False
    
    def skip_current_pair(self):
        """Пропустить текущую пару (переместить в конец)."""
        if self.current_index < len(self.pairs):
            pair = self.pairs.pop(self.current_index)
            self.pairs.append(pair)
            logger.info(f"Пара пропущена и перемещена в конец: {pair}")
            return True
        return False
    
    def select_pair(self, index: int) -> bool:
        """Выбрать пару по индексу."""
        if 0 <= index < len(self.pairs):
            self.current_index = index
            logger.info(f"Выбрана пара с индексом {index}")
            return True
        return False
    
    def get_remaining_pairs(self) -> List[Tuple[str, str]]:
        """Получить оставшиеся пары."""
        return self.pairs[self.current_index:]
    
    def get_completed_count(self) -> int:
        """Получить количество завершенных пар."""
        return len(self.completed_pairs)
    
    def get_total_count(self) -> int:
        """Получить общее количество пар."""
        return len(self.pairs)
    
    def reset(self):
        """Сбросить состояние менеджера."""
        self.pairs = []
        self.completed_pairs = []
        self.current_index = 0
        logger.info("Менеджер пар сброшен")