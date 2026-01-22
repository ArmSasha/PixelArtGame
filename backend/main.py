from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import json
import os
from typing import Dict, List

from redis_client import redis_client
from models.schemas import WebSocketMessage, PaintPixelRequest, ErasePixelRequest, LevelInfo
from services.pixel_art.game_service import pixel_art_service
from services.image_loader import image_loader
from services.image_processor.converter import image_processor
from routers import admin as admin_router


# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, WebSocket] = {}
    
    async def connect(self, user_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        print(f"✅ WebSocket connected: user_id={user_id}")
    
    def disconnect(self, user_id: int):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
            print(f"❌ WebSocket disconnected: user_id={user_id}")
    
    async def send_message(self, user_id: int, message: Dict):
        if user_id in self.active_connections:
            await self.active_connections[user_id].send_json(message)


manager = ConnectionManager()


# Lifespan events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await redis_client.connect()
    yield
    # Shutdown
    await redis_client.disconnect()


# Initialize FastAPI app
app = FastAPI(
    title="Pixel Art Game API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(admin_router.router)


# ==================== REST API Endpoints ====================

@app.get("/")
async def root():
    return {"message": "Pixel Art Game API", "version": "1.0.0"}


@app.get("/api/levels", response_model=List[LevelInfo])
async def list_levels():
    """Get list of all available levels"""
    images = image_loader.list_images()
    return [LevelInfo(**img) for img in images]


@app.get("/api/levels/{level_id}")
async def get_level(level_id: str):
    """Get specific level definition"""
    image_def = image_loader.load_image(level_id)
    
    if not image_def:
        raise HTTPException(status_code=404, detail="Level not found")
    
    return image_def


@app.post("/api/admin/generate-level")
async def generate_level(
    image: UploadFile = File(...),
    grid_size: int = Form(...),
    level_name: str = Form(None),
    admin_id: int = Form(...)
):
    """
    Admin endpoint: Generate level from uploaded image
    
    Args:
        image: Image file (JPEG, PNG)
        grid_size: Target grid size (16, 32, 48, 64)
        level_name: Optional custom name
        admin_id: Telegram user ID (for validation)
    """
    # Validate admin (check against ADMIN_TELEGRAM_IDS env var)
    admin_ids = os.getenv("ADMIN_TELEGRAM_IDS", "").split(",")
    admin_ids = [int(aid.strip()) for aid in admin_ids if aid.strip()]
    
    if admin_id not in admin_ids:
        raise HTTPException(status_code=403, detail="Access denied: Admin only")
    
    # Validate grid_size
    valid_sizes = [16, 32, 48, 64]
    if grid_size not in valid_sizes:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid grid_size. Must be one of {valid_sizes}"
        )
    
    # Read image bytes
    image_bytes = await image.read()
    
    # Process image
    try:
        image_def = image_processor.process_image(
            image_bytes=image_bytes,
            grid_size=grid_size,
            level_name=level_name
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image processing failed: {str(e)}")
    
    # Save to images directory
    file_path = image_loader.save_image(image_def)
    
    # Save original image data for future resizing
    import base64
    import json
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    data["original_image_data"] = base64.b64encode(image_bytes).decode('utf-8')
    
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    return {
        "success": True,
        "image_id": image_def.image_id,
        "name": image_def.name,
        "width": image_def.width,
        "height": image_def.height,
        "total_pixels": image_def.total_pixels,
        "num_colors": len(image_def.palette),
        "difficulty": image_def.difficulty,
        "file_path": file_path
    }


# ==================== WebSocket Endpoint ====================

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    """
    WebSocket connection for game session
    
    Client sends:
        {"type": "load_level", "payload": {"image_id": "cat_01"}}
        {"type": "paint_pixel", "payload": {"pixel_id": 25, "color_number": 2}}
        {"type": "erase_pixel", "payload": {"pixel_id": 25}}
        {"type": "reset_game", "payload": {}}
    
    Server sends:
        {"type": "pixel_art_state", "payload": {...}}
        {"type": "pixel_update", "payload": {...}}
        {"type": "image_completed", "payload": {...}}
        {"type": "error", "payload": {"message": "..."}}
    """
    await manager.connect(user_id, websocket)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            msg_type = message.get("type")
            payload = message.get("payload", {})
            
            # Handle different message types
            if msg_type == "load_level":
                # Load level and create game session
                image_id = payload.get("image_id")
                
                if not image_id:
                    await manager.send_message(user_id, {
                        "type": "error",
                        "payload": {"message": "Missing image_id"}
                    })
                    continue
                
                # Load image definition
                image_def = image_loader.load_image(image_id)
                
                if not image_def:
                    await manager.send_message(user_id, {
                        "type": "error",
                        "payload": {"message": f"Level {image_id} not found"}
                    })
                    continue
                
                # Create game session
                game_state = await pixel_art_service.create_game_session(user_id, image_def)
                
                # Send game state
                await manager.send_message(user_id, {
                    "type": "pixel_art_state",
                    "payload": {
                        "image_id": game_state.image_id,
                        "name": image_def.name,
                        "width": game_state.width,
                        "height": game_state.height,
                        "pixels": [p.model_dump() for p in game_state.pixels],
                        "palette": {str(k): v for k, v in game_state.palette.items()},
                        "correct_pixels": game_state.correct_pixels,
                        "total_pixels": game_state.total_pixels,
                        "is_completed": game_state.is_completed
                    }
                })
            
            elif msg_type == "paint_pixel":
                # Paint pixel
                pixel_id = payload.get("pixel_id")
                color_number = payload.get("color_number")
                
                print(f"🎨 Paint request: user_id={user_id}, pixel_id={pixel_id}, color={color_number}")
                
                if pixel_id is None or color_number is None:
                    await manager.send_message(user_id, {
                        "type": "error",
                        "payload": {"message": "Missing pixel_id or color_number"}
                    })
                    continue
                
                result = await pixel_art_service.paint_pixel(user_id, pixel_id, color_number)
                
                print(f"✅ Paint result: success={result.get('success')}, correct={result.get('correct')}, progress={result.get('progress')}")
                
                if not result.get("success"):
                    await manager.send_message(user_id, {
                        "type": "error",
                        "payload": {"message": result.get("error", "Paint failed")}
                    })
                    continue
                
                # Send pixel update
                await manager.send_message(user_id, {
                    "type": "pixel_update",
                    "payload": result
                })
                
                # Check if completed
                if result["progress"]["is_completed"]:
                    await manager.send_message(user_id, {
                        "type": "image_completed",
                        "payload": {
                            "message": "Congratulations! Level completed!",
                            "total_pixels": result["progress"]["total_pixels"]
                        }
                    })
            
            elif msg_type == "erase_pixel":
                # Erase pixel
                pixel_id = payload.get("pixel_id")
                
                if pixel_id is None:
                    await manager.send_message(user_id, {
                        "type": "error",
                        "payload": {"message": "Missing pixel_id"}
                    })
                    continue
                
                result = await pixel_art_service.erase_pixel(user_id, pixel_id)
                
                if not result.get("success"):
                    await manager.send_message(user_id, {
                        "type": "error",
                        "payload": {"message": result.get("error", "Erase failed")}
                    })
                    continue
                
                await manager.send_message(user_id, {
                    "type": "pixel_update",
                    "payload": result
                })
            
            elif msg_type == "reset_game":
                # Reset current game
                result = await pixel_art_service.reset_game(user_id)
                
                if not result.get("success"):
                    await manager.send_message(user_id, {
                        "type": "error",
                        "payload": {"message": result.get("error", "Reset failed")}
                    })
                    continue
                
                # Get updated state after reset
                image_id = await pixel_art_service._get_current_image_id(user_id)
                game_state = await pixel_art_service.get_game_state(user_id, image_id)
                
                await manager.send_message(user_id, {
                    "type": "game_reset",
                    "payload": {
                        "message": "Game reset",
                        "pixels": [p.model_dump() for p in game_state.pixels],
                        "progress": {
                            "correct_pixels": game_state.correct_pixels,
                            "total_pixels": game_state.total_pixels,
                            "is_completed": game_state.is_completed
                        }
                    }
                })
            
            else:
                await manager.send_message(user_id, {
                    "type": "error",
                    "payload": {"message": f"Unknown message type: {msg_type}"}
                })
    
    except WebSocketDisconnect:
        manager.disconnect(user_id)
    except Exception as e:
        print(f"❌ WebSocket error for user {user_id}: {str(e)}")
        manager.disconnect(user_id)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=os.getenv("BACKEND_HOST", "0.0.0.0"),
        port=int(os.getenv("BACKEND_PORT", 8000)),
        reload=True
    )
