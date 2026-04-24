# 🐾 Discord 宠物领养机器人

一个功能丰富的 Discord 机器人，集成了流浪动物领养、家中宠物养成、猫咖互动和便便清洁系统。

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Discord.py](https://img.shields.io/badge/discord.py-2.3.0+-blue.svg)](https://github.com/Rapptz/discord.py)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)

## ✨ 功能特色

- 🐱 **流浪动物系统**：随机生成具有不同品种、颜色、性格和特征的流浪动物，出现在公共频道
- ❤️ **好感度互动**：通过喂食/抚摸增加好感度，达到阈值后可领养
- 🏠 **家中宠物养成**：6种互动（喂食、抚摸、洗澡、玩耍、喂药、读书），影响饱食度/亲密度
- 🎲 **特殊技能**：30%概率获得“后空翻”技能，稀有宠物专属
- 🐕 **遛狗与猫瞎逛**：狗狗可以出门散步触发随机事件，猫咪会自动外出冒险
- 💩 **便便清洁系统**：宠物会产生便便，需要定时清理，否则影响亲密度
- ☕ **猫咖互动**：独立的猫咖频道，打工喵每天不同心情，支持贴贴、喂食、逗猫棒等
- 🎁 **宠物赠送**：可以将自己领养的宠物赠送给其他用户
- 📢 **公告系统**：领养、放生、宠物流浪等事件自动发布到公告频道
- 🛠️ **管理员命令**：频道管理、角色权限、猫咖配置、流浪动物管理等

## 📸 截图预览

*（此处可插入截图）*

## 🚀 快速部署

### 前置要求

- Docker 和 Docker Compose (推荐) 或 Python 3.10+
- Discord Bot Token ([获取方法](https://discord.com/developers/applications))
- 服务器 ID 和频道 ID（开启开发者模式后右键复制）

### 使用 Docker 部署（推荐）

1. **克隆项目**
   ```bash
   git clone https://github.com/yourname/pet-bot.git
   cd pet-bot
   ```

2. **创建配置文件**
   - 复制 `config.example.py` 为 `config.py` 并修改配置
   - 创建 `.env` 文件，填入 `DISCORD_BOT_TOKEN=你的Token`

3. **准备数据文件**
   - 确保 `data/stray/` 目录下有 `cat_species.json`, `dog_species.json`, `traits.json`, `colors.json`, `descriptions.json` 等
   - 确保 `data/reactions/` 目录下有 `home_pet.json`, `cat_cafe.json`, `walk_events.json`, `roam_events.json`, `home_panel.json`

4. **构建并启动**
   ```bash
   docker-compose up -d --build
   ```

5. **查看日志**
   ```bash
   docker-compose logs -f
   ```

### 本地运行

```bash
pip install -r requirements.txt
python bot.py
```

## ⚙️ 配置说明

主要配置文件为 `config.py`，以下为关键配置项：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `GUILD_ID` | 你的 Discord 服务器 ID | 必填 |
| `SYSTEM_CHANNEL_ID` | 公告频道 ID | 可选 |
| `PUBLIC_CHANNELS` | 公共频道 ID 列表 | 必填 |
| `CAT_CAFE_CHANNEL` | 猫咖频道 ID | 可选 |
| `ALLOWED_ROLES` | 允许领养的角色名称列表 | `["铲屎官", "管理员"]` |
| `MAX_STRAY_CATS` | 最大流浪猫数量 | 5 |
| `MAX_STRAY_DOGS` | 最大流浪狗数量 | 5 |
| `ADOPT_THRESHOLD` | 领养所需好感度 | 10 |
| `ENABLE_COOLDOWN` | 是否启用互动冷却 | True |
| `HOME_PET_COOLDOWN_HOURS` | 家中宠物冷却时间（小时） | 4 |
| `POOP_SYSTEM_ENABLED` | 是否启用便便系统 | True |

完整配置请参考 `config.example.py`。

## 📖 命令列表

### 普通用户命令

| 命令 | 说明 | 使用位置 |
|------|------|----------|
| `/我们的小窝 #频道` | 设置自己的家频道 | 任意 |
| `/领养 <动物名> <新名字>` | 在公共频道领养流浪动物 | 公共频道 |
| `/决定就是你了 <动物名>` | 锁定流浪动物 | 任意 |
| `/拜拜 <动物名>` | 解锁流浪动物 | 任意 |
| `/流浪动物` | 查看所有流浪动物 | 任意 |
| `/我的宠物` | 查看已领养宠物 | 任意 |
| `/出去溜溜` | 遛狗（仅限狗） | 公共频道 |
| `/放生 <宠物名>` | 放生自己的宠物 | 任意 |
| `/贴贴 [猫名]` | 在猫咖生成互动面板 | 猫咖频道 |
| `/嘬嘬嘬` | 呼出当前频道的流浪动物下拉菜单 | 公共频道 |
| `/回家` | 回家看看宠物们 | 家频道 |
| `/清洁` | 清理家中宠物的便便 | 家频道 |
| `/赠送 <宠物名> @用户` | 将宠物赠送给其他用户 | 家频道 |

### 管理员命令

所有管理员命令以 `/admin` 开头，需要管理员权限。

| 命令 | 说明 |
|------|------|
| `/admin add_channels #频道1 #频道2 ...` | 批量添加公共活动区 |
| `/admin remove_channels #频道1 #频道2 ...` | 批量移除公共活动区 |
| `/admin set_role @角色` | 设置允许领养的角色 |
| `/admin set_announce #频道` | 设置公告频道 |
| `/admin set_cat_cafe #频道` | 设置猫咖频道 |
| `/admin show_config` | 查看当前配置 |
| `/admin spawn` | 手动生成一只流浪动物 |
| `/admin cleanup_stray` | 清理所有流浪动物 |
| `/admin refresh_stray` | 刷新流浪动物 |
| `/admin remove_stray <动物名>` | 删除指定流浪动物 |
| `/admin add_cat_cafe` | 添加打工喵 |
| `/admin remove_cat_cafe` | 移除打工喵 |
| `/admin list_cat_cafe` | 列出所有打工喵 |
| `/admin self_check` | 执行系统自检 |

## 📁 数据文件结构

```
data/
├── reactions/
│   ├── home_pet.json          # 家中宠物互动反馈文本
│   ├── cat_cafe.json          # 猫咖互动反馈文本
│   ├── walk_events.json       # 遛狗随机事件
│   ├── roam_events.json       # 猫瞎逛随机事件
│   └── home_panel.json        # 回家面板随机描述
└── stray/
    ├── cat_species.json       # 猫品种配置
    ├── dog_species.json       # 狗品种配置
    ├── colors.json            # 颜色库
    ├── traits.json            # 特征库（耳朵、眼睛、尾巴等）
    ├── personalities.json     # 性格列表
    ├── descriptions.json      # 描述模板
    └── stray_reactions.json   # 流浪动物互动反馈
```

## 🐛 常见问题

### 1. 机器人没有斜杠命令？
- 确保邀请机器人时勾选了 `applications.commands` 权限
- 重新邀请机器人，等待几分钟同步

### 2. 流浪动物不出现？
- 检查 `PUBLIC_CHANNELS` 是否配置正确
- 使用 `/admin spawn` 手动生成测试

### 3. 宠物卡片不显示图片？
- 确保 `species.json` 中的图片链接为有效的 HTTPS 直链
- 建议将图片上传到 Discord 频道，复制 CDN 链接使用

### 4. 如何让所有人都能互动？
- 家中宠物按钮默认所有人都可以点击（不限制主人）
- 只有清洁按钮需要主人权限

### 5. 数据库错误？
- 删除 `adoptions.db` 后重启机器人，会自动重建

## 📄 许可证

本项目仅供学习交流使用。请勿用于商业用途。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request。

---

**享受与宠物们的快乐时光！** 🐱🐶
