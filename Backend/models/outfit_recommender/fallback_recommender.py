import random
from typing import List, Dict, Optional

class FallbackRecommender:
    @staticmethod
    def deterministic_recommendation(wardrobe_items: List[Dict], weather_data: Optional[Dict] = None) -> Dict:
        """Manually picks a valid outfit, prioritizing 'Checks + Denim' for casual styles and adjusting for cold weather."""
        tops = [i for i in wardrobe_items if i["clothing_type"] in ["t-shirt", "blouse", "sweater", "hoodie", "sweatshirt", "tank top"]]
        bottoms = [i for i in wardrobe_items if i["clothing_type"] in ["pants", "jeans", "skirt", "shorts"]]
        dresses = [i for i in wardrobe_items if i["clothing_type"] == "dress"]
        outerwear = [i for i in wardrobe_items if i["clothing_type"] in ["jacket", "coat"]]

        # Check weather conditions
        is_cold_or_rainy = False
        if weather_data:
            temp = weather_data.get("temperature", 20.0)
            cond = str(weather_data.get("description", "")).lower()
            is_rainy_or_snowy = any(c in cond for c in ["rain", "snow", "shower", "storm", "drizzle", "precipitation"])
            is_cold = temp < 15.0
            is_cold_or_rainy = is_cold or is_rainy_or_snowy

        # Filter tops for cold weather if needed
        suitable_tops = tops
        if is_cold_or_rainy:
            warm_tops = [t for t in tops if t["clothing_type"] in ["sweater", "hoodie", "sweatshirt"]]
            if warm_tops:
                suitable_tops = warm_tops

        # SCENARIO: Prioritize Checks + Denim for Casual style
        checks_top = next((i for i in suitable_tops if i.get("top_attributes", {}).get("pattern") == "checks"), None)
        denim_bottom = next((i for i in bottoms if i.get("top_attributes", {}).get("material") == "denim"), None)
        
        outfit = {"top": None, "bottom": None, "outerwear": None, "dress": None}
        logic = ""
        
        if checks_top and denim_bottom:
            outfit["top"] = {"description": f"{checks_top['clothing_type']}", "id": checks_top.get("id")}
            outfit["bottom"] = {"description": f"{denim_bottom['clothing_type']}", "id": denim_bottom.get("id")}
            logic = f"Curated a classic preppy look pairing the checks {checks_top['clothing_type']} with timeless denim pants."
        elif dresses:
            d = random.choice(dresses)
            outfit["dress"] = {"description": f"{d['top_attributes']['color']} {d['clothing_type']}", "id": d.get("id")}
            logic = f"Selected a refined {d['top_attributes']['color']} dress for a cohesive silhouette."
        elif suitable_tops and bottoms:
            t = random.choice(suitable_tops)
            b = random.choice(bottoms)
            outfit["top"] = {"description": f"{t['clothing_type']}", "id": t.get("id")}
            outfit["bottom"] = {"description": f"{b['clothing_type']}", "id": b.get("id")}
            logic = f"Balanced a structured {t['clothing_type']} with casual {b['clothing_type']}."
        else:
            logic = "Not enough items to form a complete outfit."

        # Add outerwear if cold or rainy
        if is_cold_or_rainy and outerwear:
            o = random.choice(outerwear)
            outfit["outerwear"] = {"description": f"{o['clothing_type']}", "id": o.get("id")}
            logic += f" Layered with a structured {o['clothing_type']} to ensure warmth and protection."

        return {
            "chain_of_thought": "AI Stylist Scenario: " + logic,
            "outfit": outfit,
            "why_it_works": "The outfit coordinates texture and weight to maintain a balanced, sophisticated silhouette while offering versatility.",
            "weather_advisory": "Given the cool or overcast environmental conditions, layering with outerwear is essential for comfort."
        }
