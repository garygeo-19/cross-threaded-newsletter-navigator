from typing import List, Any
from src.core.interfaces import Agent
from src.core.types import Story

class LinkRunnerAgent(Agent):
    """
    The Link Runner Agent (Retrieval Agent).
    Fetches full content from URLs found in stories.
    """
    
    def __init__(self):
        super().__init__(name="LinkRunner")

    def process(self, input_data: Any) -> List[Story]:
        """
        Input: List of Story objects.
        Output: List of Story objects (enriched).
        """
        if not isinstance(input_data, list):
            self.log("Invalid input type. Expected List[Story].", level="ERROR")
            return []

        stories = input_data
        self.log(f"Processing {len(stories)} stories for link expansion...")
        
        # MVP Stub: Just pass through for now.
        # Future: Use requests/BeautifulSoup or a headless browser to fetch URL content.
        
        for story in stories:
            if story.url:
                self.log(f"Fetching content for {story.url} (STUB)")
                # story.content += "\n[Full content fetched...]"
        
        return stories
