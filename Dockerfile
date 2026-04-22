# 使用官方 Python 运行时作为基础镜像
FROM python:3.10-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖（如果需要）
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件并安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY bot.py config.py ./
COPY data ./data

# 创建数据卷挂载点（用于数据库持久化）
VOLUME ["/app/data", "/app/adoptions.db"]

# 暴露端口（如果需要，Discord机器人不需要暴露端口，但可以保留）
EXPOSE 8080

# 启动命令
CMD ["python", "bot.py"]
