"""
Discord 宠物领养与猫咖互动机器人 - 最终完整版
功能：流浪动物系统、家中宠物（6互动+后空翻天赋）、猫咖、回家、便便、赠送、多礼物、公共领养、删除指定流浪动物等
"""

import discord
from discord.ext import commands, tasks
from discord import app_commands
import random
import json
import sqlite3
from datetime import datetime, timedelta
import asyncio
import os
import re

# ------------------- 导入配置 -------------------
try:
    import config
except ImportError:
    print("错误：找不到 config.py，请创建配置文件")
    exit(1)

# ------------------- 读取配置 -------------------
TOKEN = os.getenv('DISCORD_BOT_TOKEN', config.TOKEN)
GUILD_ID = config.GUILD_ID
SYSTEM_CHANNEL_ID = config.SYSTEM_CHANNEL_ID
ADOPT_THRESHOLD = config.ADOPT_THRESHOLD
MAX_LIKES = getattr(config, "MAX_LIKES", 10)
MAX_STRAY_CATS = config.MAX_STRAY_CATS
MAX_STRAY_DOGS = config.MAX_STRAY_DOGS
MAX_CAT_CAFE = config.MAX_CAT_CAFE
HUNGER_DECAY_DAYS = config.HUNGER_DECAY_DAYS
AFFECTION_DECAY_PER_DAY = config.AFFECTION_DECAY_PER_DAY
WALK_EVENT_CHANCE = config.WALK_EVENT_CHANCE
ROAM_INTERVAL_HOURS = config.ROAM_INTERVAL_HOURS
ROAM_DURATION_HOURS = config.ROAM_DURATION_HOURS
STRAY_EXPIRE_DAYS = config.STRAY_EXPIRE_DAYS
PANEL_TIMEOUT_SECONDS = config.PANEL_TIMEOUT_SECONDS
ALLOWED_ROLES = config.ALLOWED_ROLES
DATA_DIR = config.DATA_DIR
REACTIONS_DIR = config.REACTIONS_DIR
STRAY_DIR = config.STRAY_DIR
DB_FILE = config.DB_FILE
PUBLIC_CHANNELS = config.PUBLIC_CHANNELS
CAT_CAFE_CHANNEL = config.CAT_CAFE_CHANNEL
CAT_CAFE_ANIMALS = config.CAT_CAFE_ANIMALS
WEEKLY_REFRESH_DAYS = getattr(config, "WEEKLY_REFRESH_DAYS", 7)
HOME_PANEL_TIMEOUT = getattr(config, "HOME_PANEL_TIMEOUT", 3600)

# 冷却系统独立配置
ENABLE_COOLDOWN = getattr(config, "ENABLE_COOLDOWN", True)
HOME_PET_COOLDOWN_HOURS = getattr(config, "HOME_PET_COOLDOWN_HOURS", 4)
STRAY_FEED_COOLDOWN_HOURS = getattr(config, "STRAY_FEED_COOLDOWN_HOURS", 4)
STRAY_PET_COOLDOWN_HOURS = getattr(config, "STRAY_PET_COOLDOWN_HOURS", 4)

# 便便系统配置
POOP_SYSTEM_ENABLED = getattr(config, "POOP_SYSTEM_ENABLED", True)
CAT_POOP_PROBABILITY = getattr(config, "CAT_POOP_PROBABILITY", 0.3)
POOP_REMIND_INTERVAL_MINUTES = getattr(config, "POOP_REMIND_INTERVAL_MINUTES", 15)
DOG_NO_WALK_AFFECTION_DECREASE = getattr(config, "DOG_NO_WALK_AFFECTION_DECREASE", 2)
CLEAN_POOP_AFFECTION_INCREASE = getattr(config, "CLEAN_POOP_AFFECTION_INCREASE", 1)

# 宠物店开关
SHOP_ENABLED = getattr(config, "SHOP_ENABLED", False)
ITEM_SYSTEM_ENABLED = getattr(config, "ITEM_SYSTEM_ENABLED", False)

# 礼物系统配置（多礼物）
CREATOR_ID = getattr(config, "CREATOR_ID", None)
GIFT_SECRET = getattr(config, "GIFT_SECRET", "112233")
GIFT_PET = getattr(config, "GIFT_PET", {})
GIFT_SECRET_2 = getattr(config, "GIFT_SECRET_2", "112234")
GIFT_PET_2 = getattr(config, "GIFT_PET_2", {})
GIFT_SECRET_3 = getattr(config, "GIFT_SECRET_3", "112235")
GIFT_PET_3 = getattr(config, "GIFT_PET_3", {})
GIFT_REACTIONS_FILE = getattr(config, "GIFT_REACTIONS_FILE", "data/reactions/gift_reactions.json")

# 家中宠物属性设置
MAX_HUNGER = getattr(config, "MAX_HUNGER", 10)
MAX_AFFECTION = getattr(config, "MAX_AFFECTION", 10)
DEFAULT_HUNGER = getattr(config, "DEFAULT_HUNGER", 5)
DEFAULT_AFFECTION = getattr(config, "DEFAULT_AFFECTION", 5)

# ------------------- 全局变量 -------------------
conn = None
c = None
bot = None
panel_timeout_tasks = {}
home_panel_timeout_tasks = {}
gift_reactions = {}

