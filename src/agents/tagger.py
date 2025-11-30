from typing import List, Any
from src.core.interfaces import Agent
from src.core.types import Cluster
from src.core.llm import LLMClient

class TaggerAgent(Agent):
    """
    The Tagger Agent (Taxonomy Agent).
    Assigns tags to clusters using LLM classification.
    """
    
    def __init__(self):
        super().__init__(name="Tagger")
        self.taxonomy_file = "src/config/taxonomy.json"
        self.taxonomy = self._load_taxonomy()
        self.llm = LLMClient()

    def _load_taxonomy(self):
        import json
        import os
        if os.path.exists(self.taxonomy_file):
            with open(self.taxonomy_file, "r") as f:
                return json.load(f)
        return {}

    def process(self, input_data: Any, status_callback=None) -> List[Cluster]:
        """
        Input: List of Cluster objects.
        Output: List of Cluster objects (enriched with tags).
        """
        if not isinstance(input_data, list):
            self.log("Invalid input type. Expected List[Cluster].", level="ERROR")
            return []

        clusters = input_data
        self.log(f"Tagging {len(clusters)} clusters...")
        
        if not self.taxonomy:
            self.log("Taxonomy not loaded. Using default fallback.", level="WARNING")
        
        for i, cluster in enumerate(clusters):
            # Report progress
            if i % 5 == 0 and status_callback:
                status_callback(f"Tagging cluster {i+1}/{len(clusters)}...")

            # Combine title and story titles for context
            text = f"Cluster Title: {cluster.main_topic}\n"
            text += "Stories:\n" + "\n".join([f"- {s.title}: {s.summary}" for s in cluster.stories])
            
            # Use LLM to classify
            found_tags = self.llm.classify_cluster(text, self.taxonomy)
            
            cluster.tags.extend(found_tags)
            
            if not cluster.tags:
                cluster.tags.append("General")
                
        return clusters
