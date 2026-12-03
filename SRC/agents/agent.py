from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from SRC.tools.tools import web_search, scrape_url
from dotenv import load_dotenv

load_dotenv()

#model initialization
llm = ChatGoogleGenerativeAI(
    model='gemini-3.5-flash-lite',
    temperature=0.0
)

# Agent Creation: Search Agent
def build_search_agent():
    #system prmpt refines on how agents work
    system_prompt = '''You are a focused web research agent. Use the `web_search` tool to find 
                       recent, reliable facts. Always include source URLs in your final answer.'''
    
    return create_agent(
        model=llm,
        tools=[web_search],
        system_prompt=system_prompt,
    )

# Agent Creation: Reading Agent
def build_reader_agent():
    #system prmpt refines on how agents work
    system_prompt = '''You are a focused web scraping and content extraction agent.
                       Use the `scrape_url` tool to read and extract detailed information from the provided webpage URLs.
                       Summarize the key findings accurately and cite the exact URL you scraped.'''
    
    return create_agent(
        model=llm,
        tools=[scrape_url],
        system_prompt=system_prompt,
    )

# writer chain:  No tools only formating and tone.
writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        '''You are an expert research writer. Write clear, well-structured, and insightful reports.
Rely strictly on the provided research—do not invent facts, statistics, or URLs that are not present in the source material.'''
    ),
    (
        "human",
        '''Write a detailed research report on the topic below.

Topic: {topic}

Research gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 4 well-explained points)
- Conclusion
- Bibliography (list all important/relevant URLs from the research used for the report)

Be detailed, factual, and professional.'''
    ),
])

# Input Dict -> writer_prompt -> llm -> StrOutputParser() -> Final String
# LCEL Chain: writer Chain 
writer_chain = writer_prompt | llm | StrOutputParser()

critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        '''You are a strict, detail-oriented research editor and quality critic.
Evaluate the submitted research report objectively for structure, clarity, depth, and factual grounding.
Provide constructive, actionable feedback—do not rewrite the entire report yourself.'''
    ),
    (
        "human",
        '''Review the research report below and evaluate it against these criteria:
1. Structure: Does it clearly include an Introduction, Key Findings (at least 4 well-explained points), Conclusion, and Bibliography?
2. Depth & Clarity: Are the arguments detailed, logical, and free of fluff or vague claims?
3. Citations: Are all claims properly backed by URLs in the Bibliography, with no unsupported statements?

Report to review:
{report}

Respond in this exact format:

Score: x/100

Strengths:
- ...
- ...
- ...
- ...

Areas of Improvement:
- ...
- ...
- ...
- ...

One Line Verdict:
- ...'''
    ),
])

#LCEL Chian: Critic chian
critic_chain = critic_prompt | llm | StrOutputParser()