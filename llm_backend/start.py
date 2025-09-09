#!/usr/bin/env python3
"""
启动脚本 - 餐厅点餐推荐服务
"""

import os
import sys
import subprocess
from pathlib import Path

def check_dependencies():
    """检查依赖包是否已安装"""
    try:
        import redis
        import fastapi
        import langchain
        import faiss
        print("✓ 所有依赖包已安装")
        return True
    except ImportError as e:
        print(f"✗ 缺少依赖包: {e}")
        print("请运行: pip install -r requirements.txt")
        return False

def check_redis():
    """检查Redis连接"""
    try:
        import redis
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        r = redis.Redis.from_url(redis_url)
        r.ping()
        print("✓ Redis 连接正常")
        return True
    except Exception as e:
        print(f"✗ Redis 连接失败: {e}")
        print("请确保 Redis 服务已启动")
        return False

def check_env_vars():
    """检查环境变量"""
    required_vars = ["DEEPSEEK_API_KEY", "DASHSCOPE_API_KEY"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"✗ 缺少环境变量: {', '.join(missing_vars)}")
        print("请在 .env 文件中设置这些变量")
        return False
    else:
        print("✓ 环境变量检查通过")
        return True

def load_env():
    """加载环境变量"""
    env_file = Path(".env")
    if env_file.exists():
        try:
            from dotenv import load_dotenv
            load_dotenv()
            print("✓ 已加载 .env 文件")
        except ImportError:
            print("! python-dotenv 未安装，请手动设置环境变量")
    else:
        print("! .env 文件不存在，请参考 env.example 创建")

def main():
    """主函数"""
    print("=" * 50)
    print("餐厅点餐推荐服务启动检查")
    print("=" * 50)
    
    # 加载环境变量
    load_env()
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 检查Redis
    if not check_redis():
        print("提示: 如果使用 Docker，可以运行: docker run -d -p 6379:6379 redis:alpine")
        sys.exit(1)
    
    # 检查环境变量
    if not check_env_vars():
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("启动 FastAPI 服务...")
    print("=" * 50)
    
    # 启动服务
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "main2:app", 
            "--reload", 
            "--host", "0.0.0.0",
            "--port", "8000"
        ], check=True)
    except KeyboardInterrupt:
        print("\n服务已停止")
    except Exception as e:
        print(f"启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
