"""
main2.py

优化的端到端示例：
- FastAPI 后端
- Redis 存 Session（用户历史、偏好、已选菜）
- LangChain + VectorStore (FAISS) 做检索
- Strapi 数据库获取菜品数据
- LLM（DeepSeek）生成结构化推荐
- 提供小程序所需的 REST 接口

运行前请设置环境变量（见 README）
"""

import os
import json
import uuid
import asyncio
import requests
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime

import redis
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

# LangChain imports
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_openai import ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from langchain.prompts import PromptTemplate
from langchain_community.chat_message_histories import RedisChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.prompts import ChatPromptTemplate

# ---------------------------
# 配置 (环境变量)
# ---------------------------
REDIS_URL = os.getenv("REDIS_URL")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")
VECTORSTORE_PATH = os.getenv("VECTORSTORE_PATH", "faiss_store")
SESSION_TTL_SECONDS = int(os.getenv("SESSION_TTL_SECONDS", 60 * 60 * 2))  # 2小时默认

# Strapi 配置
STRAPI_BASE_URL = os.getenv("STRAPI_BASE_URL", "http://localhost:1337")
STRAPI_API_TOKEN = os.getenv("STRAPI_API_TOKEN")

if not DEEPSEEK_API_KEY:
    print("Warning: DEEPSEEK_API_KEY not set.")

# ---------------------------
# Redis 和 Session 管理
# ---------------------------
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)

# Redis 键定义
DISH_POPULARITY_KEY = "dish:popularity"
USER_HISTORY_KEY_PREFIX = "user:history:"


def make_session_key(session_id: str) -> str:
    """生成会话的 Redis 键名"""
    return f"session:{session_id}"


def update_dish_popularity(dish_id: str, increment: int = 1):
    """更新菜品的热度值"""
    redis_client.hincrby(DISH_POPULARITY_KEY, dish_id, increment)


def get_popular_dishes(top_n: int = 5) -> List[Tuple]:
    """获取热门菜品列表"""
    popular = redis_client.hgetall(DISH_POPULARITY_KEY)
    popular = {k: int(v) for k, v in popular.items()}
    sorted_dishes = sorted(popular.items(), key=lambda x: x[1], reverse=True)
    return sorted_dishes[:top_n]


def add_user_history(user_id: str, dish_id: str):
    """添加菜品到用户历史点餐记录"""
    redis_client.sadd(f"{USER_HISTORY_KEY_PREFIX}{user_id}", dish_id)


def get_user_history(user_id: str) -> List[str]:
    """获取用户的历史点餐记录"""
    return list(redis_client.smembers(f"{USER_HISTORY_KEY_PREFIX}{user_id}"))


def create_session(user_id: str, initial_state: Optional[dict] = None) -> str:
    """创建新的用户会话"""
    session_id = str(uuid.uuid4())
    now = datetime.utcnow().isoformat()
    state = {
        "session_id": session_id,
        "user_id": user_id,
        "created_at": now,
        "updated_at": now,
        "history": [],
        "preferences": {},
        "selected_dishes": [],
        "context": {},
    }
    if initial_state:
        state.update(initial_state)
    redis_client.setex(make_session_key(session_id), SESSION_TTL_SECONDS, json.dumps(state))
    return session_id


def load_session(session_id: str) -> dict:
    """加载会话数据"""
    raw = redis_client.get(make_session_key(session_id))
    if not raw:
        raise KeyError("session not found")
    redis_client.expire(make_session_key(session_id), SESSION_TTL_SECONDS)
    return json.loads(raw)


def save_session(session: dict):
    """保存会话数据"""
    session["updated_at"] = datetime.utcnow().isoformat()
    redis_client.setex(make_session_key(session["session_id"]), SESSION_TTL_SECONDS, json.dumps(session))


