# -*- coding: utf-8 -*-
"""
Discord 宠物领养机器人配置文件
所有设置均在此文件中完成，无需修改 bot.py 主体代码
"""

# ==================== 基础设置 ====================

# Discord Bot Token（必填）
# 获取方式：Discord Developer Portal -> 你的应用 -> Bot -> Copy Token
# 注意：实际运行时建议使用 .env 文件中的 DISCORD_BOT_TOKEN 环境变量覆盖
TOKEN = "dummy_token"

# 你的服务器 ID（用于同步斜杠命令，必填）
# 获取方式：Discord 客户端 -> 用户设置 -> 高级 -> 开启开发者模式 -> 右键服务器图标 -> 复制ID
GUILD_ID = 1496345293367804036

# 系统公告频道 ID（可选，不需要设为 None）
# 领养、放生、宠物流浪等重要事件会发送到此频道
SYSTEM_CHANNEL_ID = 1496377083679739975

# ==================== 流浪动物系统设置 ====================

# 领养所需好感度（达到此值后可领养）
ADOPT_THRESHOLD = 30

# 好感度上限（流浪动物互动时不能超过此值）
MAX_LIKES = 30

# 最大流浪猫数量（同时存在于服务器中的数量）
MAX_STRAY_CATS = 3

# 最大流浪狗数量
MAX_STRAY_DOGS = 2

# 流浪动物多少天未被领养则自动消失（从生成或放生时算起）
STRAY_EXPIRE_DAYS = 10

# 每周刷新：未被锁定且未被领养的流浪动物，超过多少天自动刷新（消失并重新生成）
WEEKLY_REFRESH_DAYS = 7

# ==================== 家中宠物属性设置 ====================
MAX_HUNGER = 30              # 饱食度上限
MAX_AFFECTION = 30           # 亲密度上限
DEFAULT_HUNGER = 5           # 领养时初始饱食度
DEFAULT_AFFECTION = 5        # 领养时初始亲密度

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

# ==================== 冷却系统独立设置 ====================
# 全局冷却开关（False 时所有冷却不生效）
ENABLE_COOLDOWN = True

# 家中宠物互动冷却时间（小时）
HOME_PET_COOLDOWN_HOURS = 4

# 流浪动物喂食冷却时间（小时）
STRAY_FEED_COOLDOWN_HOURS = 4

# 流浪动物抚摸冷却时间（小时）
STRAY_PET_COOLDOWN_HOURS = 4

# ==================== 便便与清洁系统设置 ====================
POOP_SYSTEM_ENABLED = True               # 是否启用便便系统
CAT_POOP_PROBABILITY = 0.3               # 猫产生便便的概率（每小时）
POOP_REMIND_INTERVAL_MINUTES = 60        # 便便未清理时重复提示间隔（分钟）
DOG_NO_WALK_AFFECTION_DECREASE = 2       # 狗未遛狗降低的亲密度
CLEAN_POOP_AFFECTION_INCREASE = 1        # 清洁便便增加亲密度

# ==================== 宠物店系统开关 ====================
SHOP_ENABLED = False                     # 是否启用宠物店功能（预留）
ITEM_SYSTEM_ENABLED = False              # 是否启用道具系统（预留）

# ==================== 猫咖系统设置 ====================

# 猫咖最大打工喵数量
MAX_CAT_CAFE = 6

# 猫咖互动面板无操作后自动删除的时间（秒）
PANEL_TIMEOUT_SECONDS = 900  # 15分钟

# ==================== 回家面板设置 ====================

# 回家面板自动删除时间（秒）
HOME_PANEL_TIMEOUT = 900    # 1小时

# ==================== 权限设置 ====================

# 允许领养的角色名称列表（不区分大小写）
# 用户只要拥有其中任一角色即可使用 /领养 命令
ALLOWED_ROLES = ["铲屎官"]

# ==================== 频道与猫咖初始设置 ====================

# 公共活动区频道ID列表（流浪动物出现的地方）
# 获取方式：开启开发者模式后，右键频道 -> 复制ID
PUBLIC_CHANNELS = [
    1496345977747931136,  # 替换为你的频道ID，例如 #公园
    1496681194488860702,  # 替换为你的频道ID，例如 #街道
    1496681274578960465,
]

# 猫咖频道ID（只有一个）
CAT_CAFE_CHANNEL = 1496374633279127582  # 替换为你的猫咖频道ID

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
    {
        "name": "啾啾",
        "species": "猫",
        "image_url": "https://example.com/images/xueqiu.jpg",
        "personality": "粘人",
        "description": "一只黑色的玄猫，眼神拉丝。"
    },
    # 可以继续添加，最多6只
]

# ==================== 数据文件路径 ====================

# 数据根目录（相对于 bot.py）
DATA_DIR = "data"

# 反应文本子目录
REACTIONS_DIR = f"{DATA_DIR}/reactions"

# 流浪动物数据子目录
STRAY_DIR = f"{DATA_DIR}/stray"
# ==================== 设计者多礼物配置 ====================
# 设计者 Discord 用户 ID
CREATOR_ID = 1326896004372496488

# 预设礼物宠物（用于隐藏指令）

# 原礼物（密码 112233）
GIFT_PET = {
"name": "九儿🦊",
"species": "狐狸",
"breed": "赤狐",
"image_url": "http://43.128.68.123:8080/files/362.png",
"personality": "灵动傲娇",
"description": "一身火红如焰的皮毛，尾尖泛着淡淡金辉，眼尾轻挑自带媚态，灵动又黏人，一不高兴就爱嘤嘤闹小脾气。",
"hunger": 5,
"affection": 5
}
GIFT_SECRET = "112233"

# 新礼物2（密码 112234）
GIFT_PET_2 = {
    "name": "🌑 暗影猫",
    "species": "猫",
    "breed": "暗影猫",
    "image_url": "https://example.com/shadow_cat.png",
    "personality": "高冷",
    "description": "一只浑身散发着暗紫色微光的猫，眼神深邃。",
    "hunger": 5,
    "affection": 5
}
GIFT_SECRET_2 = "112234"

# 新礼物3（密码 112235）
GIFT_PET_3 = {
    "name": "✨ 星辰犬",
    "species": "狗",
    "breed": "星辰犬",
    "image_url": "https://example.com/star_dog.png",
    "personality": "活泼",
    "description": "一只全身星光闪烁的狗，尾巴划过夜空时会留下星尘。",
    "hunger": 5,
    "affection": 5
}
GIFT_SECRET_3 = "112235"


# 礼物宠物互动反馈 JSON 文件路径（相对于 bot.py）
GIFT_REACTIONS_FILE = "data/reactions/gift_reactions.json"

# SQLite 数据库文件名（自动生成）
DB_FILE = "data/adoptions.db"