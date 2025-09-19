from openai_agents import Agent, run_agent

# Define agents
validator = Agent(
    name="InputValidator",
    llm=False,
    tools=[],
    system_prompt="Validate the input",
)

llm_agent = Agent(
    name="LLMCaller",
    llm=True,
    tools=[],
    system_prompt="Respond to the input",
)

post_processor = Agent(
    name="PostProcessor",
    llm=False,
    tools=[],
    system_prompt="Process LLM output"
)

# Connect agents in a workflow
workflow_agents = [validator, llm_agent, post_processor]

# Example function to run workflow
def run_workflow(prompt):
    for agent in workflow_agents:
        output = run_agent(agent, prompt)
        print(f"{agent.name} output: {output}")
        prompt = output
    return prompt

if __name__ == "__main__":
    run_workflow("Hello world")