# ---------------------------
# Strapi 数据库集成
# ---------------------------
class StrapiClient:
    """Strapi API 客户端"""
    
    def __init__(self, base_url: str, api_token: Optional[str] = None):
        self.base_url = base_url.rstrip('/')
        self.headers = {'Content-Type': 'application/json'}
        if api_token:
            self.headers['Authorization'] = f'Bearer {api_token}'
    
    def get_dishes(self) -> List[dict]:
        """从 Strapi 获取菜品数据"""
        try:
            url = f"{self.base_url}/api/dishes"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            dishes = []
            
            # 处理 Strapi 返回的数据结构
            for item in data.get('data', []):
                attributes = item.get('attributes', {})
                dish = {
                    'dish_id': str(item.get('id')),
                    'name': attributes.get('name', ''),
                    'category': attributes.get('category', ''),
                    'price': float(attributes.get('price', 0)),
                    'tags': attributes.get('tags', []),
                    'ingredients': attributes.get('ingredients', []),
                    'desc': attributes.get('description', ''),
                    'popularity': float(attributes.get('popularity', 0.5))
                }
                dishes.append(dish)
            
            return dishes
            
        except requests.RequestException as e:
            print(f"Strapi API 调用失败: {e}")
            return self._get_fallback_menu()
        except Exception as e:
            print(f"处理 Strapi 数据失败: {e}")
            return self._get_fallback_menu()
    
    def _get_fallback_menu(self) -> List[dict]:
        """备用菜单数据"""
        return [
            {
                "dish_id": "d001",
                "name": "宫保鸡丁",
                "category": "热菜",
                "price": 38,
                "tags": ["微辣", "下饭", "家常"],
                "ingredients": ["鸡肉", "花生", "辣椒"],
                "desc": "经典川菜，鸡丁配花生，口味香辣，微甜下饭",
                "popularity": 0.9
            },
            {
                "dish_id": "d002",
                "name": "清蒸鲈鱼",
                "category": "热菜",
                "price": 88,
                "tags": ["清淡", "鲜"],
                "ingredients": ["鲈鱼", "姜", "葱"],
                "desc": "清蒸鲈鱼，鲜嫩清淡，适合老少",
                "popularity": 0.8
            },
            {
                "dish_id": "d003",
                "name": "麻婆豆腐",
                "category": "热菜",
                "price": 28,
                "tags": ["麻辣", "下饭"],
                "ingredients": ["豆腐", "牛肉末", "花椒"],
                "desc": "麻辣鲜香的川味豆腐",
                "popularity": 0.85
            },
            {
                "dish_id": "d004",
                "name": "拍黄瓜",
                "category": "凉菜",
                "price": 12,
                "tags": ["清爽", "凉菜"],
                "ingredients": ["黄瓜", "蒜", "醋"],
                "desc": "清爽凉菜，佐餐解腻",
                "popularity": 0.6
            },
            {
                "dish_id": "d005",
                "name": "西红柿炒蛋",
                "category": "热菜",
                "price": 18,
                "tags": ["家常", "清淡"],
                "ingredients": ["番茄", "鸡蛋"],
                "desc": "简单家常菜，酸甜可口",
                "popularity": 0.95
            }
        ]


# 初始化 Strapi 客户端
strapi_client = StrapiClient(STRAPI_BASE_URL, STRAPI_API_TOKEN)

# ---------------------------
# 向量存储和文档构建
# ---------------------------
def build_documents_from_menu(menu_items: List[dict]) -> List[Document]:
    """从菜单构建文档列表"""
    docs = []
    for d in menu_items:
        text = f"{d['name']} | {d['category']} | {d['price']} 元 | tags: {', '.join(d['tags'])} | desc: {d['desc']}"
        docs.append(Document(page_content=text, metadata=d))
    return docs


def init_vectorstore(rebuild: bool = False):
    """初始化 FAISS 向量库"""
    embeddings = DashScopeEmbeddings(
        model="text-embedding-v3",
        dashscope_api_key=DASHSCOPE_API_KEY
    )
    
    if rebuild or not os.path.exists(VECTORSTORE_PATH):
        # 从 Strapi 获取菜品数据
        menu_items = strapi_client.get_dishes()
        docs = build_documents_from_menu(menu_items)
        store = FAISS.from_documents(docs, embeddings)
        os.makedirs(VECTORSTORE_PATH, exist_ok=True)
        store.save_local(VECTORSTORE_PATH)
        print("Vectorstore built and saved.")
        return store
    else:
        store = FAISS.load_local(VECTORSTORE_PATH, embeddings, allow_dangerous_deserialization=True)
        print("Vectorstore loaded from disk.")
        return store


# 初始化向量存储
vector_store = init_vectorstore(rebuild=False)
retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 8})

