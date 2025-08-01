import os
import json
from pathlib import Path
from PIL import Image
from colorthief import ColorThief
import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
from open_clip import create_model_and_transforms, get_tokenizer
import uuid

# Paths
ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
os.makedirs(PROCESSED_DIR, exist_ok=True)

# --- Load BLIP2 for captioning ---
print("Loading BLIP...")
blip_processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
blip_model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
blip_model.eval()

# --- Load CLIP for embeddings ---
print("Loading CLIP...")
device = "cuda" if torch.cuda.is_available() else "cpu"
clip_model, _, clip_preprocess = create_model_and_transforms('ViT-B-32', pretrained='openai')
clip_model = clip_model.to(device)
clip_model.eval()
clip_tokenizer = get_tokenizer('ViT-B-32')

# --- Image loop ---
for image_path in RAW_DIR.glob("*"):
    try:
        image = Image.open(image_path).convert("RGB")

        # Caption
        inputs = blip_processor(images=image, return_tensors="pt")
        with torch.no_grad():
            out = blip_model.generate(**inputs)
        caption = blip_processor.decode(out[0], skip_special_tokens=True)

        # Embedding
        image_tensor = clip_preprocess(image).unsqueeze(0).to(device)
        with torch.no_grad():
            image_embedding = clip_model.encode_image(image_tensor)
        image_embedding = image_embedding.squeeze().cpu().tolist()

        # Colors
        image.save("/tmp/tmp_image.jpg")  # colorthief needs file
        color_thief = ColorThief("/tmp/tmp_image.jpg")
        palette = color_thief.get_palette(color_count=5)
        hex_colors = [f"#{r:02x}{g:02x}{b:02x}" for r, g, b in palette]

        # Save JSON
        image_id = image_path.stem
        out_path = PROCESSED_DIR / f"{image_id}.json"
        with open(out_path, "w") as f:
            json.dump({
                "id": image_id,
                "caption": caption,
                "colors": hex_colors,
                "embedding": image_embedding
            }, f, indent=2)

        print(f"✅ Processed {image_id}")

    except Exception as e:
        print(f"❌ Error processing {image_path.name}: {e}")
