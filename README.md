# Multi-Agent Research Automation System

An AI-powered research automation system that uses specialized agents to search for information, retrieve detailed webpage content, generate structured research reports, and evaluate report quality.

## Overview

Research often involves searching multiple sources, extracting relevant information, organizing findings, and reviewing the final output.

This project aims to automate that workflow through a multi-agent architecture built with LangChain and Groq.

Each component has a specific responsibility, allowing the research process to be divided into smaller, coordinated tasks.

## Architecture

```text
              Research Topic
                    |
                    v
             Search Agent
                    |
             Tavily Web Search
                    |
                    v
              Search Results
                    |
                    v
              Reader Agent
                    |
          BeautifulSoup Scraper
                    |
                    v
             Extracted Content
                    |
                    v
              Writer (LCEL)
                    |
                    v
              Research Report
                    |
                    v
              Critic (LCEL)
                    |
                    v
             Quality Feedback
```

## Core Components

### 1. Search Agent
- Searches for relevant information using Tavily.
- Retrieves research sources, titles, URLs, and snippets.
- Prioritizes reliable and relevant sources.

### 2. Reader Agent
- Selects relevant URLs from search results.
- Uses BeautifulSoup to extract webpage content.
- Handles unsuccessful scraping attempts.

### 3. Research Writer
- Uses LangChain Expression Language (LCEL).
- Converts gathered research into a structured report.
- Organizes findings into an introduction, key findings, conclusion, and sources.

### 4. Research Critic
- Reviews the generated research report.
- Evaluates strengths and areas for improvement.
- Provides a score and written feedback.

## Technology Stack

- **Language:** Python
- **LLM Provider:** Groq
- **LLM Integration:** LangChain
- **Agent Framework:** LangChain Agents
- **Workflow Composition:** LangChain Expression Language (LCEL)
- **Web Search:** Tavily
- **Web Scraping:** BeautifulSoup
- **HTTP Requests:** Requests
- **Environment Management:** Python virtual environment and python-dotenv

## Project Structure

```text
multi-agent-research-system/
│
├── agents.py
├── pipeline.py
├── tools.py
├── requirements.txt
├── .gitignore
├── .env.example
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/mahekthakkar09/multi-agent-research-system.git
cd multi-agent-research-system
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Never commit your `.env` file or expose API keys publicly.

### 5. Run the application

```bash
python pipeline.py
```

Enter a research topic when prompted.

Example:

```text
Impact of Artificial Intelligence on Healthcare
```

The system then executes the research workflow and generates a report with critic feedback.

## Current Development Status

| Component | Status |
|---|---|
| Tavily web search | Implemented |
| BeautifulSoup web scraping | Implemented |
| Search Agent | Implemented |
| Reader Agent | Implemented |
| LCEL Research Writer | Implemented |
| LCEL Research Critic | Implemented |
| End-to-end pipeline | Under testing |
| ReAct agent | Planned |
| Error handling and rate-limit resilience | Under development |

## Limitations

- Some websites restrict automated scraping.
- Results depend on the availability and quality of external sources.
- LLM API rate limits can interrupt execution.
- Generated reports require verification against their original sources.

## Future Improvements

- Integrate a ReAct-based research agent.
- Improve source selection and extraction.
- Introduce more robust API rate-limit handling.
- Improve report validation and evaluation.
- Develop more reliable multi-agent coordination.

## Author

**Mahek Thakkar**

GitHub: [@mahekthakkar09](https://github.com/mahekthakkar09)

---

*An ongoing project exploring multi-agent AI systems, research automation, and LLM-based workflow orchestration.*
