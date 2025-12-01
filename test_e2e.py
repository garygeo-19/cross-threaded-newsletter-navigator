import urllib.request
import json
import time
import sys

BASE_URL = "http://localhost:8081"

def make_request(endpoint, method="GET", data=None):
    url = f"{BASE_URL}{endpoint}"
    req = urllib.request.Request(url, method=method)
    req.add_header('Content-Type', 'application/json')
    
    if data:
        json_data = json.dumps(data).encode('utf-8')
        req.data = json_data

    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        raise e
    except urllib.error.URLError as e:
        print(f"Error calling {url}: {e}")
        return None

def test_pipeline():
    print("1. Triggering Pipeline...")
    # Use a small number of emails for speed
    try:
        response = make_request("/api/refresh", method="POST", data={"hours": 24, "max_results": 5})
        if response and response.get("status") == "success":
            print("Pipeline triggered successfully.")
        else:
            print("Failed to trigger pipeline (unknown error).")
            sys.exit(1)
    except urllib.error.HTTPError as e:
        if e.code == 409:
            print("Pipeline already running. Proceeding to polling...")
        else:
            print(f"Error triggering pipeline: {e}")
            sys.exit(1)

    print("2. Polling Status...")
    while True:
        status = make_request("/api/status")
        if not status:
            print("Failed to get status.")
            sys.exit(1)
            
        state = status.get("status")
        msg = status.get("message")
        progress = status.get("progress")
        
        print(f"Status: {state} | Progress: {progress}% | Message: {msg}")
        
        if state == "idle" and progress == 100:
            print("Pipeline completed.")
            break
        elif state == "error":
            print(f"Pipeline failed with error: {msg}")
            sys.exit(1)
            
        time.sleep(2)

    print("3. Verifying Output...")
    output = make_request("/output.json")
    if not output:
        print("Failed to get output.json")
        sys.exit(1)
        
    clusters = output.get("clusters", [])
    newsletters = output.get("newsletters", [])
    
    print(f"Found {len(clusters)} clusters and {len(newsletters)} newsletters.")
    
    if not clusters:
        print("Warning: No clusters found. This might be valid if no emails were found, but check logs.")
    
    for i, cluster in enumerate(clusters):
        print(f"Checking Cluster {i+1}...")
        
        # Check coordinates
        if "x" not in cluster or "y" not in cluster:
            print(f"FAILURE: Cluster {cluster.get('id')} missing x/y coordinates.")
            sys.exit(1)
            
        # Check stories
        stories = cluster.get("stories")
        if stories is None: # Can be empty list, but not None
            print(f"FAILURE: Cluster {cluster.get('id')} missing 'stories' field.")
            sys.exit(1)
            
        if not isinstance(stories, list):
             print(f"FAILURE: Cluster {cluster.get('id')} 'stories' is not a list.")
             sys.exit(1)

        print(f"  - Coords: ({cluster['x']}, {cluster['y']})")
        print(f"  - Stories: {len(stories)}")

    print("\n✅ SUCCESS: End-to-End Test Passed!")

if __name__ == "__main__":
    test_pipeline()