# ---------------------------
# LLM 推荐系统
# ---------------------------
RECOMMEND_PROMPT = PromptTemplate(
    input_variables=["user_prefs_json", "context_json", "candidates_json", 
                    "current_session_dishes_json", "user_history_dishes_json", "popular_dishes_json"],
    template="""
你是餐厅点餐助手。根据用户偏好、就餐场景、当前会话已点菜品、用户历史点餐记录和热门菜品，从候选菜品中挑选 3 到 5 道推荐（按优先顺序）。
要求：
- 输出严格的 JSON（根对象）：
{{
  "recommendations": [
    {{
      "dish_id": "...",
      "name": "...",
      "price": 0,
      "reason": "...",
      "pairing": "..."
    }},
    ...
  ],
  "summary": "一句话概述推荐理由"
}}
- 过滤掉用户过敏或忌口食材（如果 user_prefs.allergies 非空）
- **优先推荐符合用户口味偏好的菜品**（如果 user_prefs 中包含口味相关信息）
- 考虑当前会话已点菜品和用户历史点餐记录，避免重复推荐
- 适当参考热门菜品，但优先满足用户偏好
- 在 reason 中简短说明"为何推荐此菜"（基于口味/价格/适合人数/搭配/用户历史偏好/热门程度）
- pairing 字段可为空，用于写"适合搭配：xx"
输入数据：
user_prefs: {user_prefs_json}
context: {context_json}
候选菜品（JSON 列表）: {candidates_json}
当前会话已点菜品（dish_id 列表）: {current_session_dishes_json}
用户历史点餐记录（dish_id 列表）: {user_history_dishes_json}
热门菜品（dish_id 和 点单次数）: {popular_dishes_json}
请直接返回 JSON，不要额外的说明文字。
"""
)


def extract_json(s: str) -> dict:
    """从字符串中提取 JSON"""
    s = s.strip()
    if not s:
        raise ValueError("输入字符串为空")
    
    # 移除可能的 Markdown 代码块标记
    if s.startswith("```json"):
        s = s[7:].strip()
    if s.startswith("```"):
        s = s[3:].strip()
    if s.endswith("```"):
        s = s[:-3].strip()
    
    try:
        return json.loads(s)
    except Exception:
        # 尝试移除可能的前缀文本
        start_json = s.find('{')
        if start_json != -1:
            try:
                return json.loads(s[start_json:])
            except:
                pass
        
        # 找第一个 { 和最后一个 }
        start = s.find("{")
        end = s.rfind("}")
        if start != -1 and end != -1 and end > start:
            sub = s[start:end+1]
            try:
                return json.loads(sub)
            except:
                pass
        
        raise ValueError(f"无法从字符串中提取有效的 JSON: {s[:100]}...")


def create_conversation_chain(session_id: str):
    """创建一个带有 Redis 历史记录的对话链"""
    def get_session_history(session_id: str):
        return RedisChatMessageHistory(
            url=REDIS_URL,
            session_id=f"conv_chain_{session_id}"
        )
    
    llm = ChatOpenAI(
        model="deepseek-chat",
        api_key=DEEPSEEK_API_KEY,
        temperature=0.7,
        max_tokens=512,
        timeout=30,
        max_retries=3,
        base_url="https://api.deepseek.com"
    )
    
    prompt = ChatPromptTemplate.from_template("{input}")
    runnable = prompt | llm
    
    with_message_history = RunnableWithMessageHistory(
        runnable=runnable,
        get_session_history=get_session_history,
        input_messages_key="input",
        history_messages_key="history"
    )
    
    return with_message_history


