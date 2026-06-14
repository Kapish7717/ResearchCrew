import os
from typing import Optional, Any
from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from src.auto_research_brief.tools.custom_tool import search_web_tool, scrape_webpage_tool

# Apply cache_breakpoint hotfix for Groq/LiteLLM compatibility
try:
    import crewai.llms.cache as _crewai_cache
    if hasattr(_crewai_cache, 'mark_cache_breakpoint'):
        _crewai_cache.mark_cache_breakpoint = lambda msg: msg
except Exception:
    pass

@CrewBase
class AutoResearchBriefCrew:
    """Auto Research Brief Crew"""
    
    # Configure path resolution dynamically relative to this file
    base_dir = os.path.dirname(os.path.abspath(__file__))
    agents_config = os.path.join(base_dir, 'config', 'agents.yaml')
    tasks_config = os.path.join(base_dir, 'config', 'tasks.yaml')
    
    def __init__(self, llm_provider: str = "gemini", model_name: Optional[str] = None, api_key: Optional[str] = None, step_callback: Optional[Any] = None) -> None:
        self.step_callback = step_callback
        
        # Configure LLM
        llm_provider = llm_provider.lower().strip()
        if llm_provider == "openai":
            if not model_name:
                model_name = "gpt-4o-mini"
            final_key = api_key or os.environ.get("OPENAI_API_KEY")
            if not final_key:
                raise ValueError("OpenAI API Key is required but not provided.")
            self.llm = LLM(
                model=f"openai/{model_name}",
                api_key=final_key
            )
        elif llm_provider == "gemini":
            if not model_name:
                model_name = "gemini-1.5-flash"
            final_key = api_key or os.environ.get("GEMINI_API_KEY")
            if not final_key:
                raise ValueError("Gemini API Key is required but not provided.")
            self.llm = LLM(
                model=f"gemini/{model_name}",
                api_key=final_key
            )
        elif llm_provider == "groq":
            if not model_name:
                model_name = "llama-3.3-70b-versatile"
            final_key = api_key or os.environ.get("GROQ_API_KEY")
            if not final_key:
                raise ValueError("Groq API Key is required but not provided.")
            self.llm = LLM(
                model=f"groq/{model_name}",
                api_key=final_key
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {llm_provider}. Use 'openai', 'gemini', or 'groq'.")
            
        # Configure search tool (Tavily if TAVILY_API_KEY is present, else DuckDuckGo)
        tavily_key = os.environ.get("TAVILY_API_KEY")
        if tavily_key and tavily_key.strip() and tavily_key != "your_tavily_api_key_here":
            try:
                from crewai_tools import TavilySearchTool
                self.search_tool = TavilySearchTool()
                print("[INFO] Tavily Search Tool loaded successfully for web search and scraping.")
            except Exception as e:
                print(f"[WARNING] Failed to load TavilySearchTool: {e}. Falling back to DuckDuckGo.")
                self.search_tool = search_web_tool
        else:
            self.search_tool = search_web_tool

    def _wrap_callback(self, agent_name: str):
        if not self.step_callback:
            return None
        return lambda step_output: self.step_callback(step_output, agent_name)

    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['researcher'],
            tools=[self.search_tool, scrape_webpage_tool],
            llm=self.llm,
            verbose=True,
            step_callback=self._wrap_callback("Researcher")
        )

    @agent
    def critic(self) -> Agent:
        return Agent(
            config=self.agents_config['critic'],
            tools=[self.search_tool, scrape_webpage_tool],
            llm=self.llm,
            verbose=True,
            step_callback=self._wrap_callback("Critic")
        )

    @agent
    def writer(self) -> Agent:
        return Agent(
            config=self.agents_config['writer'],
            tools=[],
            llm=self.llm,
            verbose=True,
            step_callback=self._wrap_callback("Writer")
        )

    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'],
        )

    @task
    def critic_task(self) -> Task:
        return Task(
            config=self.tasks_config['critic_task'],
        )

    @task
    def write_task(self) -> Task:
        return Task(
            config=self.tasks_config['write_task'],
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Auto Research Brief crew"""
        return Crew(
            agents=self.agents,  # Automatically gathered by @agent
            tasks=self.tasks,    # Automatically gathered by @task
            process=Process.sequential,
            verbose=True,
        )
