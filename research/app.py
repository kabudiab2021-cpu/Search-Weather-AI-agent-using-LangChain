import os
from pathlib import Path

import certifi
import requests
import streamlit as st
from dotenv import load_dotenv
from langchain import hub
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_openai import ChatOpenAI

os.environ["SSL_CERT_FILE"] = certifi.where()

_here = Path(__file__).resolve().parent
for env_path in (_here / ".env", _here.parent / ".env", Path.cwd() / ".env"):
    if env_path.exists() and env_path.stat().st_size > 0:
        load_dotenv(env_path, override=True)
        break
else:
    raise FileNotFoundError("No non-empty .env found")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
WEATHERSTACK_API_KEY = os.getenv("WEATHERSTACK_API_KEY")

if not OPENAI_API_KEY or not TAVILY_API_KEY:
    raise ValueError("OPENAI_API_KEY and TAVILY_API_KEY must be set in .env")
if not WEATHERSTACK_API_KEY:
    raise ValueError("WEATHERSTACK_API_KEY must be set in .env")

st.set_page_config(
    page_title="Agentic AI Assistant",
    page_icon=":robot_face:",
    layout="centered",
)
st.title("Agentic AI Assistant")
st.markdown("Search + Weather AI agent using LangChain")


@tool
def get_weather_data(city: str) -> str:
    """Fetch current weather data for a given city."""
    url = (
        f"https://api.weatherstack.com/current?"
        f"access_key={WEATHERSTACK_API_KEY}&query={city}"
    )
    response = requests.get(url)
    data = response.json()

    if "current" not in data:
        return f"Could not fetch weather data for {city}: {data}"

    return (
        f"City: {city}\n"
        f"Temperature: {data['current']['temperature']}°C\n"
        f"Weather: {data['current']['weather_descriptions'][0]}\n"
        f"Humidity: {data['current']['humidity']}%"
    )


@st.cache_resource
def get_agent_executor() -> AgentExecutor:
    search_tool = TavilySearchResults(max_results=2, tavily_api_key=TAVILY_API_KEY)
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0, api_key=OPENAI_API_KEY)
    prompt = hub.pull("hwchase17/react")
    tools = [search_tool, get_weather_data]
    agent = create_react_agent(llm=llm, tools=tools, prompt=prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True)


user_query = st.text_input(
    "Enter your query:",
    placeholder="e.g. Find the capital of India and its current weather",
)

if st.button("Run Agent"):
    if not user_query:
        st.warning("Please enter a query")
    else:
        with st.spinner("Thinking..."):
            try:
                agent_executor = get_agent_executor()
                response = agent_executor.invoke({"input": user_query})
                st.success("Response generated successfully")
                st.markdown("## Final Response")
                st.write(response["output"])
            except Exception as e:
                st.error(f"Error: {e}")
