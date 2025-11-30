from typing import List, Any
import re
from src.core.interfaces import Agent
from src.core.types import Newsletter, Story
from src.core.llm import LLMClient

class IngestionAgent(Agent):
    """
    The Ingestion & Parsing Agent (Decomposition Agent).
    Splits newsletters into atomic stories using LLM extraction.
    """
    
    def __init__(self):
        super().__init__(name="IngestionParser")
        self.llm = LLMClient()

    def process(self, input_data: Any) -> List[Story]:
        """
        Input: A Newsletter object.
        Output: A list of Story objects.
        """
        if not isinstance(input_data, Newsletter):
            self.log("Invalid input type. Expected Newsletter.", level="ERROR")
            return []

        newsletter = input_data
        self.log(f"Parsing newsletter: {newsletter.subject}")
        
        # Use LLM to extract stories
        extracted_data = self.llm.extract_stories(newsletter.content)
        
        stories = []
        if not extracted_data:
            self.log("LLM extraction failed or returned empty. Falling back to simple split.", level="WARNING")
            # Fallback logic could go here, or just return empty.
            # For now, let's assume LLM works or we accept the failure.
            # Re-implementing a basic fallback just in case.
            sections = newsletter.content.split('\n\n')
            for section in sections:
                if len(section.strip()) > 100:
                    stories.append(Story(
                        newsletter_id=newsletter.id,
                        title=section.strip()[:50] + "...",
                        summary=section.strip()[:200] + "...",
                        content=section,
                        source=newsletter.source,
                        tags=["fallback"],
                        created_at=newsletter.received_at
                    ))
        else:
            for item in extracted_data:
                story = Story(
                    newsletter_id=newsletter.id,
                    title=item.get('title', 'Untitled'),
                    summary=item.get('summary', 'No summary provided.'),
                    content=item.get('summary', ''), # LLM summary is the content for now
                    source=newsletter.source,
                    tags=item.get('tags', []),
                    created_at=newsletter.received_at
                )
                stories.append(story)

        self.log(f"Extracted {len(stories)} stories from {newsletter.subject}")
        return stories
