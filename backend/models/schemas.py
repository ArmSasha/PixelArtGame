from pydantic import BaseModel, Field
from typing import Dict, List, Optional


class Pixel(BaseModel):
    """Single pixel definition"""
    pixel_id: int
    color_number: int
    current_color: Optional[int] = None


class ImageDefinition(BaseModel):
    """Image/level definition"""
    image_id: str
    width: int
    height: int
    pixels: List[Pixel]
    palette: Dict[int, str]  # color_number -> hex_color
    total_pixels: int
    name: Optional[str] = None
    difficulty: Optional[str] = None


class GameState(BaseModel):
    """Current game state for a user session"""
    user_id: int
    image_id: str
    width: int
    height: int
    pixels: List[Pixel]
    palette: Dict[int, str]
    total_pixels: int
    correct_pixels: int = 0
    is_completed: bool = False


class PaintPixelRequest(BaseModel):
    """Request to paint a pixel"""
    pixel_id: int
    color_number: int


class ErasePixelRequest(BaseModel):
    """Request to erase a pixel"""
    pixel_id: int


class WebSocketMessage(BaseModel):
    """WebSocket message format"""
    type: str
    payload: Dict


class LevelInfo(BaseModel):
    """Level metadata for listing"""
    image_id: str
    name: str
    width: int
    height: int
    total_pixels: int
    difficulty: Optional[str] = None
    preview_url: Optional[str] = None
