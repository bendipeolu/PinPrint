import os
import json
from pathlib import Path
import numpy as np
import umap
import hdbscan
import matplotlib.pyplot as plt

# Paths
ROOT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
OUTPUT_DIR = ROOT_DIR / "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --- Load all image embeddings ---
embeddings = []
filenames = []

for file in PROCESSED_DIR.glob("*.json"):
    with open(file) as f:
        data = json.load(f)
        embeddings.append(data["embedding"])
        filenames.append(file)

embeddings = np.array(embeddings)

# --- UMAP to 2D ---
print("Reducing dimensionality...")
umap_model = umap.UMAP(n_neighbors=15, min_dist=0.1, metric='cosine')
embedding_2d = umap_model.fit_transform(embeddings)

# --- Clustering ---
print("Clustering...")
clusterer = hdbscan.HDBSCAN(min_cluster_size=5, metric='euclidean')
cluster_labels = clusterer.fit_predict(embedding_2d)

# --- Save 2D Plot ---
print("Saving cluster map...")
plt.figure(figsize=(10, 6))
scatter = plt.scatter(embedding_2d[:, 0], embedding_2d[:, 1], c=cluster_labels, cmap='Spectral', s=20)
plt.title("Image Style Clusters (UMAP + HDBSCAN)")
plt.axis('off')
plt.savefig(OUTPUT_DIR / "cluster_map.png", dpi=300)
plt.close()

# --- Write updated JSON files with cluster IDs + 2D coords ---
for file, cluster_id, coords in zip(filenames, cluster_labels, embedding_2d):
    with open(file) as f:
        data = json.load(f)

    data["cluster"] = int(cluster_id)
    data["umap_x"] = float(coords[0])
    data["umap_y"] = float(coords[1])

    with open(file, "w") as f:
        json.dump(data, f, indent=2)

print("✅ Done. Clusters assigned and map saved.")
