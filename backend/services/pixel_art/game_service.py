import json
from typing import Dict, List, Optional
from models.schemas import GameState, Pixel, ImageDefinition
from redis_client import redis_client
import os


class PixelArtService:
    """Game logic service - single source of truth"""
    
    def __init__(self):
        self.session_ttl = int(os.getenv("SESSION_TTL", 3600))
    
    async def create_game_session(self, user_id: int, image_def: ImageDefinition) -> GameState:
        """
        Create or load game session for user
        Sessions are stored per image_id to preserve progress across different levels
        """
        # Проверяем, есть ли сохранённая сессия для этого конкретного изображения
        existing_state = await self.get_game_state(user_id, image_def.image_id)
        
        # Если есть сессия для этого изображения, возвращаем её (resume)
        if existing_state:
            print(f"♻️ Resuming session for user {user_id}, image {image_def.image_id}, progress: {existing_state.correct_pixels}/{existing_state.total_pixels}")
            return existing_state
        
        # Создаём новую сессию для этого изображения
        print(f"🆕 Creating fresh session for user {user_id}, image {image_def.image_id}")
        
        # Initialize fresh pixels (all current_color = None)
        fresh_pixels = [
            Pixel(
                pixel_id=pixel.pixel_id,
                color_number=pixel.color_number,
                current_color=None
            )
            for pixel in image_def.pixels
        ]
        
        game_state = GameState(
            user_id=user_id,
            image_id=image_def.image_id,
            width=image_def.width,
            height=image_def.height,
            pixels=fresh_pixels,
            palette=image_def.palette,
            total_pixels=image_def.total_pixels,
            correct_pixels=0,
            is_completed=False
        )
        
        # Save to Redis (both specific image session and current active session)
        await self._save_game_state(user_id, game_state)
        # Also save as current active session for paint/erase/reset operations
        await self._save_current_session(user_id, game_state.image_id)
        
        return game_state
    
    async def _save_current_session(self, user_id: int, image_id: str):
        """Save reference to current active session"""
        key = f"current_session:{user_id}"
        await redis_client.set(key, image_id, ex=self.session_ttl)
    
    async def _get_current_image_id(self, user_id: int) -> Optional[str]:
        """Get current active image_id for user"""
        key = f"current_session:{user_id}"
        image_id = await redis_client.get(key)
        return image_id if image_id else None
    
    async def get_game_state(self, user_id: int, image_id: str = None) -> Optional[GameState]:
        """Retrieve game state from Redis for specific user and optionally specific image"""
        if image_id:
            # Get specific image session
            key = f"game_session:{user_id}:{image_id}"
        else:
            # Get current active session (legacy support)
            key = f"game_session:{user_id}"
        
        data = await redis_client.get(key)
        
        if not data:
            return None
        
        state_dict = json.loads(data)
        
        # Reconstruct Pixel objects
        pixels = [Pixel(**pixel) for pixel in state_dict["pixels"]]
        state_dict["pixels"] = pixels
        
        # Convert palette keys to int
        state_dict["palette"] = {int(k): v for k, v in state_dict["palette"].items()}
        
        return GameState(**state_dict)
    
    async def paint_pixel(self, user_id: int, pixel_id: int, color_number: int) -> Dict:
        """
        Paint a pixel - validates correctness on server side
        Returns: {"success": bool, "correct": bool, "pixel_id": int, "color": int}
        """
        # Get current active session
        image_id = await self._get_current_image_id(user_id)
        print(f"🔍 Current image_id for user {user_id}: {image_id}")
        if not image_id:
            print(f"❌ No active session for user {user_id}")
            return {"success": False, "error": "No active game session"}
        
        game_state = await self.get_game_state(user_id, image_id)
        print(f"🔍 Game state loaded: {game_state is not None}, pixels: {len(game_state.pixels) if game_state else 0}")
        
        if not game_state:
            print(f"❌ Failed to load game state for user {user_id}, image {image_id}")
            return {"success": False, "error": "No active game session"}
        
        # Debug: log available pixel_ids
        available_ids = [p.pixel_id for p in game_state.pixels]
        print(f"🔍 Total pixels in state: {len(game_state.pixels)}, Min: {min(available_ids)}, Max: {max(available_ids)}")
        print(f"🔍 Looking for pixel_id: {pixel_id}")
        
        # Find the pixel
        pixel = next((p for p in game_state.pixels if p.pixel_id == pixel_id), None)
        
        if not pixel:
            print(f"❌ Pixel {pixel_id} not found! Available IDs sample: {sorted(available_ids)[:20]}")
            return {"success": False, "error": "Invalid pixel_id"}
        
        # Was already correctly painted?
        was_correct = pixel.current_color == pixel.color_number
        
        # Update pixel color
        pixel.current_color = color_number
        
        # Is it correct now?
        is_correct = pixel.current_color == pixel.color_number
        
        # Recalculate correct pixels count
        game_state.correct_pixels = sum(
            1 for p in game_state.pixels if p.current_color == p.color_number
        )
        
        # Check completion
        if game_state.correct_pixels == game_state.total_pixels:
            game_state.is_completed = True
        
        # Save updated state
        await self._save_game_state(user_id, game_state)
        
        return {
            "success": True,
            "correct": is_correct,
            "pixel_id": pixel_id,
            "color": color_number,
            "progress": {
                "correct_pixels": game_state.correct_pixels,
                "total_pixels": game_state.total_pixels,
                "is_completed": game_state.is_completed
            }
        }
    
    async def erase_pixel(self, user_id: int, pixel_id: int) -> Dict:
        """Erase a pixel (set current_color to None)"""
        # Get current active session
        image_id = await self._get_current_image_id(user_id)
        if not image_id:
            return {"success": False, "error": "No active game session"}
        
        game_state = await self.get_game_state(user_id, image_id)
        
        if not game_state:
            return {"success": False, "error": "No active game session"}
        
        pixel = next((p for p in game_state.pixels if p.pixel_id == pixel_id), None)
        
        if not pixel:
            return {"success": False, "error": "Invalid pixel_id"}
        
        # Erase the pixel
        pixel.current_color = None
        
        # Recalculate progress
        game_state.correct_pixels = sum(
            1 for p in game_state.pixels if p.current_color == p.color_number
        )
        game_state.is_completed = False
        
        await self._save_game_state(user_id, game_state)
        
        return {
            "success": True,
            "pixel_id": pixel_id,
            "color": None,  # Explicitly return None to indicate erased pixel
            "progress": {
                "correct_pixels": game_state.correct_pixels,
                "total_pixels": game_state.total_pixels,
                "is_completed": game_state.is_completed
            }
        }
    
    async def reset_game(self, user_id: int) -> Dict:
        """Reset current game - clear all pixels"""
        # Get current active session
        image_id = await self._get_current_image_id(user_id)
        if not image_id:
            return {"success": False, "error": "No active game session"}
        
        game_state = await self.get_game_state(user_id, image_id)
        
        if not game_state:
            return {"success": False, "error": "No active game session"}
        
        # Clear all pixels
        for pixel in game_state.pixels:
            pixel.current_color = None
        
        game_state.correct_pixels = 0
        game_state.is_completed = False
        
        await self._save_game_state(user_id, game_state)
        
        return {"success": True, "message": "Game reset"}
    
    async def _save_game_state(self, user_id: int, game_state: GameState):
        """Save game state to Redis with TTL - separate key per image"""
        key = f"game_session:{user_id}:{game_state.image_id}"
        
        # Convert to dict for JSON serialization
        state_dict = game_state.model_dump()
        state_dict["pixels"] = [p.model_dump() for p in game_state.pixels]
        state_dict["palette"] = {str(k): v for k, v in game_state.palette.items()}
        
        data = json.dumps(state_dict, ensure_ascii=False)
        await redis_client.set(key, data, ex=self.session_ttl)


# Global instance
pixel_art_service = PixelArtService()
