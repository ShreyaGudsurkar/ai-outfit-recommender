import os
import json
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv

from .proxy.weather_service import WeatherService
from .prompt_builder import PromptBuilder
from .proxy.llm_clients import LLMClientFactory
from .fallback_recommender import FallbackRecommender

load_dotenv()

class OutfitRecommender:
    def __init__(self, api_type="huggingface"):
        self.api_type = api_type
        
        # Configure endpoints
        if api_type == "huggingface":
            self.api_key = os.getenv("HUGGINGFACE_API_KEY")
            self.api_url = "https://router.huggingface.co/v1/chat/completions"
            self.model_name = os.getenv("HUGGINGFACE_MODEL", "meta-llama/Llama-3.1-8B-Instruct")
        elif api_type == "ollama":
            self.api_url = "http://localhost:11434/api/generate"
            self.model_name = os.getenv("OLLAMA_MODEL", "llama2:7b")
        elif api_type == "openai-compatible":
            self.api_url = os.getenv("OPENAI_COMPATIBLE_URL", "https://api.openai.com/v1/chat/completions")
            self.api_key = os.getenv("OPENAI_COMPATIBLE_KEY")
        else:
            raise ValueError(f"Unsupported API type: {api_type}")
            
        self.llm_client = LLMClientFactory.get_client(
            api_type=self.api_type,
            model_name=self.model_name,
            api_url=self.api_url,
            api_key=getattr(self, "api_key", None)
        )

    def fetch_weather_data(self, location: str) -> Dict:
        return WeatherService.fetch_weather_data(location)

    def recommend_outfit(self, wardrobe_items: List[Dict], location: str = None, weather_data: Optional[Dict] = None) -> Dict:
        if not wardrobe_items:
            return {"error": "No wardrobe items provided", "success": False}

        if weather_data is None:
            if location:
                weather_data = self.fetch_weather_data(location)
            else:
                weather_data = WeatherService._get_mock_weather_data("Default Location")

        # Build prompt and call client
        prompt = PromptBuilder.build_prompt(wardrobe_items, weather_data)
        print("🖼️ Prompt is:", prompt)
        
        response_text = ""
        try:
            response_text = self.llm_client.call_api(prompt)
        except Exception as e:
            print(f"API Call Exception: {e}")
            response_text = "Error generating recommendation"

        # FALLBACK: If API failed or returned an error, use deterministic logic
        if "Error generating recommendation" in response_text or not response_text:
            print("⚠️ Cloud API failed. Using local deterministic recommendation fallback...")
            parsed_json = FallbackRecommender.deterministic_recommendation(wardrobe_items, weather_data)
            response_text = json.dumps(parsed_json)
        else:
            parsed_json = None
            try:
                cleaned = response_text.strip()
                if cleaned.startswith("```json"): cleaned = cleaned[7:]
                if cleaned.startswith("```"): cleaned = cleaned[3:]
                if cleaned.endswith("```"): cleaned = cleaned[:-3]
                parsed_json = json.loads(cleaned.strip())
                
                if isinstance(parsed_json, dict) and "recommendation" in parsed_json:
                    print("🧹 Unwrapping and merging 'recommendation' key from Cloud response...")
                    nested_content = parsed_json.pop("recommendation")
                    if isinstance(nested_content, dict):
                        parsed_json.update(nested_content)
                    else:
                        parsed_json = {"recommendation": nested_content, **parsed_json}
            except Exception as e:
                print("JSON Parse Error:", e)
                parsed_json = FallbackRecommender.deterministic_recommendation(wardrobe_items, weather_data)

        # Match wardrobe image paths to recommended items
        recommended_images = []
        try:
            outfit_data = parsed_json.get("outfit", {})
            mentioned_ids = []
            for category in ["top", "bottom", "outerwear", "dress"]:
                item_info = outfit_data.get(category)
                if item_info and isinstance(item_info, dict):
                    item_id = item_info.get("id")
                    if item_id:
                        mentioned_ids.append(item_id)
            
            for item in wardrobe_items:
                if item.get("id") in mentioned_ids:
                    recommended_images.append(item["image_path"])
        except Exception as e:
            print(f"Error extracting recommended images: {e}")
            recommended_images = [
                item["image_path"]
                for item in wardrobe_items
                if item["image_path"] in response_text or (item.get("id") and item["id"] in response_text)
            ]

        return {
            "success": True,
            "recommendation": parsed_json,
            "raw_text": response_text,
            "weather_data": weather_data,
            "recommended_images": recommended_images, 
            "wardrobe_summary": {
                "total_items": len(wardrobe_items),
                "tops": sum(1 for item in wardrobe_items if item["clothing_type"] in ["t-shirt", "blouse", "sweater", "hoodie", "sweatshirt", "tank top"]),
                "bottoms": sum(1 for item in wardrobe_items if item["clothing_type"] in ["pants", "jeans", "skirt", "shorts"]),
                "dresses": sum(1 for item in wardrobe_items if item["clothing_type"] == "dress"),
                "outerwear": sum(1 for item in wardrobe_items if item["clothing_type"] in ["jacket", "coat"]),
            },
        }
