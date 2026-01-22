# Telegram Pixel Art Coloring Game — AI Agent Instructions

## Project Overview
MVP Telegram Mini App — **Pixel Art / Coloring by Numbers** game.  
Users color an image pixel-by-pixel by selecting colors from a numbered palette and tapping on pixels.

**Critical Architecture Principle**:  
The backend is the **single source of truth**.  
The frontend is a thin rendering layer with **no game logic**.

---

## Core Architecture

```
Telegram Bot (aiogram)
        ↓
Telegram Mini App (Next.js)
        ↓
FastAPI Backend (WebSockets)
        ↓
Redis
```

---

## Key Design Constraints

- **Single-user experience**  
  One user = one active game session

- **NO multiplayer logic**  
  No rooms, shared canvases, leaderboards, or collaboration

- **Server-authoritative**  
  - All game rules
  - All pixel validation
  - All progress tracking

- **Stateless client**  
  - Frontend never decides correctness
  - Frontend never stores the full game state

---

## Game Rules & Mechanics

### Core Gameplay
- The image is represented as a **2D grid of pixels**
- Each pixel has:
  - `pixel_id`
  - `color_number`
  - `current_color` (or empty)

- A **color palette** is displayed at the bottom of the screen
- Each palette entry contains:
  - color number
  - HEX color value

### User Actions
- Select a color from the palette
- Tap a pixel → action sent to backend
- Use **eraser tool** to clear pixels
- Optional full reset (server-approved)

### Completion Logic
- Backend tracks:
  - total pixels
  - correctly painted pixels
- When complete:
  - backend emits `image_completed` event

---

## Tech Stack Specifics

### Backend (FastAPI + Python 3.11)

The backend implements **all game logic**.

#### Responsibilities
- Provide image definitions
- Store per-pixel state
- Validate paint / erase actions
- Track completion progress

#### Key Technologies
- FastAPI WebSockets for real-time updates
- Redis for:
  - session storage
  - progress persistence
  - TTL-based cleanup

❗ **The backend must never trust client input**

---

### Frontend (Next.js Telegram Mini App)

Frontend is a **display-only layer**.

#### Responsibilities
- Render pixel grid
- Render color palette
- Highlight selected color
- Send user actions to backend

#### Forbidden Logic
- ❌ Color correctness validation
- ❌ Progress calculation
- ❌ Game completion checks
- ❌ Local persistence of image state

---

## UI / Design Requirements

### Visual Style
- Clean, minimal interface
- Neutral or light background
- High-contrast colors
- Clear pixel borders

### Pixel Grid
- Square cells
- Consistent sizing
- Mobile-first layout
- Zoom / scale support

### Palette
- Numbered color swatches
- Active color highlight
- Eraser as a separate control

---

## Bot (aiogram)

### Responsibilities
- `/start` command shows **“Open Pixel Art”** button
- Launch Telegram Mini App with `initData`
- No game logic inside the bot

---

## Development Workflow

### Adding New Images
1. Create image definition (JSON):
   - width
   - height
   - pixel map
   - palette
2. Upload to backend
3. Backend handles:
   - image distribution
   - user progress

---

## File Organization (Expected Structure)

```
backend/
  ├── api/                  # WebSocket handlers
  ├── services/pixel_art/   # Game logic
  ├── models/               # Pydantic schemas
  ├── images/               # Image definitions
  └── redis_client.py       # Redis connection

frontend/
  ├── app/                  # Next.js app router
  ├── components/           # UI components
  ├── hooks/                # WebSocket hooks
  └── styles/               # Theme and design tokens

bot/
  └── handlers/             # aiogram handlers
```

---

## WebSocket Message Format

### Game State
```json
{
  "type": "pixel_art_state",
  "payload": {
    "image_id": "cat_01",
    "width": 16,
    "height": 16,
    "pixels": [
      { "pixel_id": 1, "color_number": 2, "current_color": null }
    ],
    "palette": {
      "1": "#000000",
      "2": "#ffcc00"
    }
  }
}
```

### User Action
```json
{
  "type": "paint_pixel",
  "payload": {
    "pixel_id": 25,
    "color_number": 2
  }
}
```

---

## State Management

- **Backend**:
  - owns full game state
  - broadcasts authoritative updates

- **Frontend**:
  - applies server updates only
  - no local reconciliation

---

## Performance Targets
- Image load time: **< 2 seconds**
- Pixel response time: **< 150 ms**
- Persistent WebSocket connection

---

## Anti-Patterns to Avoid

- ❌ Client-side validation
- ❌ Frontend game logic
- ❌ Rendering without server confirmation
- ❌ Offline-only gameplay

---

## Key References
- Telegram Mini Apps Documentation  
  https://core.telegram.org/bots/webapps
- Telegram Mini App SDK
- Pixel Art game UX patterns
