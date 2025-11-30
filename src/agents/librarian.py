from typing import List, Any
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans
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

        # 3. Clustering
        # Determine K dynamically (e.g., sqrt(N/2) or max 10)
        n_clusters = max(1, min(len(stories) // 3, 15))
        if n_clusters < 2:
            n_clusters = 1
            
        self.log(f"Clustering into {n_clusters} groups...")
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        labels = kmeans.fit_predict(embeddings)
        
        # 4. Group Stories
        clusters_map = {}
        for i, label in enumerate(labels):
            if label not in clusters_map:
                clusters_map[label] = {
                    "stories": [],
                    "x_sum": 0.0,
                    "y_sum": 0.0,
                    "count": 0
                }
            clusters_map[label]["stories"].append(stories[i])
            clusters_map[label]["x_sum"] += coords[i][0]
            clusters_map[label]["y_sum"] += coords[i][1]
            clusters_map[label]["count"] += 1
            
        # 5. Create Cluster Objects
        final_clusters = []
        for label, data in clusters_map.items():
            # Calculate centroid for visualization
            avg_x = data["x_sum"] / data["count"]
            avg_y = data["y_sum"] / data["count"]
            
            # Use the most representative title (closest to centroid) or just the first one
            main_topic = data["stories"][0].title 
            
            cluster = Cluster(
                stories=data["stories"],
                main_topic=main_topic,
                tags=[],
                x=float(avg_x),
                y=float(avg_y)
            )
            final_clusters.append(cluster)

        self.log(f"Created {len(final_clusters)} clusters.")
        return final_clusters
