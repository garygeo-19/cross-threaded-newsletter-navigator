from typing import List
from src.core.types import Newsletter, Story, Cluster, MasterSummary
from src.core.interfaces import Agent

class EditorInChief:
    """
    The Orchestrator Agent.
    Manages the workflow from ingestion to synthesis.
    """
    
    def __init__(self, 
                 collector: Agent,
                 parser: Agent,
                 link_runner: Agent,
                 librarian: Agent,
                 tagger: Agent,
                 synthesis: Agent):
        self.collector = collector
        self.parser = parser
        self.link_runner = link_runner
        self.librarian = librarian
        self.tagger = tagger
        self.synthesis = synthesis

    def run_pipeline(self, hours: int = 24, max_results: int = 20, status_callback=None) -> List[MasterSummary]:
        """
        Executes the full newsletter processing pipeline.
        
        Args:
            hours: Lookback window in hours.
            max_results: Maximum number of emails to fetch.
            status_callback: Optional function to report status (str).
        """
        def report(msg):
            print(msg)
            if status_callback:
                status_callback(msg)

        report("--- Starting Newsletter Pipeline ---")
        
        # 1. Collection
        report(f"1. Collecting newsletters (Last {hours}h, Max {max_results})...")
        newsletters: List[Newsletter] = self.collector.process(None, hours=hours, max_results=max_results)
        report(f"   Collected {len(newsletters)} newsletters.")
        
        if not newsletters:
            report("No newsletters found. Pipeline stopping.")
            return [], []

        # 2. Parsing (Decomposition)
        report("2. Parsing stories...")
        all_stories: List[Story] = []
        for i, nl in enumerate(newsletters):
            report(f"   Parsing newsletter {i+1}/{len(newsletters)}: {nl.subject[:30]}...")
            stories = self.parser.process(nl)
            all_stories.extend(stories)
        report(f"   Extracted {len(all_stories)} atomic stories.")

        # 3. Link Running (Context Augmentation)
        report("3. Fetching full content (Link Runner)...")
        enriched_stories = self.link_runner.process(all_stories)
        
        # 4. Clustering (Librarian)
        report("4. Clustering stories...")
        clusters: List[Cluster] = self.librarian.process(enriched_stories)
        report(f"   Formed {len(clusters)} clusters.")

        # 5. Tagging
        report("5. Tagging clusters...")
        tagged_clusters = self.tagger.process(clusters, status_callback=report)

        # 6. Synthesis
        report("6. Synthesizing master summaries...")
        summaries = []
        for i, cluster in enumerate(tagged_clusters):
            if i % 5 == 0:
                report(f"   Synthesizing cluster {i+1}/{len(tagged_clusters)}...")
            summary = self.synthesis.process(cluster)
            if summary:
                summaries.append(summary)
                
        report("--- Pipeline Complete ---")
        return summaries, newsletters
