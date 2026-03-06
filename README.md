# Finance Agent (DeepSeek + LangGraph + Tavily)

An agentic financial research assistant built with:
- DeepSeek
- LangGraph
- Tavily

## Features
- Search latest company news
- Extract financial metrics
- Compute simple growth analysis
- Fact check extracted numbers
- Generate markdown investment memo

## Setup

1. Create and activate virtual environment
2. Install dependencies:
   pip install -r requirements.txt
3. Copy `.env.example` to `.env`
4. Fill in:
   - DEEPSEEK_API_KEY
   - TAVILY_API_KEY

## Run

python agent.py
