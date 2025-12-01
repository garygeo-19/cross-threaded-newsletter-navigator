from flask import Flask, request, jsonify, send_from_directory
import os
import json
import threading
from dotenv import load_dotenv
from src.core.orchestrator import EditorInChief
from src.agents.collector import CollectorAgent
from src.agents.parser import IngestionAgent
from src.agents.link_runner import LinkRunnerAgent
from src.agents.librarian import LibrarianAgent
from src.agents.tagger import TaggerAgent
from src.agents.synthesis import SynthesisAgent

load_dotenv()

app = Flask(__name__, static_folder='frontend')

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)
OUTPUT_FILE = os.path.join(PROJECT_ROOT, 'output.json')
TAXONOMY_FILE = os.path.join(BASE_DIR, 'config', 'taxonomy.json')

# Global Status
PIPELINE_STATUS = {
    "status": "idle", # idle, running, error
    "message": "Ready",
    "progress": 0
}
PIPELINE_LOGS = []

# Initialize Agents (Lazy loading or global)
# We initialize them here to be ready for the API
collector = CollectorAgent()
parser = IngestionAgent()
link_runner = LinkRunnerAgent()
librarian = LibrarianAgent()
tagger = TaggerAgent()
synthesis = SynthesisAgent()
orchestrator = EditorInChief(collector, parser, link_runner, librarian, tagger, synthesis)

def run_pipeline_background(hours, max_results):
    global PIPELINE_STATUS, PIPELINE_LOGS
    PIPELINE_STATUS["status"] = "running"
    PIPELINE_STATUS["message"] = "Starting pipeline..."
    PIPELINE_STATUS["progress"] = 0
    PIPELINE_LOGS = [] # Clear logs on new run
    
    def update_status(msg):
        import datetime
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {msg}"
        PIPELINE_STATUS["message"] = msg
        PIPELINE_LOGS.append(log_entry)
        print(f"[Server] {msg}")

    try:
        summaries, newsletters = orchestrator.run_pipeline(hours=hours, max_results=max_results, status_callback=update_status)
        
        # Save output
        output_data = {
            "clusters": [s.model_dump() for s in summaries],
            "newsletters": [n.model_dump() for n in newsletters]
        }
        with open(OUTPUT_FILE, "w") as f:
            json.dump(output_data, f, indent=2, default=str)
            
        PIPELINE_STATUS["status"] = "idle"
        PIPELINE_STATUS["message"] = f"Completed. Processed {len(newsletters)} newsletters, created {len(summaries)} clusters."
        PIPELINE_STATUS["progress"] = 100
        update_status("Pipeline finished successfully.")
        
    except Exception as e:
        PIPELINE_STATUS["status"] = "error"
        PIPELINE_STATUS["message"] = f"Error: {str(e)}"
        update_status(f"Error: {str(e)}")
        print(f"[Server Error] {e}")

@app.route('/')
def serve_index():
    return send_from_directory('frontend', 'index.html')

@app.route('/output.json')
def serve_output():
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, 'r') as f:
            data = json.load(f)
        return jsonify(data)
    return jsonify({"error": "output.json not found"}), 404

@app.route('/api/taxonomy', methods=['GET'])
def get_taxonomy():
    if os.path.exists(TAXONOMY_FILE):
        with open(TAXONOMY_FILE, 'r') as f:
            data = json.load(f)
        return jsonify(data)
    return jsonify({}), 200

@app.route('/api/taxonomy', methods=['POST'])
def save_taxonomy():
    try:
        new_taxonomy = request.json
        with open(TAXONOMY_FILE, 'w') as f:
            json.dump(new_taxonomy, f, indent=2)
        return jsonify({"status": "success", "message": "Taxonomy saved."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/refresh', methods=['POST'])
def refresh_data():
    global PIPELINE_STATUS
    if PIPELINE_STATUS["status"] == "running":
        return jsonify({"status": "error", "message": "Pipeline is already running."}), 409
    
    data = request.json or {}
    hours = int(data.get("hours", 24))
    max_results = int(data.get("max_results", 20))
    
    thread = threading.Thread(target=run_pipeline_background, args=(hours, max_results))
    thread.start()
    
    return jsonify({"status": "success", "message": "Pipeline started."})

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify(PIPELINE_STATUS)

@app.route('/api/logs', methods=['GET'])
def get_logs():
    return jsonify(PIPELINE_LOGS)

if __name__ == '__main__':
    print(f"Starting server on http://localhost:8081")
    app.run(port=8081, debug=True)
