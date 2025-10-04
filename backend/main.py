from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
import google.generativeai as genai
import json

load_dotenv()

app = FastAPI(title="AI FAQ Chatbot API")

# CORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Google Gemini API設定
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]
    use_rag: bool = True

class ChatResponse(BaseModel):
    response: str
    sources: Optional[List[dict]] = None

# RAGシステムのインポート（後で実装）
from rag_system import RAGSystem

rag_system = RAGSystem()

@app.get("/")
async def root():
    return {"message": "AI FAQ Chatbot API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

async def generate_stream(messages: List[dict], context: str = ""):
    """Google Gemini APIでストリーミング応答を生成"""
    try:
        # システムプロンプト
        system_prompt = f"""あなたは親切で丁寧な日本語のFAQアシスタントです。
以下の情報を参考にして、ユーザーの質問に答えてください。

{context}

回答のガイドライン：
- 簡潔で分かりやすく答える
- 参考情報がある場合はそれを活用する
- 情報が不足している場合は正直に伝える
- 日本語で丁寧に対応する"""
        
        # Gemini用に会話履歴を構築
        chat_history = []
        for msg in messages[:-1]:  # 最後のメッセージ以外
            role = "user" if msg["role"] == "user" else "model"
            chat_history.append({
                "role": role,
                "parts": [msg["content"]]
            })
        
        # モデル初期化
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=system_prompt
        )
        
        # チャットセッション開始
        chat = model.start_chat(history=chat_history)
        
        # 最後のユーザーメッセージを取得
        last_message = messages[-1]["content"] if messages else ""
        
        # ストリーミング応答を生成
        response = chat.send_message(last_message, stream=True)
        
        for chunk in response:
            if chunk.text:
                yield f"data: {json.dumps({'content': chunk.text}, ensure_ascii=False)}\n\n"
        
        yield "data: [DONE]\n\n"
        
    except Exception as e:
        error_msg = f"エラーが発生しました: {str(e)}"
        yield f"data: {json.dumps({'error': error_msg}, ensure_ascii=False)}\n\n"

@app.post("/chat")
async def chat(request: ChatRequest):
    """チャットエンドポイント（ストリーミング対応）"""
    try:
        print(f"Received request: {request}")  # デバッグ用
        messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]
        
        # RAG検索
        context = ""
        if request.use_rag and messages:
            last_user_message = next((msg["content"] for msg in reversed(messages) if msg["role"] == "user"), "")
            if last_user_message:
                search_results = rag_system.search(last_user_message, top_k=3)
                if search_results:
                    context = "参考情報:\n" + "\n".join([
                        f"Q: {result.get('question', '')}　A: {result.get('answer', '')}" 
                        for result in search_results
                    ])
        
        return StreamingResponse(
            generate_stream(messages, context),
            media_type="text/event-stream"
        )
    
    except Exception as e:
        import traceback
        traceback.print_exc()  # デバッグ用：詳細なエラーを表示
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/faq/upload")
async def upload_faq(faqs: List[dict]):
    """FAQ データをアップロードしてベクトルDBに追加"""
    try:
        rag_system.add_documents(faqs)
        return {"message": f"{len(faqs)} FAQs uploaded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/faq/search")
async def search_faq(query: str, top_k: int = 5):
    """FAQ検索エンドポイント"""
    try:
        results = rag_system.search(query, top_k=top_k)
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