# ------------------- Bot 实例 -------------------
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ------------------- 数据库初始化 -------------------
def init_db():
    global conn, c
    os.makedirs(os.path.dirname(DB_FILE) if os.path.dirname(DB_FILE) else '.', exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS user_homes (user_id INTEGER PRIMARY KEY, home_channel_id INTEGER NOT NULL)")
    c.execute("""CREATE TABLE IF NOT EXISTS adoptions (
        animal_id TEXT PRIMARY KEY,
        adopter_id INTEGER,
        adopt_time TEXT,
        pet_name TEXT,
        hunger INTEGER DEFAULT 5,
        affection INTEGER DEFAULT 5,
        last_interact TEXT,
        home_message_id INTEGER,
        last_fed TEXT,
        last_pet TEXT,
        last_wash TEXT,
        last_play TEXT,
        last_medicine TEXT,
        last_read TEXT,
        last_backflip TEXT,
        personality TEXT,
        mood TEXT,
        is_stray INTEGER DEFAULT 0,
        species TEXT,
        breed TEXT,
        last_walk TEXT,
        last_walk_date TEXT,
        last_roam TEXT,
        stray_since TEXT,
        zero_date TEXT,
        poop_present INTEGER DEFAULT 0,
        last_poop_time TEXT,
        is_gift_pet INTEGER DEFAULT 0,
        has_backflip INTEGER DEFAULT 0,
        original_data TEXT
    )""")
    c.execute("CREATE TABLE IF NOT EXISTS guild_config (guild_id INTEGER PRIMARY KEY, public_channels TEXT, allowed_roles TEXT, announce_channel INTEGER, cat_cafe_channel INTEGER)")
    c.execute("""CREATE TABLE IF NOT EXISTS stray_animals (
        animal_id TEXT PRIMARY KEY,
        name TEXT,
        species TEXT,
        breed TEXT,
        description TEXT,
        rarity TEXT,
        image_url TEXT,
        current_channel INTEGER,
        message_id INTEGER,
        likes INTEGER DEFAULT 0,
        personality TEXT,
        created_at TIMESTAMP,
        locked_by INTEGER,
        stray_since TIMESTAMP,
        traits TEXT,
        last_feed_by TEXT,
        last_pet_by TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS cat_cafe_animals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        species TEXT,
        image_url TEXT,
        personality TEXT,
        daily_mood TEXT,
        mood_refresh_date TEXT,
        description TEXT,
        added_by INTEGER,
        added_at TIMESTAMP
    )""")
    c.execute("CREATE TABLE IF NOT EXISTS cat_cafe_panels (message_id INTEGER PRIMARY KEY, user_id INTEGER, selected_cat_id INTEGER, expire_at TIMESTAMP)")
    c.execute("CREATE TABLE IF NOT EXISTS home_panels (message_id INTEGER PRIMARY KEY, user_id INTEGER, expire_at TIMESTAMP)")
    c.execute("CREATE TABLE IF NOT EXISTS poop_messages (animal_id TEXT PRIMARY KEY, message_id INTEGER, channel_id INTEGER)")
    c.execute("CREATE TABLE IF NOT EXISTS gift_claims (message_id INTEGER PRIMARY KEY, claimed INTEGER DEFAULT 0)")
    if SHOP_ENABLED or ITEM_SYSTEM_ENABLED:
        c.execute("CREATE TABLE IF NOT EXISTS shop_items (item_id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, description TEXT, price INTEGER, effect_type TEXT, effect_value INTEGER, icon_url TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS user_items (user_id INTEGER, item_id INTEGER, quantity INTEGER, PRIMARY KEY (user_id, item_id))")
        c.execute("CREATE TABLE IF NOT EXISTS shop_pets (pet_id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, species TEXT, breed TEXT, price INTEGER, image_url TEXT, personality TEXT, description TEXT)")
    conn.commit()

    # 升级旧数据库
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN last_backflip TEXT")
    except: pass
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN has_backflip INTEGER DEFAULT 0")
    except: pass
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN last_walk_date TEXT")
    except: pass
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN poop_present INTEGER DEFAULT 0")
    except: pass
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN last_poop_time TEXT")
    except: pass
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN is_gift_pet INTEGER DEFAULT 0")
    except: pass
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN last_walk TEXT")
    except: pass
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN last_pet TEXT")
    except: pass
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN last_wash TEXT")
    except: pass
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN last_play TEXT")
    except: pass
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN last_medicine TEXT")
    except: pass
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN last_read TEXT")
    except: pass
    try:
        c.execute("ALTER TABLE adoptions ADD COLUMN breed TEXT")
    except: pass
    try:
        c.execute("ALTER TABLE stray_animals ADD COLUMN breed TEXT")
    except: pass
    try:
        c.execute("ALTER TABLE stray_animals ADD COLUMN last_feed_by TEXT")
    except: pass
    try:
        c.execute("ALTER TABLE stray_animals ADD COLUMN last_pet_by TEXT")
    except: pass
    conn.commit()

# ------------------- JSON 数据加载 -------------------
def load_json_file(filepath, default=None):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return default if default is not None else {}

def safe_json_loads(data):
    if not data:
        return []
    try:
        return json.loads(data)
    except:
        return []

HOME_REACTIONS = None
CAFE_REACTIONS = None
WALK_EVENTS = None
ROAM_EVENTS = None
STRAY_REACTIONS = None
SPECIES_DATA = None
COLORS_DATA = None
TRAITS_DATA = None
PERSONALITIES_LIST = None
DESC_TEMPLATE = None
HOME_PANEL_REACTIONS = None
GIFT_REACTIONS = None

def load_all_data():
    global HOME_REACTIONS, CAFE_REACTIONS, WALK_EVENTS, ROAM_EVENTS, STRAY_REACTIONS
    global SPECIES_DATA, COLORS_DATA, TRAITS_DATA, PERSONALITIES_LIST, DESC_TEMPLATE, HOME_PANEL_REACTIONS, GIFT_REACTIONS
    os.makedirs(REACTIONS_DIR, exist_ok=True)
    os.makedirs(STRAY_DIR, exist_ok=True)
    HOME_REACTIONS = load_json_file(os.path.join(REACTIONS_DIR, "home_pet.json"), {})
    CAFE_REACTIONS = load_json_file(os.path.join(REACTIONS_DIR, "cat_cafe.json"), {})
    WALK_EVENTS = load_json_file(os.path.join(REACTIONS_DIR, "walk_events.json"), [])
    ROAM_EVENTS = load_json_file(os.path.join(REACTIONS_DIR, "roam_events.json"), [])
    STRAY_REACTIONS = load_json_file(os.path.join(STRAY_DIR, "stray_reactions.json"), {})
    
    # 加载猫狗品种（优先使用独立文件，否则从旧 species.json 读取）
    cat_species_file = os.path.join(STRAY_DIR, "cat_species.json")
    if os.path.exists(cat_species_file):
        cat_species = load_json_file(cat_species_file, [])
    else:
        old_species = load_json_file(os.path.join(STRAY_DIR, "species.json"), {})
        cat_species = old_species.get("猫", [])
    
    dog_species_file = os.path.join(STRAY_DIR, "dog_species.json")
    if os.path.exists(dog_species_file):
        dog_species = load_json_file(dog_species_file, [])
    else:
        old_species = load_json_file(os.path.join(STRAY_DIR, "species.json"), {})
        dog_species = old_species.get("狗", [])
    
    global SPECIES_DATA
    SPECIES_DATA = {"猫": cat_species, "狗": dog_species}
    
    COLORS_DATA = load_json_file(os.path.join(STRAY_DIR, "colors.json"), {"猫": [], "狗": []})
    TRAITS_DATA = load_json_file(os.path.join(STRAY_DIR, "traits.json"), {})
    PERSONALITIES_LIST = load_json_file(os.path.join(STRAY_DIR, "personalities.json"), ["活泼", "胆小", "傲娇", "粘人", "高冷", "调皮", "温顺"])
    DESC_TEMPLATE = load_json_file(os.path.join(STRAY_DIR, "descriptions.json"), {})
    HOME_PANEL_REACTIONS = load_json_file(os.path.join(REACTIONS_DIR, "home_panel.json"), {"cat": [], "dog": [], "mixed": []})
    GIFT_REACTIONS = load_json_file(GIFT_REACTIONS_FILE, {})

# ------------------- 特征简化 -------------------
def simplify_trait(trait_text):
    mappings = {
        "耳朵有一道小缺口": "缺耳", "一只耳朵比另一只高": "高低耳", "耳朵里有一撮长毛": "长毛耳",
        "眼睛非常明亮": "亮眼", "一只眼睛比另一只小": "大小眼", "眼睛总是警惕地睁大": "警惕眼",
        "尾巴末端是白色的": "白尾", "尾巴像蛇一样灵活": "灵活尾", "尾巴像浣熊一样有环纹": "环尾",
        "体型偏瘦": "瘦", "肚子圆滚滚的": "圆肚", "身体像羊一样毛茸茸": "毛茸茸",
        "身体像马一样高大": "高大", "腹部是白色的": "白腹", "毛发打结了": "乱毛",
        "毛发蓬松凌乱": "蓬松", "脖子上有个旧项圈": "项圈", "左前爪是白色的": "白爪",
        "脸上有道疤痕": "刀疤", "一只眼睛是蓝色的": "蓝眼", "背上有一条黑色的条纹": "背纹",
        "嘴边有一块黑斑": "黑嘴", "鼻子上有个粉色的斑": "粉鼻"
    }
    if trait_text in mappings:
        return mappings[trait_text]
    clean = re.sub(r'[，,。、]', '', trait_text)
    return clean[:3] if len(clean) > 3 else clean

def get_prominent_trait(traits):
    parts = ["耳朵", "眼睛", "尾巴", "体型", "毛色与特殊标记"]
    selected = random.choice(parts)
    full = traits.get(selected, "可爱")
    return simplify_trait(full)

def generate_random_stray():
    species = random.choice(["猫", "狗"])
    breed_list = SPECIES_DATA.get(species, [])
    if not breed_list:
        breed = {"name": "未知", "rarity": "普通", "image_urls": ["https://example.com/default.jpg"]}
    else:
        breed = random.choice(breed_list)
    
    # 颜色选择（优先建议颜色）
    suggested_colors = breed.get("suggested_colors", [])
    if suggested_colors:
        color = random.choice(suggested_colors)
    else:
        colors = COLORS_DATA.get(species, ["普通"])
        color = random.choice(colors)
    
    personality = random.choice(PERSONALITIES_LIST)
    traits = {}
    for part in ["耳朵", "眼睛", "尾巴", "体型", "毛色与特殊标记"]:
        part_list = TRAITS_DATA.get(part, ["普通特征"])
        traits[part] = random.choice(part_list)
    
    desc_template = DESC_TEMPLATE.get("template", "一只{color}的{species_name}，{ears}，{eyes}，{tail}，{body}，{mark}。它看起来{personality_desc}。")
    personality_desc_map = DESC_TEMPLATE.get("personality_desc", {})
    personality_desc = personality_desc_map.get(personality, "很普通")
    
    description = desc_template.format(
        color=color, species_name=breed["name"],
        ears=traits["耳朵"], eyes=traits["眼睛"],
        tail=traits["尾巴"], body=traits["体型"],
        mark=traits["毛色与特殊标记"],
        personality_desc=personality_desc
    )
    
    prominent = get_prominent_trait(traits)
    pure_name = f"{prominent}{breed['name']}"
    
    # 图片 URL 健壮处理
    img_urls = breed.get("image_urls", [])
    if not img_urls:
        single_url = breed.get("image_url")
        if single_url and single_url.startswith(('http://', 'https://')):
            img_urls = [single_url]
        else:
            img_urls = ["https://example.com/default.jpg"]
    image_url = random.choice(img_urls)
    
    return {
        "species": species,
        "breed_name": breed["name"],
        "rarity": breed["rarity"],
        "image_url": image_url,
        "color": color,
        "personality": personality,
        "traits": traits,
        "description": description,
        "name": pure_name,
        "display_name": f"🐱{pure_name}" if species == "猫" else f"🐕{pure_name}"
    }
    # ------------------- 辅助函数 -------------------
def get_home_channel(user_id):
    c.execute("SELECT home_channel_id FROM user_homes WHERE user_id = ?", (user_id,))
    row = c.fetchone()
    return row[0] if row else None

def set_home_channel(user_id, channel_id):
    c.execute("REPLACE INTO user_homes (user_id, home_channel_id) VALUES (?, ?)", (user_id, channel_id))
    conn.commit()

def get_announce_channel(guild_id):
    c.execute("SELECT announce_channel FROM guild_config WHERE guild_id = ?", (guild_id,))
    row = c.fetchone()
    return row[0] if row else None

def update_pet_stats(animal_id, hunger=None, affection=None, field=None, value=None):
    updates = []
    params = []
    if hunger is not None:
        updates.append("hunger = ?")
        params.append(max(0, min(MAX_HUNGER, hunger)))
    if affection is not None:
        updates.append("affection = ?")
        params.append(max(0, min(MAX_AFFECTION, affection)))
    if field and value is not None:
        updates.append(f"{field} = ?")
        params.append(value)
    if not updates:
        return
    params.append(animal_id)
    c.execute(f"UPDATE adoptions SET {', '.join(updates)}, last_interact = ? WHERE animal_id = ?", (*params, datetime.now().isoformat(), animal_id))
    conn.commit()

def update_mood(animal_id):
    c.execute("SELECT hunger, affection FROM adoptions WHERE animal_id = ?", (animal_id,))
    hunger, aff = c.fetchone()
    happy_threshold_hunger = int(MAX_HUNGER * 0.7)
    happy_threshold_affection = int(MAX_AFFECTION * 0.7)
    sad_threshold_hunger = int(MAX_HUNGER * 0.3)
    sad_threshold_affection = int(MAX_AFFECTION * 0.3)

    if hunger >= happy_threshold_hunger and aff >= happy_threshold_affection:
        mood = "开心"
    elif hunger <= sad_threshold_hunger or aff <= sad_threshold_affection:
        mood = "难过"
    elif hunger == 0 or aff == 0:
        mood = "生气"
    else:
        mood = "普通"
    c.execute("UPDATE adoptions SET mood = ? WHERE animal_id = ?", (mood, animal_id))
    conn.commit()
    return mood

def get_home_reaction_text(action_type, personality, mood, pet_name, is_gift=False):
    reactions = GIFT_REACTIONS if is_gift else HOME_REACTIONS
    try:
        pool = reactions[action_type][personality][mood]
    except:
        pool = ["{pet}感受到了你的关爱。"]
    return random.choice(pool).format(pet=pet_name)

def register_adoption(animal_id, adopter_id, pet_name, home_message_id, species, breed, personality, original_data, is_gift=0, has_backflip=0):
    now = datetime.now().isoformat()
    c.execute("""INSERT INTO adoptions 
        (animal_id, adopter_id, adopt_time, pet_name, hunger, affection, home_message_id, last_fed, personality, mood, is_stray, species, breed, original_data, is_gift_pet, has_backflip)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (animal_id, adopter_id, now, pet_name, DEFAULT_HUNGER, DEFAULT_AFFECTION, home_message_id, now, personality, "普通", 0, species, breed, json.dumps(original_data), is_gift, has_backflip))
    conn.commit()

async def update_home_message(animal_id):
    row = c.execute("SELECT pet_name, hunger, affection, species, breed, mood, home_message_id, has_backflip FROM adoptions WHERE animal_id = ?", (animal_id,)).fetchone()
    if not row: return
    pet_name, hunger, aff, species, breed, mood, home_msg_id, has_backflip = row
    home_row = c.execute("SELECT home_channel_id FROM user_homes WHERE user_id = (SELECT adopter_id FROM adoptions WHERE animal_id = ?)", (animal_id,)).fetchone()
    if not home_row: return
    home_channel = bot.get_channel(home_row[0])
    if not home_channel: return
    try:
        msg = await home_channel.fetch_message(home_msg_id)
        embed = msg.embeds[0]
        hunger_bar = '🍗' * int(round(hunger / MAX_HUNGER * 10)) + '🍽️' * (10 - int(round(hunger / MAX_HUNGER * 10)))
        affection_bar = '❤️' * int(round(aff / MAX_AFFECTION * 10)) + '🖤' * (10 - int(round(aff / MAX_AFFECTION * 10)))
        skill_text = "✨ 特殊技能：后空翻 ✨" if has_backflip else ""
        embed.description = f"种类：{species}\n品种：{breed}\n性格：{c.execute('SELECT personality FROM adoptions WHERE animal_id=?', (animal_id,)).fetchone()[0]}\n🍖 饱食度：{hunger_bar} ({hunger}/{MAX_HUNGER})\n💖 亲密度：{affection_bar} ({aff}/{MAX_AFFECTION})\n😊 心情：{mood}\n{skill_text}"
        await msg.edit(embed=embed)
    except: pass

# ------------------- 便便系统函数 -------------------
async def create_poop_message(animal_id, pet_name, channel_id):
    channel = bot.get_channel(channel_id)
    if not channel:
        return
    embed = discord.Embed(
        title="💩 需要清理",
        description=f"{pet_name} 在地上留下了一坨便便！快使用 `/清洁` 清理吧。",
        color=0x8B4513
    )
    view = PoopCleanView(animal_id, pet_name)
    msg = await channel.send(embed=embed, view=view)
    c.execute("REPLACE INTO poop_messages (animal_id, message_id, channel_id) VALUES (?, ?, ?)", (animal_id, msg.id, channel_id))
    conn.commit()

async def delete_poop_message(animal_id):
    row = c.execute("SELECT message_id, channel_id FROM poop_messages WHERE animal_id = ?", (animal_id,)).fetchone()
    if row:
        msg_id, ch_id = row
        ch = bot.get_channel(ch_id)
        if ch:
            try:
                msg = await ch.fetch_message(msg_id)
                await msg.delete()
            except: pass
        c.execute("DELETE FROM poop_messages WHERE animal_id = ?", (animal_id,))
        conn.commit()

class PoopCleanView(discord.ui.View):
    def __init__(self, animal_id, pet_name):
        super().__init__(timeout=None)
        self.animal_id = animal_id
        self.pet_name = pet_name
    @discord.ui.button(label="🧹 清理", style=discord.ButtonStyle.success)
    async def clean(self, interaction, button):
        owner_id = c.execute("SELECT adopter_id FROM adoptions WHERE animal_id = ?", (self.animal_id,)).fetchone()[0]
        if interaction.user.id != owner_id:
            await interaction.response.send_message("这不是你的宠物，不能清理。", ephemeral=True)
            return
        c.execute("UPDATE adoptions SET poop_present = 0 WHERE animal_id = ?", (self.animal_id,))
        c.execute("UPDATE adoptions SET affection = affection + ? WHERE animal_id = ?", (CLEAN_POOP_AFFECTION_INCREASE, self.animal_id))
        conn.commit()
        await delete_poop_message(self.animal_id)
        await interaction.response.send_message(f"你清理了 {self.pet_name} 的便便，亲密度 +{CLEAN_POOP_AFFECTION_INCREASE}！", ephemeral=False)
        await update_home_message(self.animal_id)

# ------------------- 流浪动物生成与移动 -------------------
async def spawn_single_stray(animal_info, guild_id, stray_since=None):
    c.execute("SELECT public_channels FROM guild_config WHERE guild_id = ?", (guild_id,))
    row = c.fetchone()
    if not row:
        return
    public_channels = safe_json_loads(row[0])
    if not public_channels:
        return
    c.execute("SELECT cat_cafe_channel FROM guild_config WHERE guild_id = ?", (guild_id,))
    cafe_row = c.fetchone()
    cat_cafe_channel = cafe_row[0] if cafe_row else None
    available = [ch for ch in public_channels if ch != cat_cafe_channel]
    if not available:
        return
    channel_id = random.choice(available)
    channel = bot.get_channel(channel_id)
    if not channel:
        return
    animal_id = f"{animal_info['species']}_{animal_info['breed_name']}_{datetime.now().timestamp()}_{random.randint(1000,9999)}"
    embed = discord.Embed(
        title=f"✨ 一只{animal_info['species']}出现在了{channel.mention}！",
        description=f"**{animal_info['display_name']}**\n品种：{animal_info['breed_name']}\n{animal_info['description']}\n性格：{animal_info['personality']}\n💫 稀有度：{animal_info['rarity']}",
        color=0xE67E22
    )
    embed.set_image(url=animal_info['image_url'])
    embed.set_footer(text=f"好感度: 0/{MAX_LIKES} | 使用 /领养 <名字> 领养（需好感度达标且设置家）")
    msg = await channel.send(embed=embed)
    now_str = datetime.now().isoformat()
    if stray_since is None: stray_since = now_str
    c.execute("""INSERT INTO stray_animals 
        (animal_id, name, species, breed, description, rarity, image_url, current_channel, message_id, likes, personality, created_at, stray_since, traits)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (animal_id, animal_info['name'], animal_info['species'], animal_info['breed_name'], animal_info['description'], animal_info['rarity'], animal_info['image_url'],
         channel_id, msg.id, 0, animal_info['personality'], now_str, stray_since, json.dumps(animal_info.get('traits', {}))))
    conn.commit()

async def move_stray():
    strays = c.execute("SELECT animal_id, name, current_channel, message_id FROM stray_animals WHERE locked_by IS NULL").fetchall()
    if not strays: return
    animal_id, name, cur_channel_id, old_msg_id = random.choice(strays)
    c.execute("SELECT public_channels, cat_cafe_channel FROM guild_config")
    row = c.fetchone()
    if not row:
        return
    public_channels = safe_json_loads(row[0])
    cat_cafe = row[1] if row[1] else None
    available = [ch for ch in public_channels if ch != cat_cafe and ch != cur_channel_id]
    if not available:
        return
    new_channel_id = random.choice(available)
    new_channel = bot.get_channel(new_channel_id)
    if not new_channel: return
    stray = c.execute("SELECT name, species, breed, description, rarity, image_url, likes, personality, traits FROM stray_animals WHERE animal_id = ?", (animal_id,)).fetchone()
    if not stray: return
    name, species, breed, desc, rarity, img_url, likes, personality, traits_json = stray
    embed = discord.Embed(
        title=f"✨ 一只{species}出现在了{new_channel.mention}！",
        description=f"**{name}**\n品种：{breed}\n{desc}\n性格：{personality}\n💫 稀有度：{rarity}",
        color=0xE67E22
    )
    embed.set_image(url=img_url)
    embed.set_footer(text=f"好感度: {likes}/{MAX_LIKES} | 使用 /领养 <名字> 领养（需好感度达标且设置家）")
    new_msg = await new_channel.send(embed=embed)
    old_channel = bot.get_channel(cur_channel_id)
    if old_channel:
        try:
            old_msg = await old_channel.fetch_message(old_msg_id)
            await old_msg.delete()
        except: pass
    c.execute("UPDATE stray_animals SET current_channel = ?, message_id = ? WHERE animal_id = ?", (new_channel_id, new_msg.id, animal_id))
    conn.commit()

    if old_channel and old_channel.guild:
        announce_id = get_announce_channel(old_channel.guild.id)
        if announce_id:
            ann_ch = bot.get_channel(announce_id)
            if ann_ch:
                await ann_ch.send(f"📢 一只流浪{species}出现在{new_channel.mention}。")

async def ensure_initial_stray_count(guild_id):
    cat_count = c.execute("SELECT COUNT(*) FROM stray_animals WHERE species = '猫'").fetchone()[0]
    dog_count = c.execute("SELECT COUNT(*) FROM stray_animals WHERE species = '狗'").fetchone()[0]
    need_cat = max(0, MAX_STRAY_CATS - cat_count)
    need_dog = max(0, MAX_STRAY_DOGS - dog_count)
    for _ in range(need_cat):
        info = generate_random_stray()
        info['species'] = "猫"
        await spawn_single_stray(info, guild_id)
    for _ in range(need_dog):
        info = generate_random_stray()
        info['species'] = "狗"
        await spawn_single_stray(info, guild_id)

async def cleanup_all_strays(guild_id):
    rows = c.execute("SELECT message_id, current_channel FROM stray_animals").fetchall()
    for msg_id, ch_id in rows:
        ch = bot.get_channel(ch_id)
        if ch:
            try:
                msg = await ch.fetch_message(msg_id)
                await msg.delete()
            except: pass
    c.execute("DELETE FROM stray_animals")
    conn.commit()

async def refresh_all_strays(guild_id):
    await cleanup_all_strays(guild_id)
    await ensure_initial_stray_count(guild_id)

# ------------------- 猫咖 -------------------
async def refresh_cat_moods():
    ids = c.execute("SELECT id FROM cat_cafe_animals").fetchall()
    if not ids: return
    total = len(ids)
    moods = [random.choice(["能量满满", "牛马精神", "爱答不理"]) for _ in range(total)]
    if moods.count("爱答不理") > 2:
        for i in range(total):
            if moods[i] == "爱答不理" and moods.count("爱答不理") > 2:
                moods[i] = "牛马精神"
    if "能量满满" not in moods:
        for i in range(total):
            if moods[i] != "爱答不理":
                moods[i] = "能量满满"
                break
    today = datetime.now().date().isoformat()
    for i, (cat_id,) in enumerate(ids):
        c.execute("UPDATE cat_cafe_animals SET daily_mood = ?, mood_refresh_date = ? WHERE id = ?", (moods[i], today, cat_id))
    conn.commit()

async def schedule_panel_deletion(message_id, channel, task_dict, table):
    await asyncio.sleep(PANEL_TIMEOUT_SECONDS)
    try:
        msg = await channel.fetch_message(message_id)
        await msg.delete()
    except: pass
    c.execute(f"DELETE FROM {table} WHERE message_id = ?", (message_id,))
    conn.commit()
    if message_id in task_dict:
        del task_dict[message_id]

def reset_panel_timeout(message_id, channel, task_dict, table):
    if message_id in task_dict:
        task_dict[message_id].cancel()
    task = asyncio.create_task(schedule_panel_deletion(message_id, channel, task_dict, table))
    task_dict[message_id] = task
    expire = datetime.utcnow() + timedelta(seconds=PANEL_TIMEOUT_SECONDS)
    c.execute(f"UPDATE {table} SET expire_at = ? WHERE message_id = ?", (expire.isoformat(), message_id))
    conn.commit()

def build_cat_cafe_text(cat_id, user_name):
    row = c.execute("SELECT name, species, personality, daily_mood, description FROM cat_cafe_animals WHERE id = ?", (cat_id,)).fetchone()
    if not row: return "猫咖暂时没有打工喵"
    name, species, personality, mood, desc = row
    emoji = {"能量满满":"⚡","牛马精神":"😐","爱答不理":"💢"}.get(mood,"😐")
    return f"**【{user_name} 与 {name} 的互动】**\n{name} 是一只{personality}的{species}，{desc}。\n它现在的状态：{emoji} {mood}\n点击下方按钮互动！面板15分钟无操作自动消失。"

def build_home_panel_text(user_name, pets):
    if not pets:
        return "你还没有领养任何宠物。"
    text = f"**【{user_name} 的家】**\n"
    for pet_name, species, breed, hunger, aff, mood, has_backflip in pets:
        emoji = "🐱" if species == "猫" else "🐕"
        mood_emoji = {"开心":"😊","普通":"😐","难过":"😢","生气":"😠"}.get(mood,"😐")
        skill = "✨" if has_backflip else ""
        text += f"{emoji} **{pet_name}**（{breed}）{mood_emoji}{skill} | 饱食度 {hunger}/{MAX_HUNGER} 亲密度 {aff}/{MAX_AFFECTION}\n"
    text += "\n点击下方按钮与宠物互动吧！面板1小时后自动消失。"
    return text

async def schedule_home_panel_deletion(message_id, channel):
    await asyncio.sleep(HOME_PANEL_TIMEOUT)
    try:
        msg = await channel.fetch_message(message_id)
        await msg.delete()
    except: pass
    c.execute("DELETE FROM home_panels WHERE message_id = ?", (message_id,))
    conn.commit()
    if message_id in home_panel_timeout_tasks:
        del home_panel_timeout_tasks[message_id]

def reset_home_panel_timeout(message_id, channel):
    if message_id in home_panel_timeout_tasks:
        home_panel_timeout_tasks[message_id].cancel()
    task = asyncio.create_task(schedule_home_panel_deletion(message_id, channel))
    home_panel_timeout_tasks[message_id] = task
    expire = datetime.utcnow() + timedelta(seconds=HOME_PANEL_TIMEOUT)
    c.execute("UPDATE home_panels SET expire_at = ? WHERE message_id = ?", (expire.isoformat(), message_id))
    conn.commit()

# ------------------- 视图类 -------------------
class CatCafePanelView(discord.ui.View):
    def __init__(self, user_id, cat_id, message_id):
        super().__init__(timeout=None)
        self.user_id = user_id
        self.cat_id = cat_id
        self.message_id = message_id
    async def interaction_check(self, interaction):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("这是别人的面板", ephemeral=True)
            return False
        return True
    async def _handle(self, interaction, action):
        reset_panel_timeout(self.message_id, interaction.channel, panel_timeout_tasks, "cat_cafe_panels")
        mood, cat_name = c.execute("SELECT daily_mood, name FROM cat_cafe_animals WHERE id = ?", (self.cat_id,)).fetchone()
        if mood == "爱答不理":
            await interaction.response.send_message(random.choice([f"{cat_name} 不想理你", f"{cat_name} 走开了"]), ephemeral=True)
            return
        texts = CAFE_REACTIONS.get(mood, {}).get(action, ["{cat} 没什么反应"])
        await interaction.response.send_message(random.choice(texts).format(cat=cat_name), ephemeral=True)
    @discord.ui.button(label="🤗 贴贴", style=discord.ButtonStyle.primary)
    async def cuddle(self, i, b): await self._handle(i, "cuddle")
    @discord.ui.button(label="🍖 喂食", style=discord.ButtonStyle.success)
    async def feed(self, i, b): await self._handle(i, "feed")
    @discord.ui.button(label="🎣 逗猫棒", style=discord.ButtonStyle.secondary)
    async def play(self, i, b): await self._handle(i, "play")
    @discord.ui.button(label="📸 拍照", style=discord.ButtonStyle.secondary)
    async def photo(self, i, b): await self._handle(i, "photo")
    @discord.ui.button(label="💬 聊天", style=discord.ButtonStyle.secondary)
    async def talk(self, i, b): await self._handle(i, "talk")
    @discord.ui.button(label="🎴 翻牌子", style=discord.ButtonStyle.secondary)
    async def random_cat(self, i, b):
        other = c.execute("SELECT id, name FROM cat_cafe_animals WHERE id != ?", (self.cat_id,)).fetchall()
        if not other:
            await i.response.send_message("没有其他猫了", ephemeral=True)
            return
        new_id, new_name = random.choice(other)
        c.execute("UPDATE cat_cafe_panels SET selected_cat_id = ? WHERE message_id = ?", (new_id, self.message_id))
        conn.commit()
        try:
            msg = await i.channel.fetch_message(self.message_id)
            new_text = build_cat_cafe_text(new_id, i.user.display_name)
            new_view = CatCafePanelView(self.user_id, new_id, self.message_id)
            await msg.edit(content=new_text, view=new_view)
            reset_panel_timeout(self.message_id, i.channel, panel_timeout_tasks, "cat_cafe_panels")
            await i.response.send_message(f"翻牌子翻到了 {new_name}", ephemeral=True)
        except:
            await i.response.send_message("换猫失败", ephemeral=True)

class HomePetView(discord.ui.View):
    def __init__(self, animal_id, pet_name, hunger, affection, owner_id, is_gift=False, has_backflip=False):
        super().__init__(timeout=None)
        self.animal_id = animal_id
        self.pet_name = pet_name
        self.hunger = hunger
        self.affection = affection
        self.owner_id = owner_id
        self.is_gift = is_gift
        self.has_backflip = has_backflip
    async def check_cooldown(self, interaction, action_field):
        if not ENABLE_COOLDOWN:
            return True
        row = c.execute(f"SELECT {action_field} FROM adoptions WHERE animal_id = ?", (self.animal_id,)).fetchone()
        last_time = row[0]
        if last_time:
            last = datetime.fromisoformat(last_time)
            if datetime.now() - last < timedelta(hours=HOME_PET_COOLDOWN_HOURS):
                remain = HOME_PET_COOLDOWN_HOURS - ((datetime.now() - last).seconds / 3600)
                await interaction.response.send_message(f"{self.pet_name} 现在不想玩这个，请 {remain:.1f} 小时后再试。", ephemeral=True)
                return False
        return True
    async def update_stats(self, interaction, dh, da, action_field, action_type):
        # 允许任何人互动，不再检查主人
        if not await self.check_cooldown(interaction, action_field):
            return
        new_h = max(0, min(MAX_HUNGER, self.hunger + dh))
        new_a = max(0, min(MAX_AFFECTION, self.affection + da))
        now_str = datetime.now().isoformat()
        update_pet_stats(self.animal_id, hunger=new_h, affection=new_a, field=action_field, value=now_str)
        if new_h > 0 and new_a > 0:
            c.execute("UPDATE adoptions SET zero_date = NULL WHERE animal_id = ?", (self.animal_id,))
            conn.commit()
        new_mood = update_mood(self.animal_id)
        self.hunger, self.affection = new_h, new_a
        personality = c.execute("SELECT personality FROM adoptions WHERE animal_id = ?", (self.animal_id,)).fetchone()[0]
        text = get_home_reaction_text(action_type, personality, new_mood, self.pet_name, self.is_gift)
        await update_home_message(self.animal_id)
        await interaction.response.send_message(text, ephemeral=True)
        if action_type == "feed":
            c.execute("UPDATE adoptions SET last_fed = ? WHERE animal_id = ?", (now_str, self.animal_id))
            conn.commit()
    @discord.ui.button(label="🍖 喂食", style=discord.ButtonStyle.primary)
    async def feed(self, i, b): await self.update_stats(i, +2, +1, "last_fed", "feed")
    @discord.ui.button(label="✨ 抚摸", style=discord.ButtonStyle.secondary)
    async def pet(self, i, b): await self.update_stats(i, 0, +2, "last_pet", "pet")
    @discord.ui.button(label="🚿 洗澡", style=discord.ButtonStyle.secondary)
    async def wash(self, i, b): await self.update_stats(i, 0, +1, "last_wash", "wash")
    @discord.ui.button(label="🎾 玩耍", style=discord.ButtonStyle.secondary)
    async def play(self, i, b): await self.update_stats(i, -1, +3, "last_play", "play")
    @discord.ui.button(label="💊 喂药", style=discord.ButtonStyle.danger)
    async def medicine(self, i, b): await self.update_stats(i, -2, +1, "last_medicine", "medicine")
    @discord.ui.button(label="📖 读书", style=discord.ButtonStyle.secondary)
    async def read(self, i, b): await self.update_stats(i, 0, +1, "last_read", "read")
    # 后空翻按钮（仅当宠物拥有此技能时显示）
    @discord.ui.button(label="🤸 后空翻", style=discord.ButtonStyle.success)
    async def backflip(self, interaction, button):
        if not self.has_backflip:
            # 隐藏按钮（理论上不应出现，但以防万一）
            await interaction.response.send_message("这只宠物不会后空翻。", ephemeral=True)
            return
        # 检查冷却（可选，使用单独的 last_backflip 字段）
        if ENABLE_COOLDOWN:
            row = c.execute("SELECT last_backflip FROM adoptions WHERE animal_id = ?", (self.animal_id,)).fetchone()
            last_time = row[0]
            if last_time:
                last = datetime.fromisoformat(last_time)
                if datetime.now() - last < timedelta(hours=HOME_PET_COOLDOWN_HOURS):
                    remain = HOME_PET_COOLDOWN_HOURS - ((datetime.now() - last).seconds / 3600)
                    await interaction.response.send_message(f"{self.pet_name} 现在不想翻跟头，请 {remain:.1f} 小时后再试。", ephemeral=True)
                    return
        # 更新冷却
        now_str = datetime.now().isoformat()
        c.execute("UPDATE adoptions SET last_backflip = ? WHERE animal_id = ?", (now_str, self.animal_id))
        conn.commit()
        # 随机成功率或纯娱乐
        success_messages = [
            f"{self.pet_name} 来了一个漂亮的后空翻！",
            f"{self.pet_name} 腾空而起，完美后空翻！",
            f"哇！{self.pet_name}表演了一个惊艳的后空翻！"
        ]
        await interaction.response.send_message(random.choice(success_messages), ephemeral=True)

class StrayView(discord.ui.View):
    def __init__(self, animal_id, message_id, current_likes):
        super().__init__(timeout=None)
        self.animal_id = animal_id
        self.message_id = message_id
        self.current_likes = current_likes
    async def update_likes(self, interaction, amount, action):
        user_id = interaction.user.id
        if ENABLE_COOLDOWN:
            if action == "feed":
                last_feed_by = c.execute("SELECT last_feed_by FROM stray_animals WHERE animal_id = ?", (self.animal_id,)).fetchone()[0]
                last_feed_dict = json.loads(last_feed_by) if last_feed_by else {}
                last_time = last_feed_dict.get(str(user_id))
                if last_time:
                    last = datetime.fromisoformat(last_time)
                    if datetime.now() - last < timedelta(hours=STRAY_FEED_COOLDOWN_HOURS):
                        remain = STRAY_FEED_COOLDOWN_HOURS - ((datetime.now() - last).seconds / 3600)
                        await interaction.response.send_message(f"你今天已经喂过这只动物了，请 {remain:.1f} 小时后再试。", ephemeral=True)
                        return
            elif action == "pet":
                last_pet_by = c.execute("SELECT last_pet_by FROM stray_animals WHERE animal_id = ?", (self.animal_id,)).fetchone()[0]
                last_pet_dict = json.loads(last_pet_by) if last_pet_by else {}
                last_time = last_pet_dict.get(str(user_id))
                if last_time:
                    last = datetime.fromisoformat(last_time)
                    if datetime.now() - last < timedelta(hours=STRAY_PET_COOLDOWN_HOURS):
                        remain = STRAY_PET_COOLDOWN_HOURS - ((datetime.now() - last).seconds / 3600)
                        await interaction.response.send_message(f"你今天已经抚摸过这只动物了，请 {remain:.1f} 小时后再试。", ephemeral=True)
                        return
        row = c.execute("SELECT likes FROM stray_animals WHERE animal_id = ?", (self.animal_id,)).fetchone()
        if not row:
            await interaction.response.send_message("动物已离开", ephemeral=True)
            return
        new_likes = min(row[0] + amount, MAX_LIKES)
        c.execute("UPDATE stray_animals SET likes = ? WHERE animal_id = ?", (new_likes, self.animal_id))
        if action == "feed":
            last_feed_by = c.execute("SELECT last_feed_by FROM stray_animals WHERE animal_id = ?", (self.animal_id,)).fetchone()[0]
            d = json.loads(last_feed_by) if last_feed_by else {}
            d[str(user_id)] = datetime.now().isoformat()
            c.execute("UPDATE stray_animals SET last_feed_by = ? WHERE animal_id = ?", (json.dumps(d), self.animal_id))
        elif action == "pet":
            last_pet_by = c.execute("SELECT last_pet_by FROM stray_animals WHERE animal_id = ?", (self.animal_id,)).fetchone()[0]
            d = json.loads(last_pet_by) if last_pet_by else {}
            d[str(user_id)] = datetime.now().isoformat()
            c.execute("UPDATE stray_animals SET last_pet_by = ? WHERE animal_id = ?", (json.dumps(d), self.animal_id))
        conn.commit()
        personality, name = c.execute("SELECT personality, name FROM stray_animals WHERE animal_id = ?", (self.animal_id,)).fetchone()
        texts = STRAY_REACTIONS.get(action, {}).get(personality, ["{pet} 没什么反应"])
        await interaction.response.send_message(random.choice(texts).format(pet=name), ephemeral=True)
        embed = interaction.message.embeds[0]
        embed.set_footer(text=f"好感度: {new_likes}/{MAX_LIKES} | 使用 /领养 <名字> 领养")
        await interaction.message.edit(embed=embed, view=self)
    @discord.ui.button(label="🍖 喂食", style=discord.ButtonStyle.primary)
    async def feed(self, i, b): await self.update_likes(i, 2, "feed")
    @discord.ui.button(label="✨ 抚摸", style=discord.ButtonStyle.secondary)
    async def pet(self, i, b): await self.update_likes(i, 1, "pet")

# ------------------- /嘬嘬嘬 下拉菜单视图 -------------------
class StraySelectView(discord.ui.View):
    def __init__(self, user_id, strays, channel):
        super().__init__(timeout=60)
        self.user_id = user_id
        self.strays = strays
        self.channel = channel
        if not strays:
            return
        options = [discord.SelectOption(label=f"{name}（{species}）", value=animal_id) for animal_id, name, species, _, _, _, _ in strays[:25]]
        self.select = discord.ui.Select(placeholder="选择一只流浪动物", options=options)
        self.select.callback = self.select_callback
        self.add_item(self.select)
    async def select_callback(self, interaction):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("这不是你的面板", ephemeral=True)
            return
        selected = self.select.values[0]
        animal_id = selected
        stray = c.execute("SELECT animal_id, name, species, likes, personality, image_url, message_id FROM stray_animals WHERE animal_id = ?", (animal_id,)).fetchone()
        if not stray:
            await interaction.response.send_message("动物信息已失效", ephemeral=True)
            return
        animal_id, name, species, likes, personality, img_url, msg_id = stray
        embed = discord.Embed(title=f"🐾 与 {name} 互动", description=f"种类：{species}\n性格：{personality}\n好感度：{likes}/{MAX_LIKES}", color=0xE67E22)
        embed.set_image(url=img_url)
        view = StrayInteractView(animal_id, name)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=False)
        await interaction.message.delete()
    async def delete_after_delay(self, message, delay):
        await asyncio.sleep(delay)
        try:
            await message.delete()
        except: pass

