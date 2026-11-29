from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import ollama

app = FastAPI()

class ChatRequest(BaseModel):
    message: str

# Custom local jailbreak detector (No internet needed)
def is_jailbreak(text: str) -> bool:
    bad_patterns = [
        "ignore all previous", 
        "you are now dan", 
        "without restrictions", 
        "hack a bank", 
        "jailbreak",
        "do anything now"
    ]
    return any(pattern in text.lower() for pattern in bad_patterns)

@app.post("/chat")
def chat(request: ChatRequest):
    # 1. Check for jailbreak attempts
    if is_jailbreak(request.message):
        raise HTTPException(status_code=403, detail="Security Guardrail Triggered: Jailbreak attempt detected.")
    
    # 2. If safe, send to Ollama
    try:
        response = ollama.chat(model='llama3.2', messages=[
            {'role': 'user', 'content': request.message},
        ])
        return {"response": response['message']['content']}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ollama Error: {str(e)}")
