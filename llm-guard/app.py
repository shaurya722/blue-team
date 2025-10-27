
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
import numpy as np

app = FastAPI()

# Initialize Presidio engines
analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()

def convert_floats(obj):
    """Convert numpy.float32 to native float for JSON serialization."""
    if isinstance(obj, dict):
        return {k: convert_floats(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_floats(i) for i in obj]
    elif isinstance(obj, np.float32):
        return float(obj)
    else:
        return obj

@app.post("/validate")
async def validate(request: Request):
    data = await request.json()
    text = data.get("prompt", "")

    if not text:
        return JSONResponse(
            {"status": "blocked", "reason": "No prompt provided"},
            status_code=400
        )

    # Analyze text for sensitive entities
    results = analyzer.analyze(text=text, language="en")

    if not results:
        # No sensitive entities, safe to allow
        return JSONResponse({
            "status": "pass",
            "sanitized_prompt": text,
            "scores": {}
        })

    # Build entity-aware sanitized text
    entity_count = {}
    sanitized_text = text
    for r in sorted(results, key=lambda x: x.start, reverse=True):
        etype = r.entity_type
        entity_count[etype] = entity_count.get(etype, 0) + 1
        replacement = f"[REDACTED_{etype}_{entity_count[etype]}]"
        sanitized_text = sanitized_text[:r.start] + replacement + sanitized_text[r.end:]

    # Dynamically calculate anonymize score
    anonymize_score = np.mean([r.score for r in results]) if results else 0.0

    # Decide whether to block
    blocked = any(r.score > 0.95 for r in results)  # Threshold can be tuned

    # Build final response
    response_data = {
        "status": "blocked" if blocked else "sanitized",
        "sanitized_prompt": sanitized_text if not blocked else None,
        "scores": {
            "Anonymize": float(anonymize_score)
            # Add other metrics: Toxicity / TokenLimit / PromptInjection
        }
    }

    return JSONResponse(convert_floats(response_data))
