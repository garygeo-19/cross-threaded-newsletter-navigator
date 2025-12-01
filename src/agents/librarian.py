from typing import List, Any
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.cluster import DBSCAN
from sklearn.decomposition import PCA
from src.core.interfaces import Agent
from src.core.types import Story, Cluster

class LibrarianAgent(Agent):
    """
    The Librarian Agent (Clustering Agent).
    Groups stories into semantically similar clusters using vector embeddings.
    """
    
    def __init__(self):
        super().__init__(name="Librarian")
        self.model = None

    def _get_model(self):
        if self.model is None:
            self.log("Loading embedding model (all-MiniLM-L6-v2)...")
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
        return self.model

    def process(self, input_data: Any) -> List[Cluster]:
        """
        Input: List of Story objects.
        Output: List of Cluster objects with x/y coordinates.
        """
        if not isinstance(input_data, list):
            self.log("Invalid input type. Expected List[Story].", level="ERROR")
            return []

        stories = input_data
        if not stories:
            return []
            
        self.log(f"Clustering {len(stories)} stories...")
        
        # 1. Generate Embeddings
        model = self._get_model()
        texts = [f"{s.title} {s.summary}" for s in stories]
        embeddings = model.encode(texts)
        
        # 2. Dimensionality Reduction (for Visualization)
        # We want 2D coordinates for the UI
        pca = PCA(n_components=2)
        if len(embeddings) > 2:
            coords = pca.fit_transform(embeddings)
        else:
            # Fallback for very few items
            coords = np.random.rand(len(embeddings), 2)

        # 3. Clustering with DBSCAN
        # eps: The maximum distance between two samples for one to be considered as in the neighborhood of the other.
        # min_samples: The number of samples (or total weight) in a neighborhood for a point to be considered as a core point.
        # We use a relatively loose eps to group somewhat related items, but strict enough to separate distinct topics.
        dbscan = DBSCAN(eps=0.5, min_samples=2, metric='cosine')
        labels = dbscan.fit_predict(embeddings)
        
        # 4. Group Stories
        clusters_map = {}
        noise_counter = 0
        
        for i, label in enumerate(labels):
            # Handle noise points (label -1)
            # We treat each noise point as a unique cluster
            if label == -1:
                cluster_key = f"noise_{noise_counter}"
                noise_counter += 1
            else:
                cluster_key = str(label)
                
            if cluster_key not in clusters_map:
                clusters_map[cluster_key] = {
                    "stories": [],
                    "x_sum": 0.0,
                    "y_sum": 0.0,
                    "count": 0
                }
            clusters_map[cluster_key]["stories"].append(stories[i])
            clusters_map[cluster_key]["x_sum"] += coords[i][0]
            clusters_map[cluster_key]["y_sum"] += coords[i][1]
            clusters_map[cluster_key]["count"] += 1
            
        # 5. Create Cluster Objects
        final_clusters = []
        for key, data in clusters_map.items():
            # Calculate centroid for visualization
            avg_x = data["x_sum"] / data["count"]
            avg_y = data["y_sum"] / data["count"]
            
            # Use the most representative title (closest to centroid) or just the first one
            # Ideally we'd find the medoid, but first item is okay for now as Synthesis will fix the title
            main_topic = data["stories"][0].title 
            
            cluster = Cluster(
                stories=data["stories"],
                main_topic=main_topic,
                tags=[],
                x=float(avg_x),
                y=float(avg_y)
            )
            final_clusters.append(cluster)

        self.log(f"Created {len(final_clusters)} clusters (including {noise_counter} outliers).")
        return final_clusters
