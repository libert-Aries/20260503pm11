from enum import Enum
import random
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field

from config import (
    GRID_SIZE, RESOURCE_REFRESH_DAYS, BUILDINGS,
    INITIAL_WOOD, INITIAL_STONE, INITIAL_FOOD,
    INITIAL_POPULATION, INITIAL_STORAGE_LIMIT
)


class ResourceType(Enum):
    WOOD = "wood"
    STONE = "stone"
    FOOD = "food"


class CellType(Enum):
    EMPTY = "empty"
    RESOURCE = "resource"
    BUILDING = "building"


@dataclass
class ResourceCell:
    resource_type: ResourceType
    amount: int
    is_available: bool = True
    days_to_refresh: int = 0
    max_amount: int = 3

    def __post_init__(self):
        if self.amount <= 0:
            self.amount = random.randint(1, self.max_amount)


@dataclass
class Building:
    building_type: str
    level: int = 1
    grid_x: int = -1
    grid_y: int = -1

    @property
    def info(self):
        return BUILDINGS.get(self.building_type, {})
    
    @property
    def current_effects(self):
        info = self.info
        if 'level_effects' in info:
            return info['level_effects'].get(self.level, {})
        return info
    
    @property
    def can_upgrade(self):
        info = self.info
        max_level = info.get('max_level', 1)
        return self.level < max_level
    
    def get_upgrade_cost(self):
        info = self.info
        return info.get('upgrade_cost', {'wood': 0, 'stone': 0, 'food': 0})


@dataclass
class Character:
    char_id: int
    name: str
    is_busy: bool = False
    assigned_cell: Optional[Tuple[int, int]] = None
    collection_progress: float = 0.0
    collected_today: int = 0

    def reset_daily(self):
        self.collected_today = 0


@dataclass
class GridCell:
    x: int
    y: int
    cell_type: CellType = CellType.EMPTY
    resource: Optional[ResourceCell] = None
    building: Optional[Building] = None


