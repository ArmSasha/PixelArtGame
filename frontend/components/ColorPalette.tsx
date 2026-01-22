'use client';

interface ColorPaletteProps {
  palette: Record<string, string>;
  selectedColor: number | null;
  onColorSelect: (colorNumber: number) => void;
  onEraserSelect: () => void;
  pixels?: Array<{ color_number: number; current_color: number | null }>;
}

// Функция для определения яркости цвета
function getTextColorForBackground(hexColor: string): string {
  // Убираем # если есть
  const hex = hexColor.replace('#', '');
  
  // Конвертируем в RGB
  const r = parseInt(hex.substring(0, 2), 16);
  const g = parseInt(hex.substring(2, 4), 16);
  const b = parseInt(hex.substring(4, 6), 16);
  
  // Формула для определения яркости (воспринимаемая яркость)
  const brightness = (r * 299 + g * 587 + b * 114) / 1000;
  
  // Если цвет светлый (> 128), используем черный текст, иначе белый
  return brightness > 128 ? '#000' : '#fff';
}

export default function ColorPalette({
  palette,
  selectedColor,
  onColorSelect,
  onEraserSelect,
  pixels
}: ColorPaletteProps) {
  // Определяем какие цвета полностью использованы (все пиксели этого цвета закрашены)
  const getColorStatus = (colorNum: number) => {
    if (!pixels) return { isCompleted: false, hasAny: false };
    
    const colorPixels = pixels.filter(p => p.color_number === colorNum);
    const paintedPixels = colorPixels.filter(p => p.current_color === colorNum);
    
    return {
      isCompleted: colorPixels.length > 0 && colorPixels.length === paintedPixels.length,
      hasAny: colorPixels.length > 0
    };
  };
  
  return (
    <div className="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-300 p-4 shadow-lg">
      <div className="max-w-2xl mx-auto">
        <div className="flex items-center gap-2 overflow-x-auto pb-2">
          {/* Color swatches */}
          {Object.entries(palette).map(([colorNum, hexColor]) => {
            const num = parseInt(colorNum);
            const isSelected = selectedColor === num;
            const { isCompleted } = getColorStatus(num);
            
            // Скрываем цвета, которые полностью использованы
            if (isCompleted) return null;
            
            const textColor = getTextColorForBackground(hexColor);
            const shadowColor = textColor === '#000' ? '#fff' : '#000';
            
            return (
              <button
                key={colorNum}
                className={`
                  flex-shrink-0 w-12 h-12 rounded-lg border-2 transition-all
                  ${isSelected ? 'border-blue-500 scale-110 shadow-lg' : 'border-gray-300'}
                `}
                style={{ backgroundColor: hexColor }}
                onClick={() => onColorSelect(num)}
              >
                <div 
                  className="text-xs font-bold"
                  style={{
                    color: textColor,
                    textShadow: `0 0 2px ${shadowColor}, 0 0 2px ${shadowColor}, 0 0 1px ${shadowColor}`
                  }}
                >
                  {colorNum}
                </div>
              </button>
            );
          })}
          
          {/* Eraser tool */}
          <button
            className={`
              flex-shrink-0 w-12 h-12 rounded-lg border-2 transition-all
              bg-gray-100 flex items-center justify-center
              ${selectedColor === null ? 'border-blue-500 scale-110 shadow-lg' : 'border-gray-300'}
            `}
            onClick={onEraserSelect}
          >
            <span className="text-xl">🧹</span>
          </button>
        </div>
      </div>
    </div>
  );
}
