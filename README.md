# Newsletter Aggregator & Cluster Interpreter

A sophisticated AI-powered tool that aggregates newsletters from your Gmail, extracts distinct stories using LLMs, clusters them semantically using vector embeddings, and visualizes the news landscape in an interactive dashboard.

## Features

-   **Smart Extraction**: Uses Gemini Flash 2.5 to parse complex newsletters into atomic stories.
-   **Vector Clustering**: Groups related stories using `sentence-transformers` (all-MiniLM-L6-v2) and **DBSCAN** for noise handling and outlier detection.
-   **Interactive Visualization**:
    -   **Treemap**: View hierarchical topics with dynamic HSL coloring based on recency.
    -   **Cluster Map**: 2D scatter plot of the news landscape with size and brightness encoding.
-   **LLM Titles & Tagging**: Automatically generates catchy titles and classifies clusters into taxonomy categories (Tech, AI, Politics, etc.).
-   **Rate Limit Mitigation**: Built-in delays and retry logic to handle API quotas gracefully.
-   **Granular Progress**: Real-time status updates during long-running pipeline tasks.

## Prerequisites

-   **Python 3.11+** (Recommended via Conda)
-   **Google Cloud Project** with Gmail API enabled.
-   **Google AI Studio API Key** (for Gemini).

## Installation

1.  **Clone the repository** (if applicable) or navigate to the project directory.

2.  **Create a Conda Environment**:
    ```bash
    conda create -y -n newsletter_env python=3.11
    conda activate newsletter_env
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

1.  **Environment Variables**:
    Create a `.env` file in the root directory:
    ```bash
    GOOGLE_API_KEY=your_gemini_api_key_here
    ```

2.  **Gmail Credentials**:
    -   Download your `credentials.json` (OAuth 2.0 Client ID) from Google Cloud Console.
    -   Place it in the root directory.
    -   On first run, a browser window will open to authenticate and generate `token.json`.

## Usage

### Starting the Server

1.  Activate the environment:
    ```bash
    conda activate newsletter_env
    ```

2.  Run the Flask server:
    ```bash
    python -m src.server
    ```
    The server will start at `http://localhost:8081`.

### Using the Dashboard

1.  Open `http://localhost:8081` in your browser.
2.  **Run Pipeline**:
    -   Select "Lookback" (e.g., 24 Hours) and "Max Emails" (e.g., 20).
    -   Click **Run Pipeline**.
    -   Watch the status updates in the UI.
3.  **Explore**:
    -   **Treemap**: Click blocks to see stories. Darker colors = newer stories.
    -   **Cluster Map**: Explore the spatial relationship of topics.
    -   **Cards**: Read synthesized summaries with AI-generated titles.
    -   **Email Log**: View original emails and their extracted stories.

## Architecture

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

-   **Collector**: Fetches emails via Gmail API.
-   **Parser**: Extracts stories using LLM.
-   **Librarian**: Clusters stories using Vector Embeddings & **DBSCAN**.
-   **Tagger**: Classifies clusters using LLM.
-   **Synthesis**: Generates summaries using LLM.
-   **Orchestrator**: Manages the pipeline flow.
-   **Server**: Flask backend serving the frontend and API.

## Troubleshooting

-   **Rate Limits**: If you see "Quota exceeded", the system will auto-retry. A 2-second delay is enforced between calls to mitigate this.
-   **Server Crash**: If the server stops (e.g., due to memory issues during clustering), simply restart it with `python -m src.server`.
