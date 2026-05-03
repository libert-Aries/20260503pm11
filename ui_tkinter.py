import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional, Tuple, Dict, List
from enum import Enum

from models import GameState, ResourceType, CellType, Character, GridCell
from config import (
    GRID_SIZE, CELL_SIZE,
    BUILDINGS, MAX_COLLECT_PER_DAY
)


class GameScreen(Enum):
    MAIN_MENU = "main_menu"
    GUIDE = "guide"
    PLAYING = "playing"
    SETTLEMENT = "settlement"


class ResourceColors:
    WOOD = "#228B22"
    STONE = "#646464"
    FOOD = "#FFA500"
    BUILDING_HUT = "#8B4513"
    BUILDING_ADVANCED = "#643214"
    BUILDING_STATION = "#1E90FF"
    BUILDING_WAREHOUSE = "#8B5A2B"
    TEXT = "#000000"
    BG = "#E6E6E6"
    WHITE = "#FFFFFF"
    GRAY = "#C8C8C8"
    DARK_GRAY = "#646464"
    LIGHT_GRAY = "#E6E6E6"
    GREEN = "#228B22"
    BLUE = "#1E90FF"
    RED = "#DC143C"
    YELLOW = "#FFD700"
    ORANGE = "#FFA500"
    GOLD = "#FFD700"


