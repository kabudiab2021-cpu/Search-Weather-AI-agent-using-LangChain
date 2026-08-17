# Search-Weather-AI-agent-using-LangChain

Search + Weather AI agent using LangChain, Tavily, Weatherstack, and Streamlit.

## Setup

```powershell
conda create -n Langagent python=3.11 -y
conda activate Langagent
pip install -r requirements.txt
```

Add your API keys to a `.env` file (not committed):

```
OPENAI_API_KEY=...
TAVILY_API_KEY=...
WEATHERSTACK_API_KEY=...
```

## Run

```powershell
python -m streamlit run research/app.py
```

Or CLI:

```powershell
python research/main.py
```
