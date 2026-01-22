'use client';

import { useState, useEffect, useRef } from 'react';
import WebApp from '@twa-dev/sdk';
import { useWebSocket } from '../hooks/useWebSocket';
import PixelGrid from '../components/PixelGrid';
import ColorPalette from '../components/ColorPalette';
import LevelSelector from '../components/LevelSelector';
import './globals.css';

export default function Home() {
  const [userId, setUserId] = useState<number | null>(null);
  const [selectedLevel, setSelectedLevel] = useState<string | null>(null);
  const [selectedColor, setSelectedColor] = useState<number | null>(null);
  const [showCompletionModal, setShowCompletionModal] = useState(false);
  const hasShownCompletion = useRef(false);
  
  // Инициализация userId ДО создания WebSocket подключения
  useEffect(() => {
    if (typeof window !== 'undefined') {
      WebApp.ready();
      WebApp.expand();
      
      const telegramUser = WebApp.initDataUnsafe?.user;
      if (telegramUser) {
        setUserId(telegramUser.id);
        console.log('👤 User ID from Telegram:', telegramUser.id);
      } else {
        console.warn('⚠️ Not running in Telegram, using test user ID');
        setUserId(12345);
      }
    }
  }, []);
  
  const { isConnected, gameState, setGameState, sendMessage, error } = useWebSocket(userId || 0);

  const handleLevelSelect = (levelId: string) => {
    console.log('🎮 Selecting level:', levelId);
    
    // Полная очистка состояния
    setGameState(null);
    setSelectedColor(null);
    setSelectedLevel(levelId);
    
    // Небольшая задержка чтобы гарантировать что state очистился
    setTimeout(() => {
      sendMessage('load_level', { image_id: levelId });
    }, 100);
  };

  const handlePixelClick = (pixelId: number) => {
    console.log('🎨 Pixel clicked:', pixelId, 'Selected color:', selectedColor);
    
    // Отправляем на сервер сразу без оптимистичного обновления
    if (selectedColor !== null) {
      // Paint pixel with selected color
      console.log('🖌️ Sending paint_pixel:', { pixel_id: pixelId, color_number: selectedColor });
      sendMessage('paint_pixel', { pixel_id: pixelId, color_number: selectedColor });
    } else {
      // Erase pixel
      console.log('🧹 Sending erase_pixel:', { pixel_id: pixelId });
      sendMessage('erase_pixel', { pixel_id: pixelId });
    }
  };

  const handleReset = () => {
    if (confirm('Are you sure you want to reset this level?')) {
      sendMessage('reset_game', {});
    }
  };

  const handleBackToLevels = () => {
    console.log('🔙 Going back to level selector');
    // Полная очистка состояния
    setGameState(null);
    setSelectedLevel(null);
    setSelectedColor(null);
    hasShownCompletion.current = false;
    setShowCompletionModal(false);
  };

  // Handle completion
  useEffect(() => {
    if (!gameState || !gameState.is_completed || hasShownCompletion.current) return;
    
    hasShownCompletion.current = true;
    
    // Reset zoom to 100%
    if (typeof window !== 'undefined' && (window as any).__pixelGridResetZoom) {
      setTimeout(() => {
        (window as any).__pixelGridResetZoom();
      }, 300);
    }
    
    // Show confetti
    setTimeout(async () => {
      try {
        const confetti = (await import('canvas-confetti')).default;
        
        // Launch confetti
        confetti({
          particleCount: 100,
          spread: 70,
          origin: { y: 0.6 }
        });
        
        // Additional confetti bursts
        setTimeout(() => confetti({
          particleCount: 50,
          angle: 60,
          spread: 55,
          origin: { x: 0 }
        }), 250);
        
        setTimeout(() => confetti({
          particleCount: 50,
          angle: 120,
          spread: 55,
          origin: { x: 1 }
        }), 400);
      } catch (err) {
        console.warn('Confetti not available:', err);
      }
    }, 600);
    
    // Show popup via Telegram
    setTimeout(() => {
      try {
        if (WebApp.showPopup) {
          WebApp.showPopup({
            title: '🎉 Поздравляем!',
            message: 'Картина полностью закрашена!',
            buttons: [{ type: 'ok' }]
          });
        } else {
          setShowCompletionModal(true);
        }
      } catch (err) {
        setShowCompletionModal(true);
      }
    }, 1000);
  }, [gameState]);

  // Show level selector if no level selected
  if (!selectedLevel) {
    return <LevelSelector onLevelSelect={handleLevelSelect} />;
  }

  // Show loading if level selected but no game state yet
  if (!gameState) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="text-xl font-bold mb-2">Loading level...</div>
          <div className="text-gray-600">Connecting to server...</div>
        </div>
      </div>
    );
  }

  // Calculate progress percentage
  const progress = gameState.total_pixels > 0
    ? Math.round((gameState.correct_pixels / gameState.total_pixels) * 100)
    : 0;

  return (
    <div className="min-h-screen bg-gray-50" style={{ paddingTop: 'calc(var(--safe-area-top, 0px) + 1rem)', paddingBottom: 'calc(var(--safe-area-bottom, 0px) + 6rem)' }}>
      {/* Header */}
      <div className="bg-white shadow-md p-4 sticky z-50" style={{ top: 'calc(var(--safe-area-top, 0px) + 1rem)' }}>
        <div className="max-w-2xl mx-auto flex items-center justify-between">
          <button
            onClick={handleBackToLevels}
            className="px-3 py-2 bg-gray-200 rounded-lg hover:bg-gray-300 transition-colors"
          >
            ← Back
          </button>
          
          <div className="text-center flex-1 mx-4">
            <div className="font-bold text-lg">{gameState.name || gameState.image_id}</div>
            <div className="text-sm text-gray-600">
              {gameState.correct_pixels || 0} / {gameState.total_pixels || 0} pixels
            </div>
          </div>
        </div>
        
        {/* Progress bar */}
        <div className="mt-3 max-w-2xl mx-auto">
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-500 h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      </div>

      {/* Connection status */}
      {!isConnected && (
        <div className="bg-yellow-100 border border-yellow-400 text-yellow-700 px-4 py-3 text-center">
          ⚠️ Connecting to server...
        </div>
      )}

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 text-center">
          ❌ {error}
        </div>
      )}

      {/* Completion modal (fallback) */}
      {showCompletionModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-sm mx-4 text-center">
            <div className="text-6xl mb-4">🎉</div>
            <h2 className="text-2xl font-bold mb-2">Поздравляем!</h2>
            <p className="text-gray-600 mb-4">Картина полностью закрашена!</p>
            <button
              onClick={() => setShowCompletionModal(false)}
              className="bg-blue-500 text-white px-6 py-2 rounded-lg hover:bg-blue-600"
            >
              OK
            </button>
          </div>
        </div>
      )}

      {/* Pixel Grid */}
      <PixelGrid
        width={gameState.width}
        height={gameState.height}
        pixels={gameState.pixels}
        palette={gameState.palette}
        selectedColor={selectedColor}
        onPixelClick={handlePixelClick}
        onComplete={() => console.log('Level completed!')}
      />

      {/* Color Palette */}
      <ColorPalette
        palette={gameState.palette}
        selectedColor={selectedColor}
        onColorSelect={setSelectedColor}
        onEraserSelect={() => setSelectedColor(null)}
        pixels={gameState.pixels}
      />
    </div>
  );
}
