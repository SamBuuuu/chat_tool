FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY server/requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制服务端代码
COPY server/ .

# 复制Web前端
COPY web/ /app/web/

# 创建上传目录
RUN mkdir -p /app/static/uploads

# 暴露端口
EXPOSE 5000

# 环境变量
ENV HOST=0.0.0.0
ENV PORT=5000
ENV DEBUG=false

# 启动命令
CMD ["python", "app.py"]
