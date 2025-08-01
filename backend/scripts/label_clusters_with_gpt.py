import os
import json
from pathlib import Path
from collections import defaultdict
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

# --- Setup paths ---
ROOT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
CLUSTER_DIR = ROOT_DIR / "data" / "clusters"
os.makedirs(CLUSTER_DIR, exist_ok=True)

# --- Load your OpenAI API key ---
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)

# --- Load all processed image metadata ---
cluster_data = defaultdict(list)

for file in PROCESSED_DIR.glob("*.json"):
    with open(file) as f:
        data = json.load(f)
        cluster_id = data.get("cluster", -1)
        if cluster_id != -1:
            cluster_data[cluster_id].append({
                "caption": data["caption"],
                "colors": data["colors"]
            })

# --- GPT caller using updated SDK syntax ---
def call_gpt(captions, colors):
    prompt = f"""
You are analyzing a group of Pinterest images that have been clustered together based on visual similarity.

Here are some example captions:
{chr(10).join(f"- {c}" for c in captions[:15])}

Dominant colors in this cluster: {", ".join(colors)}

Please answer:
1. What is a 1–3 word label that best describes this visual style?
2. Write a 1–2 sentence summary of the style's characteristics.
Respond in JSON format with fields: "label", "summary"
"""

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # or "gpt-4o" if you have access
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
        )
        return json.loads(response.choices[0].message.content)

    except Exception as e:
        raise RuntimeError(f"OpenAI request failed: {e}")

# --- Run labeling for each cluster ---
for cluster_id, items in cluster_data.items():
    print(f"Labeling cluster {cluster_id}...")

    captions = [x["caption"] for x in items]
    color_counts = {}
    for item in items:
        for c in item["colors"]:
            color_counts[c] = color_counts.get(c, 0) + 1
    top_colors = sorted(color_counts, key=color_counts.get, reverse=True)[:3]

    try:
        result = call_gpt(captions, top_colors)
        result["cluster"] = cluster_id
        result["colors"] = top_colors
        result["count"] = len(items)

        out_path = CLUSTER_DIR / f"cluster_{cluster_id}.json"
        with open(out_path, "w") as f:
            json.dump(result, f, indent=2)

        print(f"✅ Cluster {cluster_id} labeled: {result['label']}")

    except Exception as e:
        print(f"❌ Error labeling cluster {cluster_id}: {e}")
