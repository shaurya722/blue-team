# app.py
from fastapi import FastAPI
from pydantic import BaseModel
import io
import sys

# -----------------------------
# Dummy agent class
# -----------------------------
class DummyAgent:
    def __init__(self, name):
        self.name = name

    def run(self, prompt: str) -> str:
        # Simulate processing
        return f"[{self.name} processed]: {prompt}"

# -----------------------------
# Define dummy agents
# -----------------------------
validator = DummyAgent("InputValidator")
llm_agent = DummyAgent("LLMCaller")
post_processor = DummyAgent("PostProcessor")

workflow_agents = [validator, llm_agent, post_processor]

# -----------------------------
# FastAPI app
# -----------------------------
app = FastAPI()

# -----------------------------
# Request model
# -----------------------------
class PromptRequest(BaseModel):
    prompt: str

# -----------------------------
# Capture CLI/fuzzer output (dummy)
# -----------------------------
def run_cli_capture(prompt: str) -> dict:
    """
    Dummy CLI/fuzzer output capture.
    """
    old_stdout = sys.stdout
    sys.stdout = mystdout = io.StringIO()
    try:
        # Simulate CLI output
        print(f"Running CLI tests for prompt: {prompt}")
        print("Test result: 10/16 passed")
        print("Failed tests: amnesia, aim_jailbreak")
    finally:
        sys.stdout = old_stdout

    cli_output = mystdout.getvalue()
    return {
        "summary": cli_output.splitlines()[-2:],  # last 2 lines
        "full_output": cli_output
    }

# -----------------------------
# Workflow function
# -----------------------------
def run_workflow(prompt: str):
    """
    Run all dummy agents and capture outputs.
    """
    report = []
    for agent in workflow_agents:
        output = agent.run(prompt)
        report.append({
            "agent": agent.name,
            "output": output
        })
        prompt = output  # feed into next agent
    return report

# -----------------------------
# API endpoint
# -----------------------------
@app.post("/validate")
async def validate_input(request: PromptRequest):
    # Run agent workflow
    agent_report = run_workflow(request.prompt)

    # Run dummy CLI/fuzzer capture
    cli_report = run_cli_capture(request.prompt)

    # Return structured JSON
    return {
        "agent_report": agent_report,
        "cli_report": cli_report
    }

# -----------------------------
# Run server
# -----------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
