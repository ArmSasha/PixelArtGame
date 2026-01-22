'use client';

import { type PropsWithChildren, useEffect } from 'react';
import { init, viewport } from '@tma.js/sdk';

export function Root(props: PropsWithChildren) {
  useEffect(() => {
    if (typeof window === 'undefined') return;
    
    // Устанавливаем safe area CSS переменные
    const updateSafeArea = () => {
      const tg = (window as any).Telegram?.WebApp;
      if (tg?.safeAreaInset) {
        const root = document.documentElement;
        root.style.setProperty('--safe-area-top', `${tg.safeAreaInset.top}px`);
        root.style.setProperty('--safe-area-bottom', `${tg.safeAreaInset.bottom}px`);
        console.log('📱 Safe area top:', tg.safeAreaInset.top);
      }
    };
    
    updateSafeArea();
    const interval = setInterval(updateSafeArea, 1000);
    
    // Инициализация TMA SDK
    try {
      init();
      console.log('TMA SDK initialized');
    } catch (err) {
      console.warn('TMA SDK init failed:', err);
    }
    
    const tg = (window as any).Telegram?.WebApp;
    if (tg) {
      tg.enableClosingConfirmation?.();
      console.log('📱 Enabled closing confirmation');
      
      // Fullscreen через WebApp API
      tg.requestFullscreen?.();
      console.log('📱 Fullscreen requested via WebApp');
      
      // Disable vertical swipes
      if (tg.isVerticalSwipesEnabled !== undefined) {
        tg.disableVerticalSwipes?.();
        console.log('📱 Disabled vertical swipes');
      }
    }

    // Также пробуем через SDK viewport
    try {
      if (viewport.requestFullscreen && viewport.requestFullscreen.isAvailable()) {
        viewport.requestFullscreen();
        console.log('📱 Fullscreen requested via SDK viewport');
      }
    } catch (err) {
      console.warn('Fullscreen via SDK not supported:', err);
    }
    
    return () => clearInterval(interval);
  }, []);

  return <>{props.children}</>;
}
