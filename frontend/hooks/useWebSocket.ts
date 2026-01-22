'use client';

import { useEffect, useRef, useState, useCallback } from 'react';

interface Pixel {
  pixel_id: number;
  color_number: number;
  current_color: number | null;
}

interface GameState {
  image_id: string;
  name?: string;
  width: number;
  height: number;
  pixels: Pixel[];
  palette: Record<string, string>;
  correct_pixels: number;
  total_pixels: number;
  is_completed: boolean;
}

interface UseWebSocketReturn {
  isConnected: boolean;
  gameState: GameState | null;
  setGameState: (value: GameState | null | ((prev: GameState | null) => GameState | null)) => void;
  sendMessage: (type: string, payload: any) => void;
  error: string | null;
}

export function useWebSocket(userId: number): UseWebSocketReturn {
  const [isConnected, setIsConnected] = useState(false);
  const [gameState, setGameState] = useState<GameState | null>(null);
  const [error, setError] = useState<string | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout>();
  const messageQueueRef = useRef<Array<{type: string, payload: any}>>([]);

  const connect = useCallback(() => {
    const wsUrl = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000/ws';
    const ws = new WebSocket(`${wsUrl}/${userId}`);

    ws.onopen = () => {
      console.log('✅ WebSocket connected');
      setIsConnected(true);
      setError(null);
      
      // Send queued messages
      while (messageQueueRef.current.length > 0) {
        const msg = messageQueueRef.current.shift();
        if (msg && ws.readyState === WebSocket.OPEN) {
          console.log('📤 Sending queued message:', msg);
          ws.send(JSON.stringify(msg));
        }
      }
    };

    ws.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        console.log('📨 Received:', message);

        switch (message.type) {
          case 'pixel_art_state':
            setGameState(message.payload);
            break;

          case 'pixel_update':
            // Update specific pixel and progress
            if (message.payload.success) {
              console.log('🔄 Updating pixel:', message.payload.pixel_id, 'color:', message.payload.color, 'Progress:', message.payload.progress);
              setGameState((prevState: GameState | null) => {
                if (!prevState) {
                  console.warn('⚠️ No previous state for pixel update');
                  return prevState;
                }
                
                const updatedPixels = prevState.pixels.map((p: Pixel) =>
                  p.pixel_id === message.payload.pixel_id
                    ? { ...p, current_color: message.payload.color }
                    : p
                );
                
                const newState = {
                  ...prevState,
                  pixels: updatedPixels,
                  correct_pixels: message.payload.progress.correct_pixels,
                  total_pixels: message.payload.progress.total_pixels,
                  is_completed: message.payload.progress.is_completed
                };
                
                console.log('✅ State updated. Pixels:', newState.correct_pixels, '/', newState.total_pixels);
                return newState;
              });
            } else {
              console.error('❌ Pixel update failed:', message.payload);
            }
            break;

          case 'image_completed':
            console.log('🎉 Level completed!');
            // Update completion status using callback to get latest state
            setGameState((prevState: GameState | null) => {
              if (!prevState) return prevState;
              return {
                ...prevState,
                is_completed: true
              };
            });
            break;

          case 'game_reset':
            setGameState((prevState: GameState | null) => {
              if (!prevState) return prevState;
              return {
                ...prevState,
                pixels: message.payload.pixels,
                correct_pixels: message.payload.progress.correct_pixels,
                total_pixels: message.payload.progress.total_pixels,
                is_completed: message.payload.progress.is_completed
              };
            });
            break;

          case 'error':
            console.error('❌ Server error:', message.payload.message);
            setError(message.payload.message);
            break;
        }
      } catch (err) {
        console.error('❌ Failed to parse message:', err);
      }
    };

    ws.onerror = (event) => {
      console.error('❌ WebSocket error:', event);
      setError('Connection error');
    };

    ws.onclose = () => {
      console.log('❌ WebSocket disconnected');
      setIsConnected(false);
      wsRef.current = null;

      // Auto-reconnect after 3 seconds
      reconnectTimeoutRef.current = setTimeout(() => {
        console.log('🔄 Reconnecting...');
        connect();
      }, 3000);
    };

    wsRef.current = ws;
  }, [userId]);

  useEffect(() => {
    // Не подключаемся если userId = 0
    if (userId === 0) {
      console.log('⏳ Waiting for valid userId...');
      return;
    }
    
    connect();

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [connect, userId]);

  const sendMessage = useCallback((type: string, payload: any) => {
    const message = { type, payload };
    
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      console.log('📤 Sending message:', message);
      wsRef.current.send(JSON.stringify(message));
    } else {
      console.warn('⚠️ WebSocket not ready, queueing message:', message);
      messageQueueRef.current.push(message);
      // Don't show error - message is queued
    }
  }, []);

  return { isConnected, gameState, setGameState, sendMessage, error };
}
