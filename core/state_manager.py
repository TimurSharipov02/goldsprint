"""
Управление сохранением и загрузкой состояния турнира.
"""
import json
import logging
from pathlib import Path
from typing import Optional
from .models import TournamentState

logger = logging.getLogger(__name__)


class StateManager:
    """Менеджер сохранения состояния турнира."""
    
    def __init__(self, save_dir: str = "saves"):
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(exist_ok=True)
    
    def save_tournament(self, state: TournamentState, filename: str = "tournament.json.txt") -> bool:
        """Сохранение состояния турнира в файл."""
        try:
            filepath = self.save_dir / filename
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(state.to_dict(), f, ensure_ascii=False, indent=2)
            logger.info(f"Турнир сохранен в {filepath}")
            return True
        except Exception as e:
            logger.error(f"Ошибка сохранения турнира: {e}")
            return False
    
    def load_tournament(self, filename: str = "tournament.json.txt") -> Optional[TournamentState]:
        """Загрузка состояния турнира из файла."""
        try:
            filepath = self.save_dir / filename
            if not filepath.exists():
                logger.warning(f"Файл {filepath} не существует")
                return None
            
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            state = TournamentState.from_dict(data)
            logger.info(f"Турнир загружен из {filepath}")
            return state
        except Exception as e:
            logger.error(f"Ошибка загрузки турнира: {e}")
            return None
    
    def get_save_files(self) -> list:
        """Возвращает список файлов сохранений."""
        try:
            files = list(self.save_dir.glob("*.json.txt"))
            return sorted(files, key=lambda x: x.stat().st_mtime, reverse=True)
        except Exception as e:
            logger.error(f"Ошибка получения списка файлов: {e}")
            return []