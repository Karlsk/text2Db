# 使用官方 Python 镜像作为基础
FROM python:3.11-slim

# 环境变量优化：不生成 pyc 文件，UTF-8 支持
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LANG=C.UTF-8

# 设置工作目录
WORKDIR /app

# 完全替换 APT 源，避免连接 deb.debian.org
RUN rm -f /etc/apt/sources.list && \
    echo "deb http://mirrors.ustc.edu.cn/debian/ bookworm main contrib non-free" > /etc/apt/sources.list && \
    echo "deb http://mirrors.ustc.edu.cn/debian/ bookworm-updates main contrib non-free" >> /etc/apt/sources.list && \
    echo "deb http://mirrors.ustc.edu.cn/debian/ bookworm-backports main contrib non-free" >> /etc/apt/sources.list && \
    echo "deb http://mirrors.ustc.edu.cn/debian-security bookworm-security main contrib non-free" >> /etc/apt/sources.list && \
    rm -rf /etc/apt/sources.list.d/* && \
    apt-get update && \
    apt-get install -y gcc && \
    rm -rf /var/lib/apt/lists/*

# 拷贝 requirements.txt 并安装依赖
COPY requirements.txt .
RUN pip install -i https://mirrors.ustc.edu.cn/pypi/simple pip -U && \
    pip config set global.index-url https://mirrors.ustc.edu.cn/pypi/simple && \
    pip install --no-cache-dir -r requirements.txt

# 拷贝 app 源码到容器中
COPY app/ ./app/

## ✅ 设置 PYTHONPATH，确保可以从项目根目录中找到 app、api 等模块
#ENV PYTHONPATH=/app

# 暴露端口（FastAPI + Gradio）
EXPOSE 8000

# 启动 FastAPI 服务，假设 app/main.py 中有 app 对象
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]