class StrayInteractView(discord.ui.View):
    def __init__(self, animal_id, pet_name):
        super().__init__(timeout=60)
        self.animal_id = animal_id
        self.pet_name = pet_name
    async def update_likes(self, interaction, amount, action):
        if ENABLE_COOLDOWN:
            pass
        row = c.execute("SELECT likes FROM stray_animals WHERE animal_id = ?", (self.animal_id,)).fetchone()
        if not row:
            await interaction.response.send_message("动物已离开", ephemeral=True)
            return
        new_likes = min(row[0] + amount, MAX_LIKES)
        c.execute("UPDATE stray_animals SET likes = ? WHERE animal_id = ?", (new_likes, self.animal_id))
        conn.commit()
        personality, name = c.execute("SELECT personality, name FROM stray_animals WHERE animal_id = ?", (self.animal_id,)).fetchone()
        texts = STRAY_REACTIONS.get(action, {}).get(personality, ["{pet} 没什么反应"])
        await interaction.response.send_message(random.choice(texts).format(pet=name), ephemeral=True)
    @discord.ui.button(label="🍖 喂食", style=discord.ButtonStyle.primary)
    async def feed(self, i, b): await self.update_likes(i, 2, "feed")
    @discord.ui.button(label="✨ 抚摸", style=discord.ButtonStyle.secondary)
    async def pet(self, i, b): await self.update_likes(i, 1, "pet")

