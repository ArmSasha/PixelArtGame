import io
import os
from typing import Tuple, Dict, List
from PIL import Image, ImageEnhance
import numpy as np
from sklearn.cluster import KMeans
from models.schemas import ImageDefinition, Pixel
import uuid


class ImageProcessor:
    """Convert uploaded photos to game levels"""
    
    def __init__(self):
        self.min_colors = 6
        self.max_colors = 20
    
    def process_image(
        self, 
        image_bytes: bytes, 
        grid_size: int,
        level_name: str = None
    ) -> ImageDefinition:
        """
        Main pipeline: preprocess → pixelize → quantize → generate definition
        
        Args:
            image_bytes: Original image bytes
            grid_size: Target grid size (e.g., 16, 32, 48, 64)
            level_name: Optional custom name for the level
        
        Returns:
            ImageDefinition ready to save
        """
        # Load image
        img = Image.open(io.BytesIO(image_bytes))
        
        # Preprocess
        img = self._preprocess_image(img)
        
        # Pixelize to target grid size
        pixelized = self._pixelize(img, grid_size)
        
        # Quantize colors and build palette
        color_grid, palette = self._quantize_colors(pixelized)
        
        # Generate game definition
        image_def = self._generate_definition(
            color_grid, 
            palette, 
            grid_size,
            level_name
        )
        
        return image_def
    
    def _preprocess_image(self, img: Image.Image) -> Image.Image:
        """
        Standardize image: square crop, enhance contrast/brightness
        """
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Square crop from center
        width, height = img.size
        min_dimension = min(width, height)
        
        left = (width - min_dimension) // 2
        top = (height - min_dimension) // 2
        right = left + min_dimension
        bottom = top + min_dimension
        
        img = img.crop((left, top, right, bottom))
        
        # Enhance contrast and brightness slightly
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.2)
        
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(1.1)
        
        return img
    
    def _pixelize(self, img: Image.Image, grid_size: int) -> Image.Image:
        """
        Resize image to grid_size × grid_size with nearest neighbor
        """
        # Resize to target grid size
        pixelized = img.resize((grid_size, grid_size), Image.Resampling.LANCZOS)
        
        return pixelized
    
    def _quantize_colors(self, img: Image.Image) -> Tuple[np.ndarray, Dict[int, str]]:
        """
        Reduce colors using k-means clustering
        
        Returns:
            color_grid: 2D array of color numbers (1-indexed)
            palette: Dict mapping color_number → hex_color
        """
        # Convert image to numpy array
        img_array = np.array(img)
        height, width, _ = img_array.shape
        
        # Reshape to list of RGB pixels
        pixels = img_array.reshape(-1, 3)
        
        # Determine optimal number of colors
        n_colors = self._determine_optimal_colors(pixels)
        
        # K-means clustering
        kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
        labels = kmeans.fit_predict(pixels)
        
        # Get cluster centers (RGB colors)
        centers = kmeans.cluster_centers_.astype(int)
        
        # Build palette (1-indexed color numbers)
        palette = {}
        for i, rgb in enumerate(centers):
            color_number = i + 1  # 1-indexed
            hex_color = self._rgb_to_hex(rgb)
            palette[color_number] = hex_color
        
        # Create color grid (1-indexed)
        color_grid = (labels + 1).reshape(height, width)
        
        return color_grid, palette
    
    def _determine_optimal_colors(self, pixels: np.ndarray) -> int:
        """
        Determine optimal number of colors using elbow method
        (simplified version for performance)
        """
        # Count unique colors
        unique_colors = len(np.unique(pixels, axis=0))
        
        # If image already has few colors, use that
        if unique_colors <= self.max_colors:
            return max(self.min_colors, unique_colors)
        
        # Otherwise, use heuristic based on variance
        # More variance = more complex image = more colors needed
        variance = np.var(pixels)
        
        if variance > 5000:
            return self.max_colors  # Complex image
        elif variance > 2000:
            return 14  # Medium complexity
        else:
            return 10  # Simple image
    
    def _rgb_to_hex(self, rgb: np.ndarray) -> str:
        """Convert RGB array to hex color string"""
        return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
    
    def _generate_definition(
        self, 
        color_grid: np.ndarray, 
        palette: Dict[int, str],
        grid_size: int,
        level_name: str = None
    ) -> ImageDefinition:
        """
        Generate ImageDefinition from color grid and palette
        """
        height, width = color_grid.shape
        
        # Generate unique image ID
        image_id = f"level_{uuid.uuid4().hex[:8]}"
        
        # Create pixel list
        pixels = []
        pixel_id = 1
        
        for y in range(height):
            for x in range(width):
                color_number = int(color_grid[y, x])
                
                pixels.append(Pixel(
                    pixel_id=pixel_id,
                    color_number=color_number,
                    current_color=None
                ))
                
                pixel_id += 1
        
        # Determine difficulty based on size and colors
        total_pixels = width * height
        num_colors = len(palette)
        
        if total_pixels <= 256 and num_colors <= 8:
            difficulty = "easy"
        elif total_pixels <= 1024 and num_colors <= 12:
            difficulty = "medium"
        else:
            difficulty = "hard"
        
        return ImageDefinition(
            image_id=image_id,
            width=width,
            height=height,
            pixels=pixels,
            palette=palette,
            total_pixels=total_pixels,
            name=level_name or f"Level {image_id[-8:]}",
            difficulty=difficulty
        )


# Global instance
image_processor = ImageProcessor()