class TkinterGame:
    def __init__(self, engine):
        self.engine = engine
        self.root = tk.Tk()
        self.root.title("资源模拟经营沙盘 - 打造你的小部落")
        self.root.geometry("1200x800")
        self.root.resizable(False, False)
        
        self.current_screen = GameScreen.MAIN_MENU
        self.state: Optional[GameState] = None
        self.selected_character: Optional[int] = None
        self.selected_building: Optional[str] = None
        self.day_result: dict = {}
        self.grid_buttons: List[List[tk.Button]] = []
        self.char_buttons: List[tk.Button] = []
        self.build_buttons: Dict[str, tk.Button] = {}
        
        self._setup_styles()
        self._show_main_menu()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Title.TLabel', 
                       font=('Microsoft YaHei', 28, 'bold'),
                       foreground=ResourceColors.BUILDING_HUT)
        style.configure('Subtitle.TLabel',
                       font=('Microsoft YaHei', 16),
                       foreground=ResourceColors.DARK_GRAY)
        style.configure('Header.TLabel',
                       font=('Microsoft YaHei', 14, 'bold'),
                       foreground=ResourceColors.TEXT)
        style.configure('Normal.TLabel',
                       font=('Microsoft YaHei', 12),
                       foreground=ResourceColors.TEXT)
        style.configure('Small.TLabel',
                       font=('Microsoft YaHei', 10),
                       foreground=ResourceColors.DARK_GRAY)
        
        style.configure('Game.TButton',
                       font=('Microsoft YaHei', 14),
                       padding=15)
        style.configure('Small.TButton',
                       font=('Microsoft YaHei', 11),
                       padding=8)

    def _clear_frame(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def _show_main_menu(self):
        self._clear_frame()
        self.current_screen = GameScreen.MAIN_MENU
        
        main_frame = tk.Frame(self.root, bg=ResourceColors.LIGHT_GRAY)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_frame = tk.Frame(main_frame, bg=ResourceColors.LIGHT_GRAY)
        title_frame.pack(pady=80)
        
        ttk.Label(title_frame, text="资源模拟经营沙盘", style='Title.TLabel',
                  background=ResourceColors.LIGHT_GRAY).pack()
        ttk.Label(title_frame, text="打造你的小部落", style='Subtitle.TLabel',
                  background=ResourceColors.LIGHT_GRAY).pack(pady=10)
        
        from save_manager import SaveManager
        has_save = SaveManager.has_save()
        high_score = SaveManager.load_high_score()
        
        if high_score > 0:
            ttk.Label(title_frame, text=f"历史最高分: {high_score}", 
                     font=('Microsoft YaHei', 12),
                     foreground=ResourceColors.GOLD,
                     background=ResourceColors.LIGHT_GRAY).pack(pady=5)
        
        button_frame = tk.Frame(main_frame, bg=ResourceColors.LIGHT_GRAY)
        button_frame.pack(pady=20)
        
        btn_width = 20
        
        ttk.Button(button_frame, text="新游戏", style='Game.TButton',
                  width=btn_width, command=self._start_new_game).pack(pady=10)
        
        continue_btn = ttk.Button(button_frame, text="继续游戏", style='Game.TButton',
                                  width=btn_width, command=self._continue_game)
        continue_btn.pack(pady=10)
        if not has_save:
            continue_btn.state(['disabled'])
        
        ttk.Button(button_frame, text="查看攻略", style='Game.TButton',
                  width=btn_width, command=self._show_guide).pack(pady=10)
        
        ttk.Button(button_frame, text="退出游戏", style='Game.TButton',
                  width=btn_width, command=self.root.quit).pack(pady=10)

    def _show_guide(self):
        self._clear_frame()
        self.current_screen = GameScreen.GUIDE
        
        main_frame = tk.Frame(self.root, bg=ResourceColors.LIGHT_GRAY)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=30)
        
        ttk.Label(main_frame, text="游戏攻略", style='Title.TLabel',
                  background=ResourceColors.LIGHT_GRAY).pack(pady=10)
        
        guide_frame = tk.Frame(main_frame, bg=ResourceColors.LIGHT_GRAY)
        guide_frame.pack(fill=tk.BOTH, expand=True, pady=20)
        
        guides = [
            ("目标", "管理资源，建造建筑，发展你的部落，获取高分！"),
            ("资源", "木材(绿色)、矿石(灰色)、食物(橙色) - 点击空闲村民，再点击资源点采集"),
            ("采集", "点击空闲村民选中(变黄)，再点击资源点开始采集。每人每天最多3次。"),
            ("建筑", "点击建筑类型选中，点击地图空白格子建造。查看建筑描述了解效果。"),
            ("人口", "建造小屋增加人口。每人每天消耗1个食物，食物不足会失去村民！"),
            ("计分", "每日得分 = 资源×0.5 + 人口×1 + 建筑×2。连续7天资源充足+50分。"),
            ("失败", "食物耗尽且无刷新来源时游戏结束。请保持资源平衡！"),
            ("提示", "建造采集站可加快采集速度(0.5天/个)，建造仓库增加存储上限。")
        ]
        
        canvas = tk.Canvas(guide_frame, bg=ResourceColors.LIGHT_GRAY, highlightthickness=0)
        scrollbar = ttk.Scrollbar(guide_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=ResourceColors.LIGHT_GRAY)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        for i, (title, text) in enumerate(guides):
            item_frame = tk.Frame(scrollable_frame, bg=ResourceColors.LIGHT_GRAY)
            item_frame.pack(fill=tk.X, pady=10)
            
            ttk.Label(item_frame, text=f"【{title}】", 
                     font=('Microsoft YaHei', 13, 'bold'),
                     foreground=ResourceColors.BUILDING_HUT,
                     background=ResourceColors.LIGHT_GRAY).pack(anchor=tk.W)
            ttk.Label(item_frame, text=text, 
                     font=('Microsoft YaHei', 11),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.LIGHT_GRAY,
                     wraplength=1000).pack(anchor=tk.W, pady=5)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        ttk.Button(main_frame, text="返回主菜单", style='Game.TButton',
                  command=self._show_main_menu).pack(pady=20)

    def _start_new_game(self):
        self.state = self.engine.new_game()
        self.selected_character = None
        self.selected_building = None
        self._show_game_screen()

    def _continue_game(self):
        self.state = self.engine.continue_game()
        if self.state:
            self.selected_character = None
            self.selected_building = None
            self._show_game_screen()
        else:
            messagebox.showerror("错误", "无法加载存档")

    def _show_game_screen(self):
        self._clear_frame()
        self.current_screen = GameScreen.PLAYING
        
        main_frame = tk.Frame(self.root, bg=ResourceColors.LIGHT_GRAY)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        top_frame = tk.Frame(main_frame, bg=ResourceColors.WHITE, height=80)
        top_frame.pack(fill=tk.X)
        top_frame.pack_propagate(False)
        
        self._draw_top_bar(top_frame)
        
        content_frame = tk.Frame(main_frame, bg=ResourceColors.LIGHT_GRAY)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        left_frame = tk.Frame(content_frame, bg=ResourceColors.LIGHT_GRAY)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        grid_frame = tk.Frame(left_frame, bg=ResourceColors.LIGHT_GRAY)
        grid_frame.pack(pady=10)
        
        self._draw_grid(grid_frame)
        
        right_frame = tk.Frame(content_frame, bg=ResourceColors.WHITE, 
                               relief=tk.RIDGE, borderwidth=2)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(20, 0))
        
        self._draw_right_panel(right_frame)

    def _draw_top_bar(self, parent):
        left_part = tk.Frame(parent, bg=ResourceColors.WHITE)
        left_part.pack(side=tk.LEFT, padx=20, pady=15)
        
        day_text = f"第 {self.state.day} 天" if self.state else "第 1 天"
        ttk.Label(left_part, text=day_text, 
                 font=('Microsoft YaHei', 16, 'bold'),
                 background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=10)
        
        pop_text = f"人口: {self.state.population}" if self.state else "人口: 1"
        ttk.Label(left_part, text=pop_text,
                 font=('Microsoft YaHei', 14),
                 foreground=ResourceColors.BLUE,
                 background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=20)
        
        score_text = f"得分: {self.state.score}" if self.state else "得分: 0"
        ttk.Label(left_part, text=score_text,
                 font=('Microsoft YaHei', 14),
                 foreground=ResourceColors.GOLD,
                 background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=20)
        
        right_part = tk.Frame(parent, bg=ResourceColors.WHITE)
        right_part.pack(side=tk.RIGHT, padx=20, pady=15)
        
        if self.state:
            wood = self.state.resources[ResourceType.WOOD]
            stone = self.state.resources[ResourceType.STONE]
            food = self.state.resources[ResourceType.FOOD]
            storage_total = sum(self.state.resources.values())
            storage_limit = self.state.storage_limit
            
            res_frame = tk.Frame(right_part, bg=ResourceColors.WHITE)
            res_frame.pack()
            
            ttk.Label(res_frame, text=f"木材: {wood}",
                     font=('Microsoft YaHei', 12),
                     foreground=ResourceColors.GREEN,
                     background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=15)
            ttk.Label(res_frame, text=f"矿石: {stone}",
                     font=('Microsoft YaHei', 12),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=15)
            
            food_warning = food < self.state.population * 3
            food_color = ResourceColors.RED if food_warning else ResourceColors.ORANGE
            ttk.Label(res_frame, text=f"食物: {food}",
                     font=('Microsoft YaHei', 12),
                     foreground=food_color,
                     background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=15)
            
            storage_frame = tk.Frame(right_part, bg=ResourceColors.WHITE)
            storage_frame.pack(pady=5)
            
            ttk.Label(storage_frame, text=f"存储: {storage_total}/{storage_limit}",
                     font=('Microsoft YaHei', 10),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=10)
            
            if self.state.consecutive_good_days > 0:
                bonus_color = ResourceColors.GOLD if self.state.consecutive_good_days >= 7 else ResourceColors.YELLOW
                ttk.Label(storage_frame, 
                         text=f"连续好日子: {self.state.consecutive_good_days}/7",
                         font=('Microsoft YaHei', 10),
                         foreground=bonus_color,
                         background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=20)

    def _draw_grid(self, parent):
        self.grid_buttons = []
        
        for y in range(GRID_SIZE):
            row_buttons = []
            row_frame = tk.Frame(parent, bg=ResourceColors.LIGHT_GRAY)
            row_frame.pack()
            
            for x in range(GRID_SIZE):
                btn = tk.Button(row_frame, width=8, height=3,
                               font=('Microsoft YaHei', 9),
                               command=lambda gx=x, gy=y: self._on_grid_click(gx, gy))
                btn.pack(side=tk.LEFT, padx=1, pady=1)
                row_buttons.append(btn)
            
            self.grid_buttons.append(row_buttons)
        
        self._update_grid_display()

    def _update_grid_display(self):
        if not self.state:
            return
        
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                btn = self.grid_buttons[y][x]
                cell = self.state.grid[y][x]
                
                bg_color = ResourceColors.WHITE
                text = ""
                fg_color = ResourceColors.TEXT
                
                assigned_chars = []
                for char in self.state.characters:
                    if char.assigned_cell == (x, y):
                        assigned_chars.append(char)
                
                if self.selected_building and cell.cell_type == CellType.EMPTY:
                    bg_color = ResourceColors.YELLOW
                
                if cell.cell_type == CellType.RESOURCE and cell.resource:
                    res = cell.resource
                    if res.is_available:
                        color_map = {
                            ResourceType.WOOD: ResourceColors.WOOD,
                            ResourceType.STONE: ResourceColors.STONE,
                            ResourceType.FOOD: ResourceColors.FOOD
                        }
                        bg_color = color_map.get(res.resource_type, ResourceColors.GRAY)
                        
                        symbol_map = {
                            ResourceType.WOOD: "木",
                            ResourceType.STONE: "矿",
                            ResourceType.FOOD: "食"
                        }
                        symbol = symbol_map.get(res.resource_type, "?")
                        text = f"{symbol}\nx{res.amount}"
                        fg_color = ResourceColors.WHITE
                    else:
                        bg_color = ResourceColors.GRAY
                        text = f"{res.days_to_refresh}\n天"
                
                elif cell.cell_type == CellType.BUILDING and cell.building:
                    btype = cell.building.building_type
                    color_map = {
                        'hut': ResourceColors.BUILDING_HUT,
                        'advanced_hut': ResourceColors.BUILDING_ADVANCED,
                        'collection_station': ResourceColors.BUILDING_STATION,
                        'warehouse': ResourceColors.BUILDING_WAREHOUSE
                    }
                    bg_color = color_map.get(btype, ResourceColors.GRAY)
                    
                    symbol_map = {
                        'hut': "屋",
                        'advanced_hut': "豪",
                        'collection_station': "采",
                        'warehouse': "仓"
                    }
                    symbol = symbol_map.get(btype, "建")
                    text = symbol
                    fg_color = ResourceColors.WHITE
                
                if assigned_chars:
                    if cell.cell_type == CellType.EMPTY:
                        text = f"👷\nx{len(assigned_chars)}"
                    else:
                        text += f"\n+{len(assigned_chars)}人"
                
                btn.config(bg=bg_color, fg=fg_color, text=text)

    def _draw_right_panel(self, parent):
        canvas = tk.Canvas(parent, bg=ResourceColors.WHITE, highlightthickness=0, width=260)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=ResourceColors.WHITE)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        char_frame = tk.Frame(scrollable_frame, bg=ResourceColors.WHITE)
        char_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(char_frame, text="村民列表", style='Header.TLabel',
                  background=ResourceColors.WHITE).pack(anchor=tk.W)
        
        self.char_buttons = []
        if self.state:
            max_display = 5
            for i, char in enumerate(self.state.characters[:max_display]):
                char_btn_frame = tk.Frame(char_frame, bg=ResourceColors.WHITE)
                char_btn_frame.pack(fill=tk.X, pady=3)
                
                is_selected = self.selected_character == char.char_id
                is_busy = char.is_busy
                
                bg_color = ResourceColors.YELLOW if is_selected else (
                    ResourceColors.GRAY if is_busy else ResourceColors.WHITE
                )
                
                btn = tk.Button(char_btn_frame, 
                               font=('Microsoft YaHei', 9),
                               bg=bg_color,
                               justify=tk.LEFT,
                               command=lambda cid=char.char_id: self._on_char_click(cid))
                btn.pack(fill=tk.X)
                
                status_text = "工作中" if is_busy else "空闲"
                status_color = ResourceColors.ORANGE if is_busy else ResourceColors.GREEN
                btn_text = f"{char.name} - {status_text}\n今日采集: {char.collected_today}/{MAX_COLLECT_PER_DAY}"
                btn.config(text=btn_text)
                
                self.char_buttons.append(btn)
            
            if len(self.state.characters) > max_display:
                ttk.Label(char_frame, 
                         text=f"... 还有 {len(self.state.characters) - max_display} 人",
                         style='Small.TLabel',
                         background=ResourceColors.WHITE).pack(anchor=tk.W, pady=5)
        
        separator = ttk.Separator(scrollable_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=10, padx=10)
        
        build_frame = tk.Frame(scrollable_frame, bg=ResourceColors.WHITE)
        build_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(build_frame, text="建筑建造", style='Header.TLabel',
                  background=ResourceColors.WHITE).pack(anchor=tk.W)
        
        self.build_buttons = {}
        for building_key, building_info in BUILDINGS.items():
            bld_btn_frame = tk.Frame(build_frame, bg=ResourceColors.WHITE)
            bld_btn_frame.pack(fill=tk.X, pady=3)
            
            can_afford = self.state.can_afford(building_key) if self.state else False
            is_selected = self.selected_building == building_key
            
            bg_color = ResourceColors.YELLOW if is_selected else (
                ResourceColors.WHITE if can_afford else ResourceColors.GRAY
            )
            
            btn = tk.Button(bld_btn_frame,
                           font=('Microsoft YaHei', 9),
                           bg=bg_color,
                           justify=tk.LEFT,
                           command=lambda bk=building_key: self._on_building_select(bk))
            btn.pack(fill=tk.X)
            
            cost = building_info['cost']
            btn_text = (f"{building_info['name']}\n"
                       f"木:{cost['wood']} 矿:{cost['stone']} 食:{cost['food']}\n"
                       f"{building_info['description']}")
            btn.config(text=btn_text)
            
            self.build_buttons[building_key] = btn
        
        separator2 = ttk.Separator(scrollable_frame, orient='horizontal')
        separator2.pack(fill=tk.X, pady=10, padx=10)
        
        action_frame = tk.Frame(scrollable_frame, bg=ResourceColors.WHITE)
        action_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(action_frame, text="下一天", style='Game.TButton',
                  command=self._advance_day).pack(fill=tk.X, pady=5)
        
        ttk.Button(action_frame, text="返回菜单", style='Small.TButton',
                  command=self._show_main_menu).pack(fill=tk.X, pady=5)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _on_grid_click(self, grid_x: int, grid_y: int):
        if not self.state:
            return
        
        if self.selected_building:
            success, msg = self.state.build_structure(self.selected_building, grid_x, grid_y)
            if success:
                self.selected_building = None
                messagebox.showinfo("成功", msg)
                self._refresh_game_screen()
            else:
                messagebox.showwarning("提示", msg)
            return
        
        if self.selected_character is not None:
            success, msg = self.engine.assign_character_to_collect(
                self.selected_character, grid_x, grid_y
            )
            if success:
                self.selected_character = None
                messagebox.showinfo("成功", msg)
                self._refresh_game_screen()
            else:
                messagebox.showwarning("提示", msg)
            return

    def _on_char_click(self, char_id: int):
        if not self.state:
            return
        
        for char in self.state.characters:
            if char.char_id == char_id:
                if char.is_busy:
                    messagebox.showinfo("提示", f"{char.name}正在工作中")
                    return
                
                if self.selected_character == char_id:
                    self.selected_character = None
                else:
                    self.selected_character = char_id
                    self.selected_building = None
                self._refresh_game_screen()
                break

    def _on_building_select(self, building_key: str):
        if self.selected_building == building_key:
            self.selected_building = None
        else:
            self.selected_building = building_key
            self.selected_character = None
        self._refresh_game_screen()

    def _refresh_game_screen(self):
        self._show_game_screen()

    def _advance_day(self):
        if not self.state:
            return
        
        self.day_result = self.engine.advance_day()
        
        if self.day_result.get('event_message'):
            event_type = self.day_result.get('event_type', 'info')
            if event_type == 'danger':
                messagebox.showerror("事件", self.day_result['event_message'])
            elif event_type == 'warning':
                messagebox.showwarning("事件", self.day_result['event_message'])
            elif event_type == 'bonus' or event_type == 'critical':
                messagebox.showinfo("事件", self.day_result['event_message'])
        
        self.selected_character = None
        self.selected_building = None
        self._show_settlement_screen()

    def _show_settlement_screen(self):
        self._clear_frame()
        self.current_screen = GameScreen.SETTLEMENT
        
        main_frame = tk.Frame(self.root, bg=ResourceColors.LIGHT_GRAY)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        overlay = tk.Frame(main_frame, bg='gray')
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        box_width = 500
        box_height = 450 if self.state.game_over else 380
        
        dialog_frame = tk.Frame(main_frame, bg=ResourceColors.WHITE, 
                                relief=tk.RIDGE, borderwidth=3)
        dialog_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, 
                          width=box_width, height=box_height)
        
        title = "游戏结束" if self.state.game_over else "每日结算"
        title_color = ResourceColors.RED if self.state.game_over else ResourceColors.BLUE
        
        ttk.Label(dialog_frame, text=title, 
                 font=('Microsoft YaHei', 24, 'bold'),
                 foreground=title_color,
                 background=ResourceColors.WHITE).pack(pady=20)
        
        content_frame = tk.Frame(dialog_frame, bg=ResourceColors.WHITE)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=30)
        
        if not self.state.game_over:
            day_score = self.day_result.get('day_score', 0)
            bonus_score = self.day_result.get('bonus_score', 0)
            
            ttk.Label(content_frame, text=f"今日得分: +{day_score}",
                     font=('Microsoft YaHei', 14),
                     background=ResourceColors.WHITE).pack(anchor=tk.W, pady=5)
            
            if bonus_score > 0:
                ttk.Label(content_frame, text=f"连续7天奖励: +{bonus_score}",
                         font=('Microsoft YaHei', 14),
                         foreground=ResourceColors.GOLD,
                         background=ResourceColors.WHITE).pack(anchor=tk.W, pady=5)
            
            ttk.Label(content_frame, text=f"总得分: {self.state.score}",
                     font=('Microsoft YaHei', 16, 'bold'),
                     foreground=ResourceColors.GOLD,
                     background=ResourceColors.WHITE).pack(anchor=tk.W, pady=15)
            
            ttk.Label(content_frame, text="资源剩余:",
                     font=('Microsoft YaHei', 11),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.WHITE).pack(anchor=tk.W, pady=5)
            
            res_text = (f"木材: {self.state.resources[ResourceType.WOOD]}  "
                       f"矿石: {self.state.resources[ResourceType.STONE]}  "
                       f"食物: {self.state.resources[ResourceType.FOOD]}")
            ttk.Label(content_frame, text=res_text,
                     font=('Microsoft YaHei', 12),
                     background=ResourceColors.WHITE).pack(anchor=tk.W, padx=20)
            
            ttk.Label(content_frame, 
                     text=f"人口: {self.state.population}  建筑: {self.state.get_building_count()}",
                     font=('Microsoft YaHei', 11),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.WHITE).pack(anchor=tk.W, pady=10)
        else:
            final_score = self.state.score
            is_new_record = final_score >= self.state.high_score and final_score > 0
            
            ttk.Label(content_frame, text=f"最终得分: {final_score}",
                     font=('Microsoft YaHei', 20, 'bold'),
                     foreground=ResourceColors.GOLD,
                     background=ResourceColors.WHITE).pack(pady=10)
            
            if is_new_record:
                ttk.Label(content_frame, text="新纪录！",
                         font=('Microsoft YaHei', 16, 'bold'),
                         foreground=ResourceColors.GOLD,
                         background=ResourceColors.WHITE).pack(pady=5)
            
            ttk.Label(content_frame, text=f"历史最高分: {self.state.high_score}",
                     font=('Microsoft YaHei', 14),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.WHITE).pack(pady=10)
            
            ttk.Label(content_frame, text=f"存活天数: {self.state.day - 1} 天",
                     font=('Microsoft YaHei', 12),
                     background=ResourceColors.WHITE).pack(pady=5)
            
            ttk.Label(content_frame, 
                     text=f"最终人口: {self.state.population}  建筑数量: {self.state.get_building_count()}",
                     font=('Microsoft YaHei', 11),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.WHITE).pack(pady=5)
        
        button_frame = tk.Frame(dialog_frame, bg=ResourceColors.WHITE)
        button_frame.pack(side=tk.BOTTOM, pady=20)
        
        if self.state.game_over:
            ttk.Button(button_frame, text="重新开始", style='Game.TButton',
                      command=self._start_new_game).pack(side=tk.LEFT, padx=20)
            ttk.Button(button_frame, text="返回菜单", style='Game.TButton',
                      command=self._show_main_menu).pack(side=tk.LEFT, padx=20)
        else:
            ttk.Button(button_frame, text="继续游戏", style='Game.TButton',
                      command=self._show_game_screen).pack(side=tk.LEFT, padx=20)
            ttk.Button(button_frame, text="结束游戏", style='Game.TButton',
                      command=self._end_game).pack(side=tk.LEFT, padx=20)

    def _end_game(self):
        if messagebox.askyesno("确认", "确定要结束游戏吗？"):
            self._show_main_menu()

    def run(self):
        self.root.mainloop()


def run_game(engine):
    game = TkinterGame(engine)
    game.run()