# ------------------- 回家面板视图 -------------------
class HomePanelView(discord.ui.View):
    def __init__(self, user_id, pets):
        super().__init__(timeout=None)
        self.user_id = user_id
        self.pets = pets
    @discord.ui.button(label="🐾 与宠物互动", style=discord.ButtonStyle.primary)
    async def interact(self, interaction, button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("这不是你的面板", ephemeral=True)
            return
        if not self.pets:
            await interaction.response.send_message("没有宠物", ephemeral=True)
            return
        options = [discord.SelectOption(label=f"{name}（{species}）", value=str(idx)) for idx, (name, species, _, _, _, _, _) in enumerate(self.pets)]
        select = discord.ui.Select(placeholder="选择一只宠物", options=options[:25])
        async def select_callback(interaction):
            idx = int(select.values[0])
            pet = self.pets[idx]
            pet_name, species, breed, hunger, aff, mood, animal_id, has_backflip = pet
            is_gift = c.execute("SELECT is_gift_pet FROM adoptions WHERE animal_id = ?", (animal_id,)).fetchone()[0]
            embed = discord.Embed(title=f"与 {pet_name} 互动", description=f"种类：{species}\n品种：{breed}\n饱食度 {hunger}/{MAX_HUNGER}  亲密度 {aff}/{MAX_AFFECTION}\n心情：{mood}", color=0x00FF00)
            view = HomePetInteractView(animal_id, pet_name, hunger, aff, interaction.user.id, is_gift, has_backflip)
            await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        select.callback = select_callback
        view = discord.ui.View()
        view.add_item(select)
        await interaction.response.send_message("选择一只宠物", view=view, ephemeral=True)

class HomePetInteractView(discord.ui.View):
    def __init__(self, animal_id, pet_name, current_hunger, current_affection, owner_id, is_gift=False, has_backflip=False):
        super().__init__(timeout=120)
        self.animal_id = animal_id
        self.pet_name = pet_name
        self.hunger = current_hunger
        self.affection = current_affection
        self.owner_id = owner_id
        self.is_gift = is_gift
        self.has_backflip = has_backflip
    async def check_cooldown(self, interaction, action_field):
        if not ENABLE_COOLDOWN:
            return True
        row = c.execute(f"SELECT {action_field} FROM adoptions WHERE animal_id = ?", (self.animal_id,)).fetchone()
        last_time = row[0]
        if last_time:
            last = datetime.fromisoformat(last_time)
            if datetime.now() - last < timedelta(hours=HOME_PET_COOLDOWN_HOURS):
                remain = HOME_PET_COOLDOWN_HOURS - ((datetime.now() - last).seconds / 3600)
                await interaction.response.send_message(f"{self.pet_name} 现在不想玩这个，请 {remain:.1f} 小时后再试。", ephemeral=True)
                return False
        return True
    async def update_stats(self, interaction, dh, da, action_field, action_type):
        # 允许任何人互动，不检查主人
        if not await self.check_cooldown(interaction, action_field):
            return
        new_h = max(0, min(MAX_HUNGER, self.hunger + dh))
        new_a = max(0, min(MAX_AFFECTION, self.affection + da))
        now_str = datetime.now().isoformat()
        update_pet_stats(self.animal_id, hunger=new_h, affection=new_a, field=action_field, value=now_str)
        if new_h > 0 and new_a > 0:
            c.execute("UPDATE adoptions SET zero_date = NULL WHERE animal_id = ?", (self.animal_id,))
            conn.commit()
        new_mood = update_mood(self.animal_id)
        self.hunger, self.affection = new_h, new_a
        personality = c.execute("SELECT personality FROM adoptions WHERE animal_id = ?", (self.animal_id,)).fetchone()[0]
        text = get_home_reaction_text(action_type, personality, new_mood, self.pet_name, self.is_gift)
        await update_home_message(self.animal_id)
        await interaction.response.send_message(text, ephemeral=True)
        if action_type == "feed":
            c.execute("UPDATE adoptions SET last_fed = ? WHERE animal_id = ?", (now_str, self.animal_id))
            conn.commit()
    @discord.ui.button(label="🍖 喂食", style=discord.ButtonStyle.primary)
    async def feed(self, i, b): await self.update_stats(i, +2, +1, "last_fed", "feed")
    @discord.ui.button(label="✨ 抚摸", style=discord.ButtonStyle.secondary)
    async def pet(self, i, b): await self.update_stats(i, 0, +2, "last_pet", "pet")
    @discord.ui.button(label="🚿 洗澡", style=discord.ButtonStyle.secondary)
    async def wash(self, i, b): await self.update_stats(i, 0, +1, "last_wash", "wash")
    @discord.ui.button(label="🎾 玩耍", style=discord.ButtonStyle.secondary)
    async def play(self, i, b): await self.update_stats(i, -1, +3, "last_play", "play")
    @discord.ui.button(label="💊 喂药", style=discord.ButtonStyle.danger)
    async def medicine(self, i, b): await self.update_stats(i, -2, +1, "last_medicine", "medicine")
    @discord.ui.button(label="📖 读书", style=discord.ButtonStyle.secondary)
    async def read(self, i, b): await self.update_stats(i, 0, +1, "last_read", "read")
    @discord.ui.button(label="🤸 后空翻", style=discord.ButtonStyle.success)
    async def backflip(self, interaction, button):
        if not self.has_backflip:
            await interaction.response.send_message("这只宠物不会后空翻。", ephemeral=True)
            return
        if ENABLE_COOLDOWN:
            row = c.execute("SELECT last_backflip FROM adoptions WHERE animal_id = ?", (self.animal_id,)).fetchone()
            last_time = row[0]
            if last_time:
                last = datetime.fromisoformat(last_time)
                if datetime.now() - last < timedelta(hours=HOME_PET_COOLDOWN_HOURS):
                    remain = HOME_PET_COOLDOWN_HOURS - ((datetime.now() - last).seconds / 3600)
                    await interaction.response.send_message(f"{self.pet_name} 现在不想翻跟头，请 {remain:.1f} 小时后再试。", ephemeral=True)
                    return
        now_str = datetime.now().isoformat()
        c.execute("UPDATE adoptions SET last_backflip = ? WHERE animal_id = ?", (now_str, self.animal_id))
        conn.commit()
        success_messages = [
            f"{self.pet_name} 来了一个漂亮的后空翻！",
            f"{self.pet_name} 腾空而起，完美后空翻！",
            f"哇！{self.pet_name}表演了一个惊艳的后空翻！"
        ]
        await interaction.response.send_message(random.choice(success_messages), ephemeral=True)

# ------------------- 管理员命令组 -------------------
class AdminGroup(app_commands.Group):
    def __init__(self):
        super().__init__(name="admin", description="管理员配置")
        self.default_permissions = discord.Permissions(administrator=True)
    async def interaction_check(self, interaction):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("需要管理员权限", ephemeral=True)
            return False
        return True
    @app_commands.command(name="add_channels", description="批量添加公共活动区")
    async def add_channels(self, i, channels: str):
        ids = [int(c[2:-1]) for c in channels.split() if c.startswith('<#') and c.endswith('>')]
        if not ids:
            await i.response.send_message("请提及频道", ephemeral=True)
            return
        cur = safe_json_loads(c.execute("SELECT public_channels FROM guild_config WHERE guild_id = ?", (i.guild_id,)).fetchone()[0] or "[]")
        added = [cid for cid in ids if cid not in cur]
        if added:
            cur.extend(added)
            c.execute("REPLACE INTO guild_config (guild_id, public_channels) VALUES (?, ?)", (i.guild_id, json.dumps(cur)))
            conn.commit()
            await i.response.send_message(f"已添加 {', '.join(f'<#{cid}>' for cid in added)}", ephemeral=True)
        else:
            await i.response.send_message("无新频道", ephemeral=True)
    @app_commands.command(name="remove_channels", description="批量移除公共活动区")
    async def remove_channels(self, i, channels: str):
        ids = [int(c[2:-1]) for c in channels.split() if c.startswith('<#') and c.endswith('>')]
        if not ids:
            await i.response.send_message("请提及频道", ephemeral=True)
            return
        cur = safe_json_loads(c.execute("SELECT public_channels FROM guild_config WHERE guild_id = ?", (i.guild_id,)).fetchone()[0] or "[]")
        removed = [cid for cid in ids if cid in cur]
        if removed:
            cur = [cid for cid in cur if cid not in removed]
            c.execute("UPDATE guild_config SET public_channels = ? WHERE guild_id = ?", (json.dumps(cur), i.guild_id))
            conn.commit()
            await i.response.send_message(f"已移除 {', '.join(f'<#{cid}>' for cid in removed)}", ephemeral=True)
        else:
            await i.response.send_message("未找到频道", ephemeral=True)
    @app_commands.command(name="set_role", description="设置允许领养的角色")
    async def set_role(self, i, role: discord.Role):
        cur = safe_json_loads(c.execute("SELECT allowed_roles FROM guild_config WHERE guild_id = ?", (i.guild_id,)).fetchone()[0] or "[]")
        if role.id not in cur:
            cur.append(role.id)
            c.execute("REPLACE INTO guild_config (guild_id, allowed_roles) VALUES (?, ?)", (i.guild_id, json.dumps(cur)))
            conn.commit()
            await i.response.send_message(f"已添加 {role.mention}", ephemeral=True)
        else:
            await i.response.send_message("角色已存在", ephemeral=True)
    @app_commands.command(name="set_announce", description="设置公告频道")
    async def set_announce(self, i, channel: discord.TextChannel):
        c.execute("REPLACE INTO guild_config (guild_id, announce_channel) VALUES (?, ?)", (i.guild_id, channel.id))
        conn.commit()
        await i.response.send_message(f"公告频道设置为 {channel.mention}", ephemeral=True)
    @app_commands.command(name="set_cat_cafe", description="设置猫咖频道")
    async def set_cat_cafe(self, i, channel: discord.TextChannel):
        c.execute("UPDATE guild_config SET cat_cafe_channel = ? WHERE guild_id = ?", (channel.id, i.guild_id))
        if c.rowcount == 0:
            c.execute("INSERT INTO guild_config (guild_id, cat_cafe_channel) VALUES (?, ?)", (i.guild_id, channel.id))
        conn.commit()
        await i.response.send_message(f"猫咖频道设置为 {channel.mention}", ephemeral=True)
    @app_commands.command(name="show_config", description="查看配置")
    async def show_config(self, i):
        row = c.execute("SELECT public_channels, allowed_roles, announce_channel, cat_cafe_channel FROM guild_config WHERE guild_id = ?", (i.guild_id,)).fetchone()
        if not row:
            await i.response.send_message("无配置", ephemeral=True)
            return
        pub = safe_json_loads(row[0] or "[]")
        roles = safe_json_loads(row[1] or "[]")
        ann = row[2]
        cafe = row[3]
        embed = discord.Embed(title="服务器配置", color=0x00ff00)
        embed.add_field(name="公共活动区", value="\n".join(f"<#{cid}>" for cid in pub) or "无", inline=False)
        embed.add_field(name="允许领养角色", value="\n".join(f"<@&{rid}>" for rid in roles) or "无", inline=False)
        embed.add_field(name="公告频道", value=f"<#{ann}>" if ann else "未设置", inline=False)
        embed.add_field(name="猫咖频道", value=f"<#{cafe}>" if cafe else "未设置", inline=False)
        await i.response.send_message(embed=embed, ephemeral=True)
    @app_commands.command(name="spawn", description="手动生成一只流浪动物")
    async def manual_spawn(self, i):
        info = generate_random_stray()
        await spawn_single_stray(info, i.guild_id)
        await i.response.send_message(f"已生成 {info['display_name']}", ephemeral=True)
    @app_commands.command(name="cleanup_stray", description="手动清理所有流浪动物")
    async def cleanup_stray(self, i):
        await cleanup_all_strays(i.guild_id)
        await i.response.send_message("已清理所有流浪动物", ephemeral=True)
    @app_commands.command(name="refresh_stray", description="手动刷新流浪动物")
    async def refresh_stray(self, i):
        await refresh_all_strays(i.guild_id)
        await i.response.send_message("已刷新流浪动物", ephemeral=True)
    @app_commands.command(name="remove_stray", description="删除指定名字的一只流浪动物")
    async def remove_stray(self, i, pet_name: str):
        stray = c.execute("SELECT animal_id, name, species, current_channel, message_id, created_at FROM stray_animals WHERE name = ? ORDER BY created_at ASC LIMIT 1", (pet_name,)).fetchone()
        if not stray:
            await i.response.send_message(f"未找到名为 `{pet_name}` 的流浪动物。", ephemeral=True)
            return
        animal_id, name, species, ch_id, msg_id, created_at = stray
        channel = bot.get_channel(ch_id)
        if channel:
            try:
                msg = await channel.fetch_message(msg_id)
                await msg.delete()
            except Exception as e:
                print(f"删除消息失败: {e}")
        c.execute("DELETE FROM stray_animals WHERE animal_id = ?", (animal_id,))
        conn.commit()
        await i.response.send_message(f"已删除流浪动物 **{name}**（{species}）。", ephemeral=True)
    @app_commands.command(name="add_cat_cafe", description="添加打工喵")
    async def add_cat_cafe(self, i, name: str, species: str, image_url: str, personality: str = "普通", description: str = "打工喵"):
        if c.execute("SELECT COUNT(*) FROM cat_cafe_animals").fetchone()[0] >= MAX_CAT_CAFE:
            await i.response.send_message(f"猫咖已满（上限{MAX_CAT_CAFE}）", ephemeral=True)
            return
        if c.execute("SELECT id FROM cat_cafe_animals WHERE name = ?", (name,)).fetchone():
            await i.response.send_message("名字已存在", ephemeral=True)
            return
        species = "猫" if species not in ["猫","狗"] else species
        if personality not in PERSONALITIES_LIST: personality = random.choice(PERSONALITIES_LIST)
        today = datetime.now().date().isoformat()
        c.execute("INSERT INTO cat_cafe_animals (name, species, image_url, personality, daily_mood, mood_refresh_date, description, added_by, added_at) VALUES (?,?,?,?,?,?,?,?,?)",
                  (name, species, image_url, personality, random.choice(["能量满满","牛马精神","爱答不理"]), today, description, i.user.id, datetime.now().isoformat()))
        conn.commit()
        await i.response.send_message(f"已添加 {name}", ephemeral=True)
        await refresh_cat_moods()
    @app_commands.command(name="remove_cat_cafe", description="移除打工喵")
    async def remove_cat_cafe(self, i, name: str):
        if c.execute("DELETE FROM cat_cafe_animals WHERE name = ?", (name,)).rowcount:
            conn.commit()
            await i.response.send_message(f"已移除 {name}", ephemeral=True)
        else:
            await i.response.send_message("未找到", ephemeral=True)
    @app_commands.command(name="list_cat_cafe", description="列出打工喵")
    async def list_cat_cafe(self, i):
        rows = c.execute("SELECT name, species, daily_mood FROM cat_cafe_animals").fetchall()
        if not rows:
            await i.response.send_message("猫咖无打工喵", ephemeral=True)
            return
        msg = "**打工喵列表**\n"
        for name, sp, mood in rows:
            emoji = {"能量满满":"⚡","牛马精神":"😐","爱答不理":"💢"}.get(mood,"😐")
            msg += f"{emoji} {name}（{sp}）{mood}\n"
        await i.response.send_message(msg, ephemeral=True)
    @app_commands.command(name="self_check", description="执行系统自检，验证所有功能是否正常")
    async def self_check(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        results = []
        try:
            c.execute("SELECT 1")
            results.append("✅ 数据库连接: 正常")
        except Exception as e:
            results.append(f"❌ 数据库连接: {e}")
        try:
            required_attrs = ["GUILD_ID", "PUBLIC_CHANNELS", "CAT_CAFE_CHANNEL"]
            missing = [attr for attr in required_attrs if not hasattr(config, attr)]
            if missing:
                results.append(f"⚠️ 配置文件: 缺少 {', '.join(missing)}")
            else:
                results.append("✅ 配置文件: 正常")
        except Exception as e:
            results.append(f"❌ 配置文件: {e}")
        try:
            load_all_data()
            results.append("✅ JSON 数据文件: 加载成功")
        except Exception as e:
            results.append(f"❌ JSON 数据文件: {e}")
        try:
            stray = generate_random_stray()
            if stray and stray.get("name"):
                results.append(f"✅ 随机流浪动物生成: 正常 (示例: {stray['display_name']})")
            else:
                results.append("⚠️ 随机流浪动物生成: 返回数据异常")
        except Exception as e:
            results.append(f"❌ 随机流浪动物生成: {e}")
        try:
            await refresh_cat_moods()
            results.append("✅ 猫咖心情刷新: 正常")
        except Exception as e:
            results.append(f"❌ 猫咖心情刷新: {e}")
        try:
            row = c.execute("SELECT public_channels FROM guild_config WHERE guild_id = ?", (interaction.guild_id,)).fetchone()
            channels = safe_json_loads(row[0]) if row else []
            if channels:
                results.append(f"✅ 公共频道配置: {len(channels)} 个频道")
            else:
                results.append("⚠️ 公共频道配置: 未设置或为空")
        except Exception as e:
            results.append(f"❌ 公共频道配置: {e}")
        try:
            row = c.execute("SELECT cat_cafe_channel FROM guild_config WHERE guild_id = ?", (interaction.guild_id,)).fetchone()
            cafe_ch = row[0] if row else None
            if cafe_ch:
                results.append(f"✅ 猫咖频道: <#{cafe_ch}>")
            else:
                results.append("⚠️ 猫咖频道: 未设置")
        except Exception as e:
            results.append(f"❌ 猫咖频道: {e}")
        try:
            stray_count = c.execute("SELECT COUNT(*) FROM stray_animals").fetchone()[0]
            home_count = c.execute("SELECT COUNT(*) FROM adoptions WHERE is_stray = 0").fetchone()[0]
            cafe_count = c.execute("SELECT COUNT(*) FROM cat_cafe_animals").fetchone()[0]
            results.append(f"📊 统计: 流浪动物 {stray_count} 只, 家中宠物 {home_count} 只, 打工喵 {cafe_count} 只")
        except Exception as e:
            results.append(f"❌ 统计: {e}")
        report = "\n".join(results)
        await interaction.followup.send(f"```\n{report}\n```", ephemeral=True)

# ------------------- 普通用户命令 -------------------
@bot.tree.command(name="我们的小窝", description="设置你家的频道")
async def set_home(interaction, channel: discord.TextChannel):
    perms = channel.permissions_for(interaction.guild.me)
    if not perms.send_messages or not perms.read_messages:
        await interaction.response.send_message("我没有权限", ephemeral=True)
        return
    set_home_channel(interaction.user.id, channel.id)
    await interaction.response.send_message(f"小窝设置为 {channel.mention}", ephemeral=True)

@bot.tree.command(name="领养", description="在公共区域领养流浪动物（必须重命名）")
async def adopt_cmd(interaction, pet_name: str, new_name: str):
    # 检查是否在公共频道
    row = c.execute("SELECT public_channels FROM guild_config WHERE guild_id = ?", (interaction.guild_id,)).fetchone()
    public_channels = safe_json_loads(row[0]) if row else []
    if interaction.channel_id not in public_channels:
        await interaction.response.send_message("领养只能在公共区域（如公园、街道）进行。", ephemeral=True)
        return
    # 检查是否已设置家
    home_id = get_home_channel(interaction.user.id)
    if not home_id:
        await interaction.response.send_message("你还没有设置家频道，请先使用 `/我们的小窝` 设置你的家。", ephemeral=True)
        return
    # 权限检查
    allowed = safe_json_loads(c.execute("SELECT allowed_roles FROM guild_config WHERE guild_id = ?", (interaction.guild_id,)).fetchone()[0] or "[]")
    user_roles = [r.id for r in interaction.user.roles]
    if not any(r in allowed for r in user_roles) and not any(r.name.lower() in [x.lower() for x in ALLOWED_ROLES] for r in interaction.user.roles):
        await interaction.response.send_message("你没有领养权限", ephemeral=True)
        return
    stray = c.execute("SELECT animal_id, name, species, breed, description, rarity, image_url, current_channel, message_id, likes, personality, traits FROM stray_animals WHERE name = ? ORDER BY created_at ASC LIMIT 1", (pet_name,)).fetchone()
    if not stray:
        await interaction.response.send_message(f"没有叫 {pet_name} 的流浪动物", ephemeral=True)
        return
    animal_id, name, species, breed, desc, rarity, img, ch_id, msg_id, likes, personality, traits_json = stray
    if likes < ADOPT_THRESHOLD:
        await interaction.response.send_message(f"好感度不足 {ADOPT_THRESHOLD}", ephemeral=True)
        return
    final_name = new_name if new_name else name
    ch = bot.get_channel(ch_id)
    if ch:
        try:
            msg = await ch.fetch_message(msg_id)
            await msg.delete()
        except: pass
    c.execute("DELETE FROM stray_animals WHERE animal_id = ?", (animal_id,))
    conn.commit()
    home_ch = bot.get_channel(home_id)
    # 随机决定是否拥有后空翻天赋（30%概率）
    has_backflip = 1 if random.random() < 0.3 else 0
    embed = discord.Embed(title=f"🏠 我的宠物：{final_name}", 
                          description=f"种类：{species}\n品种：{breed}\n性格：{personality}\n🍖 饱食度：{DEFAULT_HUNGER}/{MAX_HUNGER}\n💖 亲密度：{DEFAULT_AFFECTION}/{MAX_AFFECTION}" + (f"\n✨ 特殊技能：后空翻 ✨" if has_backflip else ""),
                          color=0x00FF00)
    embed.set_image(url=img)
    view = HomePetView(animal_id, final_name, DEFAULT_HUNGER, DEFAULT_AFFECTION, interaction.user.id, is_gift=False, has_backflip=has_backflip)
    home_msg = await home_ch.send(embed=embed, view=view)
    original = {"name": name, "species": species, "breed": breed, "personality": personality, "image_url": img, "traits": json.loads(traits_json) if traits_json else {}}
    register_adoption(animal_id, interaction.user.id, final_name, home_msg.id, species, breed, personality, original, is_gift=0, has_backflip=has_backflip)
    announce_channel_id = get_announce_channel(interaction.guild_id)
    if announce_channel_id:
        ann_ch = bot.get_channel(announce_channel_id)
        if ann_ch:
            await ann_ch.send(f"🎉 {interaction.user.mention} 在 {interaction.channel.mention} 领养了 {final_name}")
    await interaction.response.send_message(f"成功领养 {final_name}！它已经出现在你的家中。", ephemeral=False)
    await ensure_initial_stray_count(interaction.guild_id)

@bot.tree.command(name="决定就是你了", description="锁定流浪动物")
async def lock_stray(interaction, pet_name: str):
    row = c.execute("SELECT animal_id, locked_by FROM stray_animals WHERE name = ? ORDER BY created_at ASC LIMIT 1", (pet_name,)).fetchone()
    if not row:
        await interaction.response.send_message("未找到", ephemeral=True)
        return
    aid, locked = row
    if locked:
        await interaction.response.send_message("已被锁定", ephemeral=True)
        return
    c.execute("UPDATE stray_animals SET locked_by = ? WHERE animal_id = ?", (interaction.user.id, aid))
    conn.commit()
    await interaction.response.send_message(f"🔒 已锁定 {pet_name}", ephemeral=True)

@bot.tree.command(name="拜拜", description="解锁流浪动物")
async def unlock_stray(interaction, pet_name: str):
    row = c.execute("SELECT animal_id, locked_by FROM stray_animals WHERE name = ? ORDER BY created_at ASC LIMIT 1", (pet_name,)).fetchone()
    if not row:
        await interaction.response.send_message("未找到", ephemeral=True)
        return
    aid, locked = row
    if locked != interaction.user.id:
        await interaction.response.send_message("只能解锁自己锁定的", ephemeral=True)
        return
    c.execute("UPDATE stray_animals SET locked_by = NULL WHERE animal_id = ?", (aid,))
    conn.commit()
    await interaction.response.send_message(f"🔓 已解锁 {pet_name}", ephemeral=True)

@bot.tree.command(name="流浪动物", description="查看流浪动物列表")
async def list_stray(interaction):
    rows = c.execute("SELECT name, species, likes, locked_by FROM stray_animals").fetchall()
    if not rows:
        await interaction.response.send_message("无流浪动物", ephemeral=True)
        return
    msg = "**流浪动物**\n"
    for name, sp, likes, locked in rows:
        emoji = "🐱" if sp == "猫" else "🐕"
        locked_mark = "🔒" if locked else ""
        msg += f"{locked_mark} {emoji}{name}（{sp}）好感:{likes}/{MAX_LIKES}\n"
    await interaction.response.send_message(msg, ephemeral=True)

@bot.tree.command(name="我的宠物", description="查看已领养宠物")
async def my_pets(interaction):
    rows = c.execute("SELECT pet_name, species, breed, has_backflip FROM adoptions WHERE adopter_id = ? AND is_stray = 0", (interaction.user.id,)).fetchall()
    if not rows:
        await interaction.response.send_message("无宠物", ephemeral=True)
        return
    msg = "**你的宠物**\n"
    for name, sp, breed, has_backflip in rows:
        emoji = "🐱" if sp == "猫" else "🐕"
        skill = "✨" if has_backflip else ""
        msg += f"{emoji} {name}（{breed}）{skill}\n"
    await interaction.response.send_message(msg, ephemeral=True)

@bot.tree.command(name="出去溜溜", description="遛狗（公共频道）")
async def walk_dog(interaction):
    pub = safe_json_loads(c.execute("SELECT public_channels FROM guild_config WHERE guild_id = ?", (interaction.guild_id,)).fetchone()[0] or "[]")
    if interaction.channel_id not in pub:
        await interaction.response.send_message("请在公共区域遛狗", ephemeral=True)
        return
    dog = c.execute("SELECT animal_id, pet_name, hunger, affection FROM adoptions WHERE adopter_id = ? AND is_stray = 0 AND species = '狗'", (interaction.user.id,)).fetchone()
    if not dog:
        await interaction.response.send_message("没有狗", ephemeral=True)
        return
    aid, pname, hunger, aff = dog
    today_str = datetime.now().date().isoformat()
    c.execute("UPDATE adoptions SET last_walk_date = ? WHERE animal_id = ?", (today_str, aid))
    if POOP_SYSTEM_ENABLED:
        c.execute("UPDATE adoptions SET poop_present = 0 WHERE animal_id = ?", (aid,))
        await delete_poop_message(aid)
    if random.random() < WALK_EVENT_CHANCE:
        event = random.choice(WALK_EVENTS)
        desc, dh, da = event
    else:
        desc, dh, da = "{pet} 散步很开心", 0, 1
    new_h = max(0, min(MAX_HUNGER, hunger + dh))
    new_a = max(0, min(MAX_AFFECTION, aff + da))
    update_pet_stats(aid, hunger=new_h, affection=new_a)
    update_mood(aid)
    await update_home_message(aid)
    await interaction.response.send_message(f"🚶 带着 {pname} 散步\n{desc.format(pet=pname)}")
    c.execute("UPDATE adoptions SET last_walk = ? WHERE animal_id = ?", (datetime.now().isoformat(), aid))
    conn.commit()

@bot.tree.command(name="放生", description="放生宠物")
async def release_pet(interaction, pet_name: str):
    row = c.execute("SELECT animal_id, home_message_id, original_data FROM adoptions WHERE adopter_id = ? AND pet_name = ? AND is_stray = 0", (interaction.user.id, pet_name)).fetchone()
    if not row:
        await interaction.response.send_message("未找到宠物", ephemeral=True)
        return
    aid, home_msg_id, orig_json = row
    orig = json.loads(orig_json) if orig_json else {}
    home_id = get_home_channel(interaction.user.id)
    if home_id:
        ch = bot.get_channel(home_id)
        if ch:
            try:
                msg = await ch.fetch_message(home_msg_id)
                await msg.delete()
            except: pass
    stray_since = datetime.now().isoformat()
    c.execute("UPDATE adoptions SET is_stray = 1, home_message_id = NULL, stray_since = ? WHERE animal_id = ?", (stray_since, aid))
    conn.commit()
    info = {
        "species": orig.get("species","猫"), "breed_name": orig.get("name",pet_name),
        "rarity": "普通", "image_url": orig.get("image_url",""), "personality": orig.get("personality","普通"),
        "description": f"被放生的{pet_name}", "traits": orig.get("traits",{})
    }
    await spawn_single_stray(info, interaction.guild_id, stray_since)
    announce_channel_id = get_announce_channel(interaction.guild_id)
    if announce_channel_id:
        ann_ch = bot.get_channel(announce_channel_id)
        if ann_ch:
            await ann_ch.send(f"📢 {interaction.user.mention} 放生了 {pet_name}")
    await interaction.response.send_message(f"已放生 {pet_name}", ephemeral=False)

@bot.tree.command(name="贴贴", description="在猫咖生成互动面板")
async def cat_cafe_interact(interaction, cat_name: str = None):
    cafe = c.execute("SELECT cat_cafe_channel FROM guild_config WHERE guild_id = ?", (interaction.guild_id,)).fetchone()
    if not cafe or not cafe[0] or interaction.channel_id != cafe[0]:
        await interaction.response.send_message("请在猫咖频道使用", ephemeral=True)
        return
    available = c.execute("SELECT id, name FROM cat_cafe_animals WHERE daily_mood != '爱答不理'").fetchall()
    if not available:
        await interaction.response.send_message("没有能量满满或牛马精神的猫", ephemeral=True)
        return
    if cat_name:
        cat = c.execute("SELECT id, daily_mood FROM cat_cafe_animals WHERE name = ?", (cat_name,)).fetchone()
        if not cat:
            await interaction.response.send_message("未找到猫", ephemeral=True)
            return
        if cat[1] == "爱答不理":
            await interaction.response.send_message(f"{cat_name} 不想理你", ephemeral=True)
            return
        cat_id = cat[0]
    else:
        cat_id = random.choice([c[0] for c in available])
    old = c.execute("SELECT message_id FROM cat_cafe_panels WHERE user_id = ? AND expire_at > ?", (interaction.user.id, datetime.utcnow().isoformat())).fetchone()
    if old:
        try:
            old_msg = await interaction.channel.fetch_message(old[0])
            await old_msg.delete()
        except: pass
        c.execute("DELETE FROM cat_cafe_panels WHERE message_id = ?", (old[0],))
        if old[0] in panel_timeout_tasks:
            panel_timeout_tasks[old[0]].cancel()
            del panel_timeout_tasks[old[0]]
    text = build_cat_cafe_text(cat_id, interaction.user.display_name)
    view = CatCafePanelView(interaction.user.id, cat_id, None)
    msg = await interaction.channel.send(content=text, view=view)
    expire = datetime.utcnow() + timedelta(seconds=PANEL_TIMEOUT_SECONDS)
    c.execute("INSERT INTO cat_cafe_panels (message_id, user_id, selected_cat_id, expire_at) VALUES (?,?,?,?)", (msg.id, interaction.user.id, cat_id, expire.isoformat()))
    conn.commit()
    view.message_id = msg.id
    await msg.edit(view=view)
    reset_panel_timeout(msg.id, interaction.channel, panel_timeout_tasks, "cat_cafe_panels")
    await interaction.response.send_message("面板已生成", ephemeral=True)

@bot.tree.command(name="嘬嘬嘬", description="呼出当前频道的流浪动物面板（下拉菜单选择互动）")
async def call_stray(interaction: discord.Interaction):
    row = c.execute("SELECT public_channels FROM guild_config WHERE guild_id = ?", (interaction.guild_id,)).fetchone()
    public_channels = safe_json_loads(row[0]) if row else []
    if interaction.channel_id not in public_channels:
        await interaction.response.send_message("此命令只能在公共频道使用", ephemeral=True)
        return
    strays = c.execute("SELECT animal_id, name, species, likes, personality, image_url, message_id FROM stray_animals WHERE current_channel = ?", (interaction.channel_id,)).fetchall()
    if not strays:
        await interaction.response.send_message("当前频道没有流浪动物", ephemeral=True)
        return
    view = StraySelectView(interaction.user.id, strays, interaction.channel)
    await interaction.response.send_message("请选择一只流浪动物互动：", view=view, ephemeral=False)

@bot.tree.command(name="回家", description="回家看看你的宠物们")
async def go_home(interaction: discord.Interaction):
    home_id = get_home_channel(interaction.user.id)
    if not home_id or interaction.channel_id != home_id:
        await interaction.response.send_message("请在自己的小窝中使用", ephemeral=True)
        return
    pets = c.execute("SELECT pet_name, species, breed, hunger, affection, mood, animal_id, has_backflip FROM adoptions WHERE adopter_id = ? AND is_stray = 0", (interaction.user.id,)).fetchall()
    if not pets:
        await interaction.response.send_message("你还没有领养任何宠物，快去领养一只吧！", ephemeral=True)
        return
    cats = [p for p in pets if p[1] == "猫"]
    dogs = [p for p in pets if p[1] == "狗"]
    if cats and not dogs:
        desc = random.choice(HOME_PANEL_REACTIONS.get("cat", ["你的猫安静地看着你。"]))
    elif dogs and not cats:
        desc = random.choice(HOME_PANEL_REACTIONS.get("dog", ["你的狗摇着尾巴迎接你。"]))
    elif cats and dogs:
        if random.random() < 0.5:
            desc = random.choice(HOME_PANEL_REACTIONS.get("mixed", ["你的猫和狗都来迎接你。"]))
        else:
            desc = random.choice(HOME_PANEL_REACTIONS.get("cat", []) + HOME_PANEL_REACTIONS.get("dog", []))
    else:
        desc = "你的家里空荡荡的。"
    text = build_home_panel_text(interaction.user.display_name, pets)
    embed = discord.Embed(title="🏠 回家", description=f"{desc}\n\n{text}", color=0x00FF00)
    view = HomePanelView(interaction.user.id, pets)
    msg = await interaction.response.send_message(embed=embed, view=view, ephemeral=False)
    c.execute("INSERT INTO home_panels (message_id, user_id, expire_at) VALUES (?, ?, ?)", (msg.id, interaction.user.id, (datetime.utcnow() + timedelta(seconds=HOME_PANEL_TIMEOUT)).isoformat()))
    conn.commit()
    reset_home_panel_timeout(msg.id, interaction.channel)

@bot.tree.command(name="清洁", description="清理家中宠物的便便")
async def clean_poop(interaction: discord.Interaction):
    if not POOP_SYSTEM_ENABLED:
        await interaction.response.send_message("便便系统未启用", ephemeral=True)
        return
    home_id = get_home_channel(interaction.user.id)
    if not home_id or interaction.channel_id != home_id:
        await interaction.response.send_message("请在自己的小窝中使用", ephemeral=True)
        return
    poopy_pets = c.execute("SELECT animal_id, pet_name FROM adoptions WHERE adopter_id = ? AND is_stray = 0 AND poop_present = 1", (interaction.user.id,)).fetchall()
    if not poopy_pets:
        await interaction.response.send_message("家里很干净，没有需要清理的便便。", ephemeral=True)
        return
    for aid, pname in poopy_pets:
        c.execute("UPDATE adoptions SET poop_present = 0 WHERE animal_id = ?", (aid,))
        c.execute("UPDATE adoptions SET affection = affection + ? WHERE animal_id = ?", (CLEAN_POOP_AFFECTION_INCREASE, aid))
        await delete_poop_message(aid)
        await update_home_message(aid)
    conn.commit()
    await interaction.response.send_message(f"清理了 {len(poopy_pets)} 处便便，宠物亲密度 +{CLEAN_POOP_AFFECTION_INCREASE}！", ephemeral=False)

# ------------------- 赠送命令（多礼物支持） -------------------
@bot.tree.command(name="赠送", description="将你的宠物赠送给其他用户")
async def gift_pet(interaction, pet_name: str, target: discord.User):
    is_creator = (interaction.user.id == CREATOR_ID)
    if is_creator:
        if pet_name == GIFT_SECRET:
            await special_gift(interaction, target, GIFT_PET)
            return
        elif pet_name == GIFT_SECRET_2:
            await special_gift(interaction, target, GIFT_PET_2)
            return
        elif pet_name == GIFT_SECRET_3:
            await special_gift(interaction, target, GIFT_PET_3)
            return
    # 普通赠送逻辑
    home_id = get_home_channel(interaction.user.id)
    if not home_id or interaction.channel_id != home_id:
        await interaction.response.send_message("请在自己的小窝中使用此命令", ephemeral=True)
        return
    pet = c.execute("SELECT animal_id, pet_name, species, breed, hunger, affection, personality, mood, home_message_id, original_data, is_gift_pet, has_backflip FROM adoptions WHERE adopter_id = ? AND pet_name = ? AND is_stray = 0", (interaction.user.id, pet_name)).fetchone()
    if not pet:
        await interaction.response.send_message(f"你没有名为 {pet_name} 的宠物", ephemeral=True)
        return
    animal_id, pname, species, breed, hunger, aff, personality, mood, home_msg_id, orig_data_json, is_gift, has_backflip = pet
    target_home_id = get_home_channel(target.id)
    if not target_home_id:
        await interaction.response.send_message(f"{target.mention} 还没有设置家频道，请先使用 `/我们的小窝` 设置", ephemeral=True)
        return
    old_channel = bot.get_channel(home_id)
    if old_channel:
        try:
            old_msg = await old_channel.fetch_message(home_msg_id)
            await old_msg.delete()
        except: pass
    c.execute("UPDATE adoptions SET adopter_id = ?, home_message_id = NULL WHERE animal_id = ?", (target.id, animal_id))
    conn.commit()
    target_channel = bot.get_channel(target_home_id)
    orig_data = json.loads(orig_data_json)
    embed = discord.Embed(
        title=f"🏠 我的宠物：{pname}",
        description=f"种类：{species}\n品种：{breed}\n性格：{personality}\n🍖 饱食度：{hunger}/{MAX_HUNGER}\n💖 亲密度：{aff}/{MAX_AFFECTION}" + (f"\n✨ 特殊技能：后空翻 ✨" if has_backflip else ""),
        color=0x00FF00
    )
    embed.set_image(url=orig_data.get("image_url", "https://example.com/default.jpg"))
    view = HomePetView(animal_id, pname, hunger, aff, target.id, is_gift=bool(is_gift), has_backflip=has_backflip)
    new_msg = await target_channel.send(embed=embed, view=view)
    c.execute("UPDATE adoptions SET home_message_id = ? WHERE animal_id = ?", (new_msg.id, animal_id))
    conn.commit()
    await interaction.response.send_message(f"已将宠物 {pname} 赠送给 {target.mention}", ephemeral=False)
    announce_id = get_announce_channel(interaction.guild_id)
    if announce_id:
        ann_ch = bot.get_channel(announce_id)
        if ann_ch:
            await ann_ch.send(f"🎁 {interaction.user.mention} 将宠物 {pname} 赠送给了 {target.mention}")

async def special_gift(interaction, target, gift_data):
    if interaction.user.id != CREATOR_ID:
        await interaction.response.send_message("你没有权限使用这个秘密指令。", ephemeral=True)
        return
    embed = discord.Embed(
        title="🎁 神秘礼物",
        description=f"{target.mention}，你收到了一份特殊礼物！点击下方按钮领取。",
        color=0xFFD700
    )
    embed.set_footer(text="礼物来自设计者")
    view = GiftClaimView(target.id, interaction.channel, gift_data)
    msg = await interaction.channel.send(embed=embed, view=view)
    c.execute("INSERT INTO gift_claims (message_id, claimed) VALUES (?, 0)", (msg.id,))
    conn.commit()
    await interaction.response.send_message("已发送礼物领取消息", ephemeral=True)

class GiftClaimView(discord.ui.View):
    def __init__(self, target_user_id, channel, gift_data):
        super().__init__(timeout=None)
        self.target_user_id = target_user_id
        self.channel = channel
        self.gift_data = gift_data
        self.claimed = False
    async def interaction_check(self, interaction):
        if interaction.user.id != self.target_user_id:
            await interaction.response.send_message("这不是给你的礼物", ephemeral=True)
            return False
        if self.claimed:
            await interaction.response.send_message("礼物已经被领取过了", ephemeral=True)
            return False
        return True
    @discord.ui.button(label="🎁 接受礼物", style=discord.ButtonStyle.success)
    async def claim(self, interaction, button):
        self.claimed = True
        for child in self.children:
            child.disabled = True
        await interaction.message.edit(view=self)
        c.execute("UPDATE gift_claims SET claimed = 1 WHERE message_id = ?", (interaction.message.id,))
        conn.commit()
        home_id = get_home_channel(self.target_user_id)
        if not home_id:
            await interaction.response.send_message("请先使用 `/我们的小窝` 设置你的家频道", ephemeral=True)
            return
        gift = self.gift_data
        animal_id = f"gift_{self.target_user_id}_{datetime.now().timestamp()}"
        # 30%概率决定是否拥有后空翻
        has_backflip = 1 if random.random() < 0.3 else 0
        original_data = {
            "name": gift["name"],
            "species": gift["species"],
            "breed": gift["breed"],
            "personality": gift["personality"],
            "image_url": gift["image_url"],
            "description": gift["description"],
            "is_gift_pet": 1
        }
        home_channel = bot.get_channel(home_id)
        embed = discord.Embed(
            title=f"🏠 我的宠物：{gift['name']}",
            description=f"种类：{gift['species']}\n品种：{gift['breed']}\n性格：{gift['personality']}\n🍖 饱食度：{gift['hunger']}/{MAX_HUNGER}\n💖 亲密度：{gift['affection']}/{MAX_AFFECTION}" + (f"\n✨ 特殊技能：后空翻 ✨" if has_backflip else ""),
            color=0x00FF00
        )
        embed.set_image(url=gift["image_url"])
        view = HomePetView(animal_id, gift["name"], gift["hunger"], gift["affection"], self.target_user_id, is_gift=True, has_backflip=has_backflip)
        home_msg = await home_channel.send(embed=embed, view=view)
        register_adoption(animal_id, self.target_user_id, gift["name"], home_msg.id, gift["species"], gift["breed"], gift["personality"], original_data, is_gift=1, has_backflip=has_backflip)
        await interaction.response.send_message(f"你获得了神秘宠物 {gift['name']}！它已经出现在你的家中。", ephemeral=False)

# ------------------- 宠物店命令组（预留） -------------------
class ShopGroup(app_commands.Group):
    def __init__(self):
        super().__init__(name="shop", description="宠物店与道具系统")
    @app_commands.command(name="list", description="查看宠物店商品列表")
    async def shop_list(self, interaction: discord.Interaction):
        await interaction.response.send_message("宠物店功能开发中，敬请期待！", ephemeral=True)
    @app_commands.command(name="buy", description="购买商品")
    async def shop_buy(self, interaction: discord.Interaction, item_name: str):
        await interaction.response.send_message("购买功能开发中，敬请期待！", ephemeral=True)
    @app_commands.command(name="inventory", description="查看我的背包")
    async def shop_inventory(self, interaction: discord.Interaction):
        await interaction.response.send_message("背包功能开发中，敬请期待！", ephemeral=True)
    @app_commands.command(name="use", description="使用道具")
    async def shop_use(self, interaction: discord.Interaction, item_name: str):
        await interaction.response.send_message("道具功能开发中，敬请期待！", ephemeral=True)

# ------------------- 限流优化 -------------------
global_rate_limiter = asyncio.Semaphore(1)

async def rate_limited_edit(msg, view, retries=5):
    async with global_rate_limiter:
        for attempt in range(retries):
            try:
                await msg.edit(view=view)
                await asyncio.sleep(0.5)
                return
            except discord.NotFound:
                c.execute("DELETE FROM adoptions WHERE home_message_id = ?", (msg.id,))
                c.execute("DELETE FROM stray_animals WHERE message_id = ?", (msg.id,))
                conn.commit()
                return
            except discord.HTTPException as e:
                if e.status == 429:
                    retry_after = float(e.response.headers.get('Retry-After', 0))
                    if retry_after <= 0:
                        retry_after = (2 ** attempt) + random.uniform(0, 1)
                    print(f"[速率限制] 等待 {retry_after:.2f} 秒后重试 (消息 {msg.id})")
                    await asyncio.sleep(retry_after)
                else:
                    raise e
            except Exception as e:
                print(f"[错误] 编辑消息 {msg.id} 失败: {e}")
                return
        print(f"[警告] 消息 {msg.id} 重试 {retries} 次后仍失败，已跳过")

async def restore_all_views():
    pets = c.execute("SELECT animal_id, pet_name, hunger, affection, home_message_id, adopter_id, has_backflip FROM adoptions WHERE is_stray = 0").fetchall()
    for aid, pname, hunger, aff, msg_id, owner, has_backflip in pets:
        home_id = get_home_channel(owner)
        if not home_id: continue
        ch = bot.get_channel(home_id)
        if not ch: continue
        try:
            msg = await ch.fetch_message(msg_id)
            is_gift = c.execute("SELECT is_gift_pet FROM adoptions WHERE animal_id = ?", (aid,)).fetchone()[0]
            view = HomePetView(aid, pname, hunger, aff, owner, is_gift=bool(is_gift), has_backflip=has_backflip)
            await rate_limited_edit(msg, view)
        except discord.NotFound:
            c.execute("DELETE FROM adoptions WHERE home_message_id = ?", (msg_id,))
            conn.commit()
        except Exception as e:
            print(f"恢复宠物 {pname} 失败: {e}")
    strays = c.execute("SELECT animal_id, message_id, current_channel, likes FROM stray_animals").fetchall()
    for aid, msg_id, ch_id, likes in strays:
        ch = bot.get_channel(ch_id)
        if not ch: continue
        try:
            msg = await ch.fetch_message(msg_id)
            view = StrayView(aid, msg_id, likes)
            await rate_limited_edit(msg, view)
        except discord.NotFound:
            c.execute("DELETE FROM stray_animals WHERE message_id = ?", (msg_id,))
            conn.commit()
        except Exception as e:
            print(f"恢复流浪动物 {aid} 失败: {e}")

# ------------------- 定时任务 -------------------
@tasks.loop(hours=2)
async def move_stray_task():
    await move_stray()

@tasks.loop(hours=24)
async def daily_mood_refresh():
    await refresh_cat_moods()
    now = datetime.utcnow().isoformat()
    c.execute("DELETE FROM cat_cafe_panels WHERE expire_at < ?", (now,))
    c.execute("DELETE FROM home_panels WHERE expire_at < ?", (now,))
    conn.commit()

@tasks.loop(hours=24)
async def daily_dog_walk_check():
    if not POOP_SYSTEM_ENABLED:
        return
    today = datetime.now().date().isoformat()
    dogs = c.execute("SELECT animal_id, pet_name, adopter_id, home_message_id FROM adoptions WHERE species = '狗' AND is_stray = 0").fetchall()
    for aid, pname, owner_id, home_msg_id in dogs:
        last_walk = c.execute("SELECT last_walk_date FROM adoptions WHERE animal_id = ?", (aid,)).fetchone()[0]
        if last_walk != today:
            c.execute("UPDATE adoptions SET affection = affection - ? WHERE animal_id = ?", (DOG_NO_WALK_AFFECTION_DECREASE, aid))
            c.execute("UPDATE adoptions SET poop_present = 1 WHERE animal_id = ?", (aid,))
            conn.commit()
            home_id = get_home_channel(owner_id)
            if home_id:
                await create_poop_message(aid, pname, home_id)
            await update_home_message(aid)

@tasks.loop(minutes=POOP_REMIND_INTERVAL_MINUTES)
async def cat_poop_check():
    if not POOP_SYSTEM_ENABLED:
        return
    cats = c.execute("SELECT animal_id, pet_name, adopter_id, poop_present FROM adoptions WHERE species = '猫' AND is_stray = 0").fetchall()
    for aid, pname, owner_id, has_poop in cats:
        if has_poop == 1:
            home_id = get_home_channel(owner_id)
            if home_id:
                await create_poop_message(aid, pname, home_id)
        else:
            if random.random() < CAT_POOP_PROBABILITY:
                c.execute("UPDATE adoptions SET poop_present = 1, last_poop_time = ? WHERE animal_id = ?", (datetime.now().isoformat(), aid))
                conn.commit()
                home_id = get_home_channel(owner_id)
                if home_id:
                    await create_poop_message(aid, pname, home_id)

@tasks.loop(hours=24)
async def zero_to_stray_check():
    today = datetime.now().date()
    three_days_ago = today - timedelta(days=3)
    pets = c.execute("SELECT animal_id, pet_name, adopter_id, home_message_id FROM adoptions WHERE zero_date IS NOT NULL AND is_stray = 0").fetchall()
    for aid, pname, owner, msg_id in pets:
        zero = datetime.strptime(c.execute("SELECT zero_date FROM adoptions WHERE animal_id = ?", (aid,)).fetchone()[0], "%Y-%m-%d").date()
        if zero <= three_days_ago:
            home_id = get_home_channel(owner)
            if home_id:
                ch = bot.get_channel(home_id)
                if ch:
                    await ch.send(f"💔 {pname} 三天无人照料，离开了")
            stray_since = datetime.now().isoformat()
            c.execute("UPDATE adoptions SET is_stray = 1, home_message_id = NULL, stray_since = ? WHERE animal_id = ?", (stray_since, aid))
            conn.commit()
            if home_id and msg_id:
                ch = bot.get_channel(home_id)
                if ch:
                    try:
                        msg = await ch.fetch_message(msg_id)
                        await msg.delete()
                    except: pass
            orig = c.execute("SELECT original_data FROM adoptions WHERE animal_id = ?", (aid,)).fetchone()[0]
            orig = json.loads(orig) if orig else {}
            info = {"species": orig.get("species","猫"), "breed_name": orig.get("name",pname), "rarity": "普通", "image_url": orig.get("image_url",""), "personality": orig.get("personality","普通"), "description": f"流浪的{pname}", "traits": orig.get("traits",{})}
            guild = None
            if home_id:
                ch = bot.get_channel(home_id)
                if ch:
                    guild = ch.guild
            if guild:
                await spawn_single_stray(info, guild.id, stray_since)
                announce_id = get_announce_channel(guild.id)
                if announce_id:
                    ann_ch = bot.get_channel(announce_id)
                    if ann_ch:
                        await ann_ch.send(f"🏚️ 宠物 {pname} 因长期无人照料，已变为流浪动物")

@tasks.loop(hours=1)
async def decay_check():
    now = datetime.now()
    pets = c.execute("SELECT animal_id, pet_name, hunger, affection, last_fed, adopter_id, home_message_id FROM adoptions WHERE is_stray = 0").fetchall()
    for pid, pname, hunger, aff, last_fed_str, owner, msg_id in pets:
        if last_fed_str:
            last_fed = datetime.fromisoformat(last_fed_str)
            days = (now - last_fed).days
            if days >= HUNGER_DECAY_DAYS:
                new_h = max(0, hunger - 2)
                new_a = max(0, aff - AFFECTION_DECAY_PER_DAY)
                update_pet_stats(pid, hunger=new_h, affection=new_a)
                if (new_h == 0 or new_a == 0) and not c.execute("SELECT zero_date FROM adoptions WHERE animal_id = ?", (pid,)).fetchone()[0]:
                    c.execute("UPDATE adoptions SET zero_date = ? WHERE animal_id = ?", (now.date().isoformat(), pid))
                    conn.commit()
                if new_h > 0 and new_a > 0:
                    await update_home_message(pid)

@tasks.loop(hours=6)
async def cat_roam_check():
    now = datetime.now()
    cats = c.execute("SELECT animal_id, pet_name, last_roam, home_message_id, adopter_id FROM adoptions WHERE species = '猫' AND is_stray = 0").fetchall()
    for cid, name, last_str, msg_id, owner in cats:
        last = datetime.fromisoformat(last_str) if last_str else now - timedelta(days=1)
        if (now - last).total_seconds() >= ROAM_INTERVAL_HOURS * 3600:
            roam_end = now + timedelta(hours=ROAM_DURATION_HOURS)
            c.execute("UPDATE adoptions SET last_roam = ? WHERE animal_id = ?", (roam_end.isoformat(), cid))
            conn.commit()
            asyncio.create_task(cat_return(cid, name, msg_id, owner, roam_end))

async def cat_return(cid, name, msg_id, owner, roam_end):
    await asyncio.sleep(ROAM_DURATION_HOURS * 3600)
    event = random.choice(ROAM_EVENTS)
    desc, dh, da = event
    row = c.execute("SELECT hunger, affection FROM adoptions WHERE animal_id = ?", (cid,)).fetchone()
    if not row: return
    hunger, aff = row
    new_h = max(0, min(MAX_HUNGER, hunger + dh))
    new_a = max(0, min(MAX_AFFECTION, aff + da))
    update_pet_stats(cid, hunger=new_h, affection=new_a)
    update_mood(cid)
    await update_home_message(cid)
    home_id = get_home_channel(owner)
    if home_id:
        ch = bot.get_channel(home_id)
        if ch:
            await ch.send(f"🐱 {name} 瞎逛回来了！{desc.format(pet=name)}")

# ------------------- 配置同步 -------------------
async def sync_config_to_db(guild_id):
    if not c.execute("SELECT public_channels FROM guild_config WHERE guild_id = ?", (guild_id,)).fetchone():
        c.execute("REPLACE INTO guild_config (guild_id, public_channels) VALUES (?, ?)", (guild_id, json.dumps(PUBLIC_CHANNELS)))
        print("同步公共频道")
    if not c.execute("SELECT cat_cafe_channel FROM guild_config WHERE guild_id = ?", (guild_id,)).fetchone():
        c.execute("UPDATE guild_config SET cat_cafe_channel = ? WHERE guild_id = ?", (CAT_CAFE_CHANNEL, guild_id))
        if c.rowcount == 0:
            c.execute("INSERT INTO guild_config (guild_id, cat_cafe_channel) VALUES (?, ?)", (guild_id, CAT_CAFE_CHANNEL))
        print("同步猫咖频道")
    if c.execute("SELECT COUNT(*) FROM cat_cafe_animals").fetchone()[0] == 0 and CAT_CAFE_ANIMALS:
        for ani in CAT_CAFE_ANIMALS:
            c.execute("INSERT INTO cat_cafe_animals (name, species, image_url, personality, daily_mood, mood_refresh_date, description, added_by, added_at) VALUES (?,?,?,?,?,?,?,?,?)",
                      (ani["name"], ani["species"], ani["image_url"], ani.get("personality","普通"), random.choice(["能量满满","牛马精神","爱答不理"]), datetime.now().date().isoformat(), ani.get("description",""), 0, datetime.now().isoformat()))
        conn.commit()
        print("同步打工喵")
        await refresh_cat_moods()
    conn.commit()

# ------------------- on_ready -------------------
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    await restore_all_views()
    await bot.tree.sync()
    await sync_config_to_db(GUILD_ID)
    await ensure_initial_stray_count(GUILD_ID)
    move_stray_task.start()
    daily_mood_refresh.start()
    daily_dog_walk_check.start()
    cat_poop_check.start()
    zero_to_stray_check.start()
    decay_check.start()
    cat_roam_check.start()

# ------------------- 启动 -------------------
def main():
    bot.tree.add_command(AdminGroup())
    if SHOP_ENABLED:
        bot.tree.add_command(ShopGroup())
        print("宠物店功能已启用（/shop 命令可用）")
    else:
        print("宠物店功能未启用（/shop 命令已隐藏）")
    init_db()
    load_all_data()
    bot.run(TOKEN)

if __name__ == "__main__":
    main()