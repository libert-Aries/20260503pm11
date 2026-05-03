import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional, Tuple, Dict, List
from enum import Enum

from models import GameState, ResourceType, CellType, Character, GridCell, Building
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
    BUILDING_HUT_L2 = "#654321"
    BUILDING_STATION = "#1E90FF"
    BUILDING_WAREHOUSE = "#8B5A2B"
    BUILDING_WAREHOUSE_L2 = "#6B4423"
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
    PURPLE = "#9370DB"


class TkinterGame:
    def __init__(self, engine):
        self.engine = engine
        self.root = tk.Tk()
        self.root.title("资源模拟经营沙盘 - 打造你的小部落")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        
        self.current_screen = GameScreen.MAIN_MENU
        self.state: Optional[GameState] = None
        self.selected_character: Optional[int] = None
        self.selected_building: Optional[str] = None
        self.day_result: dict = {}
        self.grid_buttons: List[List[tk.Button]] = []
        self.char_buttons: List[tk.Button] = []
        self.build_buttons: Dict[str, tk.Button] = {}
        
        self.zoom_level: float = 1.0
        self.min_zoom: float = 0.6
        self.max_zoom: float = 1.5
        self.zoom_step: float = 0.1
        
        self.drag_data = {
            'active': False,
            'char_id': None,
            'start_x': 0,
            'start_y': 0,
            'widget': None
        }
        self.drag_indicator: Optional[tk.Toplevel] = None
        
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
        style.configure('Zoom.TButton',
                       font=('Microsoft YaHei', 12),
                       padding=5)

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
            ("资源", "木材(绿色)、矿石(灰色)、食物(橙色) - 通过村民采集获得"),
            ("采集", "拖动村民（按住鼠标左键）到资源点，释放开始采集。每人每天最多3次。"),
            ("建筑", "点击建筑类型选中，点击地图空白格子建造。小屋和仓库可升级！"),
            ("升级", "点击已有建筑(显示Lv1)，如果资源充足可升级为Lv2，获得更强效果。"),
            ("人口", "建造/升级小屋增加人口。每人每天消耗1个食物，食物不足会失去村民！"),
            ("缩放", "使用右上角的 +/- 按钮或鼠标滚轮缩放地图，方便查看细节。"),
            ("计分", "每日得分 = 资源×0.5 + 人口×1 + 建筑×2。连续7天资源充足+50分。"),
            ("失败", "食物耗尽且无刷新来源时游戏结束。请保持资源平衡！")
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
        self.zoom_level = 1.0
        self._show_game_screen()

    def _continue_game(self):
        self.state = self.engine.continue_game()
        if self.state:
            self.selected_character = None
            self.selected_building = None
            self.zoom_level = 1.0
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
        
        zoom_frame = tk.Frame(left_frame, bg=ResourceColors.LIGHT_GRAY)
        zoom_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(zoom_frame, text="地图缩放:", style='Small.TLabel',
                 background=ResourceColors.LIGHT_GRAY).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(zoom_frame, text="-", style='Zoom.TButton', width=3,
                  command=lambda: self._adjust_zoom(-1)).pack(side=tk.LEFT, padx=2)
        
        self.zoom_label = ttk.Label(zoom_frame, text=f"{int(self.zoom_level * 100)}%",
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    background=ResourceColors.LIGHT_GRAY)
        self.zoom_label.pack(side=tk.LEFT, padx=10)
        
        ttk.Button(zoom_frame, text="+", style='Zoom.TButton', width=3,
                  command=lambda: self._adjust_zoom(1)).pack(side=tk.LEFT, padx=2)
        
        ttk.Label(zoom_frame, text="(或使用鼠标滚轮)", style='Small.TLabel',
                 background=ResourceColors.LIGHT_GRAY).pack(side=tk.LEFT, padx=10)
        
        grid_frame = tk.Frame(left_frame, bg=ResourceColors.LIGHT_GRAY)
        grid_frame.pack(pady=5)
        
        self._draw_grid(grid_frame)
        
        right_frame = tk.Frame(content_frame, bg=ResourceColors.WHITE, 
                               relief=tk.RIDGE, borderwidth=2)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(20, 0))
        
        self._draw_right_panel(right_frame)
        
        self.root.bind_all("<MouseWheel>", self._on_mousewheel)

    def _adjust_zoom(self, direction: int):
        new_zoom = self.zoom_level + direction * self.zoom_step
        new_zoom = max(self.min_zoom, min(self.max_zoom, new_zoom))
        
        if new_zoom != self.zoom_level:
            self.zoom_level = new_zoom
            self._show_game_screen()

    def _on_mousewheel(self, event):
        if self.current_screen == GameScreen.PLAYING:
            if event.delta > 0:
                self._adjust_zoom(1)
            else:
                self._adjust_zoom(-1)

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
        
        cell_width = int(8 * self.zoom_level)
        cell_height = int(3 * self.zoom_level)
        font_size = max(7, int(9 * self.zoom_level))
        
        for y in range(GRID_SIZE):
            row_buttons = []
            row_frame = tk.Frame(parent, bg=ResourceColors.LIGHT_GRAY)
            row_frame.pack()
            
            for x in range(GRID_SIZE):
                btn = tk.Button(row_frame, width=cell_width, height=cell_height,
                               font=('Microsoft YaHei', font_size),
                               command=lambda gx=x, gy=y: self._on_grid_click(gx, gy))
                btn.pack(side=tk.LEFT, padx=1, pady=1)
                
                btn.grid_x = x
                btn.grid_y = y
                
                btn.bind('<ButtonRelease-1>', 
                        lambda e, gx=x, gy=y: self._on_grid_drop(gx, gy))
                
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
                    building = cell.building
                    btype = building.building_type
                    level = building.level
                    
                    color_map = {
                        'hut': ResourceColors.BUILDING_HUT if level == 1 else ResourceColors.BUILDING_HUT_L2,
                        'collection_station': ResourceColors.BUILDING_STATION,
                        'warehouse': ResourceColors.BUILDING_WAREHOUSE if level == 1 else ResourceColors.BUILDING_WAREHOUSE_L2
                    }
                    bg_color = color_map.get(btype, ResourceColors.GRAY)
                    
                    symbol_map = {
                        'hut': "屋",
                        'collection_station': "采",
                        'warehouse': "仓"
                    }
                    symbol = symbol_map.get(btype, "建")
                    
                    if building.can_upgrade:
                        text = f"{symbol}\nLv{level}↑"
                    else:
                        text = f"{symbol}\nLv{level}"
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
        
        ttk.Label(char_frame, text="村民列表 (可拖动到资源点)", 
                 font=('Microsoft YaHei', 12, 'bold'),
                 background=ResourceColors.WHITE).pack(anchor=tk.W)
        ttk.Label(char_frame, text="提示: 按住左键拖动村民到资源点", 
                 style='Small.TLabel',
                 foreground=ResourceColors.PURPLE,
                 background=ResourceColors.WHITE).pack(anchor=tk.W, pady=2)
        
        self.char_buttons = []
        if self.state:
            max_display = 6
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
                               justify=tk.LEFT)
                btn.pack(fill=tk.X)
                
                btn.char_id = char.char_id
                btn.is_busy = is_busy
                
                btn.bind('<Button-1>', 
                        lambda e, cid=char.char_id, b=btn: self._on_char_press(e, cid, b))
                btn.bind('<B1-Motion>', self._on_char_drag)
                btn.bind('<ButtonRelease-1>', self._on_char_release)
                btn.bind('<Button-3>', 
                        lambda e, cid=char.char_id: self._on_char_right_click(cid))
                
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
        ttk.Label(build_frame, text="点击选中 → 点击地图空格子建造", 
                 style='Small.TLabel',
                 background=ResourceColors.WHITE).pack(anchor=tk.W, pady=2)
        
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
            max_level = building_info.get('max_level', 1)
            level_text = f"(可升级到Lv{max_level})" if max_level > 1 else ""
            
            btn_text = (f"{building_info['name']} {level_text}\n"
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

    def _on_char_press(self, event, char_id: int, button: tk.Button):
        if button.is_busy:
            return
        
        self.drag_data['active'] = True
        self.drag_data['char_id'] = char_id
        self.drag_data['start_x'] = event.x_root
        self.drag_data['start_y'] = event.y_root
        self.drag_data['widget'] = button
        
        self._create_drag_indicator(char_id, event.x_root, event.y_root)

    def _create_drag_indicator(self, char_id: int, x: int, y: int):
        if self.drag_indicator:
            self.drag_indicator.destroy()
        
        char = None
        for c in self.state.characters:
            if c.char_id == char_id:
                char = c
                break
        
        self.drag_indicator = tk.Toplevel(self.root)
        self.drag_indicator.overrideredirect(True)
        self.drag_indicator.attributes('-topmost', True)
        
        indicator = tk.Label(self.drag_indicator,
                            text=f"👷 {char.name if char else '村民'}\n拖动到资源点",
                            font=('Microsoft YaHei', 10, 'bold'),
                            bg=ResourceColors.YELLOW,
                            fg=ResourceColors.TEXT,
                            padx=10, pady=5,
                            relief=tk.RAISED, borderwidth=2)
        indicator.pack()
        
        self.drag_indicator.geometry(f"+{x + 10}+{y + 10}")

    def _on_char_drag(self, event):
        if not self.drag_data['active'] or not self.drag_indicator:
            return
        
        x = self.root.winfo_pointerx()
        y = self.root.winfo_pointery()
        self.drag_indicator.geometry(f"+{x + 10}+{y + 10}")

    def _on_char_release(self, event):
        if not self.drag_data['active']:
            return
        
        if self.drag_indicator:
            self.drag_indicator.destroy()
            self.drag_indicator = None
        
        x = self.root.winfo_pointerx()
        y = self.root.winfo_pointery()
        
        grid_pos = self._screen_to_grid(x, y)
        
        if grid_pos and self.drag_data['char_id']:
            grid_x, grid_y = grid_pos
            self._try_collect(self.drag_data['char_id'], grid_x, grid_y)
        
        self.drag_data['active'] = False
        self.drag_data['char_id'] = None
        self.drag_data['widget'] = None

    def _screen_to_grid(self, screen_x: int, screen_y: int) -> Optional[Tuple[int, int]]:
        if not self.grid_buttons:
            return None
        
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                btn = self.grid_buttons[y][x]
                try:
                    btn_x = btn.winfo_rootx()
                    btn_y = btn.winfo_rooty()
                    btn_width = btn.winfo_width()
                    btn_height = btn.winfo_height()
                    
                    if (btn_x <= screen_x < btn_x + btn_width and
                        btn_y <= screen_y < btn_y + btn_height):
                        return (x, y)
                except:
                    continue
        
        return None

    def _on_grid_drop(self, grid_x: int, grid_y: int):
        pass

    def _try_collect(self, char_id: int, grid_x: int, grid_y: int) -> bool:
        if not self.state:
            return False
        
        cell = self.state.grid[grid_y][grid_x]
        
        if cell.cell_type == CellType.BUILDING and cell.building:
            building = cell.building
            if building.can_upgrade:
                self._try_upgrade_building(grid_x, grid_y)
            return False
        
        success, msg = self.engine.assign_character_to_collect(char_id, grid_x, grid_y)
        
        if success:
            messagebox.showinfo("成功", msg)
            self._refresh_game_screen()
        else:
            messagebox.showwarning("提示", msg)
        
        return success

    def _try_upgrade_building(self, grid_x: int, grid_y: int) -> bool:
        if not self.state:
            return False
        
        cell = self.state.grid[grid_y][grid_x]
        if not cell.building:
            return False
        
        building = cell.building
        if not building.can_upgrade:
            messagebox.showinfo("提示", "该建筑已达最高等级")
            return False
        
        can_upgrade, msg = self.state.can_afford_upgrade(grid_x, grid_y)
        
        if not can_upgrade:
            messagebox.showwarning("无法升级", msg)
            return False
        
        cost = building.get_upgrade_cost()
        
        if messagebox.askyesno("确认升级", 
            f"升级 {building.info['name']} 到 Lv{building.level + 1}？\n"
            f"消耗: 木材:{cost['wood']} 矿石:{cost['stone']} 食物:{cost['food']}"):
            
            success, result_msg = self.state.upgrade_building(grid_x, grid_y)
            if success:
                messagebox.showinfo("升级成功", result_msg)
                self._refresh_game_screen()
            else:
                messagebox.showwarning("升级失败", result_msg)
            return success
        
        return False

    def _on_char_right_click(self, char_id: int):
        if not self.state:
            return
        
        for char in self.state.characters:
            if char.char_id == char_id:
                if char.is_busy:
                    if messagebox.askyesno("取消工作", 
                        f"{char.name}正在工作中，确定要取消吗？"):
                        self.engine.cancel_character_assignment(char_id)
                        self._refresh_game_screen()
                return

    def _on_grid_click(self, grid_x: int, grid_y: int):
        if not self.state:
            return
        
        cell = self.state.grid[grid_y][grid_x]
        
        if cell.cell_type == CellType.BUILDING and cell.building:
            if cell.building.can_upgrade:
                self._try_upgrade_building(grid_x, grid_y)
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
        
        box_width = 550
        box_height = 520 if self.state.game_over else 450
        
        dialog_frame = tk.Frame(main_frame, bg=ResourceColors.WHITE, 
                                relief=tk.RIDGE, borderwidth=3)
        dialog_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, 
                          width=box_width, height=box_height)
        
        title = "游戏结束" if self.state.game_over else "每日结算"
        title_color = ResourceColors.RED if self.state.game_over else ResourceColors.BLUE
        
        ttk.Label(dialog_frame, text=title, 
                 font=('Microsoft YaHei', 24, 'bold'),
                 foreground=title_color,
                 background=ResourceColors.WHITE).pack(pady=15)
        
        canvas_container = tk.Frame(dialog_frame, bg=ResourceColors.WHITE)
        canvas_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        
        canvas = tk.Canvas(canvas_container, bg=ResourceColors.WHITE, highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_container, orient="vertical", command=canvas.yview)
        content_frame = tk.Frame(canvas, bg=ResourceColors.WHITE)
        
        content_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=content_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        if not self.state.game_over:
            day_score = self.day_result.get('day_score', 0)
            bonus_score = self.day_result.get('bonus_score', 0)
            daily_log = self.day_result.get('daily_log', '')
            
            ttk.Label(content_frame, text="━━━━ 今日结算 ━━━━",
                     font=('Microsoft YaHei', 14, 'bold'),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.WHITE).pack(pady=5)
            
            ttk.Label(content_frame, text=f"今日得分: +{day_score}",
                     font=('Microsoft YaHei', 14),
                     background=ResourceColors.WHITE).pack(anchor=tk.W, pady=3)
            
            if bonus_score > 0:
                ttk.Label(content_frame, text=f"连续7天奖励: +{bonus_score}",
                         font=('Microsoft YaHei', 14),
                         foreground=ResourceColors.GOLD,
                         background=ResourceColors.WHITE).pack(anchor=tk.W, pady=3)
            
            ttk.Label(content_frame, text=f"总得分: {self.state.score}",
                     font=('Microsoft YaHei', 16, 'bold'),
                     foreground=ResourceColors.GOLD,
                     background=ResourceColors.WHITE).pack(anchor=tk.W, pady=10)
            
            ttk.Label(content_frame, text="━━━━ 资源状态 ━━━━",
                     font=('Microsoft YaHei', 12, 'bold'),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.WHITE).pack(pady=5)
            
            res_frame = tk.Frame(content_frame, bg=ResourceColors.WHITE)
            res_frame.pack(fill=tk.X, pady=5)
            
            ttk.Label(res_frame, text=f"木材: {self.state.resources[ResourceType.WOOD]}",
                     font=('Microsoft YaHei', 12),
                     foreground=ResourceColors.GREEN,
                     background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=15)
            ttk.Label(res_frame, text=f"矿石: {self.state.resources[ResourceType.STONE]}",
                     font=('Microsoft YaHei', 12),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=15)
            ttk.Label(res_frame, text=f"食物: {self.state.resources[ResourceType.FOOD]}",
                     font=('Microsoft YaHei', 12),
                     foreground=ResourceColors.ORANGE,
                     background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=15)
            
            info_frame = tk.Frame(content_frame, bg=ResourceColors.WHITE)
            info_frame.pack(fill=tk.X, pady=5)
            
            ttk.Label(info_frame, text=f"人口: {self.state.population}",
                     font=('Microsoft YaHei', 12),
                     foreground=ResourceColors.BLUE,
                     background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=15)
            ttk.Label(info_frame, text=f"建筑: {self.state.get_building_count()}",
                     font=('Microsoft YaHei', 12),
                     foreground=ResourceColors.BUILDING_HUT,
                     background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=15)
            
            storage_total = sum(self.state.resources.values())
            ttk.Label(info_frame, text=f"存储: {storage_total}/{self.state.storage_limit}",
                     font=('Microsoft YaHei', 10),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.WHITE).pack(side=tk.LEFT, padx=15)
            
            if daily_log:
                ttk.Label(content_frame, text="━━━━ 今日日志 ━━━━",
                         font=('Microsoft YaHei', 12, 'bold'),
                         foreground=ResourceColors.DARK_GRAY,
                         background=ResourceColors.WHITE).pack(pady=5)
                
                log_text = tk.Text(content_frame, height=6, width=55,
                                  font=('Microsoft YaHei', 10),
                                  bg=ResourceColors.LIGHT_GRAY,
                                  wrap=tk.WORD)
                log_text.pack(pady=5)
                log_text.insert(tk.END, daily_log if daily_log else "无特殊事件")
                log_text.config(state=tk.DISABLED)
        
        else:
            final_score = self.state.score
            is_new_record = final_score >= self.state.high_score and final_score > 0
            
            ttk.Label(content_frame, text="━━━━ 游戏结束 ━━━━",
                     font=('Microsoft YaHei', 14, 'bold'),
                     foreground=ResourceColors.RED,
                     background=ResourceColors.WHITE).pack(pady=5)
            
            ttk.Label(content_frame, text=f"最终得分: {final_score}",
                     font=('Microsoft YaHei', 22, 'bold'),
                     foreground=ResourceColors.GOLD,
                     background=ResourceColors.WHITE).pack(pady=10)
            
            if is_new_record:
                ttk.Label(content_frame, text="★ 新纪录！★",
                         font=('Microsoft YaHei', 18, 'bold'),
                         foreground=ResourceColors.GOLD,
                         background=ResourceColors.WHITE).pack(pady=5)
            
            ttk.Label(content_frame, text=f"历史最高分: {self.state.high_score}",
                     font=('Microsoft YaHei', 14),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.WHITE).pack(pady=10)
            
            ttk.Label(content_frame, text="━━━━ 最终统计 ━━━━",
                     font=('Microsoft YaHei', 12, 'bold'),
                     foreground=ResourceColors.DARK_GRAY,
                     background=ResourceColors.WHITE).pack(pady=5)
            
            stat_frame = tk.Frame(content_frame, bg=ResourceColors.WHITE)
            stat_frame.pack(fill=tk.X, pady=5)
            
            ttk.Label(stat_frame, text=f"存活天数: {self.state.day - 1} 天",
                     font=('Microsoft YaHei', 12),
                     background=ResourceColors.WHITE).pack(anchor=tk.W, pady=2)
            ttk.Label(stat_frame, text=f"最终人口: {self.state.population}",
                     font=('Microsoft YaHei', 12),
                     background=ResourceColors.WHITE).pack(anchor=tk.W, pady=2)
            ttk.Label(stat_frame, text=f"建筑数量: {self.state.get_building_count()}",
                     font=('Microsoft YaHei', 12),
                     background=ResourceColors.WHITE).pack(anchor=tk.W, pady=2)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        button_frame = tk.Frame(dialog_frame, bg=ResourceColors.WHITE)
        button_frame.pack(side=tk.BOTTOM, pady=15)
        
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