class GameState:
    def __init__(self):
        self.day: int = 1
        self.resources: Dict[ResourceType, int] = {
            ResourceType.WOOD: INITIAL_WOOD,
            ResourceType.STONE: INITIAL_STONE,
            ResourceType.FOOD: INITIAL_FOOD
        }
        self.storage_limit: int = INITIAL_STORAGE_LIMIT
        self.population: int = INITIAL_POPULATION
        self.characters: List[Character] = []
        self.grid: List[List[GridCell]] = []
        self.buildings: List[Building] = []
        self.score: int = 0
        self.high_score: int = 0
        self.consecutive_good_days: int = 0
        self.game_over: bool = False
        self.game_paused: bool = False
        self.has_collection_boost: bool = False
        self._next_char_id: int = 1

    def initialize_grid(self):
        self.grid = []
        for y in range(GRID_SIZE):
            row = []
            for x in range(GRID_SIZE):
                row.append(GridCell(x=x, y=y))
            self.grid.append(row)
        self._generate_resources()

    def _generate_resources(self):
        resource_types = [ResourceType.WOOD, ResourceType.STONE, ResourceType.FOOD]
        total_resources = random.randint(15, 25)
        
        placed = 0
        while placed < total_resources:
            x = random.randint(0, GRID_SIZE - 1)
            y = random.randint(0, GRID_SIZE - 1)
            cell = self.grid[y][x]
            
            if cell.cell_type == CellType.EMPTY:
                res_type = random.choice(resource_types)
                cell.cell_type = CellType.RESOURCE
                cell.resource = ResourceCell(
                    resource_type=res_type,
                    amount=random.randint(1, 3)
                )
                placed += 1

    def initialize_characters(self):
        self.characters = []
        for i in range(self.population):
            self.characters.append(
                Character(
                    char_id=self._next_char_id,
                    name=f"村民{i+1}"
                )
            )
            self._next_char_id += 1

    def can_afford(self, building_type: str) -> bool:
        info = BUILDINGS.get(building_type)
        if not info:
            return False
        
        cost = info['cost']
        if self.resources[ResourceType.WOOD] < cost['wood']:
            return False
        if self.resources[ResourceType.STONE] < cost['stone']:
            return False
        if self.resources[ResourceType.FOOD] < cost['food']:
            return False
        return True

    def spend_resources(self, building_type: str) -> bool:
        if not self.can_afford(building_type):
            return False
        
        info = BUILDINGS[building_type]
        cost = info['cost']
        
        self.resources[ResourceType.WOOD] -= cost['wood']
        self.resources[ResourceType.STONE] -= cost['stone']
        self.resources[ResourceType.FOOD] -= cost['food']
        return True

    def build_structure(self, building_type: str, x: int, y: int) -> Tuple[bool, str]:
        cell = self.grid[y][x]
        
        if cell.cell_type != CellType.EMPTY:
            return False, "该位置已被占用"
        
        if not self.can_afford(building_type):
            return False, "资源不足"
        
        if not self.spend_resources(building_type):
            return False, "扣除资源失败"
        
        building = Building(building_type=building_type, level=1, grid_x=x, grid_y=y)
        cell.cell_type = CellType.BUILDING
        cell.building = building
        self.buildings.append(building)
        
        return self._apply_building_effects(building, is_upgrade=False)

    def _apply_building_effects(self, building: Building, is_upgrade: bool = False) -> Tuple[bool, str]:
        effects = building.current_effects
        info = building.info
        level_text = f"(等级{building.level})" if building.level > 1 else ""
        
        if 'population_boost' in effects:
            boost = effects['population_boost']
            if is_upgrade:
                prev_level = building.level - 1
                prev_effects = info['level_effects'].get(prev_level, {})
                prev_boost = prev_effects.get('population_boost', 0)
                boost = boost - prev_boost
                if boost <= 0:
                    return True, f"升级成功：{info['name']}{level_text}"
            
            self.population += boost
            for _ in range(boost):
                self.characters.append(
                    Character(
                        char_id=self._next_char_id,
                        name=f"村民{self._next_char_id}"
                    )
                )
                self._next_char_id += 1
        
        if effects.get('collection_boost', False):
            self.has_collection_boost = True
        
        if 'storage_boost' in effects:
            storage_boost = effects['storage_boost']
            if is_upgrade:
                prev_level = building.level - 1
                prev_effects = info['level_effects'].get(prev_level, {})
                prev_storage = prev_effects.get('storage_boost', 0)
                storage_boost = storage_boost - prev_storage
            
            self.storage_limit += storage_boost
        
        if is_upgrade:
            return True, f"升级成功：{info['name']}{level_text}"
        return True, f"建造成功：{info['name']}"

    def can_afford_upgrade(self, x: int, y: int) -> Tuple[bool, str]:
        cell = self.grid[y][x]
        
        if cell.cell_type != CellType.BUILDING or not cell.building:
            return False, "该位置没有建筑"
        
        building = cell.building
        if not building.can_upgrade:
            return False, "该建筑已达最高等级"
        
        cost = building.get_upgrade_cost()
        if self.resources[ResourceType.WOOD] < cost['wood']:
            return False, f"木材不足，需要{cost['wood']}"
        if self.resources[ResourceType.STONE] < cost['stone']:
            return False, f"矿石不足，需要{cost['stone']}"
        if self.resources[ResourceType.FOOD] < cost['food']:
            return False, f"食物不足，需要{cost['food']}"
        
        return True, "可以升级"

    def upgrade_building(self, x: int, y: int) -> Tuple[bool, str]:
        can_upgrade, msg = self.can_afford_upgrade(x, y)
        if not can_upgrade:
            return False, msg
        
        cell = self.grid[y][x]
        building = cell.building
        cost = building.get_upgrade_cost()
        
        self.resources[ResourceType.WOOD] -= cost['wood']
        self.resources[ResourceType.STONE] -= cost['stone']
        self.resources[ResourceType.FOOD] -= cost['food']
        
        building.level += 1
        
        return self._apply_building_effects(building, is_upgrade=True)

    def add_resource(self, resource_type: ResourceType, amount: int) -> int:
        current = self.resources[resource_type]
        new_total = min(current + amount, self.storage_limit)
        added = new_total - current
        self.resources[resource_type] = new_total
        return added

    def check_resource_depletion(self) -> bool:
        wood_empty = (self.resources[ResourceType.WOOD] == 0 and 
                      not self._has_refreshing_resource(ResourceType.WOOD))
        stone_empty = (self.resources[ResourceType.STONE] == 0 and 
                       not self._has_refreshing_resource(ResourceType.STONE))
        food_empty = (self.resources[ResourceType.FOOD] == 0 and 
                      not self._has_refreshing_resource(ResourceType.FOOD))
        
        if wood_empty and self._needs_wood():
            return True
        if stone_empty and self._needs_stone():
            return True
        if food_empty:
            return True
        return False

    def _has_refreshing_resource(self, resource_type: ResourceType) -> bool:
        for row in self.grid:
            for cell in row:
                if (cell.cell_type == CellType.RESOURCE and 
                    cell.resource and 
                    cell.resource.resource_type == resource_type):
                    if cell.resource.is_available or cell.resource.days_to_refresh > 0:
                        return True
        return False

    def _needs_wood(self) -> bool:
        for building_info in BUILDINGS.values():
            if building_info['cost']['wood'] > 0:
                if self.resources[ResourceType.WOOD] < building_info['cost']['wood']:
                    return True
        return False

    def _needs_stone(self) -> bool:
        for building_info in BUILDINGS.values():
            if building_info['cost']['stone'] > 0:
                if self.resources[ResourceType.STONE] < building_info['cost']['stone']:
                    return True
        return False

    def get_building_count(self) -> int:
        return len(self.buildings)

    def to_dict(self) -> dict:
        return {
            'day': self.day,
            'resources': {k.value: v for k, v in self.resources.items()},
            'storage_limit': self.storage_limit,
            'population': self.population,
            'score': self.score,
            'high_score': self.high_score,
            'consecutive_good_days': self.consecutive_good_days,
            'game_over': self.game_over,
            'has_collection_boost': self.has_collection_boost,
            '_next_char_id': self._next_char_id,
            'grid': self._grid_to_dict(),
            'characters': self._characters_to_dict(),
            'buildings': [b.building_type for b in self.buildings]
        }

    def _grid_to_dict(self) -> list:
        grid_data = []
        for row in self.grid:
            row_data = []
            for cell in row:
                cell_dict = {
                    'x': cell.x,
                    'y': cell.y,
                    'cell_type': cell.cell_type.value
                }
                if cell.resource:
                    cell_dict['resource'] = {
                        'type': cell.resource.resource_type.value,
                        'amount': cell.resource.amount,
                        'is_available': cell.resource.is_available,
                        'days_to_refresh': cell.resource.days_to_refresh,
                        'max_amount': cell.resource.max_amount
                    }
                if cell.building:
                    cell_dict['building'] = {
                        'type': cell.building.building_type,
                        'level': cell.building.level
                    }
                row_data.append(cell_dict)
            grid_data.append(row_data)
        return grid_data

    def _characters_to_dict(self) -> list:
        return [
            {
                'char_id': c.char_id,
                'name': c.name,
                'is_busy': c.is_busy,
                'assigned_cell': c.assigned_cell,
                'collection_progress': c.collection_progress,
                'collected_today': c.collected_today
            }
            for c in self.characters
        ]

    @classmethod
    def from_dict(cls, data: dict) -> 'GameState':
        state = cls()
        state.day = data['day']
        state.resources = {ResourceType(k): v for k, v in data['resources'].items()}
        state.storage_limit = data['storage_limit']
        state.population = data['population']
        state.score = data['score']
        state.high_score = data.get('high_score', 0)
        state.consecutive_good_days = data['consecutive_good_days']
        state.game_over = data['game_over']
        state.has_collection_boost = data['has_collection_boost']
        state._next_char_id = data.get('_next_char_id', 1)
        
        state.grid = state._dict_to_grid(data['grid'])
        state.characters = state._dict_to_characters(data['characters'])
        state.buildings = [Building(building_type=bt) for bt in data.get('buildings', [])]
        
        return state

    def _dict_to_grid(self, grid_data: list) -> List[List[GridCell]]:
        grid = []
        for row_data in grid_data:
            row = []
            for cell_dict in row_data:
                cell = GridCell(
                    x=cell_dict['x'],
                    y=cell_dict['y'],
                    cell_type=CellType(cell_dict['cell_type'])
                )
                if 'resource' in cell_dict:
                    res = cell_dict['resource']
                    cell.resource = ResourceCell(
                        resource_type=ResourceType(res['type']),
                        amount=res['amount'],
                        is_available=res['is_available'],
                        days_to_refresh=res['days_to_refresh'],
                        max_amount=res['max_amount']
                    )
                if 'building' in cell_dict:
                    bld = cell_dict['building']
                    cell.building = Building(
                        building_type=bld['type'],
                        level=bld.get('level', 1)
                    )
                row.append(cell)
            grid.append(row)
        return grid

    def _dict_to_characters(self, chars_data: list) -> List[Character]:
        return [
            Character(
                char_id=c['char_id'],
                name=c['name'],
                is_busy=c['is_busy'],
                assigned_cell=tuple(c['assigned_cell']) if c['assigned_cell'] else None,
                collection_progress=c['collection_progress'],
                collected_today=c['collected_today']
            )
            for c in chars_data
        ]
