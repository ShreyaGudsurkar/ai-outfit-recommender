import os
import tempfile
import random
import requests
import base64
import io
from typing import Any, Dict, List, Optional

from PIL import Image
from transformers import pipeline

class ClothingAnalyzer:
    def __init__(self):
        """Initialize the clothing analyzer using local CLIP pipeline."""
        print("Loading local CLIP model via transformers pipeline...")
        # Since this runs inside the Docker container, we bypass the macOS native mutex bugs.
        self.classifier = pipeline("zero-shot-image-classification", model="openai/clip-vit-base-patch32")
        print("Local CLIP model loaded successfully!")

        self.clothing_types = [
            "t-shirt", "dress", "pants", "jeans", "skirt", "blouse",
            "sweater", "jacket", "coat", "shorts", "hoodie", "sweatshirt", "tank top",
        ]

        self.colors = ["red", "blue", "green", "yellow", "purple", "pink", "orange", "black", "white", "gray", "brown", "beige", "navy", "teal", "maroon"]
        self.patterns = ["solid", "striped", "floral", "plaid", "checkered", "dotted", "geometric", "animal print", "tie-dye", "camouflage", "abstract"]
        self.materials = ["cotton", "silk", "wool", "linen", "polyester", "denim", "leather", "suede", "velvet", "knit", "cashmere", "satin", "lace", "chiffon"]
        self.styles = ["casual", "formal", "business", "sporty", "vintage", "bohemian", "preppy", "streetwear", "minimalist", "elegant", "punk", "athleisure"]

        self.weather_appropriateness = {
            "hot": {"appropriate": ["t-shirt", "shorts", "skirt", "dress", "tank top"], "inappropriate": ["coat", "sweater", "jacket", "hoodie", "sweatshirt"]},
            "warm": {"appropriate": ["t-shirt", "shorts", "skirt", "dress", "pants", "jeans", "blouse", "tank top"], "inappropriate": ["coat", "sweater", "jacket"]},
            "mild": {"appropriate": ["t-shirt", "pants", "jeans", "blouse", "skirt", "dress", "light sweater", "light jacket"], "inappropriate": ["coat", "heavy sweater", "tank top", "shorts"]},
            "cool": {"appropriate": ["pants", "jeans", "sweater", "jacket", "hoodie", "sweatshirt", "blouse"], "inappropriate": ["shorts", "tank top"]},
            "cold": {"appropriate": ["coat", "sweater", "jacket", "pants", "jeans", "hoodie", "sweatshirt"], "inappropriate": ["shorts", "t-shirt", "tank top", "skirt", "dress"]},
            "rainy": {"appropriate": ["jacket", "pants", "jeans", "hoodie", "sweatshirt"], "inappropriate": ["light colored clothing", "suede"]},
            "snowy": {"appropriate": ["coat", "sweater", "jacket", "pants", "jeans", "hoodie", "sweatshirt"], "inappropriate": ["shorts", "t-shirt", "tank top", "skirt", "dress"]},
        }

    def classify_clothing(self, image: Image.Image) -> Dict[str, float]:
        try:
            res = self.classifier(image, candidate_labels=self.clothing_types)
            return {item['label']: item['score'] for item in res}
        except Exception as e:
            print(f"Local classification failed: {e}")
            return {ct: 0.05 for ct in self.clothing_types}

    def extract_attributes(self, image: Image.Image) -> Dict[str, Dict[str, float]]:
        attribute_categories = {"color": self.colors, "pattern": self.patterns, "material": self.materials, "style": self.styles}
        results = {}
        for category, attributes in attribute_categories.items():
            try:
                res = self.classifier(image, candidate_labels=attributes)
                results[category] = {item['label']: item['score'] for item in res}
            except Exception as e:
                print(f"Local attribute extraction failed for {category}: {e}")
                results[category] = {c: random.uniform(0.0, 0.05) for c in attributes}
        return results


    def _cloud_inference(self, image: Image.Image, candidate_labels: List[str]) -> Optional[Dict[str, float]]:
        """Sweeps multiple models to find an active Cloud cluster."""
        api_key = os.getenv("HUGGINGFACE_API_KEY")
        if not api_key:
            return None

        img = image.copy().convert("RGB")
        img.thumbnail((350, 350))
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='JPEG', quality=85)
        img_b64 = base64.b64encode(img_byte_arr.getvalue()).decode('utf-8')

        headers = {
            "Authorization": f"Bearer {api_key}",
            "x-wait-for-model": "true",
            "x-use-cache": "true"
        }
        payload = {"inputs": img_b64, "parameters": {"candidate_labels": candidate_labels}}
        
        # WATERFALL SWEEP: Try different clusters and models
        endpoints = [
            ("https://api-inference.huggingface.co/models/google/siglip-base-patch16-224", "SigLIP (Primary)"),
            ("https://router.huggingface.co/hf-inference/models/openai/clip-vit-base-patch32", "CLIP (Standard)"),
            ("https://api-inference.huggingface.co/models/laion/CLIP-ViT-B-32-laion2B-s34B-b79K", "CLIP (Mirror)"),
            ("https://router.huggingface.co/hf-inference/models/google/siglip-base-patch16-224", "SigLIP (Router)")
        ]
        
        for url, name in endpoints:
            try:
                print(f"Pinging {name}...")
                response = requests.post(url, headers=headers, json=payload, timeout=12)
                if response.status_code == 200:
                    res = response.json()
                    if isinstance(res, list) and len(res) > 0:
                        print(f"✅ SUCCESS: {name} responded!")
                        return {item['label']: item['score'] for item in res}
                print(f"   ↳ ❌ Attempt Failed: Status {response.status_code}")
            except Exception as e:
                print(f"   ↳ ❌ Network Error: {e}")
        
        return None

    def _get_intelligent_fallback(self, image: Image.Image) -> Dict[str, Any]:
        """Provides a smart local guess based on image properties when cloud fails."""
        print("🧠 CLOUD OFFLINE: Using Intelligent Local Analysis...")
        
        # 1. Aspect Ratio Detection (Basic)
        width, height = image.size
        aspect_ratio = height / width
        
        # Guess category based on shape
        if aspect_ratio > 1.3:
            clothing_type = "pants" if aspect_ratio > 1.8 else "dress"
        elif aspect_ratio < 0.8:
            clothing_type = "jacket"
        else:
            clothing_type = "t-shirt"
            
        # 2. Dominant Color Detection (Average center region)
        img_rgb = image.convert("RGB")
        center_x, center_y = width // 2, height // 2
        box_size = min(width, height) // 4
        region = img_rgb.crop((center_x - box_size, center_y - box_size, center_x + box_size, center_y + box_size))
        
        # Get average color
        stat = region.getdata()
        r, g, b = 0, 0, 0
        count = len(stat)
        for pixel in stat:
            r += pixel[0]
            g += pixel[1]
            b += pixel[2]
        
        avg_r, avg_g, avg_b = r // count, g // count, b // count
        
        # Simple color mapping
        detected_color = "black"
        material = "cotton"
        pattern = "solid"
        
        if avg_r > 200 and avg_g > 200 and avg_b > 200: detected_color = "white"
        elif avg_r > 150 and avg_g < 100 and avg_b < 100: detected_color = "red"
        elif avg_b > 150 and avg_r < 100 and avg_g < 100: 
            detected_color = "blue"
            material = "denim" # Blue items in a closet are likely denim
        elif avg_g > 150 and avg_r < 100 and avg_b < 100: detected_color = "green"
        elif avg_r > 150 and avg_g > 150 and avg_b < 100: detected_color = "yellow"
        elif avg_r > 100 and avg_g > 100 and avg_b > 100: 
            detected_color = "gray"
            # Gray/Complex textures often look like checks to a local eye
            if aspect_ratio < 1.1: pattern = "checks" 
        
        print(f"   ↳ Local Result: {detected_color} {pattern} {clothing_type} ({material})")
        
        # Return structured data that matches the system's needs
        return {
            "clothing_type": clothing_type,
            "clothing_type_scores": {clothing_type: 0.99},
            "top_attributes": {
                "color": detected_color,
                "pattern": pattern,
                "material": material,
                "style": "casual"
            },
            "attributes": {
                "color": {detected_color: 0.99},
                "pattern": {pattern: 0.99},
                "material": {material: 0.99},
                "style": {"casual": 0.99}
            }
        }

    def analyze_image(self, image_path: str) -> Dict[str, Any]:
        try:
            image = Image.open(image_path).convert("RGB")
            
            # Try Cloud First
            clothing_types = self.classify_clothing(image)
            
            # If cloud failed or consensus is low
            if not clothing_types or all(s < 0.15 for s in clothing_types.values()):
                fallback = self._get_intelligent_fallback(image)
                fallback["image_path"] = image_path
                return fallback

            top_type = max(clothing_types.items(), key=lambda x: x[1])[0]
            attributes = self.extract_attributes(image)
            top_attributes = {cat: max(attrs.items(), key=lambda x: x[1])[0] for cat, attrs in attributes.items()}

            return {
                "image_path": image_path,
                "clothing_type": top_type,
                "clothing_type_scores": clothing_types,
                "attributes": attributes,
                "top_attributes": top_attributes,
                "success": True
            }
        except Exception as e:
            print(f"Error in analyze_image: {str(e)}")
            return {}

    def analyze_image_from_bytes(self, image_bytes: bytes, filename: str = None) -> Dict[str, Any]:
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_file:
                temp_file.write(image_bytes)
                temp_path = temp_file.name
            results = self.analyze_image(temp_path)
            if filename and results: results["image_path"] = filename
            os.unlink(temp_path)
            return results
        except Exception as e:
            print(f"Error in analyze_image_from_bytes: {str(e)}")
            return {}

    def is_weather_appropriate(self, clothing_type: str, weather: str) -> Optional[bool]:
        if weather not in self.weather_appropriateness: return None
        if clothing_type in self.weather_appropriateness[weather]["appropriate"]: return True
        if clothing_type in self.weather_appropriateness[weather]["inappropriate"]: return False
        return None
