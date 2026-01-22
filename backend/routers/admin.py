from fastapi import APIRouter, HTTPException, Form, UploadFile, File
from typing import List
import os
import json

from services.image_loader import image_loader
from services.image_processor.converter import ImageProcessor
from models.schemas import LevelInfo, ImageDefinition, Pixel


router = APIRouter(prefix="/api/admin", tags=["admin"])


def verify_admin(admin_id: int) -> bool:
    """Verify if user is admin"""
    admin_ids = os.getenv("ADMIN_TELEGRAM_IDS", "").split(",")
    admin_ids = [int(aid.strip()) for aid in admin_ids if aid.strip()]
    return admin_id in admin_ids


@router.get("/levels", response_model=List[LevelInfo])
async def list_all_levels(admin_id: int):
    """Get list of all levels with full details (admin only)"""
    if not verify_admin(admin_id):
        raise HTTPException(status_code=403, detail="Admin access required")
    
    images = image_loader.list_images()
    return [LevelInfo(**img) for img in images]


@router.put("/levels/{level_id}")
async def update_level(
    level_id: str,
    admin_id: int = Form(...),
    name: str = Form(None),
    difficulty: str = Form(None)
):
    """Update level metadata (admin only)"""
    if not verify_admin(admin_id):
        raise HTTPException(status_code=403, detail="Admin access required")
    
    # Load existing level
    image_def = image_loader.load_image(level_id)
    if not image_def:
        raise HTTPException(status_code=404, detail="Level not found")
    
    # Update fields
    if name:
        image_def.name = name
    if difficulty:
        image_def.difficulty = difficulty
    
    # Save updated definition
    image_loader.save_image(image_def)
    
    return {
        "success": True,
        "image_id": image_def.image_id,
        "name": image_def.name,
        "difficulty": image_def.difficulty
    }


@router.delete("/levels/{level_id}")
async def delete_level(level_id: str, admin_id: int):
    """Delete a level (admin only)"""
    if not verify_admin(admin_id):
        raise HTTPException(status_code=403, detail="Admin access required")
    
    # Delete image file
    file_path = os.path.join("images", f"{level_id}.json")
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Level not found")
    
    os.remove(file_path)
    
    return {"success": True, "message": f"Level {level_id} deleted"}


@router.put("/levels/{level_id}/resize")
async def resize_level(
    level_id: str,
    admin_id: int = Form(...),
    new_size: int = Form(...)
):
    """Resize level canvas (admin only) - recreates pixel grid"""
    print(f"📐 Resize request: level_id={level_id}, admin_id={admin_id}, new_size={new_size}")
    
    if not verify_admin(admin_id):
        raise HTTPException(status_code=403, detail="Admin access required")
    
    # Load existing level
    image_def = image_loader.load_image(level_id)
    if not image_def:
        raise HTTPException(status_code=404, detail="Level not found")
    
    print(f"✅ Loaded level: {image_def.name}, current size: {image_def.width}x{image_def.height}")
    
    # Validate new size
    if new_size not in [16, 32, 48, 64]:
        raise HTTPException(status_code=400, detail="Invalid size. Must be 16, 32, 48, or 64")
    
    # Read original JSON to get source image if available
    file_path = os.path.join("images", f"{level_id}.json")
    with open(file_path, "r", encoding="utf-8") as f:
        original_data = json.load(f)
    
    # Check if we have original image data
    if "original_image_data" in original_data:
        print(f"♻️ Regenerating from original image")
        # Regenerate from original image
        import base64
        from io import BytesIO
        from PIL import Image
        
        image_bytes = base64.b64decode(original_data["original_image_data"])
        
        # Use processor to regenerate
        processor = ImageProcessor()
        new_image_def = processor.process_image(
            image_bytes=image_bytes,
            grid_size=new_size,
            level_name=image_def.name
        )
        
        # Keep original ID
        new_image_def.image_id = image_def.image_id
        
        # Save with original image data
        file_path = image_loader.save_image(new_image_def)
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        data["original_image_data"] = original_data["original_image_data"]
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Regenerated: {new_image_def.width}x{new_image_def.height}, {len(new_image_def.pixels)} pixels")
    else:
        print(f"⚠️ No original image data, creating simple grid")
        # No original image - create simple grid resize
        # This will lose detail, but maintain basic structure
        new_total_pixels = new_size * new_size
        
        # Create new pixel grid
        new_pixels = []
        for i in range(new_total_pixels):
            new_pixels.append(Pixel(
                pixel_id=i,
                color_number=1,  # Default color
                current_color=None
            ))
        
        # Update image definition
        image_def.width = new_size
        image_def.height = new_size
        image_def.total_pixels = new_total_pixels
        image_def.pixels = new_pixels
        image_def.difficulty = _determine_difficulty(new_size)
        
        # Save updated definition
        image_loader.save_image(image_def)
    
    return {
        "success": True,
        "image_id": image_def.image_id,
        "name": image_def.name,
        "width": new_size,
        "height": new_size,
        "total_pixels": new_size * new_size,
        "difficulty": image_def.difficulty
    }


def _determine_difficulty(grid_size: int) -> str:
    """Determine difficulty based on grid size"""
    if grid_size <= 16:
        return "easy"
    elif grid_size <= 32:
        return "medium"
    elif grid_size <= 48:
        return "hard"
    else:
        return "expert"
