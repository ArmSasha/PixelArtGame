'use client';

import { useState, useEffect, useRef, useMemo, useCallback } from 'react';

interface Pixel {
  pixel_id: number;
  color_number: number;
  current_color: number | null;
}

interface PixelGridProps {
  width: number;
  height: number;
  pixels: Pixel[];
  palette: Record<string, string>;
  selectedColor: number | null;
  onPixelClick: (pixelId: number) => void;
  onComplete?: () => void;
}

export default function PixelGrid({
  width,
  height,
  pixels,
  palette,
  selectedColor,
  onPixelClick,
  onComplete
}: PixelGridProps) {
  const [hoveredPixel, setHoveredPixel] = useState<number | null>(null);
  const [scale, setScale] = useState(1);
  const [baseScale, setBaseScale] = useState(1);
  const [translate, setTranslate] = useState({ x: 0, y: 0 });
  const [isDragMode, setIsDragMode] = useState(false);
  const [isZooming, setIsZooming] = useState(false);
  
  const containerRef = useRef<HTMLDivElement>(null);
  const gridRef = useRef<HTMLDivElement>(null);
  const lastTouchDistance = useRef<number>(0);
  const isPinching = useRef(false);
  const isDrawing = useRef(false);
  const lastPaintedPixel = useRef<number | null>(null);
  const longPressTimer = useRef<NodeJS.Timeout | null>(null);
  const touchStartPos = useRef<{ x: number; y: number } | null>(null);
  const rafRef = useRef<number | null>(null);

  // Calculate cell size based on current level dimensions
  const cellSize = useMemo(() => {
    const maxGridSize = typeof window !== 'undefined' ? Math.min(window.innerWidth - 32, 600) : 600;
    const calculatedSize = Math.floor(maxGridSize / Math.max(width, height));
    console.log('📐 Cell size recalculated:', calculatedSize, 'for', width, 'x', height);
    return calculatedSize;
  }, [width, height]);

  // Calculate base scale (fit-to-screen)
  useEffect(() => {
    if (typeof window === 'undefined' || !gridRef.current) return;
    
    const gridWidth = width * cellSize;
    const containerWidth = window.innerWidth - 32;
    const calculatedBaseScale = Math.min(1, containerWidth / gridWidth);
    
    setBaseScale(calculatedBaseScale);
    setScale(calculatedBaseScale);
    
    console.log('📏 Base scale calculated:', calculatedBaseScale, 'Grid:', gridWidth, 'Container:', containerWidth);
  }, [width, height, cellSize]);

  // Reset zoom to base scale (exposed via ref)
  const resetZoom = useCallback(() => {
    setIsZooming(true);
    setScale(baseScale);
    setTranslate({ x: 0, y: 0 });
    
    setTimeout(() => setIsZooming(false), 300);
  }, [baseScale]);

  // Expose resetZoom to parent
  useEffect(() => {
    if (onComplete) {
      (window as any).__pixelGridResetZoom = resetZoom;
    }
  }, [resetZoom, onComplete]);

  // Haptic feedback helper
  const triggerHaptic = (type: 'light' | 'medium' | 'heavy') => {
    try {
      if (typeof window !== 'undefined' && (window as any).Telegram?.WebApp) {
        const WebApp = (window as any).Telegram.WebApp;
        WebApp.HapticFeedback?.impactOccurred?.(type);
      }
    } catch (err) {
      console.warn('Haptic feedback not supported:', err);
    }
  };

  // Get pixel at position
  const getPixelAtPosition = (x: number, y: number): number | null => {
    if (!gridRef.current) return null;
    
    const rect = gridRef.current.getBoundingClientRect();
    const relX = (x - rect.left) / scale;
    const relY = (y - rect.top) / scale;
    
    const col = Math.floor(relX / cellSize);
    const row = Math.floor(relY / cellSize);
    
    if (col < 0 || col >= width || row < 0 || row >= height) return null;
    
    // Вычисляем pixel_id напрямую: 1-based, row-major order
    const pixel_id = row * width + col + 1;
    return pixel_id;
  };

  // Get pixel data by pixel_id
  const getPixelData = (pixelId: number): Pixel | null => {
    return pixels.find(p => p.pixel_id === pixelId) || null;
  };

  // Throttled paint function with RAF
  const throttledPaint = useCallback((pixelId: number) => {
    if (rafRef.current) return;
    
    rafRef.current = requestAnimationFrame(() => {
      onPixelClick(pixelId);
      rafRef.current = null;
    });
  }, [onPixelClick]);

  // Handle pinch-to-zoom and long press drag
  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const handleTouchStart = (e: TouchEvent) => {
      if (e.touches.length === 2) {
        e.preventDefault();
        // Clear any long press timer
        if (longPressTimer.current) {
          clearTimeout(longPressTimer.current);
          longPressTimer.current = null;
        }
        
        // Pinch zoom
        isPinching.current = true;
        const dx = e.touches[0].clientX - e.touches[1].clientX;
        const dy = e.touches[0].clientY - e.touches[1].clientY;
        lastTouchDistance.current = Math.sqrt(dx * dx + dy * dy);
        isDrawing.current = false;
        setIsDragMode(false);
      } else if (e.touches.length === 1) {
        const touch = e.touches[0];
        touchStartPos.current = { x: touch.clientX, y: touch.clientY };
        const pixelId = getPixelAtPosition(touch.clientX, touch.clientY);
        
        console.log('👆 Touch start at', touch.clientX, touch.clientY, 'pixelId:', pixelId);
        
        if (pixelId && !isPinching.current && selectedColor !== null) {
          const pixel = getPixelData(pixelId);
          
          // Start long press timer for drag mode
          longPressTimer.current = setTimeout(() => {
            // Activate drag mode after long press
            console.log('✨ Long press detected! Activating drag mode...');
            setIsDragMode(true);
            isDrawing.current = true;
            triggerHaptic('medium');
            console.log('✨ Drag mode activated!');
          }, 500); // 500ms long press
          
          // Paint immediately on touch
          e.preventDefault();
          lastPaintedPixel.current = pixelId;
          onPixelClick(pixelId);
          triggerHaptic('light');
        }
      }
    };

    const handleTouchMove = (e: TouchEvent) => {
      // Clear long press timer if moved too much
      if (longPressTimer.current && touchStartPos.current) {
        const touch = e.touches[0];
        const dx = touch.clientX - touchStartPos.current.x;
        const dy = touch.clientY - touchStartPos.current.y;
        const distance = Math.sqrt(dx * dx + dy * dy);
        
        // If moved more than 15px, cancel long press
        if (distance > 15) {
          console.log('🚫 Movement detected, canceling long press:', distance.toFixed(1), 'px');
          clearTimeout(longPressTimer.current);
          longPressTimer.current = null;
        }
      }
      
      if (e.touches.length === 2 && isPinching.current) {
        e.preventDefault();
        
        const dx = e.touches[0].clientX - e.touches[1].clientX;
        const dy = e.touches[0].clientY - e.touches[1].clientY;
        const distance = Math.sqrt(dx * dx + dy * dy);
        
        const delta = distance - lastTouchDistance.current;
        // Improved zoom with base scale limit: baseScale to 10x
        const newScale = Math.max(baseScale, Math.min(10, scale + delta * 0.01));
        
        setScale(newScale);
        lastTouchDistance.current = distance;
      } else if (e.touches.length === 1 && (isDrawing.current || isDragMode)) {
        e.preventDefault();
        const touch = e.touches[0];
        const pixelId = getPixelAtPosition(touch.clientX, touch.clientY);
        
        if (pixelId && pixelId !== lastPaintedPixel.current) {
          lastPaintedPixel.current = pixelId;
          
          if (isDragMode) {
            // In drag mode, paint all pixels along the path
            throttledPaint(pixelId);
            console.log('🎨 Drag painting pixel:', pixelId);
          } else {
            // Normal drawing mode
            throttledPaint(pixelId);
            triggerHaptic('light');
          }
        }
      }
    };

    const handleTouchEnd = (e: TouchEvent) => {
      // Clear long press timer
      if (longPressTimer.current) {
        clearTimeout(longPressTimer.current);
        longPressTimer.current = null;
      }
      
      if (e.touches.length === 0) {
        if (isDragMode) {
          triggerHaptic('light');
          console.log('✨ Drag mode ended');
        }
        
        // Add smooth transition after pinch ends
        if (isPinching.current) {
          setIsZooming(true);
          setTimeout(() => setIsZooming(false), 300);
        }
        
        isPinching.current = false;
        isDrawing.current = false;
        setIsDragMode(false);
        lastPaintedPixel.current = null;
        touchStartPos.current = null;
      }
    };

    container.addEventListener('touchstart', handleTouchStart, { passive: false });
    container.addEventListener('touchmove', handleTouchMove, { passive: false });
    container.addEventListener('touchend', handleTouchEnd);
    container.addEventListener('touchcancel', handleTouchEnd);

    return () => {
      if (longPressTimer.current) {
        clearTimeout(longPressTimer.current);
      }
      if (rafRef.current) {
        cancelAnimationFrame(rafRef.current);
      }
      container.removeEventListener('touchstart', handleTouchStart);
      container.removeEventListener('touchmove', handleTouchMove);
      container.removeEventListener('touchend', handleTouchEnd);
      container.removeEventListener('touchcancel', handleTouchEnd);
    };
  }, [scale, baseScale, selectedColor, isDragMode, throttledPaint]);

  // Memoize sorted pixels for performance
  const sortedPixels = useMemo(() => {
    return [...pixels].sort((a, b) => a.pixel_id - b.pixel_id);
  }, [pixels]);

  return (
    <div className="flex items-center justify-center p-4 pixel-grid-container" ref={containerRef}>
      {/* Drag mode indicator */}
      {isDragMode && (
        <div className="fixed top-24 left-1/2 transform -translate-x-1/2 bg-blue-500 text-white px-4 py-2 rounded-full shadow-lg z-50 animate-pulse">
          ✨ Drag Mode Active
        </div>
      )}
      <div
        className="grid gap-[1px] bg-gray-300 p-[1px] rounded-lg shadow-lg"
        style={{
          gridTemplateColumns: `repeat(${width}, ${cellSize}px)`,
          gridTemplateRows: `repeat(${height}, ${cellSize}px)`,
          transform: `scale(${scale}) translate(${translate.x}px, ${translate.y}px)`,
          transformOrigin: 'center center',
          transition: isZooming ? 'transform 0.3s cubic-bezier(0.4, 0, 0.2, 1)' : 'none',
          willChange: 'transform'
        }}
        ref={gridRef}
      >
        {sortedPixels.map((pixel) => {
          const isPainted = pixel.current_color !== null;
          const isCorrect = pixel.current_color === pixel.color_number;
          const isWrong = isPainted && !isCorrect;
          const isHovered = hoveredPixel === pixel.pixel_id;
          
          const currentColor = isPainted && pixel.current_color
            ? palette[pixel.current_color]
            : '#ffffff';
          
          return (
            <div
              key={pixel.pixel_id}
              className={`
                relative cursor-pointer transition-all
                ${isHovered ? 'scale-110 z-10' : ''}
              `}
              style={{
                width: cellSize,
                height: cellSize,
                backgroundColor: currentColor,
                opacity: isWrong ? 0.3 : 1,  // Полупрозрачность для неправильных
                border: '1px solid rgba(0,0,0,0.1)'
              }}
              onClick={() => onPixelClick(pixel.pixel_id)}
              onMouseEnter={() => setHoveredPixel(pixel.pixel_id)}
              onMouseLeave={() => setHoveredPixel(null)}
            >
              {/* Show color number if pixel is not painted OR painted incorrectly */}
              {(!isPainted || isWrong) && (
                <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                  <span
                    className="text-xs font-bold"
                    style={{ 
                      fontSize: Math.max(8, cellSize / 3),
                      color: '#000',
                      textShadow: '0 0 3px #fff, 0 0 3px #fff, 0 0 3px #fff'
                    }}
                  >
                    {pixel.color_number}
                  </span>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
