# 餐厅点餐推荐服务（优化版）

这是一个基于FastAPI和LangChain的餐厅点餐推荐服务，提供个性化的菜品推荐功能。已优化代码结构并集成Strapi数据库。

## 功能特点
- FastAPI后端服务
- Redis存储会话信息（用户历史、偏好、已选菜品）
- LangChain + VectorStore (FAISS) 做菜品检索
- **Strapi数据库集成**，动态获取菜品数据
- **用户历史点餐记录跨会话持久化**
- **菜品热度统计和推荐**
- 集成DeepSeek LLM生成结构化推荐
- 提供完整的REST API接口，适用于小程序等前端应用
- 优化的代码结构，移除重复代码

## 安装说明

1. 克隆或下载此项目到本地

2. 安装依赖包
```bash
pip install -r requirements.txt
```

## 环境配置

1. 确保已安装Redis并启动服务

2. 设置Strapi数据库（可选，如未设置将使用备用菜单）
   - 安装并启动Strapi服务
   - 创建dishes集合类型，包含以下字段：
     - name (文本)
     - category (文本)
     - price (数字)
     - tags (JSON)
     - ingredients (JSON)
     - description (文本)
     - popularity (数字，0-1之间)

3. 复制 `env.example` 文件并重命名为 `.env`
4. 在 `.env` 文件中填入所需的环境变量：
```
REDIS_URL=redis://localhost:6379/0
DEEPSEEK_API_KEY=your_deepseek_api_key
DASHSCOPE_API_KEY=your_dashscope_api_key
STRAPI_BASE_URL=http://localhost:1337
STRAPI_API_TOKEN=your_strapi_api_token (可选)
VECTORSTORE_PATH=faiss_store
SESSION_TTL_SECONDS=7200
```

## 启动方法

### 启动main2.py服务
```bash
# 使用uvicorn启动FastAPI服务
uvicorn main2:app --reload --port 8000
```

服务启动后，访问 `http://localhost:8000/docs` 可以查看详细的API文档和进行测试。

## API接口调用说明

### 1. 创建会话
- URL: `/session/create`
- 方法: `POST`
- 请求体:
  ```json
  {
    "user_id": "用户唯一标识",
    "context": {
      "table_size": 4,
      "time": "dinner",
      "special_request": "需要儿童椅"
    }
  }
  ```
- 响应:
  ```json
  {
    "session_id": "生成的会话ID"
  }
  ```

### 2. 更新用户偏好
- URL: `/session/{session_id}/prefs`
- 方法: `POST`
- 请求体:
  ```json
  {
    "preferences": {
      "spicy": false,
      "budget": 80,
      "vegetarian": true
    }
  }
  ```
- 响应:
  ```json
  {
    "ok": true,
    "preferences": {
      "spicy": false,
      "budget": 80,
      "vegetarian": true
    }
  }
  ```

### 3. 获取推荐菜品
- URL: `/recommend`
- 方法: `POST`
- 请求体:
  ```json
  {
    "session_id": "会话ID",
    "user_message": "不吃辣，想要清淡的",
    "override_prefs": {
      "budget": 100
    }
  }
  ```
- 响应:
  ```json
  {
    "ok": true,
    "result": {
      "recommendations": [
        {
          "dish_id": "d002",
          "name": "清蒸鲈鱼",
          "reason": "清蒸鲈鱼口味清淡，适合不吃辣的顾客..."
        }
        // 更多推荐...
      ]
    }
  }
  ```

### 4. 选择菜品
- URL: `/session/select`
- 方法: `POST`
- 请求体:
  ```json
  {
    "session_id": "会话ID",
    "dish_id": "d002"
  }
  ```
- 响应:
  ```json
  {
    "ok": true,
    "selected": ["d002"]
  }
  ```

### 5. 获取会话信息
- URL: `/session/{session_id}`
- 方法: `GET`
- 响应: 返回完整会话信息，包括历史记录、偏好、已选菜品等

### 6. 清除会话
- URL: `/session/clear`
- 方法: `POST`
- 响应:
  ```json
  {
    "ok": true
  }
  ```

### 7. 获取所有菜品（调试用）
- URL: `/dishes`
- 方法: `GET`
- 响应: 返回从Strapi获取的所有菜品数据

### 8. 重建向量存储
- URL: `/vectorstore/rebuild`
- 方法: `POST`
- 说明: 当Strapi中的菜品数据更新后，可调用此接口重建向量存储

### 9. 健康检查
- URL: `/health`
- 方法: `GET`
- 响应:
  ```json
  {
    "status": "ok"
  }
  ```

## 接口调用顺序

```
创建会话 → [更新偏好] → 获取推荐 → 选择菜品 → [获取会话信息/清除会话]
```

## 项目结构
- `main2.py`: 主应用文件，包含所有API接口和业务逻辑
- `main.py`: 旧版主文件（不推荐使用）
- `api.py`: 旧版API文件（不推荐使用）
- `requirements.txt`: 项目依赖包列表
- `.env`: 环境变量配置文件
- `README.md`: 项目说明文档

## 主要优化内容

1. **代码精简**：移除了重复代码，特别是 `call_deepseek_recommend` 函数中的重复逻辑
2. **Strapi集成**：添加了 `StrapiClient` 类来管理与Strapi数据库的交互
3. **错误处理**：改进了错误处理机制，提供备用方案
4. **代码结构**：重新组织了代码结构，提高可读性和维护性
5. **新增功能**：
   - 菜品热度统计
   - 用户历史记录跨会话持久化
   - 向量存储重建接口
   - 菜品数据获取接口

## 注意事项
1. 确保Redis服务已启动并正常运行
2. 替换`.env`文件中的API密钥为您自己的密钥
3. 推荐使用Python 3.9+运行此项目
4. 服务默认运行在8000端口，如需更改，请修改启动命令中的`--port`参数
5. `session_id`是整个流程的核心，请妥善保管
6. 如果Strapi服务不可用，系统会自动使用备用菜单数据
7. 建议定期调用 `/vectorstore/rebuild` 接口来同步最新的菜品数据