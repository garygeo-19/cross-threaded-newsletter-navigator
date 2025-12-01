# System Architecture

## Agentic Workflow

```mermaid
graph TD
    User([User]) -->|Trigger Pipeline| Server[Server API]
    Server -->|Start Thread| Orch[EditorInChief<br/>(Orchestrator)]
    
    subgraph "Phase 1: Ingestion"
        Orch -->|1. Fetch Emails| Coll[CollectorAgent]
        Coll -->|Gmail API| GMail((Gmail))
        GMail -->|Raw Emails| Coll
        Coll -->|List[Newsletter]| Orch
    end
    
    subgraph "Phase 2: Processing"
        Orch -->|2. Parse Stories| Parser[IngestionAgent]
        Parser -->|LLM Extraction| Gemini1((Gemini Flash))
        Gemini1 -->|Atomic Stories| Parser
        Parser -->|List[Story]| Orch
        
        Orch -->|3. Enrich Content| Runner[LinkRunnerAgent]
        Runner -->|Fetch URLs| Web((Web))
        Web -->|Full Text| Runner
        Runner -->|List[Story] Enriched| Orch
    end
    
    subgraph "Phase 3: Organization"
        Orch -->|4. Cluster Stories| Lib[LibrarianAgent]
        Lib -->|Embeddings| SBERT(SentenceTransformer)
        SBERT -->|Vectors| Lib
        Lib -->|Clustering| DBSCAN(DBSCAN Algo)
        DBSCAN -->|Grouped Stories| Lib
        Lib -->|List[Cluster]| Orch
        
        Orch -->|5. Tag Clusters| Tagger[TaggerAgent]
        Tagger -->|Classify| Gemini2((Gemini Flash))
        Gemini2 -->|Tags| Tagger
        Tagger -->|List[Cluster] Tagged| Orch
    end
    
    subgraph "Phase 4: Synthesis"
        Orch -->|6. Summarize| Synth[SynthesisAgent]
        Synth -->|Generate Title/Summary| Gemini3((Gemini Flash))
        Gemini3 -->|Title & Summary| Synth
        Synth -->|MasterSummary| Orch
    end
    
    Orch -->|Save| JSON[(output.json)]
    JSON -->|Read| Frontend[Frontend Dashboard]
    
    style Orch fill:#f9f,stroke:#333,stroke-width:2px
    style Gemini1 fill:#cff,stroke:#333,stroke-width:2px
    style Gemini2 fill:#cff,stroke:#333,stroke-width:2px
    style Gemini3 fill:#cff,stroke:#333,stroke-width:2px
    style JSON fill:#ff9,stroke:#333,stroke-width:2px
```
