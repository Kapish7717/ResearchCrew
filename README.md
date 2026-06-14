# 🧠 Auto Research Brief (CrewAI Multi-Agent Pipeline)

An autonomous multi-agent orchestration pipeline built with **CrewAI** designed to compile, critique, and synthesize highly structured, verified research briefs on any topic. 

This repository leverages the standard CrewAI project package structure and integrates support for **Groq**, **Google Gemini**, and **OpenAI** LLM models, along with dynamic web-searching providers (**Tavily** & **DuckDuckGo**).

---

## 🔄 How It Works (Pipeline Architecture)

The project utilizes a sequential workflow comprising three specialized, collaborative agents:

```mermaid
graph TD
    A[User Inputs Topic] --> B[Researcher Agent]
    B -->|1. Searches & Scrapes Web| C[Raw Research Markdown]
    C --> D[Analyst / Critic Agent]
    D -->|2. Identifies Gaps & Resolves Gaps| E[Refined Fact Report]
    E --> F[Writer Agent]
    F -->|3. Synthesizes & Polishes Report| G[Final Research Brief]
```

1. **Researcher Agent (`Senior Lead Researcher`)**: Conducts initial web queries and scrapes content to assemble a broad, raw list of facts, dates, figures, and reference URLs.
2. **Analyst/Critic Agent (`Strategic Analyst and Critic`)**: Evaluates the researcher's output for inaccuracies, logical gaps, or contradictions, executing targeted follow-up searches to resolve anomalies himself.
3. **Writer Agent (`Senior Technical Writer`)**: Formulates the verified facts and critical additions into a professional, publication-ready research brief.

---

## ✨ Features

- 📁 **Proper CrewAI Folder Structure**: Separates logic (`crew.py`) from configuration (`agents.yaml` and `tasks.yaml`) for clean, production-ready maintainability.
- ⚡ **Streamlit Dashboard**: A dark glassmorphic UI featuring secure API key overrides, model parameter sliders, and a thread-safe live console capturing logs in real-time.
- 🚀 **Multi-Provider Support**: Supports Gemini, OpenAI, and Groq backends (with a built-in `cache_breakpoint` bypass hotfix for Groq/LiteLLM compatibility).
- 🔍 **Dynamic Search Engines**: Automatically upgrades search queries to Tavily's premium API if a key is provided, falling back to a free DuckDuckGo search tool if not.

---

## 📁 Project Directory

```text
multi_agent_research/
├── .env.example             # Template for API keys
├── requirements.txt         # Package dependencies
├── agent.py                 # Streamlit adapter & root CLI entry
├── app.py                   # Streamlit dashboard
├── run.bat                  # Windows startup batch file
└── src/
    └── auto_research_brief/
        ├── __init__.py
        ├── crew.py           # Decorator-driven Crew definition (CrewBase)
        ├── main.py           # Standard CLI run entry
        ├── config/
        │   ├── agents.yaml   # Decoupled agent definitions
        │   └── tasks.yaml    # Decoupled task definitions
        └── tools/
            ├── __init__.py
            └── custom_tool.py# Web search and scraping tools
```

---

## ⚙️ Installation & Setup

Ensure you have **Python 3.12** and **uv** installed.

1. **Clone or navigate to the repository folder:**
   ```bash
   cd multi_agent_research
   ```

2. **Configure environment variables:**
   Copy the example environment file and fill in your API keys:
   ```bash
   copy .env.example .env
   ```
   *Example `.env` structure:*
   ```env
   GROQ_API_KEY=gsk_your_groq_key_here
   TAVILY_API_KEY=tvly-your_tavily_key_here
   ```

3. **Install dependencies and activate the environment:**
   Using `uv` (recommended):
   ```bash
   uv venv --python 3.12
   .\.venv\Scripts\Activate.ps1   # Windows PowerShell
   uv pip install -r requirements.txt
   ```

---

## 🚀 Usage

### 🖥️ Option A: Streamlit Web UI (Recommended)
Launch the interactive web application by running the batch launcher or executing:
```bash
streamlit run app.py
```
This launches a browser window where you can choose LLM backends, input keys securely, specify search engines, and watch the agents collaborate in real-time.

### 💻 Option B: Command Line Interface (CLI)
Run the script directly from your terminal:
```bash
python agent.py --topic "Fusion Energy Breakthroughs"
```
The script will automatically detect active keys in your `.env` file, choose the correct provider (Groq/Gemini/OpenAI), and save the markdown output as `research_brief_<topic>.md`.

---

## 🧩 Customization

To modify agent backstories or task guidelines, tweak the respective configuration files under `src/auto_research_brief/config/`:
- **Modify Agents**: Edit [`agents.yaml`](file:///c:/Kapish/multi_agent_research/src/auto_research_brief/config/agents.yaml) to customize agent personas or goals.
- **Modify Tasks**: Edit [`tasks.yaml`](file:///c:/Kapish/multi_agent_research/src/auto_research_brief/config/tasks.yaml) to define custom deliverables, rules, or inputs.

---

## 📄 License
This project is open-source and available under the [MIT License](https://opensource.org/licenses/MIT).