async def call_deepseek_recommend(user_prefs: dict, context: dict, candidates: List[dict], session_id: str) -> dict:
    """使用 DeepSeek LLM 生成推荐结果"""
    conversation = create_conversation_chain(session_id)
    
    # 获取用户信息和相关数据
    s = load_session(session_id)
    user_id = s["user_id"]
    current_session_dishes = s.get("selected_dishes", [])
    user_history_dishes = get_user_history(user_id)
    popular_dishes = get_popular_dishes(5)
    
    # 构建提示词参数
    prompt_params = {
        "user_prefs_json": json.dumps(user_prefs, ensure_ascii=False),
        "context_json": json.dumps(context, ensure_ascii=False),
        "candidates_json": json.dumps(candidates, ensure_ascii=False),
        "current_session_dishes_json": json.dumps(current_session_dishes, ensure_ascii=False),
        "user_history_dishes_json": json.dumps(user_history_dishes, ensure_ascii=False),
        "popular_dishes_json": json.dumps(popular_dishes, ensure_ascii=False)
    }
    
    prompt = RECOMMEND_PROMPT.format(**prompt_params)
    
    try:
        response = conversation.invoke(
            {"input": prompt},
            config={"configurable": {"session_id": session_id}}
        )
        
        if not response.content.strip():
            print("LLM 调用警告: 返回内容为空")
            return get_fallback_recommendations(candidates)
            
        return extract_json(response.content)
        
    except Exception as e:
        print(f"LLM 调用错误: {e}")
        return get_fallback_recommendations(candidates)


def get_fallback_recommendations(candidates: List[dict]) -> dict:
    """生成备用推荐结果"""
    cand_sorted = sorted(candidates, key=lambda x: (-x.get("popularity", 0), x.get("price", 9999)))
    recs = []
    for c in cand_sorted[:3]:
        recs.append({
            "dish_id": c["dish_id"],
            "name": c["name"],
            "price": c["price"],
            "reason": "基于热度和价格的推荐",
            "pairing": ""
        })
    return {"recommendations": recs, "summary": "基于热度和价格的默认推荐"}


# ---------------------------
# 菜品过滤和检索
# ---------------------------
def filter_menu(menu: List[dict], prefs: dict, context: dict) -> List[dict]:
    """硬过滤：按 budget、allergies、忌口标签等"""
    filtered = []
    for dish in menu:
        # 过敏原过滤
        allergies = prefs.get("allergies", [])
        if any(ing in allergies for ing in dish.get("ingredients", [])):
            continue
        
        # 价格过滤
        if prefs.get("max_price_per_dish") and dish.get("price", 0) > prefs["max_price_per_dish"]:
            continue
        
        # 口味偏好过滤
        taste_preference = prefs.get("taste")
        if taste_preference:
            dish_tags = dish.get("tags", [])
            # 用户想吃辣但菜品不辣 - 跳过
            if taste_preference.lower() == "吃辣" and not any("辣" in tag for tag in dish_tags):
                continue
            # 用户不吃辣但菜品辣 - 跳过
            elif taste_preference.lower() == "不吃辣" and any("辣" in tag for tag in dish_tags):
                continue
        
        filtered.append(dish)
    return filtered


def retriever_candidates(user_text: str, top_k: int = 8) -> List[dict]:
    """使用向量检索获取候选菜品"""
    docs = retriever.invoke(user_text)
    candidates = []
    seen = set()
    
    for doc in docs:
        meta = doc.metadata
        if meta["dish_id"] not in seen:
            seen.add(meta["dish_id"])
            candidates.append(meta)
    
    return candidates[:top_k]


# ---------------------------
# FastAPI 应用和 API 模型
# ---------------------------
app = FastAPI(title="餐厅点餐推荐服务（优化版）")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class CreateSessionReq(BaseModel):
    user_id: str
    context: Optional[dict] = {}


class UpdatePrefsReq(BaseModel):
    preferences: dict


class RecommendReq(BaseModel):
    session_id: str
    user_message: Optional[str] = None
    override_prefs: Optional[dict] = None


class SelectDishReq(BaseModel):
    session_id: str
    dish_id: str


# ---------------------------
# API 端点
# ---------------------------
@app.post("/session/create")
def api_create_session(req: CreateSessionReq):
    """创建会话"""
    sid = create_session(req.user_id, {"context": req.context})
    return {"session_id": sid}


@app.get("/session/{session_id}")
def api_get_session(session_id: str):
    """获取会话信息"""
    try:
        s = load_session(session_id)
        return s
    except KeyError:
        raise HTTPException(status_code=404, detail="session not found")


@app.post("/session/{session_id}/prefs")
def api_update_prefs(session_id: str, req: UpdatePrefsReq):
    """更新用户偏好"""
    try:
        s = load_session(session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="session not found")
    
    s["preferences"].update(req.preferences)
    s["history"].append({
        "role": "system",
        "content": f"update_prefs:{json.dumps(req.preferences, ensure_ascii=False)}",
        "ts": datetime.utcnow().isoformat()
    })
    save_session(s)
    return {"ok": True, "preferences": s["preferences"]}


