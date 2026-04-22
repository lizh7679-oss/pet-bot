# Discord 宠物领养机器人 - 完整部署文档

## 📖 项目简介

一个功能丰富的 Discord 机器人，集成了**流浪动物动态生成与领养**、**家中宠物养成**、**猫咖互动娱乐**三大系统。所有数据持久化存储，支持多服务器配置。

- **流浪动物系统**：自动在公共频道生成具有随机外观、性格、特征的流浪动物，用户通过互动增加好感度后即可领养。
- **家中宠物系统**：领养后的宠物在家中频道拥有专属卡片，可喂食、抚摸、洗澡、遛狗/猫瞎逛，饱食度和亲密度会影响宠物心情，长期不照料会导致宠物流浪。
- **猫咖系统**：独立的打工喵互动区，用户可通过 `/贴贴` 生成专属互动面板，与不同心情的打工喵进行贴贴、喂食、逗猫棒、拍照、聊天等互动，每日心情刷新。

## 🚀 快速开始

### 1. 环境要求

- Python 3.8+ （本地运行） 或 Docker + Docker Compose
- Discord 服务器管理员权限
- 已创建 Discord Bot 应用并获取 Token

### 2. 下载与文件准备

克隆或下载本项目，确保目录结构如下：

```
your_project/
├── bot.py                 # 主程序
├── config.py              # 配置文件
├── requirements.txt       # Python依赖
├── Dockerfile             # Docker构建文件
├── docker-compose.yml     # Docker编排文件
├── .env                   # 环境变量（仅存放Token）
├── .gitignore
└── data/                  # 数据目录（必须）
    ├── reactions/
    │   ├── home_pet.json
    │   ├── cat_cafe.json
    │   ├── walk_events.json
    │   └── roam_events.json
    └── stray/
        ├── species.json
        ├── colors.json
        ├── traits.json
        ├── personalities.json
        ├── descriptions.json
        └── stray_reactions.json
```

> **注意**：所有 JSON 文件的内容模板请参考项目提供的示例或按照格式自行创建。

### 3. 配置

#### 3.1 编辑 `config.py`

填写你的服务器和频道信息：

```python
# 基础设置（Token 可留空，从 .env 读取）
TOKEN = "占位符"
GUILD_ID = 你的服务器ID                 # 例如：1496345293367804036
SYSTEM_CHANNEL_ID = 公告频道ID          # 可选，设为 None 则不发送公告

# 流浪动物数量上限
MAX_STRAY_CATS = 5
MAX_STRAY_DOGS = 5

# 公共活动区频道ID列表（流浪动物出现的地方）
PUBLIC_CHANNELS = [
    频道ID1,   # 例如 #公园
    频道ID2,   # 例如 #街道
]

# 猫咖频道ID（仅一个）
CAT_CAFE_CHANNEL = 猫咖频道ID

# 猫咖打工喵列表（最多6只）
CAT_CAFE_ANIMALS = [
    {
        "name": "花花",
        "species": "猫",
        "image_url": "https://example.com/huahua.jpg",
        "personality": "活泼",
        "description": "一只爱撒娇的橘猫"
    },
    # 更多...
]

# 其他参数（按需调整）
ADOPT_THRESHOLD = 10
PANEL_TIMEOUT_SECONDS = 900
# ... 其余保持默认
```

#### 3.2 创建 `.env` 文件

```env
DISCORD_BOT_TOKEN=你的Bot令牌
```

> 切勿将 `.env` 提交到公开仓库。

#### 3.3 准备数据文件

确保 `data/` 目录下所有 JSON 文件存在且格式正确。你可以使用项目提供的模板或从已有安装中复制。

### 4. 部署运行

#### 方式一：Docker 部署（推荐）

```bash
# 构建并启动
docker-compose up -d --build

# 查看日志
docker-compose logs -f

# 停止
docker-compose down
```

#### 方式二：本地 Python 运行

```bash
# 安装依赖
pip install -r requirements.txt

# 运行
python bot.py
```

### 5. 首次配置（在 Discord 中）

机器人启动后，请在服务器中执行以下斜杠命令：

- `/admin add_channels #频道1 #频道2` （添加公共活动区，若已在 config.py 中配置会自动同步）
- `/admin set_role @铲屎官` （设置允许领养的角色）
- `/admin show_config` （查看当前配置）
- `/admin spawn` （手动生成一只流浪动物，可选）

之后用户即可使用 `/我们的小窝` 设置家，并开始领养与互动。

## 📋 命令列表

### 管理员命令（需管理员权限）

