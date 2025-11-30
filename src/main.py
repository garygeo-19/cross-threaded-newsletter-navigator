import argparse
import json
from src.core.orchestrator import EditorInChief
from src.agents.collector import CollectorAgent
from src.agents.parser import IngestionAgent
from src.agents.link_runner import LinkRunnerAgent
from src.agents.librarian import LibrarianAgent
from src.agents.tagger import TaggerAgent
from src.agents.synthesis import SynthesisAgent
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

def main():
    parser = argparse.ArgumentParser(description="Newsletter Aggregator Cluster Interpreter")
    parser.add_argument("--output", default="output.json", help="Path to save the output JSON")
    args = parser.parse_args()

    # Initialize Agents
    collector = CollectorAgent()
    parser_agent = IngestionAgent()
    link_runner = LinkRunnerAgent()
    librarian = LibrarianAgent()
    tagger = TaggerAgent()
    synthesis = SynthesisAgent()

    # Initialize Orchestrator
    editor = EditorInChief(
        collector=collector,
        parser=parser_agent,
        link_runner=link_runner,
        librarian=librarian,
        tagger=tagger,
        synthesis=synthesis
    )

    # Run the pipeline
    summaries, newsletters = editor.run_pipeline(hours=24, max_results=20)
    
    # Save output
    output_data = {
        "clusters": [s.dict() for s in summaries],
        "newsletters": [n.dict() for n in newsletters]
    }
    
    # Convert datetime objects to string for JSON serialization
    def json_serial(obj):
        from datetime import datetime
        if isinstance(obj, datetime):
            return obj.isoformat()
        raise TypeError (f"Type {type(obj)} not serializable")

    with open(args.output, "w") as f:
        json.dump(output_data, f, indent=2, default=json_serial)

    print(f"Successfully saved {len(summaries)} summaries and {len(newsletters)} newsletters to {args.output}")

if __name__ == "__main__":
    main()
