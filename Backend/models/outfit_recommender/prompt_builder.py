from typing import List, Dict

class PromptBuilder:
    @staticmethod
    def build_prompt(wardrobe_items: List[Dict], weather_data: Dict) -> str:
        """Build a prompt for the LLM with clear instructions for logical outfit recommendations."""
        wardrobe_text = "My wardrobe contains the following items:\n"
        tops = []
        bottoms = []
        dresses = []
        outerwear = []

        for i, item in enumerate(wardrobe_items, 1):
            category = item["clothing_type"]
            item_id = item.get("id", "no-id")
            desc = f"{i}. {category} [ID: {item_id}]: {item['top_attributes']['color']} {item['top_attributes']['pattern']}, material: {item['top_attributes']['material']}, style:{item['top_attributes']['style']}"

            if category in ["t-shirt", "blouse", "sweater", "hoodie", "sweatshirt", "tank top"]:
                tops.append((i, desc))
            elif category in ["pants", "jeans", "skirt", "shorts"]:
                bottoms.append((i, desc))
            elif category in ["dress"]:
                dresses.append((i, desc))
            elif category in ["jacket", "coat"]:
                outerwear.append((i, desc))

        if tops:
            wardrobe_text += "\nTops:\n" + "\n".join([desc for _, desc in tops])
        if bottoms:
            wardrobe_text += "\n\nBottoms:\n" + "\n".join([desc for _, desc in bottoms])
        if dresses:
            wardrobe_text += "\n\nDresses:\n" + "\n".join([desc for _, desc in dresses])
        if outerwear:
            wardrobe_text += "\n\nOuterwear:\n" + "\n".join([desc for _, desc in outerwear])

        weather_text = f"Current weather conditions: {weather_data['description']}, temperature: {weather_data['temperature']}°C ({weather_data.get('temperature_feels_like', weather_data['temperature'])}°C feels like), humidity: {weather_data.get('humidity', 'N/A')}%, precipitation: {weather_data.get('precipitation_chance', 'N/A')}%, wind: {weather_data.get('wind_speed', 'N/A')} km/h"

        prompt = f"""You are a high-end personal fashion assistant. I need you to select exactly ONE outfit from my digital wardrobe based on the current weather and my style preference.

WARDROBE ITEMS:
{wardrobe_text}

ENVIRONMENTAL CONTEXT:
{weather_text}

STRICT FASHION RULES:
1. You must create one highly logical, weather-appropriate outfit.
2. If selecting a Dress, do NOT return a Top or Bottom.
3. If not selecting a Dress, you MUST return exactly one Top and one Bottom.
4. TEMPERATURE & WEATHER RULES:
   - If the temperature is below 15°C/59°F or if it is rainy/snowy, you MUST recommend exactly one Outerwear item (jacket/coat) from the digital wardrobe (if any are available) in addition to your Top + Bottom (or Dress).
   - If the temperature is 15°C/59°F or above and it is NOT rainy/snowy, do NOT recommend any Outerwear.
   - Avoid recommending sleeveless or extremely light tops (like tank tops) for cold weather (below 10°C/50°F) unless they are layered under warm outerwear or a sweater.
5. JSON SCHEMA COMPLIANCE: Your JSON response keys under `outfit` must strictly reflect your weather decision. Do NOT include the `outerwear` key in the `outfit` object if the temperature is 15°C/59°F or above and it is not rainy/snowy.
6. FASHION GUIDELINES: For 'casual' or 'relaxed' vibes, favor classic patterns (like red checks) and timeless materials (like denim) if they are available and complement each other. These are versatile staples for an effortless look.
7. VOICE: Sound like a high-end personal stylist. Use sophisticated terminology (e.g., 'visual texture,' 'balanced silhouette') and NEVER reference internal logic, instructions, or 'user preferences' by name.
8. Consider color theory (complementary colors) and fabric weight based on the weather.

OUTPUT FORMAT (JSON ONLY):
You MUST return your response as a valid, parsable JSON object exactly like the example structures below. Do not include markdown codeblocks, conversational filler, or intro text. Just the raw JSON object.

Example Output Structure 1 (Warm Weather: 15°C or above and NOT rainy/snowy -> NO outerwear key):
{{
  "chain_of_thought": "Your fashion reasoning here...",
  "outfit": {{
      "top": {{"description": "Item name", "id": "wardrobe_id_123"}},
      "bottom": {{"description": "Item name", "id": "wardrobe_id_456"}}
  }},
  "why_it_works": "Style explanation here...",
  "weather_advisory": "Practical weather advice here..."
}}

Example Output Structure 2 (Cold/Rainy Weather: below 15°C or rainy/snowy -> MUST include outerwear):
{{
  "chain_of_thought": "Your fashion reasoning here...",
  "outfit": {{
      "top": {{"description": "Item name", "id": "wardrobe_id_123"}},
      "bottom": {{"description": "Item name", "id": "wardrobe_id_456"}},
      "outerwear": {{"description": "Item name", "id": "wardrobe_id_789"}}
  }},
  "why_it_works": "Style explanation here...",
  "weather_advisory": "Practical weather advice here..."
}}

Example Output Structure 3 (Dress Outfit: with outerwear if cold/rainy, without outerwear if warm):
{{
  "chain_of_thought": "Your fashion reasoning here...",
  "outfit": {{
      "dress": {{"description": "Item name", "id": "wardrobe_id_111"}},
      "outerwear": {{"description": "Item name", "id": "wardrobe_id_789"}}  // Include ONLY if cold/rainy
  }},
  "why_it_works": "Style explanation here...",
  "weather_advisory": "Practical weather advice here..."
}}

Respond ONLY with valid JSON based on my actual wardrobe provided above:"""

        return prompt
