import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from main import ask_question

# 创建FastAPI应用
app = FastAPI(title="DeepSeek API", description="调用DeepSeek模型的API接口")

# 定义请求模型
class QuestionRequest(BaseModel):
    question: str

# 定义响应模型
class AnswerResponse(BaseModel):
    answer: str

# 定义API接口
@app.post("/ask", response_model=AnswerResponse)
async def ask_endpoint(request: QuestionRequest):
    try:
        # 调用模型获取回答
        answer = ask_question(request.question)
        return AnswerResponse(answer=answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"调用模型时出错: {str(e)}")

# 根路径接口
@app.get("/")
async def root():
    return {"message": "欢迎使用DeepSeek API，请访问/docs查看接口文档"}

# 启动服务器
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)