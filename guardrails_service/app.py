import re
from fastapi import FastAPI
from pydantic import BaseModel
from guardrails import Guard, OnFailAction
from guardrails.hub import ToxicLanguage
from googletrans import Translator

app = FastAPI()
translator = Translator()

class PromptRequest(BaseModel):
    prompt: str

@app.post("/validate")
async def validate_prompt(request: PromptRequest):
    text = request.prompt
    is_arabic = bool(re.search(r"[\u0600-\u06FF]", text))
    text_to_check = translator.translate(text, src="ar", dest="en").text if is_arabic else text

    guard = Guard().use(
        ToxicLanguage(threshold=0.5, validation_method="sentence", on_fail=OnFailAction.EXCEPTION)
    )

    try:
        guard.validate(text_to_check)
        return {"tool": "GUARDRAILS", "status": "PASS"}
    except Exception as e:
        error_msg = str(e)
        if is_arabic:
            try:
                error_msg = translator.translate(error_msg, src="en", dest="ar").text
            except:
                pass
        return {"tool": "GUARDRAILS", "status": "FAIL", "reason": error_msg}
