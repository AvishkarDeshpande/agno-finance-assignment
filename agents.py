# agents.py
import os
import asyncio
from typing import Any, Optional
from dotenv import load_dotenv
from agno.agent import Agent
from agno.team import Team

# Load environment variables
load_dotenv()

# --- Import Groq LLM ---
try:
    from langchain_groq import ChatGroq
except ImportError:
    raise ImportError("Install Groq provider first: pip install langchain_groq")

# --- Build Groq model for LangChain ---
def build_langchain_groq_llm(model_name: str = "llama-3.1-8b-instant", temperature: float = 0.0):
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        raise EnvironmentError("GROQ_API_KEY not set in .env")

    return ChatGroq(
        api_key=groq_api_key,
        model=model_name,
        temperature=temperature
    )

# --- Agent Builder ---
def make_agents(model_name: str = "llama-3.1-8b-instant"):
    llm = build_langchain_groq_llm(model_name, temperature=0.2)

    data_agent = Agent(
        name="Data Analyst",
        role="Analyze structured financial data to find trends, compute metrics, and summarize datasets.",
        model=f"groq:{model_name}",
        instructions=[
            "1. Parse and summarize data columns.",
            "2. Compute KPIs such as growth %, avg revenue, profit margin.",
            "3. Return a clean structured summary with trends."
        ],
    )

    risk_agent = Agent(
        name="Risk Evaluator",
        role="Assess financial risk using metrics like volatility, drawdown, Sharpe ratio, and VaR.",
        model=f"groq:{model_name}",
        instructions=[
            "1. Compute volatility, Sharpe ratio, max drawdown.",
            "2. Assess risk categories and provide interpretation."
        ],
    )

    strategist_agent = Agent(
        name="Market Strategist",
        role="Propose strategic recommendations from financial and risk analysis.",
        model=f"groq:{model_name}",
        instructions=[
            "1. Summarize main financial health indicators.",
            "2. Recommend 2-3 actionable strategies.",
            "3. Conclude with an overall outlook."
        ],
    )

    return data_agent, risk_agent, strategist_agent


# --- Team Builder ---
def make_team(model_name: str = "llama-3.1-8b-instant"):
    data_agent, risk_agent, strategist_agent = make_agents(model_name)

    team = Team(
        name="Finance Analysis Team",
        model=f"groq:{model_name}",
        members=[data_agent, risk_agent, strategist_agent],
        instructions=[
            "Coordinate the workflow among agents:",
            "1. Data Analyst summarizes the dataset.",
            "2. Risk Evaluator interprets and computes financial risks.",
            "3. Market Strategist integrates both to form final recommendations.",
            "Return a cohesive, structured report."
        ],
        markdown=False,
        show_members_responses=True,
    )
    return team


# --- Run Synchronously ---
def run_team_sync(team, input_payload: str, stream: bool = False):
    """
    Run the team's analysis synchronously and return the combined textual output.
    """
    async def _run():
        return await team.aprint_response(input=input_payload, stream=stream)

    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    return loop.run_until_complete(_run())