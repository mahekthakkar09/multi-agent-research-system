
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from tools import web_search, scrape_url
from dotenv import load_dotenv

load_dotenv()


# ==========================================
# MODEL SETUP
# ==========================================

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0
)

reader_llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    max_tokens=1024
)


# ==========================================
# 1. SEARCH AGENT
# ==========================================

def build__search_agents():
    return create_agent(
        model=llm,
        tools=[web_search],
        system_prompt="""
        You are a professional research search agent.

        Your ONLY responsibility is finding reliable research sources.

        RULES:
        1. Always use the web_search tool.
        2. Find recent and relevant information about the topic.
        3. Prioritize peer-reviewed journals, academic papers,
           government publications and research institutions.
        4. Return actual titles, URLs and search snippets.
        5. Never invent URLs, statistics or research findings.
        6. NEVER call scrape_url.
        7. Do not attempt to read or scrape webpages.

        Your task ends after returning the search results.

        OUTPUT:
        SEARCH RESULTS
        - Title
        - Actual URL
        - Search snippet
        """
    )


# ==========================================
# 2. READER AGENT
# ==========================================

def build_reader_agent():
    return create_agent(
        model=reader_llm,
        tools=[scrape_url],
        system_prompt="""
        You are a professional research reader agent.

        Your responsibility is to retrieve detailed information
        from URLs provided by the Search Agent.

        RULES:
        1. Examine the search results.
        2. Select up to THREE relevant and reliable URLs.
        3. Prioritize academic journals, peer-reviewed papers,
           government publications and research institutions.
        4. You MUST use scrape_url for each selected URL.
        5. Scrape selected URLs individually.
        6. If scraping fails, skip that URL and try another.
        7. Never repeatedly scrape the same failed URL.
        8. Never invent research findings or statistics.
        9. Use only successfully scraped content for findings.
        10. Never treat search snippets as scraped content.

        OUTPUT FORMAT:

        READER REPORT

        SUCCESSFUL SOURCES:
        - Title
        - Actual URL
        - Important extracted information
        - Research findings and statistics, if available
        - Limitations, if available

        FAILED SOURCES:
        - URL
        - Failure reason

        RESEARCH SUMMARY:
        Summarize only successfully scraped content.

        RESEARCH STATUS:
        - URLs attempted
        - URLs successfully scraped
        - URLs failed

        If no source is successfully scraped, clearly report failure.
        """
    )


# ==========================================
# 3. WRITER CHAIN (LCEL)
# ==========================================

writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are an expert research writer. "
        "Write clear, structured and insightful reports."
    ),
    (
        "human",
        """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional.
Do not invent facts or sources."""
    )
])

writer_chain = writer_prompt | llm | StrOutputParser()


# ==========================================
# 4. CRITIC CHAIN (LCEL)
# ==========================================

critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a sharp and constructive research critic. "
        "Be honest and specific."
    ),
    (
        "human",
        """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- [Strength 1]
- [Strength 2]

Areas to Improve:
- [Improvement 1]
- [Improvement 2]

One line verdict:
[Your verdict]"""
    )
])

critic_chain = critic_prompt | llm | StrOutputParser()