| 命令 | 说明 |
|------|------|
| `/admin add_channels #频道1 #频道2 ...` | 批量添加公共活动区 |
| `/admin remove_channels #频道1 #频道2 ...` | 批量移除公共活动区 |
| `/admin remove_channel #频道` | 移除单个公共活动区 |
| `/admin set_role @角色` | 设置允许领养的角色（可多次添加） |
| `/admin set_announce #频道` | 设置公告频道 |
| `/admin set_cat_cafe #频道` | 设置猫咖频道 |
| `/admin show_config` | 查看当前配置 |
| `/admin spawn` | 手动生成一只流浪动物 |
| `/admin cleanup` | 手动清理过期流浪动物 |
| `/admin add_cat_cafe` | 添加打工喵 |
| `/admin remove_cat_cafe <名字>` | 移除打工喵 |
| `/admin list_cat_cafe` | 列出所有打工喵 |

### 普通用户命令

| 命令 | 说明 | 使用位置 |
|------|------|----------|
| `/我们的小窝 #频道` | 设置自己的家频道 | 任意 |
| `/领养 <动物名> [新名字]` | 领养流浪动物（需好感度10） | 自己的家频道 |
| `/决定就是你了 <动物名>` | 锁定流浪动物，防止每周刷新 | 任意 |
| `/拜拜 <动物名>` | 解锁自己锁定的动物 | 任意 |
| `/流浪动物` | 查看所有流浪动物及其好感度 | 任意 |
| `/我的宠物` | 查看已领养的宠物列表 | 任意 |
| `/出去溜溜` | 遛狗（仅限狗） | 公共频道 |
| `/放生 <宠物名>` | 主动放生自己的宠物 | 任意 |
| `/贴贴 [猫名]` | 在猫咖生成互动面板 | 猫咖频道 |

## ⚙️ 配置参数说明

`config.py` 中可调整的参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `ADOPT_THRESHOLD` | 10 | 领养所需好感度 |
| `MAX_STRAY_CATS` | 5 | 最大流浪猫数量 |
| `MAX_STRAY_DOGS` | 5 | 最大流浪狗数量 |
| `MAX_CAT_CAFE` | 6 | 猫咖最大打工喵数量 |
| `HUNGER_DECAY_DAYS` | 2 | 多少天不喂食开始衰减 |
| `AFFECTION_DECAY_PER_DAY` | 2 | 每天衰减的亲密度 |
| `WALK_EVENT_CHANCE` | 0.4 | 遛狗随机事件概率 |
| `ROAM_INTERVAL_HOURS` | 24 | 猫瞎逛间隔（小时） |
| `ROAM_DURATION_HOURS` | 2 | 猫瞎逛持续时长（小时） |
| `STRAY_EXPIRE_DAYS` | 10 | 流浪动物未被领养多少天后消失 |
| `PANEL_TIMEOUT_SECONDS` | 900 | 猫咖面板无互动自动删除时间（秒） |
| `WEEKLY_REFRESH_DAYS` | 7 | 每周刷新未被锁定流浪动物的天数 |

## 🐛 常见问题

### 1. 斜杠命令不显示？
- 确保机器人已邀请到服务器并具有 `applications.commands` 权限。
- 重新邀请机器人，或等待最多1小时 Discord 缓存刷新。

### 2. 提示“没有配置任何公共频道”？
- 执行 `/admin add_channels` 手动添加，或检查 `config.py` 中的 `PUBLIC_CHANNELS` 是否正确同步。

### 3. 猫咖面板无法生成？
- 确认 `CAT_CAFE_CHANNEL` 设置正确，且你在该频道使用 `/贴贴`。
- 确保至少有一只打工喵存在（可通过 `/admin add_cat_cafe` 添加）。

### 4. JSON 文件缺失错误？
- 根据错误提示创建对应的 JSON 文件，内容可参考项目提供的模板。

### 5. 数据库错误 `no such table`？
- 删除 `adoptions.db` 后重启机器人，代码会自动重建表结构。

### 6. Docker 容器无法写入数据库？
- 确保宿主机 `./data` 目录具有写权限：`chmod 777 data`。

## 📦 数据持久化与备份

- **数据库**：`adoptions.db` 保存在宿主机 `./data` 目录（Docker 挂载）或项目根目录（本地运行）。
- **JSON 数据**：所有互动文本和流浪动物模板均存储在 `data/` 下，修改后需重启机器人生效。
- **备份**：定期备份整个 `./data` 目录即可。

## 🔒 安全建议

- **保护 Token**：使用 `.env` 文件存储，不要写死在代码中。
- **限制权限**：仅授予机器人必要的权限（发送消息、嵌入链接、管理消息、读取消息历史等），避免授予管理员权限。
- **定期更新**：关注 `discord.py` 的安全更新。

## 📄 许可证

本项目仅供学习交流使用。

## 🤝 贡献与支持

如有问题，请提交 Issue 或查看日志排查。祝你的宠物社区热闹有趣！ 🐱🐶
