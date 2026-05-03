import pygame
from typing import Dict, Optional, Tuple, List
from dataclasses import dataclass

from models import GameState, ResourceType, CellType, Character, GridCell
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, GRID_SIZE, CELL_SIZE,
    MAP_MARGIN_X, MAP_MARGIN_Y,
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY,
    GREEN, BROWN, BLUE, RED, YELLOW, ORANGE, GOLD,
    BUILDINGS, MAX_COLLECT_PER_DAY
)


@dataclass
class UIButton:
    rect: pygame.Rect
    text: str
    color: Tuple[int, int, int]
    hover_color: Tuple[int, int, int]
    text_color: Tuple[int, int, int] = BLACK
    disabled: bool = False
    data: dict = None


class UIRenderer:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font_large: pygame.font.Font = None
        self.font_medium: pygame.font.Font = None
        self.font_small: pygame.font.Font = None
        self.zoom: float = 1.0
        self._initialize_fonts()

    def _initialize_fonts(self):
        pygame.font.init()
        try:
            self.font_large = pygame.font.Font(None, 48)
            self.font_medium = pygame.font.Font(None, 32)
            self.font_small = pygame.font.Font(None, 24)
        except:
            self.font_large = pygame.font.SysFont('simhei, microsoftyahei, arial', 48)
            self.font_medium = pygame.font.SysFont('simhei, microsoftyahei, arial', 32)
            self.font_small = pygame.font.SysFont('simhei, microsoftyahei, arial', 24)

    def draw_text(self, text: str, x: int, y: int, font: pygame.font.Font = None, 
                  color: Tuple[int, int, int] = BLACK, center: bool = False) -> pygame.Rect:
        if font is None:
            font = self.font_medium
        text_surface = font.render(text, True, color)
        if center:
            rect = text_surface.get_rect(center=(x, y))
        else:
            rect = text_surface.get_rect(topleft=(x, y))
        self.screen.blit(text_surface, rect)
        return rect

    def draw_button(self, button: UIButton, mouse_pos: Tuple[int, int]) -> bool:
        is_hovered = button.rect.collidepoint(mouse_pos) and not button.disabled
        
        color = button.hover_color if is_hovered else button.color
        if button.disabled:
            color = GRAY
        
        pygame.draw.rect(self.screen, color, button.rect, border_radius=8)
        pygame.draw.rect(self.screen, DARK_GRAY, button.rect, 2, border_radius=8)
        
        text_x = button.rect.centerx
        text_y = button.rect.centery
        self.draw_text(button.text, text_x, text_y, self.font_medium, button.text_color, center=True)
        
        return is_hovered

    def draw_main_menu(self, mouse_pos: Tuple[int, int], has_save: bool, high_score: int) -> Dict[str, UIButton]:
        self.screen.fill(LIGHT_GRAY)
        
        title_y = 100
        self.draw_text("资源模拟经营沙盘", SCREEN_WIDTH // 2, title_y, self.font_large, BROWN, center=True)
        self.draw_text("打造你的小部落", SCREEN_WIDTH // 2, title_y + 60, self.font_medium, DARK_GRAY, center=True)
        
        if high_score > 0:
            self.draw_text(f"历史最高分: {high_score}", SCREEN_WIDTH // 2, title_y + 110, self.font_small, GOLD, center=True)
        
        button_width = 250
        button_height = 50
        start_y = 250
        spacing = 70
        
        buttons = {}
        
        new_game_btn = UIButton(
            rect=pygame.Rect((SCREEN_WIDTH - button_width) // 2, start_y, button_width, button_height),
            text="新游戏",
            color=GREEN,
            hover_color=(50, 180, 50),
            text_color=WHITE
        )
        buttons['new_game'] = new_game_btn
        self.draw_button(new_game_btn, mouse_pos)
        
        continue_btn = UIButton(
            rect=pygame.Rect((SCREEN_WIDTH - button_width) // 2, start_y + spacing, button_width, button_height),
            text="继续游戏",
            color=BLUE,
            hover_color=(50, 170, 255),
            text_color=WHITE,
            disabled=not has_save
        )
        buttons['continue'] = continue_btn
        self.draw_button(continue_btn, mouse_pos)
        
        guide_btn = UIButton(
            rect=pygame.Rect((SCREEN_WIDTH - button_width) // 2, start_y + spacing * 2, button_width, button_height),
            text="查看攻略",
            color=ORANGE,
            hover_color=(255, 180, 50),
            text_color=WHITE
        )
        buttons['guide'] = guide_btn
        self.draw_button(guide_btn, mouse_pos)
        
        exit_btn = UIButton(
            rect=pygame.Rect((SCREEN_WIDTH - button_width) // 2, start_y + spacing * 3, button_width, button_height),
            text="退出游戏",
            color=RED,
            hover_color=(255, 80, 80),
            text_color=WHITE
        )
        buttons['exit'] = exit_btn
        self.draw_button(exit_btn, mouse_pos)
        
        return buttons

    def draw_guide_screen(self, mouse_pos: Tuple[int, int]) -> UIButton:
        self.screen.fill(LIGHT_GRAY)
        
        self.draw_text("游戏攻略", SCREEN_WIDTH // 2, 60, self.font_large, BROWN, center=True)
        
        guides = [
            ("目标", "管理资源，建造建筑，发展你的部落，获取高分！"),
            ("资源", "木材(绿色)、矿石(灰色)、食物(橙色) - 采集获得"),
            ("采集", "点击空闲村民，再点击资源点开始采集。每人每天最多3次。"),
            ("建筑", "选择建筑类型，点击地图空白格子建造。"),
            ("人口", "建造小屋增加人口。每人每天消耗1个食物。"),
            ("计分", "每日得分 = 资源×0.5 + 人口×1 + 建筑×2。连续7天资源充足+50分。"),
            ("失败", "食物耗尽且无刷新来源时游戏结束。"),
            ("提示", "建造采集站可加快采集速度，建造仓库增加存储上限。")
        ]
        
        y = 120
        for title, text in guides:
            title_rect = self.draw_text(f"【{title}】", 80, y, self.font_medium, BROWN)
            self.draw_text(text, 80, y + 30, self.font_small, DARK_GRAY)
            y += 70
        
        button_width = 150
        button_height = 45
        
        back_btn = UIButton(
            rect=pygame.Rect((SCREEN_WIDTH - button_width) // 2, SCREEN_HEIGHT - 100, button_width, button_height),
            text="返回",
            color=GRAY,
            hover_color=LIGHT_GRAY,
            text_color=BLACK
        )
        self.draw_button(back_btn, mouse_pos)
        
        return back_btn

    def draw_game_ui(self, state: GameState, mouse_pos: Tuple[int, int],
                      selected_character: Optional[int] = None,
                      selected_building: Optional[str] = None,
                      message: str = "", message_type: str = "") -> Dict:
        self.screen.fill(LIGHT_GRAY)
        
        self._draw_top_bar(state)
        
        grid_rect = self._draw_grid(state, mouse_pos, selected_character, selected_building)
        
        right_panel_rect = self._draw_right_panel(state, mouse_pos, selected_character, selected_building)
        
        if message:
            self._draw_message_box(message, message_type)
        
        return {
            'grid_rect': grid_rect,
            'right_panel_rect': right_panel_rect
        }

    def _draw_top_bar(self, state: GameState):
        bar_height = 80
        pygame.draw.rect(self.screen, WHITE, (0, 0, SCREEN_WIDTH, bar_height))
        pygame.draw.line(self.screen, DARK_GRAY, (0, bar_height), (SCREEN_WIDTH, bar_height), 2)
        
        self.draw_text(f"第 {state.day} 天", 30, 40, self.font_medium, BLACK)
        self.draw_text(f"人口: {state.population}", 180, 40, self.font_medium, BLUE)
        self.draw_text(f"得分: {state.score}", 320, 40, self.font_medium, GOLD)
        
        resource_x = 480
        resource_spacing = 140
        
        wood_color = GREEN
        wood_text = f"木材: {state.resources[ResourceType.WOOD]}"
        self.draw_text(wood_text, resource_x, 20, self.font_small, wood_color)
        
        stone_color = DARK_GRAY
        stone_text = f"矿石: {state.resources[ResourceType.STONE]}"
        self.draw_text(stone_text, resource_x, 50, self.font_small, stone_color)
        
        food_color = ORANGE
        food_warning = state.resources[ResourceType.FOOD] < state.population * 3
        food_color = RED if food_warning else ORANGE
        food_text = f"食物: {state.resources[ResourceType.FOOD]}"
        self.draw_text(food_text, resource_x + resource_spacing, 20, self.font_small, food_color)
        
        storage_text = f"存储: {sum(state.resources.values())}/{state.storage_limit}"
        self.draw_text(storage_text, resource_x + resource_spacing, 50, self.font_small, DARK_GRAY)
        
        if state.consecutive_good_days > 0:
            bonus_text = f"连续好日子: {state.consecutive_good_days}/7"
            color = GOLD if state.consecutive_good_days >= 7 else YELLOW
            self.draw_text(bonus_text, resource_x + resource_spacing * 2, 35, self.font_small, color)

    def _draw_grid(self, state: GameState, mouse_pos: Tuple[int, int],
                   selected_character: Optional[int], selected_building: Optional[str]) -> pygame.Rect:
        grid_width = GRID_SIZE * CELL_SIZE
        grid_height = GRID_SIZE * CELL_SIZE
        
        start_x = MAP_MARGIN_X
        start_y = MAP_MARGIN_Y
        
        grid_rect = pygame.Rect(start_x, start_y, grid_width, grid_height)
        
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                cell_rect = pygame.Rect(
                    start_x + x * CELL_SIZE,
                    start_y + y * CELL_SIZE,
                    CELL_SIZE,
                    CELL_SIZE
                )
                
                pygame.draw.rect(self.screen, WHITE, cell_rect)
                pygame.draw.rect(self.screen, GRAY, cell_rect, 1)
                
                cell = state.grid[y][x]
                
                assigned_chars = []
                for char in state.characters:
                    if char.assigned_cell == (x, y):
                        assigned_chars.append(char)
                
                self._draw_cell_content(cell_rect, cell, assigned_chars, state, x, y)
                
                if selected_building and cell.cell_type == CellType.EMPTY:
                    pygame.draw.rect(self.screen, (*YELLOW, 100), cell_rect)
                    pygame.draw.rect(self.screen, YELLOW, cell_rect, 2)

        return grid_rect

    def _draw_cell_content(self, cell_rect: pygame.Rect, cell: GridCell, 
                           assigned_chars: List[Character], state: GameState,
                           grid_x: int, grid_y: int):
        cx = cell_rect.centerx
        cy = cell_rect.centery
        
        if cell.cell_type == CellType.RESOURCE and cell.resource:
            res = cell.resource
            if res.is_available:
                color_map = {
                    ResourceType.WOOD: GREEN,
                    ResourceType.STONE: DARK_GRAY,
                    ResourceType.FOOD: ORANGE
                }
                color = color_map.get(res.resource_type, GRAY)
                
                symbol_map = {
                    ResourceType.WOOD: "木",
                    ResourceType.STONE: "矿",
                    ResourceType.FOOD: "食"
                }
                symbol = symbol_map.get(res.resource_type, "?")
                
                pygame.draw.circle(self.screen, color, (cx, cy), 20)
                self.draw_text(symbol, cx, cy, self.font_medium, WHITE, center=True)
                self.draw_text(f"x{res.amount}", cx, cy + 22, self.font_small, BLACK, center=True)
            else:
                pygame.draw.circle(self.screen, LIGHT_GRAY, (cx, cy), 20)
                self.draw_text(str(res.days_to_refresh), cx, cy, self.font_small, DARK_GRAY, center=True)
        
        elif cell.cell_type == CellType.BUILDING and cell.building:
            building_type = cell.building.building_type
            building_info = BUILDINGS.get(building_type, {})
            
            color_map = {
                'hut': BROWN,
                'advanced_hut': (100, 50, 20),
                'collection_station': BLUE,
                'warehouse': (139, 90, 43)
            }
            color = color_map.get(building_type, GRAY)
            
            symbol_map = {
                'hut': "屋",
                'advanced_hut': "豪",
                'collection_station': "采",
                'warehouse': "仓"
            }
            symbol = symbol_map.get(building_type, "建")
            
            pygame.draw.rect(self.screen, color, (cx - 22, cy - 22, 44, 44))
            self.draw_text(symbol, cx, cy, self.font_medium, WHITE, center=True)
        
        if assigned_chars:
            char_indicator_y = cy + 30 if cell.cell_type != CellType.EMPTY else cy
            for i, char in enumerate(assigned_chars):
                offset = (i - len(assigned_chars) / 2 + 0.5) * 15
                pygame.draw.circle(self.screen, BLUE, (int(cx + offset), char_indicator_y), 6)

    def _draw_right_panel(self, state: GameState, mouse_pos: Tuple[int, int],
                          selected_character: Optional[int], selected_building: Optional[str]) -> pygame.Rect:
        panel_x = MAP_MARGIN_X + GRID_SIZE * CELL_SIZE + 30
        panel_y = MAP_MARGIN_Y
        panel_width = 280
        panel_height = SCREEN_HEIGHT - MAP_MARGIN_Y - 20
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(self.screen, WHITE, panel_rect, border_radius=8)
        pygame.draw.rect(self.screen, DARK_GRAY, panel_rect, 2, border_radius=8)
        
        current_y = panel_y + 15
        buttons = {}
        
        self.draw_text("村民列表", panel_x + 15, current_y, self.font_medium, BLACK)
        current_y += 35
        
        char_height = 50
        max_chars = 5
        displayed_chars = state.characters[:max_chars]
        
        for char in displayed_chars:
            char_rect = pygame.Rect(panel_x + 10, current_y, panel_width - 20, char_height - 5)
            
            is_selected = selected_character == char.char_id
            bg_color = YELLOW if is_selected else (LIGHT_GRAY if char.is_busy else WHITE)
            
            pygame.draw.rect(self.screen, bg_color, char_rect, border_radius=5)
            pygame.draw.rect(self.screen, DARK_GRAY, char_rect, 1, border_radius=5)
            
            status_color = GREEN if not char.is_busy else ORANGE
            status_text = "空闲" if not char.is_busy else "工作中"
            self.draw_text(f"{char.name} - {status_text}", char_rect.x + 8, char_rect.y + 5, 
                          self.font_small, status_color)
            
            collected_text = f"今日采集: {char.collected_today}/{MAX_COLLECT_PER_DAY}"
            self.draw_text(collected_text, char_rect.x + 8, char_rect.y + 25,
                          self.font_small, DARK_GRAY)
            
            buttons[f'char_{char.char_id}'] = char_rect
            current_y += char_height
        
        if len(state.characters) > max_chars:
            self.draw_text(f"... 还有 {len(state.characters) - max_chars} 人", 
                          panel_x + 15, current_y, self.font_small, DARK_GRAY)
            current_y += 25
        
        current_y += 10
        pygame.draw.line(self.screen, GRAY, (panel_x + 10, current_y), (panel_x + panel_width - 10, current_y), 1)
        current_y += 15
        
        self.draw_text("建筑建造", panel_x + 15, current_y, self.font_medium, BLACK)
        current_y += 35
        
        for building_key, building_info in BUILDINGS.items():
            can_afford = state.can_afford(building_key)
            is_selected = selected_building == building_key
            
            bld_rect = pygame.Rect(panel_x + 10, current_y, panel_width - 20, 55)
            
            if is_selected:
                bg_color = YELLOW
            elif can_afford:
                bg_color = WHITE
            else:
                bg_color = GRAY
            
            pygame.draw.rect(self.screen, bg_color, bld_rect, border_radius=5)
            pygame.draw.rect(self.screen, DARK_GRAY, bld_rect, 1, border_radius=5)
            
            name_color = BLACK if can_afford else DARK_GRAY
            self.draw_text(building_info['name'], bld_rect.x + 8, bld_rect.y + 5,
                          self.font_small, name_color)
            
            cost = building_info['cost']
            cost_text = f"木:{cost['wood']} 矿:{cost['stone']} 食:{cost['food']}"
            self.draw_text(cost_text, bld_rect.x + 8, bld_rect.y + 25,
                          self.font_small, DARK_GRAY)
            
            desc_color = BLUE if can_afford else DARK_GRAY
            self.draw_text(building_info['description'], bld_rect.x + 8, bld_rect.y + 40,
                          self.font_small, desc_color)
            
            buttons[f'build_{building_key}'] = bld_rect
            current_y += 65
        
        current_y += 10
        pygame.draw.line(self.screen, GRAY, (panel_x + 10, current_y), (panel_x + panel_width - 10, current_y), 1)
        current_y += 15
        
        next_day_btn = UIButton(
            rect=pygame.Rect(panel_x + 10, current_y, panel_width - 20, 45),
            text="下一天",
            color=GREEN,
            hover_color=(50, 180, 50),
            text_color=WHITE
        )
        buttons['next_day'] = next_day_btn
        self.draw_button(next_day_btn, mouse_pos)
        
        current_y += 55
        
        menu_btn = UIButton(
            rect=pygame.Rect(panel_x + 10, current_y, panel_width - 20, 35),
            text="返回菜单",
            color=GRAY,
            hover_color=LIGHT_GRAY,
            text_color=BLACK
        )
        buttons['menu'] = menu_btn
        self.draw_button(menu_btn, mouse_pos)
        
        return panel_rect

    def _draw_message_box(self, message: str, message_type: str):
        box_width = 400
        box_height = 120
        box_x = (SCREEN_WIDTH - box_width) // 2
        box_y = (SCREEN_HEIGHT - box_height) // 2
        
        color_map = {
            'success': GREEN,
            'warning': YELLOW,
            'danger': RED,
            'bonus': GOLD,
            'critical': (255, 100, 100),
            'info': BLUE
        }
        border_color = color_map.get(message_type, GRAY)
        
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 100))
        self.screen.blit(s, (0, 0))
        
        box_rect = pygame.Rect(box_x, box_y, box_width, box_height)
        pygame.draw.rect(self.screen, WHITE, box_rect, border_radius=10)
        pygame.draw.rect(self.screen, border_color, box_rect, 3, border_radius=10)
        
        words = message.split(" ")
        lines = []
        current_line = ""
        max_width = box_width - 40
        
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            test_surface = self.font_medium.render(test_line, True, BLACK)
            if test_surface.get_width() <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)
        
        total_height = len(lines) * 30
        start_y = box_y + (box_height - total_height) // 2
        
        for i, line in enumerate(lines):
            self.draw_text(line, box_x + box_width // 2, start_y + i * 30, 
                          self.font_medium, BLACK, center=True)

    def draw_settlement_screen(self, day_result: dict, state: GameState, 
                                mouse_pos: Tuple[int, int]) -> Dict[str, UIButton]:
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 150))
        self.screen.blit(s, (0, 0))
        
        box_width = 500
        box_height = 450 if state.game_over else 380
        box_x = (SCREEN_WIDTH - box_width) // 2
        box_y = (SCREEN_HEIGHT - box_height) // 2
        
        box_rect = pygame.Rect(box_x, box_y, box_width, box_height)
        pygame.draw.rect(self.screen, WHITE, box_rect, border_radius=15)
        pygame.draw.rect(self.screen, DARK_GRAY, box_rect, 3, border_radius=15)
        
        if state.game_over:
            title = "游戏结束"
            title_color = RED
        else:
            title = "每日结算"
            title_color = BLUE
        
        self.draw_text(title, box_x + box_width // 2, box_y + 40, self.font_large, title_color, center=True)
        
        current_y = box_y + 100
        
        if not state.game_over:
            day_score = day_result.get('day_score', 0)
            bonus_score = day_result.get('bonus_score', 0)
            
            self.draw_text(f"今日得分: +{day_score}", box_x + 40, current_y, self.font_medium, BLACK)
            current_y += 40
            
            if bonus_score > 0:
                self.draw_text(f"连续7天奖励: +{bonus_score}", box_x + 40, current_y, self.font_medium, GOLD)
                current_y += 40
            
            current_y += 10
            
            self.draw_text(f"总得分: {state.score}", box_x + 40, current_y, self.font_medium, GOLD)
            current_y += 50
            
            self.draw_text("资源剩余:", box_x + 40, current_y, self.font_small, DARK_GRAY)
            current_y += 25
            
            res_text = (f"木材: {state.resources[ResourceType.WOOD]}  "
                       f"矿石: {state.resources[ResourceType.STONE]}  "
                       f"食物: {state.resources[ResourceType.FOOD]}")
            self.draw_text(res_text, box_x + 60, current_y, self.font_small, BLACK)
            current_y += 40
            
            self.draw_text(f"人口: {state.population}  建筑: {state.get_building_count()}",
                          box_x + 40, current_y, self.font_small, DARK_GRAY)
        else:
            final_score = state.score
            is_new_record = final_score >= state.high_score and final_score > 0
            
            self.draw_text(f"最终得分: {final_score}", box_x + 40, current_y, self.font_large, GOLD)
            current_y += 60
            
            if is_new_record:
                self.draw_text("新纪录！", box_x + box_width // 2, current_y, 
                              self.font_medium, GOLD, center=True)
                current_y += 45
            
            self.draw_text(f"历史最高分: {state.high_score}", box_x + 40, current_y, 
                          self.font_medium, DARK_GRAY)
            current_y += 50
            
            self.draw_text(f"存活天数: {state.day - 1} 天", box_x + 40, current_y,
                          self.font_small, BLACK)
            current_y += 30
            
            self.draw_text(f"最终人口: {state.population}  建筑数量: {state.get_building_count()}",
                          box_x + 40, current_y, self.font_small, BLACK)
        
        current_y = box_y + box_height - 80
        buttons = {}
        
        if state.game_over:
            restart_btn = UIButton(
                rect=pygame.Rect(box_x + 40, current_y, 180, 45),
                text="重新开始",
                color=GREEN,
                hover_color=(50, 180, 50),
                text_color=WHITE
            )
            buttons['restart'] = restart_btn
            self.draw_button(restart_btn, mouse_pos)
            
            menu_btn = UIButton(
                rect=pygame.Rect(box_x + box_width - 220, current_y, 180, 45),
                text="返回菜单",
                color=GRAY,
                hover_color=LIGHT_GRAY,
                text_color=BLACK
            )
            buttons['menu'] = menu_btn
            self.draw_button(menu_btn, mouse_pos)
        else:
            continue_btn = UIButton(
                rect=pygame.Rect(box_x + 40, current_y, 180, 45),
                text="继续游戏",
                color=GREEN,
                hover_color=(50, 180, 50),
                text_color=WHITE
            )
            buttons['continue'] = continue_btn
            self.draw_button(continue_btn, mouse_pos)
            
            end_btn = UIButton(
                rect=pygame.Rect(box_x + box_width - 220, current_y, 180, 45),
                text="结束游戏",
                color=RED,
                hover_color=(255, 80, 80),
                text_color=WHITE
            )
            buttons['end'] = end_btn
            self.draw_button(end_btn, mouse_pos)
        
        return buttons

    def get_grid_cell_from_pos(self, pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        start_x = MAP_MARGIN_X
        start_y = MAP_MARGIN_Y
        grid_width = GRID_SIZE * CELL_SIZE
        grid_height = GRID_SIZE * CELL_SIZE
        
        if not (start_x <= pos[0] < start_x + grid_width and
                start_y <= pos[1] < start_y + grid_height):
            return None
        
        grid_x = (pos[0] - start_x) // CELL_SIZE
        grid_y = (pos[1] - start_y) // CELL_SIZE
        
        return (int(grid_x), int(grid_y))
