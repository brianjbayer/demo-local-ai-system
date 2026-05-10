# Python script demonstrating LangChain Ollama agents with tools

import os

# General environment variable handling
def require_env(name: str) -> str:
    """Get Required Environment Variable Value"""
    env_var_value = os.getenv(name)
    if not env_var_value:
        raise RuntimeError(f"{name} is not set")
    return env_var_value.strip()

# - Custom Tool Definitions -
from langchain.tools import tool

import datetime

@tool
def get_current_datetime(format: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Returns the current date and time, formatted according to the provided Python strftime format string.
    Use this tool whenever the user asks for the current date, time, or both.
    Example format strings: '%Y-%m-%d' for date, '%H:%M:%S' for time.
    If no format is specified, defaults to '%Y-%m-%d %H:%M:%S'.
    """
    try:
        return datetime.datetime.now().strftime(format)
    except Exception as e:
        return f"Error formatting date/time: {e}"

import urllib.request

@tool
def get_weather(city) -> str:
    """Returns the weather in the specified city as a string."""
    url = f"https://wttr.in/{city}?format=3"
    try:
        with urllib.request.urlopen(url) as response:
            return response.read().decode('utf-8').strip()
    except Exception as e:
        return f"Error retrieving weather for {city}: {e}"

# List of tools the agent can use
tools = [get_current_datetime, get_weather]
print("...Custom tools defined")

# - LLM for Agent -
from langchain_ollama import ChatOllama

def get_agent_llm(server_url, model_name, temperature=0):
    """Initializes the ChatOllama model for the agent."""
    # Ensure Ollama server is running (ollama serve)
    llm = ChatOllama(
        base_url=server_url,
        model=model_name,
        temperature=temperature # Lower temperature for more predictable tool use
        # Consider increasing num_ctx if expecting long conversations or complex reasoning
        # num_ctx=8192
    )
    print(f"...Initialized Agent's ChatOllama {model_name} LLM at {server_url}")
    return llm

# - The Agent with LLM and Tools (Prompt) -
from langchain.agents import create_agent

def build_agent(agent_llm, tools, prompt):
    """Builds the tool-calling agent runnable."""
    agent = create_agent(
        model=agent_llm,
        tools=tools,
        system_prompt=prompt
    )
    return agent

# - Agent Messaging -
# Messages to Agent (query)
def build_agent_message(message):
    return {
        "messages": [{"role": "user", "content": message}]
    }

# Response from Agent
def get_messages(class_name, response):
    messages = [m for m in response["messages"] if m.__class__.__name__ == class_name]
    return messages

def last_message_content(messages, default="no response"):
    if not messages:
        return default
    return getattr(messages[-1], "content", default)

def query_agent(agent, query):
    print(f"\n{query}")
    response = agent.invoke(build_agent_message(query))
    tool_response = last_message_content(get_messages("ToolMessage", response))
    agent_response = last_message_content(get_messages("AIMessage", response))
    print(f"---")
    print(f"agent response: {agent_response}")
    print(f" tool response: {tool_response}")

# --- Main ---
ollama_llm_url = require_env("OLLAMA_LLM_HOST")
ollama_llm_model = require_env("OLLAMA_LLM_MODEL")

agent_llm = get_agent_llm(ollama_llm_url, ollama_llm_model)

basic_tools_agent_prompt = (
    "You are a helpful assistant."
    "Use tools when appropriate."
    "When using tool outputs, preserve all symbols and emojis exactly as returned."
)

# No-tools query
query_agent(
    build_agent(agent_llm, tools, basic_tools_agent_prompt),
    "Tell me a dad joke"
)

# Weather tool query - keep tool-returned emojis
query_agent(
    build_agent(agent_llm, tools, basic_tools_agent_prompt),
    "What is the weather in Hoboken?"
)

# Time query - coerce 12-hour time
time_agent_prompt = (
    basic_tools_agent_prompt
    + "\nWhen expressing time, always use 12-hour format with AM/PM (e.g., 3:05 PM), never 24-hour time (e.g., 15:05)."
    "If a tool returns time in 24-hour format, convert it before responding."
    "Preserve accuracy when converting times and do not omit seconds if they are provided."
    "If the time is ambiguous or missing timezone context, do not assume—ask for clarification."
)
query_agent(
    build_agent(agent_llm, tools, time_agent_prompt),
    "What time is it?"
)


