# Multi-Agent Research Assistant

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![LangChain](https://img.shields.io/badge/LangChain-Agent-1C3C3C?style=flat-square)
![Groq](https://img.shields.io/badge/Groq-LLaMA_3.3_70B-F55036?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?style=flat-square&logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## Overview

This project implements a multi-agent research pipeline that takes any topic as input and produces a structured, critic-reviewed research report. Four specialised components work in sequence: a search agent retrieves relevant sources from the web, a reader agent scrapes and extracts deeper content from the most relevant URL, a writer chain synthesises the gathered research into a formatted report, and a critic chain evaluates the output and provides a scored review with actionable feedback.

The pipeline is exposed through both a command-line interface and a Streamlit web application.

---

## Pipeline Architecture

```
User Input (topic)
       |
  Search Agent         <-- Tavily web search, returns titles, URLs, snippets
       |
  Reader Agent         <-- Scrapes the most relevant URL for deeper content
       |
  Writer Chain         <-- LLM chain: synthesises research into a structured report
       |
  Critic Chain         <-- LLM chain: scores and reviews the report
       |
  Final Output         <-- Report + critic feedback returned to UI
```

---

## Project Structure

```
multi-agent-research/
│
├── agents.py           # Search agent, reader agent, writer chain, critic chain
├── pipeline.py         # Orchestrates the four-step research pipeline
├── tools.py            # LangChain tools: web_search (Tavily) and scrape_url
├── app.py              # Streamlit web interface
├── requirements.txt
└── .gitignore
```

---

## Agents and Chains

**Search Agent** (`build_search_agent`)
Uses the `web_search` tool powered by the Tavily API to retrieve up to five recent and relevant results for a given topic. Returns titles, URLs, and content snippets.

**Reader Agent** (`build_reader_agent`)
Uses the `scrape_url` tool to fetch and parse the full text of the most relevant URL identified by the search agent. Strips scripts, styles, nav, and footer elements before returning up to 3000 characters of clean content.

**Writer Chain** (`writer_chain`)
A LangChain prompt chain that receives the combined search results and scraped content, then produces a structured report with an introduction, a minimum of three key findings, a conclusion, and a sources section.

**Critic Chain** (`critic_chain`)
A LangChain prompt chain that evaluates the generated report and responds with a score out of ten, a list of strengths, areas to improve, and a one-line verdict.

All agents and chains run on **LLaMA 3.3 70B** served via the Groq inference API.

---

## Installation

```bash
# Clone the repository
git clone https://github.com/Teja-3011-dot/multi-agent-research.git
cd multi-agent-research

# Create and activate a virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file in the project root with the following keys:

```
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

- Groq API key: [console.groq.com](https://console.groq.com)
- Tavily API key: [app.tavily.com](https://app.tavily.com)

---

## Usage

**Command line**

```bash
python pipeline.py
```

You will be prompted to enter a research topic. The pipeline will print the output of each step to the terminal.

**Streamlit app**

```bash
streamlit run app.py
```

Navigate to [http://localhost:8501](http://localhost:8501) to use the web interface.

---

## Dependencies

```
langchain
langchain-groq
langchain-core
tavily-python
requests
beautifulsoup4
streamlit
python-dotenv
rich
```

---

## Author

Teja — [github.com/Teja-3011-dot](https://github.com/Teja-3011-dot)
