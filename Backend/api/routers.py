import io
import os
import shutil
import sys
import tempfile
from typing import Any, Dict, List, Optional

from fastapi import (
    APIRouter,
    Body,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    Request,
    UploadFile,
)
from fastapi.responses import FileResponse
from PIL import Image
from utils.storage import WardrobeStorage
from utils.rabbitmq_client import RabbitMQRPCClient
from limiter import limiter

from models.outfit_recommender import OutfitRecommender

from . import models

# Create routers
wardrobe_router = APIRouter(prefix="/wardrobe", tags=["wardrobe"])
analysis_router = APIRouter(prefix="/analyze", tags=["analyze"])
outfit_router = APIRouter(prefix="/outfit", tags=["outfit"])
weather_router = APIRouter(prefix="/weather", tags=["weather"])




def get_recommender():
    """Dependency to get outfit recommender instance."""
    return OutfitRecommender(api_type="huggingface") 


def get_storage():
    """Dependency to get wardrobe storage instance."""
    return WardrobeStorage()


def get_rpc_client():
    """Dependency to get RabbitMQ RPC Client instance. Returns None if connection fails."""
    try:
        return RabbitMQRPCClient()
    except Exception as e:
        print(f"[!] RabbitMQ connection failed: {e}. Local fallback will be used.")
        return None


# Wardrobe Endpoints
@wardrobe_router.get(
    "", response_model=models.WardrobeResponse, summary="Get all wardrobe items"
)
async def get_wardrobe(
    storage: WardrobeStorage = Depends(get_storage),
    clothing_type: Optional[str] = Query(None, description="Filter by clothing type"),
):
    """Get all clothing items in the wardrobe, with optional filtering."""
    try:
        if clothing_type:
            items = storage.filter_items({"clothing_type": clothing_type})
        else:
            items = storage.get_all_items()

        return {"items": items, "count": len(items), "success": True}
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error retrieving wardrobe: {str(e)}"
        )


@wardrobe_router.get(
    "/{item_id}", response_model=models.ClothingItem, summary="Get wardrobe item"
)
async def get_wardrobe_item(
    item_id: str,
    storage: WardrobeStorage = Depends(get_storage),
):
    """Get a specific clothing item by ID."""
    item = storage.get_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Item with ID {item_id} not found")
    return item


@wardrobe_router.get(
    "/{item_id}/image", response_class=FileResponse, summary="Get item image"
)
async def get_item_image(
    item_id: str,
    storage: WardrobeStorage = Depends(get_storage),
):
    """Get the image for a specific clothing item."""
    image_path = storage.get_image_path(item_id)
    if not image_path or not os.path.exists(image_path):
        raise HTTPException(
            status_code=404, detail=f"Image for item {item_id} not found"
        )

    return FileResponse(image_path)


