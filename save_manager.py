import json
import os
from typing import Optional
from models import GameState


SAVE_DIR = "saves"
AUTO_SAVE_FILE = "auto_save.json"
HIGH_SCORE_FILE = "high_score.json"


class SaveManager:
    @staticmethod
    def _ensure_save_dir():
        if not os.path.exists(SAVE_DIR):
            os.makedirs(SAVE_DIR)

    @staticmethod
    def save_game(state: GameState, filename: str = None) -> bool:
        SaveManager._ensure_save_dir()
        if filename is None:
            filename = AUTO_SAVE_FILE
        
        filepath = os.path.join(SAVE_DIR, filename)
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(state.to_dict(), f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"存档失败: {e}")
            return False

    @staticmethod
    def load_game(filename: str = None) -> Optional[GameState]:
        SaveManager._ensure_save_dir()
        if filename is None:
            filename = AUTO_SAVE_FILE
        
        filepath = os.path.join(SAVE_DIR, filename)
        if not os.path.exists(filepath):
            return None
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return GameState.from_dict(data)
        except Exception as e:
            print(f"读档失败: {e}")
            return None

    @staticmethod
    def has_save() -> bool:
        SaveManager._ensure_save_dir()
        filepath = os.path.join(SAVE_DIR, AUTO_SAVE_FILE)
        return os.path.exists(filepath)

    @staticmethod
    def save_high_score(score: int) -> bool:
        SaveManager._ensure_save_dir()
        filepath = os.path.join(SAVE_DIR, HIGH_SCORE_FILE)
        try:
            data = {'high_score': score}
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f)
            return True
        except Exception as e:
            print(f"保存最高分失败: {e}")
            return False

    @staticmethod
    def load_high_score() -> int:
        SaveManager._ensure_save_dir()
        filepath = os.path.join(SAVE_DIR, HIGH_SCORE_FILE)
        if not os.path.exists(filepath):
            return 0
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data.get('high_score', 0)
        except Exception as e:
            print(f"读取最高分失败: {e}")
            return 0

    @staticmethod
    def delete_auto_save() -> bool:
        filepath = os.path.join(SAVE_DIR, AUTO_SAVE_FILE)
        if os.path.exists(filepath):
            try:
                os.remove(filepath)
                return True
            except Exception as e:
                print(f"删除存档失败: {e}")
        return False
