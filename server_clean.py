from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from typing import List, Optional

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

from dotenv import load_dotenv
load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

session_store = {}

def get_session_history(session_id: str) -> InMemoryChatMessageHistory:
    if session_id not in session_store:
        session_store[session_id] = InMemoryChatMessageHistory()
    return session_store[session_id]

class Goal(BaseModel):
    id: int
    text: str
    category: str

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"
    api_key: Optional[str] = None
    system_instruction: Optional[str] = (
        "You are a helpful and patient math teacher. You explain concepts clearly, "
        "step-by-step. If the user asks non-math questions, politely steer them back to math."
    )

class ChatResponse(BaseModel):
    reply: str

@app.get("/api/goals", response_model=List[Goal])
async def get_goals():
    goals = [
        {"id": 1, "text": "Finish Prompt Engineering Course", "category": "Prompt Engineering"},
        {"id": 2, "text": "FastApi as a server", "category": "FastApi"},
        {"id": 3, "text": "Chatbot using Langchain", "category": "Langchain"},
    ]
    return goals

@app.get("/api/message")
async def get_message():
    return {"message": "Heyy arwa and tala :) !"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    user_message = request.message
    session_id = request.session_id
    system_instruction = request.system_instruction
    api_key = os.getenv("OPENAI_API_KEY") or request.api_key

    if api_key:
        try:
            llm = ChatOpenAI(api_key=api_key, model="gpt-3.5-turbo")
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_instruction),
                MessagesPlaceholder(variable_name="history"),
                ("user", "{input}")
            ])
            chain = prompt | llm | StrOutputParser()
            with_message_history = RunnableWithMessageHistory(
                chain,
                get_session_history,
                input_messages_key="input",
                history_messages_key="history",
            )
            response_text = with_message_history.invoke(
                {"input": user_message},
                config={"configurable": {"session_id": session_id}},
            )
            return {"reply": response_text}
        except Exception as e:
            print(f"Error in chatbot: {e}")
            return {"reply": f"Error: Something went wrong with my brain. ({str(e)})"}

    history = get_session_history(session_id)
    history.add_user_message(user_message)
    msg_lower = user_message.lower()
    reply = ""
    if "hello" in msg_lower or "hi" in msg_lower:
        reply = (
            "Hello! I am your Math Teacher (Free Mode). Ask me any math question "
            "(like '2 + 2' or '10 * 5')."
        )
    elif all(c in set("0123456789+-*/(). ") for c in user_message.strip()):
        try:
            result = eval(user_message)
            reply = f"The answer is {result}. (Free Mode Calculation)"
        except Exception:
            pass
    if not reply:
        reply = (
            "I am in Free Mode (no API Key). I can solve simple math like '5 + 5'. "
            "For complex explanations, please provide an OpenAI API Key!"
        )
    history.add_ai_message(reply)
    return {"reply": reply}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