@app.post("/recommend")
async def api_recommend(req: RecommendReq):
    """获取推荐菜品"""
    try:
        s = load_session(req.session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="session not found")
    
    # 处理用户偏好
    user_prefs = s.get("preferences", {}).copy()
    if req.override_prefs:
        user_prefs.update(req.override_prefs)
    
    # 提取口味偏好
    if req.user_message:
        if "吃辣" in req.user_message and "不吃辣" not in req.user_message:
            user_prefs["taste"] = "吃辣"
        elif "不吃辣" in req.user_message or "清淡" in req.user_message or "不辣" in req.user_message:
            user_prefs["taste"] = "不吃辣"
    
    # 构建检索文本
    user_text = req.user_message or "，".join([f"{k}:{v}" for k,v in user_prefs.items() if v]) or "推荐 菜品"
    
    # 获取菜品数据并过滤
    menu_items = strapi_client.get_dishes()
    filtered_menu = filter_menu(menu_items, user_prefs, s.get("context", {}))
    
    if not filtered_menu:
        return {"ok": False, "msg": "无符合偏好的菜品"}
    
    # 向量检索候选菜品
    candidates = retriever_candidates(user_text)
    filtered_ids = {m["dish_id"] for m in filtered_menu}
    candidates = [c for c in candidates if c["dish_id"] in filtered_ids]
    
    # 补充候选菜品
    if len(candidates) < 3:
        extra = sorted(filtered_menu, key=lambda x: (-x.get("popularity", 0), x.get("price", 9999)))
        for e in extra:
            if e["dish_id"] not in {c["dish_id"] for c in candidates}:
                candidates.append(e)
            if len(candidates) >= 8:
                break
    
    # 调用 LLM 生成推荐
    rec = await call_deepseek_recommend(
        user_prefs=user_prefs,
        context=s.get("context", {}),
        candidates=candidates,
        session_id=req.session_id
    )
    
    # 记录会话历史
    s["history"].extend([
        {
            "role": "user",
            "content": req.user_message or json.dumps(user_prefs, ensure_ascii=False),
            "ts": datetime.utcnow().isoformat()
        },
        {
            "role": "assistant",
            "content": json.dumps(rec, ensure_ascii=False),
            "ts": datetime.utcnow().isoformat()
        }
    ])
    save_session(s)
    
    return {"ok": True, "result": rec}


@app.post("/session/select")
def api_select_dish(req: SelectDishReq):
    """选择菜品"""
    try:
        s = load_session(req.session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="session not found")
    
    # 验证菜品存在
    menu_items = strapi_client.get_dishes()
    dish = next((d for d in menu_items if d["dish_id"] == req.dish_id), None)
    if not dish:
        raise HTTPException(status_code=404, detail="dish not found")
    
    s["selected_dishes"].append(req.dish_id)
    s["history"].append({
        "role": "user",
        "content": f"select:{req.dish_id}",
        "ts": datetime.utcnow().isoformat()
    })
    save_session(s)
    
    # 更新相关统计数据
    update_dish_popularity(req.dish_id)
    add_user_history(s["user_id"], req.dish_id)
    
    return {"ok": True, "selected": s["selected_dishes"]}


@app.post("/session/clear")
def api_clear_session(session_id: str):
    """清除会话"""
    try:
        s = load_session(session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="session not found")
    
    s["preferences"] = {}
    s["selected_dishes"] = []
    s["history"].append({
        "role": "system",
        "content": "clear_session",
        "ts": datetime.utcnow().isoformat()
    })
    save_session(s)
    return {"ok": True}


@app.get("/health")
def health():
    """健康检查"""
    return {"status": "ok"}


@app.get("/dishes")
def api_get_dishes():
    """获取所有菜品（用于调试）"""
    return {"dishes": strapi_client.get_dishes()}


@app.post("/vectorstore/rebuild")
def api_rebuild_vectorstore():
    """重建向量存储（用于更新菜品数据）"""
    global vector_store, retriever
    vector_store = init_vectorstore(rebuild=True)
    retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 8})
    return {"ok": True, "message": "Vector store rebuilt successfully"}