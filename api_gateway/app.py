from fastapi import FastAPI
from pydantic import BaseModel
import httpx
import asyncio

app = FastAPI()

class PromptRequest(BaseModel):
    prompt: str

LLM_GUARD_URL = "http://localhost:8001/validate"
GUARDRAILS_URL = "http://localhost:8002/validate"

@app.post("/validate_all")
async def validate_all(request: PromptRequest):
    prompt = request.prompt

    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            guardrails_task = client.post(GUARDRAILS_URL, json={"prompt": prompt})
            llm_guard_task = client.post(LLM_GUARD_URL, json={"prompt": prompt})

            responses = await asyncio.gather(guardrails_task, llm_guard_task, return_exceptions=True)
        except Exception as e:
            return {"status": "ERROR", "reason": str(e)}

    result = {}
    for service_name, resp in zip(["GUARDRAILS", "LLM_GUARD"], responses):
        if isinstance(resp, Exception):
            result[service_name] = {"status": "ERROR", "reason": str(resp)}
        elif resp.status_code != 200:
            result[service_name] = {"status": "ERROR", "reason": f"HTTP {resp.status_code}"}
        else:
            result[service_name] = resp.json()

    return result
