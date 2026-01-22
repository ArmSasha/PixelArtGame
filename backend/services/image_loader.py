import json
import os
from typing import List, Dict, Optional
from models.schemas import ImageDefinition, Pixel


class ImageLoader:
    """Load and manage image definitions"""
    
    def __init__(self, images_dir: str = "images"):
        self.images_dir = images_dir
        os.makedirs(images_dir, exist_ok=True)
    
    def load_image(self, image_id: str) -> Optional[ImageDefinition]:
        """Load image definition from JSON file"""
        file_path = os.path.join(self.images_dir, f"{image_id}.json")
        
        if not os.path.exists(file_path):
            return None
        
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # Convert pixels list to Pixel objects
        pixels = [Pixel(**pixel) for pixel in data["pixels"]]
        
        return ImageDefinition(
            image_id=data["image_id"],
            width=data["width"],
            height=data["height"],
            pixels=pixels,
            palette={int(k): v for k, v in data["palette"].items()},
            total_pixels=data["total_pixels"],
            name=data.get("name"),
            difficulty=data.get("difficulty")
        )
    
    def save_image(self, image_def: ImageDefinition) -> str:
        """Save image definition to JSON file"""
        file_path = os.path.join(self.images_dir, f"{image_def.image_id}.json")
        
        # Convert to dict for JSON serialization
        data = {
            "image_id": image_def.image_id,
            "width": image_def.width,
            "height": image_def.height,
            "pixels": [pixel.model_dump() for pixel in image_def.pixels],
            "palette": {str(k): v for k, v in image_def.palette.items()},
            "total_pixels": image_def.total_pixels,
            "name": image_def.name,
            "difficulty": image_def.difficulty
        }
        
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return file_path
    
    def list_images(self) -> List[Dict]:
        """List all available images with metadata"""
        images = []
        
        for filename in os.listdir(self.images_dir):
            if filename.endswith(".json"):
                image_id = filename[:-5]  # Remove .json extension
                image_def = self.load_image(image_id)
                
                if image_def:
                    images.append({
                        "image_id": image_def.image_id,
                        "name": image_def.name or image_id,
                        "width": image_def.width,
                        "height": image_def.height,
                        "total_pixels": image_def.total_pixels,
                        "difficulty": image_def.difficulty
                    })
        
        return images


# Global instance
image_loader = ImageLoader()
