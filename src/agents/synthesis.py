from typing import List, Any
from src.core.interfaces import Agent
from src.core.types import Cluster, MasterSummary
from src.core.llm import LLMClient

class SynthesisAgent(Agent):
    """
    The Synthesis Agent (Editor-in-Chief).
    Generates the final master summary for each cluster.
    """
    
    def __init__(self):
        super().__init__(name="Synthesis")
        self.llm = LLMClient()

    def process(self, input_data: Any) -> MasterSummary:
        """
        Input: Cluster object.
        Output: MasterSummary object.
        """
        if not isinstance(input_data, Cluster):
            self.log("Invalid input type. Expected Cluster.", level="ERROR")
            return None

        cluster = input_data
        self.log(f"Synthesizing cluster: {cluster.main_topic}")
        
        # Prepare text for LLM
        stories_text = "\n\n".join([f"Title: {s.title}\nSummary: {s.summary}" for s in cluster.stories])
        
        # Generate summary using LLM
        llm_summary = self.llm.summarize_cluster(stories_text)
        
        summary = MasterSummary(
            cluster_id=cluster.id,
            title=cluster.main_topic,
            takeaway=llm_summary,
            angle_analysis="Multiple perspectives found (Stub).",
            sources=cluster.stories,
            tags=cluster.tags
        )
        
        return summary
