import os
import sys
import argparse
from dotenv import load_dotenv

# Ensure the root project folder is in the python path when run directly
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if base_dir not in sys.path:
    sys.path.append(base_dir)

from src.auto_research_brief.crew import AutoResearchBriefCrew

load_dotenv()

def run():
    """Run the crew."""
    parser = argparse.ArgumentParser(description="Auto Research Brief Pipeline - CLI Run")
    parser.add_argument("--topic", type=str, help="The topic to research.")
    parser.add_argument("--provider", type=str, choices=["openai", "gemini", "groq"], default=None, help="LLM Provider.")
    parser.add_argument("--model", type=str, help="Specific LLM Model name.")
    args = parser.parse_args()
    
    topic = args.topic
    if not topic:
        topic = input("Enter the research topic: ").strip()
    if not topic:
        print("Error: Topic cannot be empty.")
        sys.exit(1)
        
    # Auto-detect provider if not explicitly provided
    provider = args.provider
    if not provider:
        if os.environ.get("GROQ_API_KEY"):
            provider = "groq"
        elif os.environ.get("OPENAI_API_KEY"):
            provider = "openai"
        elif os.environ.get("GEMINI_API_KEY"):
            provider = "gemini"
        else:
            provider = "gemini" # default fallback
            
    model = args.model
    
    print(f"\nRunning Auto Research Brief for topic: '{topic}' using {provider}...")
    try:
        crew_instance = AutoResearchBriefCrew(
            llm_provider=provider,
            model_name=model
        )
        result = crew_instance.crew().kickoff(inputs={"topic": topic})
        
        filename = f"research_brief_{topic.replace(' ', '_').lower()}.md"
        filename = "".join(c for c in filename if c.isalnum() or c in ('_', '.', '-'))
        
        with open(filename, "w", encoding="utf-8") as f:
            f.write(str(result))
            
        print(f"\nSuccess! Research Brief saved to {filename}\n")
    except Exception as e:
        print(f"\nError running pipeline: {str(e)}\n")
        sys.exit(1)

if __name__ == "__main__":
    run()
