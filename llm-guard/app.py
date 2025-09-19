from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from llm_guard import scan_prompt, scan_output
from llm_guard.input_scanners import Anonymize, PromptInjection, TokenLimit, Toxicity
from llm_guard.output_scanners import Deanonymize, NoRefusal, Relevance, Sensitive
from llm_guard.vault import Vault

# Initialize vault
vault = Vault()

# Define scanners
input_scanners = [Anonymize(vault), Toxicity(), TokenLimit(), PromptInjection()]
output_scanners = [Deanonymize(vault), NoRefusal(), Relevance(), Sensitive()]

# FastAPI app
app = FastAPI()

class PromptRequest(BaseModel):
    prompt: str

@app.post("/validate")
def validate(prompt_request: PromptRequest):
    try:
        prompt = prompt_request.prompt

        sanitized_prompt, results_valid, results_score = scan_prompt(input_scanners, prompt)

        if any(not result for result in results_valid.values()):
            return {"status": "blocked", "message": "Prompt is NOT valid", "scores": results_score}

        model_response = f"LLM response to: {sanitized_prompt}"

        sanitized_response, output_valid, output_score = scan_output(
            output_scanners, sanitized_prompt, model_response
        )

        if any(not result for result in output_valid.values()):
            return {"status": "blocked", "message": "Output is NOT valid", "scores": output_score}

        return {
            "status": "passed",
            "sanitized_prompt": sanitized_prompt,
            "sanitized_output": sanitized_response
        }
    except Exception as e:
        return {"status": "ERROR", "reason": str(e)}