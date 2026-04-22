# -*- coding: utf-8 -*-
"""
Discord 宠物领养机器人配置文件
所有设置均在此文件中完成，无需修改 bot.py 主体代码
"""

# ==================== 基础设置 ====================

# Discord Bot Token（必填）
# 获取方式：登录 Discord Developer Portal -> 你的应用 -> Bot -> Copy Token
TOKEN = "你的Bot Token"

# 你的服务器 ID（用于同步斜杠命令，必填）
# 获取方式：Discord 客户端 -> 服务器设置 -> 小齿轮 -> 概述 -> 服务器 ID（需开启开发者模式）
GUILD_ID = 123456789012345678

# 系统公告频道 ID（可选，不想要公告可设为 None）
# 领养、放生、宠物流浪等重要事件会发送到此频道
SYSTEM_CHANNEL_ID = 112233445566  # 或 None

# ==================== 流浪动物系统设置 ====================

# 领养所需好感度（喂食+2，抚摸+1，达到此值后可领养）
ADOPT_THRESHOLD = 10

# 最大流浪猫数量（同时存在于服务器中的数量）
MAX_STRAY_CATS = 5

# 最大流浪狗数量
MAX_STRAY_DOGS = 5

# 流浪动物多少天未被领养则自动消失（从生成或放生时算起）
STRAY_EXPIRE_DAYS = 10

# 每周刷新：未被锁定且未被领养的流浪动物，超过多少天自动刷新（消失并重新生成）
WEEKLY_REFRESH_DAYS = 7

# ==================== 家中宠物系统设置 ====================

# 多少天不喂食后开始衰减饱食度和亲密度
HUNGER_DECAY_DAYS = 2

# 每天衰减的亲密度值（同时饱食度每天减少相同值）
AFFECTION_DECAY_PER_DAY = 2

# 遛狗随机事件触发概率（0~1之间）
WALK_EVENT_CHANCE = 0.4

# 猫瞎逛间隔（小时）
ROAM_INTERVAL_HOURS = 24

# 猫每次瞎逛持续时长（小时）
ROAM_DURATION_HOURS = 2

# ==================== 猫咖系统设置 ====================

# 猫咖最大打工喵数量
MAX_CAT_CAFE = 6

# 猫咖互动面板无操作后自动删除的时间（秒）
PANEL_TIMEOUT_SECONDS = 900  # 15分钟

# ==================== 频道与猫咖初始设置 ====================
# 公共活动区频道ID列表（流浪动物出现的地方）
# 获取方式：Discord 客户端 -> 频道右键 -> 复制ID（需开启开发者模式）
PUBLIC_CHANNELS = [
    123456789012345678,  # 替换为你的频道ID，例如 #公园
    987654321098765432,  # 替换为你的频道ID，例如 #街道
]

# 猫咖频道ID（只有一个）
CAT_CAFE_CHANNEL = 112233445566778899  # 替换为你的猫咖频道ID

# 猫咖打工喵列表（最多6只）
# 每个动物包含以下字段：
#   name: 名字（唯一）
#   species: 种类（"猫" 或 "狗"）
#   image_url: 图片链接（必须有效）
#   personality: 性格（可选，从列表中选择：活泼、胆小、傲娇、粘人、高冷、调皮、温顺）
#   description: 描述文本（简短介绍）
CAT_CAFE_ANIMALS = [
    {
        "name": "花花",
        "species": "猫",
        "image_url": "https://example.com/images/huahua.jpg",
        "personality": "活泼",
        "description": "一只爱撒娇的橘猫，最喜欢蹭人腿。"
    },
    {
        "name": "雪球",
        "species": "猫",
        "image_url": "https://example.com/images/xueqiu.jpg",
        "personality": "高冷",
        "description": "一只纯白色的波斯猫，眼神高傲。"
    },
    # 可以继续添加，最多6只
]

# ==================== 流浪动物命名设置 ====================
# 命名模式：可选 "breed_only"（仅品种名）、"trait_breed"（特征+品种）
ANIMAL_NAME_MODE = "trait_breed"   # 或 "breed_only"

# ==================== 权限设置 ====================

# 允许领养的角色名称列表（不区分大小写）
# 用户只要拥有其中任一角色即可使用 /领养 命令
ALLOWED_ROLES = ["铲屎官", "管理员"]

# ==================== 数据文件路径 ====================

# 数据根目录（相对于 bot.py）
DATA_DIR = "data"

# 反应文本子目录
REACTIONS_DIR = f"{DATA_DIR}/reactions"

# 流浪动物数据子目录
STRAY_DIR = f"{DATA_DIR}/stray"

# ==================== 其他 ====================

# SQLite 数据库文件名（自动生成）
DB_FILE = "adoptions.db"
