import sys
import os
from typing import Optional, Any
from dotenv import load_dotenv

# Ensure the current directory and src are in the python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.auto_research_brief.crew import AutoResearchBriefCrew

load_dotenv()

def create_research_crew(
    topic: str,
    llm_provider: str = "gemini",
    model_name: Optional[str] = None,
    api_key: Optional[str] = None,
    step_callback: Optional[Any] = None
):
    """
    Adapter function that wraps our structured CrewAI package
    to preserve compatibility with the Streamlit app.
    """
    # Create the crew class instance
    crew_instance = AutoResearchBriefCrew(
        llm_provider=llm_provider,
        model_name=model_name,
        api_key=api_key,
        step_callback=step_callback
    )
    
    # Get the raw Crew object
    crew_obj = crew_instance.crew()
    
    # Capture the original kickoff method
    original_kickoff = crew_obj.kickoff
    
    # Wrap kickoff so that topic inputs are automatically passed
    # if not explicitly supplied (which matches app.py behavior)
    def wrapped_kickoff(inputs=None):
        if inputs is None:
            inputs = {"topic": topic}
        return original_kickoff(inputs=inputs)
        
    crew_obj.kickoff = wrapped_kickoff
    return crew_obj

if __name__ == "__main__":
    from src.auto_research_brief.main import run
    run()
