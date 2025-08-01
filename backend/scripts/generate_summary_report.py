import os
import json
from pathlib import Path
from collections import Counter, defaultdict

# --- Setup paths ---
ROOT_DIR = Path(__file__).resolve().parent.parent
CLUSTER_DIR = ROOT_DIR / "data" / "clusters"
SUMMARY_PATH = ROOT_DIR / "data" / "summary_report.md"

# --- Load all cluster files ---
clusters = []
for file in CLUSTER_DIR.glob("cluster_*.json"):
    with open(file) as f:
        clusters.append(json.load(f))

# --- Compute statistics ---
total_clusters = len(clusters)
total_images = sum(c["count"] for c in clusters)
label_counter = Counter(c["label"] for c in clusters)
color_counter = Counter(color for c in clusters for color in c["colors"])

# --- Sort by most common ---
top_labels = label_counter.most_common()
top_colors = color_counter.most_common()

# --- Write summary report ---
with open(SUMMARY_PATH, "w") as f:
    f.write(f"# Pinterest Board Aesthetic Summary\n\n")
    f.write(f"**Total Clusters:** {total_clusters}\n\n")
    f.write(f"**Total Images Analyzed:** {total_images}\n\n")

    f.write(f"## Most Common Style Labels\n")
    for label, count in top_labels:
        f.write(f"- {label} ({count} clusters)\n")
    f.write("\n")

    f.write(f"## Overall Dominant Colors\n")
    for color, count in top_colors:
        f.write(f"- {color} ({count} occurrences)\n")
    f.write("\n")

    f.write(f"## Cluster Breakdown\n")
    for cluster in sorted(clusters, key=lambda c: c["cluster"]):
        f.write(f"### Cluster {cluster['cluster']}: {cluster['label']}\n")
        f.write(f"- Image Count: {cluster['count']}\n")
        f.write(f"- Colors: {', '.join(cluster['colors'])}\n")
        f.write(f"- Summary: {cluster['summary']}\n\n")

print(f"✅ Summary written to {SUMMARY_PATH}")
