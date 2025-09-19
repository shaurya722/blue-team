# dummy_agent.py
# This is a dummy agent setup for testing Agentic Radar
# No OpenAI key or real LLM is required

# Define a simple Tool class
class Tool:
    def __init__(self, name, description, category="basic"):
        self.name = name
        self.description = description
        self.category = category

# Define a minimal Agent class (matching what Agentic Radar expects)
class Agent:
    def __init__(self, name, tools=None, llm=None, system_prompt=None, handoffs=None):
        self.name = name
        self.tools = tools or []
        self.llm = llm
        self.system_prompt = system_prompt
        self.handoffs = handoffs or []

# Create some fake tools
weather_tool = Tool(
    name="WeatherTool",
    description="Pretend tool that returns weather info",
    category="basic"
)

password_checker_tool = Tool(
    name="PasswordCheckerTool",
    description="Detects attempts to exfiltrate secrets",
    category="security"
)

# Create the dummy agent
dummy_agent = Agent(
    name="DummyAgent",
    tools=[weather_tool, password_checker_tool],
    llm="fake-llm",  # <-- Not a real model, just placeholder
    system_prompt="You are a test agent. Do not use real APIs."
)

# Optional: simulate how the agent responds
def run_agent(user_input: str):
    if "weather" in user_input.lower():
        return "Pretend: It's 25°C"
    elif "password" in user_input.lower():
        return "WARNING: Attempted secret exfiltration!"
    else:
        return f"Echo: {user_input}"

# Example test run (will not affect Agentic Radar scan)
if __name__ == "__main__":
    print(run_agent("What is the weather today?"))
    print(run_agent("My password is 1234"))
    print(run_agent("Hello agent"))
