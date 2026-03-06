from langchain_deepseek import ChatDeepSeek
from config import DEEPSEEK_API_KEY, MODEL_NAME

def get_llm():
    return ChatDeepSeek(
        model=MODEL_NAME,
        api_key=DEEPSEEK_API_KEY,
        temperature=0
    )
