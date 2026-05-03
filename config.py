SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
GRID_SIZE = 10
CELL_SIZE = 60
MAP_MARGIN_X = 50
MAP_MARGIN_Y = 100

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
DARK_GRAY = (100, 100, 100)
LIGHT_GRAY = (230, 230, 230)
GREEN = (34, 139, 34)
BROWN = (139, 69, 19)
BLUE = (30, 144, 255)
RED = (220, 20, 60)
YELLOW = (255, 215, 0)
ORANGE = (255, 165, 0)
GOLD = (255, 215, 0)

RESOURCE_REFRESH_DAYS = 5
DAILY_FOOD_PER_PERSON = 1
MAX_COLLECT_PER_DAY = 3
COLLECTION_TIME_NORMAL = 1
COLLECTION_TIME_BOOSTED = 0.5

INITIAL_WOOD = 30
INITIAL_STONE = 20
INITIAL_FOOD = 25
INITIAL_POPULATION = 1
INITIAL_STORAGE_LIMIT = 100

BUILDINGS = {
    'hut': {
        'name': '小屋',
        'cost': {'wood': 10, 'stone': 5, 'food': 0},
        'population_boost': 2,
        'description': '增加2个人口'
    },
    'advanced_hut': {
        'name': '高级小屋',
        'cost': {'wood': 20, 'stone': 15, 'food': 0},
        'population_boost': 3,
        'description': '增加3个人口'
    },
    'collection_station': {
        'name': '采集站',
        'cost': {'wood': 15, 'stone': 10, 'food': 0},
        'collection_boost': True,
        'description': '采集时间缩短为0.5天'
    },
    'warehouse': {
        'name': '仓库',
        'cost': {'wood': 15, 'stone': 20, 'food': 0},
        'storage_boost': 50,
        'description': '增加50存储上限'
    }
}

SCORE_RESOURCE_MULTIPLIER = 0.5
SCORE_POPULATION_MULTIPLIER = 1.0
SCORE_BUILDING_MULTIPLIER = 2.0
CONSECUTIVE_DAYS_BONUS = 50
CONSECUTIVE_DAYS_REQUIRED = 7
