# Multi-Agent Research Pipeline

An autonomous 4-agent research assistant built with **LangChain**, **LangGraph**, and **Streamlit**. Given a topic, the system discovers reliable web sources, scrapes full article content with a 3-tier fallback pipeline, synthesizes a structured research report with citations, and runs an automated critic review.

## Architecture

1. **Search Agent** (`build_search_agent`) — Finds recent, reliable web sources for the given topic.
2. **Reader Agent** (`build_reader_agent`) — Selects the most relevant URL from the search results and scrapes deeper content (using `trafilatura`, `readability-lxml`, and `BeautifulSoup` fallbacks).
3. **Writer Chain** (`writer_chain`) — Combines search findings and scraped context into a structured report (Introduction, Key Findings, Conclusion, Bibliography).
4. **Critic Chain** (`critic_chain`) — Reviews the generated report and returns quality feedback.

## Project Structure

    .
    ├── .streamlit/
    │   └── config.toml         # Matte black & purple theme configuration
    ├── SRC/
    │   └── agents/
    │       └── agent.py        # Search, Reader, Writer, and Critic definitions
    ├── app.py                  # Streamlit web interface
    └── requirements.txt        # Python dependencies

## Setup

    # Create the virtual environment
    uv venv multi --python 3.11

    # Activate the env [macOS / Linux]
    source multi/bin/activate

    # Activate the env [Windows]
    multi\Scripts\activate

    # Install dependencies
    uv pip install -r requirements.txt

## Usage

### Run the Streamlit App

    streamlit run app.py

### Run via Python

    from SRC.agents.agent import build_search_agent, build_reader_agent, writer_chain, critic_chain
    # Or import your run_research_pipeline(topic) function directly

## UI Features

- **Live 4-Stage Pipeline Stepper:** Tracks each agent (`Waiting` → `In progress…` → `Completed`) in real time.
- **Executive Summary Metrics:** Displays pipeline status, report word count, and total execution time.
- **Tabbed Research Dossier:** Separates the Final Report, Critic Review, Search Sources, and raw Scraped Context.
- **Markdown Export:** One-click download of the final report as a `.md` file.
- **Custom Theme:** Matte black & purple palette with **Poppins** typography (configured via `.streamlit/config.toml` and custom CSS in `app.py`).