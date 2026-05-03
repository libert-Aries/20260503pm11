from typing import Dict, Tuple, Optional
import random

from models import GameState, ResourceType, CellType
from config import (
    RESOURCE_REFRESH_DAYS, DAILY_FOOD_PER_PERSON,
    MAX_COLLECT_PER_DAY, COLLECTION_TIME_NORMAL, COLLECTION_TIME_BOOSTED,
    SCORE_RESOURCE_MULTIPLIER, SCORE_POPULATION_MULTIPLIER, SCORE_BUILDING_MULTIPLIER,
    CONSECUTIVE_DAYS_BONUS, CONSECUTIVE_DAYS_REQUIRED
)
from save_manager import SaveManager


class GameEngine:
    def __init__(self):
        self.state: Optional[GameState] = None
        self.daily_log: str = ""
        self.event_message: str = ""
        self.event_type: str = ""

    def new_game(self) -> GameState:
        self.state = GameState()
        self.state.high_score = SaveManager.load_high_score()
        self.state.initialize_grid()
        self.state.initialize_characters()
        return self.state

    def continue_game(self) -> Optional[GameState]:
        self.state = SaveManager.load_game()
        if self.state:
            self.state.high_score = SaveManager.load_high_score()
        return self.state

    def assign_character_to_collect(self, char_id: int, grid_x: int, grid_y: int) -> Tuple[bool, str]:
        if not self.state:
            return False, "游戏未初始化"
        
        character = None
        for c in self.state.characters:
            if c.char_id == char_id:
                character = c
                break
        
        if not character:
            return False, "未找到该角色"
        
        if character.is_busy:
            return False, "该角色正在工作中"
        
        if character.collected_today >= MAX_COLLECT_PER_DAY:
            return False, "该角色今天已采集满额"
        
        cell = self.state.grid[grid_y][grid_x]
        if cell.cell_type != CellType.RESOURCE:
            return False, "该位置不是资源点"
        
        if not cell.resource or not cell.resource.is_available:
            return False, "该资源点暂时不可用"
        
        character.is_busy = True
        character.assigned_cell = (grid_x, grid_y)
        character.collection_progress = 0.0
        
        return True, f"{character.name}开始采集"

    def cancel_character_assignment(self, char_id: int) -> Tuple[bool, str]:
        if not self.state:
            return False, "游戏未初始化"
        
        for c in self.state.characters:
            if c.char_id == char_id:
                c.is_busy = False
                c.assigned_cell = None
                c.collection_progress = 0.0
                return True, f"{c.name}已取消工作"
        
        return False, "未找到该角色"

    def advance_day(self) -> Dict:
        if not self.state or self.state.game_over:
            return {'success': False, 'message': '游戏已结束'}
        
        self.daily_log = ""
        self.event_message = ""
        self.event_type = ""
        
        self._process_collection_progress()
        self._check_random_events()
        self._consume_food()
        self._refresh_resources()
        
        day_score = self._calculate_daily_score()
        self.state.score += day_score
        
        all_resources_ok = (
            self.state.resources[ResourceType.WOOD] > 0 and
            self.state.resources[ResourceType.STONE] > 0 and
            self.state.resources[ResourceType.FOOD] > 0
        )
        
        if all_resources_ok:
            self.state.consecutive_good_days += 1
        else:
            self.state.consecutive_good_days = 0
        
        bonus_score = 0
        if self.state.consecutive_good_days >= CONSECUTIVE_DAYS_REQUIRED:
            bonus_score = CONSECUTIVE_DAYS_BONUS
            self.state.score += bonus_score
            self.event_message = f"连续{CONSECUTIVE_DAYS_REQUIRED}天资源充足！额外获得{bonus_score}分！"
            self.event_type = "bonus"
        
        if self.state.check_resource_depletion():
            self.state.game_over = True
            if self.state.score > self.state.high_score:
                self.state.high_score = self.state.score
                SaveManager.save_high_score(self.state.high_score)
            SaveManager.delete_auto_save()
        
        self.state.day += 1
        
        for c in self.state.characters:
            c.reset_daily()
        
        if not self.state.game_over:
            SaveManager.save_game(self.state)
        
        result = {
            'success': True,
            'day_score': day_score,
            'bonus_score': bonus_score,
            'total_score': self.state.score,
            'game_over': self.state.game_over,
            'daily_log': self.daily_log,
            'event_message': self.event_message,
            'event_type': self.event_type
        }
        
        return result

    def _process_collection_progress(self):
        if not self.state:
            return
        
        collection_time = COLLECTION_TIME_BOOSTED if self.state.has_collection_boost else COLLECTION_TIME_NORMAL
        
        for character in self.state.characters:
            if not character.is_busy or character.assigned_cell is None:
                continue
            
            grid_x, grid_y = character.assigned_cell
            cell = self.state.grid[grid_y][grid_x]
            
            if not cell.resource or not cell.resource.is_available:
                character.is_busy = False
                character.assigned_cell = None
                character.collection_progress = 0.0
                continue
            
            character.collection_progress += 1.0
            
            if character.collection_progress >= collection_time:
                amount = 1
                added = self.state.add_resource(cell.resource.resource_type, amount)
                character.collected_today += 1
                character.collection_progress = 0.0
                
                res_name = {
                    ResourceType.WOOD: "木材",
                    ResourceType.STONE: "矿石",
                    ResourceType.FOOD: "食物"
                }.get(cell.resource.resource_type, "资源")
                
                self.daily_log += f"{character.name}采集了{added}个{res_name}。\n"
                
                cell.resource.amount -= 1
                if cell.resource.amount <= 0:
                    cell.resource.is_available = False
                    cell.resource.days_to_refresh = RESOURCE_REFRESH_DAYS
                    character.is_busy = False
                    character.assigned_cell = None
                
                if character.collected_today >= MAX_COLLECT_PER_DAY:
                    character.is_busy = False
                    character.assigned_cell = None

    def _check_random_events(self):
        if not self.state:
            return
        
        event_chance = random.random()
        
        if event_chance < 0.1:
            resource_types = [ResourceType.WOOD, ResourceType.STONE, ResourceType.FOOD]
            res_type = random.choice(resource_types)
            bonus = random.randint(3, 8)
            added = self.state.add_resource(res_type, bonus)
            
            res_name = {
                ResourceType.WOOD: "木材",
                ResourceType.STONE: "矿石",
                ResourceType.FOOD: "食物"
            }.get(res_type, "资源")
            
            self.event_message = f"资源暴击！获得{added}个{res_name}！"
            self.event_type = "critical"
            self.daily_log += f"事件：{self.event_message}\n"
        
        elif event_chance < 0.15:
            low_resources = []
            if self.state.resources[ResourceType.WOOD] < 10:
                low_resources.append("木材")
            if self.state.resources[ResourceType.STONE] < 5:
                low_resources.append("矿石")
            if self.state.resources[ResourceType.FOOD] < self.state.population * 3:
                low_resources.append("食物")
            
            if low_resources:
                self.event_message = f"资源警告：{', '.join(low_resources)}不足！"
                self.event_type = "warning"
                self.daily_log += f"警告：{self.event_message}\n"

    def _consume_food(self):
        if not self.state:
            return
        
        required_food = self.state.population * DAILY_FOOD_PER_PERSON
        
        if self.state.resources[ResourceType.FOOD] >= required_food:
            self.state.resources[ResourceType.FOOD] -= required_food
            self.daily_log += f"人口消耗了{required_food}个食物。\n"
        else:
            available = self.state.resources[ResourceType.FOOD]
            self.state.resources[ResourceType.FOOD] = 0
            
            deficit = required_food - available
            people_to_lose = min(self.state.population - 1, (deficit + DAILY_FOOD_PER_PERSON - 1) // DAILY_FOOD_PER_PERSON)
            
            if people_to_lose > 0 and self.state.population > 1:
                self.state.population -= people_to_lose
                self.state.characters = self.state.characters[:self.state.population]
                
                self.event_message = f"食物不足！失去了{people_to_lose}个村民！"
                self.event_type = "danger"
                self.daily_log += f"灾难：{self.event_message}\n"

    def _refresh_resources(self):
        if not self.state:
            return
        
        for row in self.state.grid:
            for cell in row:
                if cell.cell_type == CellType.RESOURCE and cell.resource:
                    if not cell.resource.is_available and cell.resource.days_to_refresh > 0:
                        cell.resource.days_to_refresh -= 1
                        if cell.resource.days_to_refresh <= 0:
                            cell.resource.is_available = True
                            cell.resource.amount = random.randint(1, cell.resource.max_amount)
                            res_name = {
                                ResourceType.WOOD: "木材",
                                ResourceType.STONE: "矿石",
                                ResourceType.FOOD: "食物"
                            }.get(cell.resource.resource_type, "资源")
                            self.daily_log += f"位置({cell.x},{cell.y})的{res_name}已刷新。\n"

    def _calculate_daily_score(self) -> int:
        if not self.state:
            return 0
        
        total_resources = sum(self.state.resources.values())
        population = self.state.population
        buildings = self.state.get_building_count()
        
        score = int(
            total_resources * SCORE_RESOURCE_MULTIPLIER +
            population * SCORE_POPULATION_MULTIPLIER +
            buildings * SCORE_BUILDING_MULTIPLIER
        )
        
        return score

    def get_collection_time_per_resource(self) -> float:
        if not self.state:
            return COLLECTION_TIME_NORMAL
        return COLLECTION_TIME_BOOSTED if self.state.has_collection_boost else COLLECTION_TIME_NORMAL
