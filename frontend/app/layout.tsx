import type { Metadata } from 'next'
import { Root } from '../components/Root'
import Script from 'next/script'
import './globals.css'

export const metadata: Metadata = {
  title: 'Pixel Art Game',
  description: 'Color by numbers - Telegram Mini App',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=0, viewport-fit=cover, interactive-widget=resizes-content" />
        <meta name="apple-mobile-web-app-capable" content="yes" />
        <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
        <meta name="mobile-web-app-capable" content="yes" />
        <meta name="format-detection" content="telephone=no" />
        
        <script dangerouslySetInnerHTML={{
          __html: `
            (function() {
              // Блокировка double-tap zoom для iOS
              let lastTouchEnd = 0;
              document.addEventListener('touchend', function(e) {
                const now = Date.now();
                if (now - lastTouchEnd <= 300) {
                  e.preventDefault();
                }
                lastTouchEnd = now;
              }, false);
            })();
          `
        }} />
        <Script 
          src="https://telegram.org/js/telegram-web-app.js" 
          strategy="beforeInteractive"
        />
      </head>
      <body suppressHydrationWarning style={{ touchAction: 'pan-y', userSelect: 'none', WebkitUserSelect: 'none' }}>
        <Root>
          {children}
        </Root>
      </body>
    </html>
  )
}