@wardrobe_router.delete(
    "/{item_id}", response_model=Dict[str, Any], summary="Delete wardrobe item"
)
async def delete_wardrobe_item(
    item_id: str,
    storage: WardrobeStorage = Depends(get_storage),
):
    """Delete a clothing item from the wardrobe."""
    success = storage.delete_item(item_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Item with ID {item_id} not found")

    return {"success": True, "message": f"Item {item_id} deleted successfully"}


@wardrobe_router.delete(
    "", response_model=Dict[str, Any], summary="Delete all wardrobe items"
)
async def delete_all_wardrobe_items(
    storage: WardrobeStorage = Depends(get_storage),
):
    """Delete all clothing items from the wardrobe to start a fresh session."""
    success = storage.clear_all_items()
    if not success:
        raise HTTPException(status_code=500, detail="Failed to clear wardrobe")

    return {"success": True, "message": "Wardrobe cleared successfully"}


# Analysis Endpoints
@analysis_router.post(
    "",
    response_model=models.ClothingAnalysisResponse,
    summary="Analyze clothing image",
)
@limiter.limit("25/minute")
async def analyze_clothing(
    request: Request,
    file: UploadFile = File(...),
    rpc_client: Optional[RabbitMQRPCClient] = Depends(get_rpc_client),
    storage: Optional[WardrobeStorage] = Depends(get_storage),
    add_to_wardrobe: bool = Form(False),
):
    """
    Analyze a clothing image using RabbitMQ worker.

    - **file**: The image file to analyze
    - **add_to_wardrobe**: Whether to add the analyzed item to the wardrobe
    """
    try:
        # Read the file contents
        contents = await file.read()

        if rpc_client is None:
            raise HTTPException(
                status_code=503,
                detail="RabbitMQ RPC service is currently unavailable. Please verify the worker container is running."
            )

        analysis_result = None
        try:
            # Base64 encode the image bytes to send over RabbitMQ
            import base64
            img_b64 = base64.b64encode(contents).decode('utf-8')

            payload = {
                "image_bytes_b64": img_b64,
                "filename": file.filename
            }

            # Dispatch RPC request to RabbitMQ worker
            analysis_result = rpc_client.call(payload)
        except Exception as rpc_err:
            print(f"[!] RabbitMQ RPC failed: {rpc_err}")
            raise HTTPException(
                status_code=500,
                detail=f"RabbitMQ worker failed to process the request: {str(rpc_err)}"
            )

        if not analysis_result or not analysis_result.get("success", False):
            error_detail = analysis_result.get("error", "Failed to analyze image via worker") if analysis_result else "No response from worker"
            raise HTTPException(
                status_code=500,
                detail=f"Analysis failed: {error_detail}"
            )

        # Add to wardrobe if requested and analysis succeeded
        if add_to_wardrobe:
            stored_item = storage.add_item(
                analysis_result, image_data=contents, image_path=file.filename
            )
            analysis_result["id"] = stored_item["id"]
            analysis_result["image_path"] = stored_item["image_path"]

        return {**analysis_result, "success": True}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing image: {str(e)}")


# Outfit Endpoints
@outfit_router.post(
    "/recommend",
    response_model=models.OutfitRecommendation,
    summary="Get outfit recommendation",
)
@limiter.limit("10/minute")
async def recommend_outfit(
    request: Request,
    body: models.OutfitRequest,
    recommender: OutfitRecommender = Depends(get_recommender),
    storage: WardrobeStorage = Depends(get_storage),
):
    """
    Get an outfit recommendation based on wardrobe items and weather.

    Either provide:
    - wardrobe_ids: List of wardrobe item IDs to use for the recommendation
    - location: City name for weather data
    - weather_data: Manual weather data
    """
    try:
        # Get wardrobe items
        # Get wardrobe items - Robust fallback for placeholder IDs
        print(f"🔍 Recommendation requested. Initial wardrobe search...")
        
        # Check if we have real IDs (not placeholders)
        use_all = True
        if body.wardrobe_ids:
            real_ids = [id for id in body.wardrobe_ids if id != "default-wardrobe-id"]
            if real_ids:
                print(f"   - Filtering for real IDs: {real_ids}")
                items = [storage.get_item(id) for id in real_ids if storage.get_item(id)]
                if items:
                    use_all = False
        
        if use_all:
            print(f"   - Falling back to all wardrobe items...")
            items = storage.get_all_items()
            
        print(f"   - Found {len(items)} items in wardrobe.")

        if not items:
            print(f"❌ ERROR: Wardrobe is EMPTY. Returning 400.")
            raise HTTPException(
                status_code=400, detail="Wardrobe is empty. Please upload some images first!"
            )

        print(f"🖼️  Sending {len(items)} items to Recommender Engine...")
        # Generate recommendation
        result = recommender.recommend_outfit(
            wardrobe_items=items,
            weather_data=body.weather_data.dict() if body.weather_data else None,
        )
        print(f"✅ Recommender returned success: {result.get('success')}")

        if not result.get("success", False):
            raise HTTPException(
                status_code=500,
                detail=result.get("error", "Failed to generate recommendation"),
            )

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error generating outfit recommendation: {str(e)}"
        )


# Weather Endpoints
@weather_router.post(
    "/current", response_model=models.WeatherData, summary="Get current weather data"
)
async def get_weather(
    request: models.WeatherRequest,
    recommender: OutfitRecommender = Depends(get_recommender),
):
    """
    Get current weather data for a location.

    - **location**: City name or coordinates
    """
    try:
        weather_data = recommender.fetch_weather_data(request.location)
        return weather_data
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error fetching weather data: {str(e)}"
        )