'use client';

import { useEffect, useState } from 'react';

interface Level {
  image_id: string;
  name: string;
  width: number;
  height: number;
  total_pixels: number;
  difficulty?: string;
}

interface LevelSelectorProps {
  onLevelSelect: (levelId: string) => void;
}

export default function LevelSelector({ onLevelSelect }: LevelSelectorProps) {
  const [levels, setLevels] = useState<Level[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchLevels();
  }, []);

  const fetchLevels = async () => {
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
      const response = await fetch(`${apiUrl}/api/levels`);
      
      if (!response.ok) {
        throw new Error('Failed to fetch levels');
      }
      
      const data = await response.json();
      setLevels(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  };

  const getDifficultyColor = (difficulty?: string) => {
    switch (difficulty) {
      case 'easy':
        return 'bg-green-100 text-green-800';
      case 'medium':
        return 'bg-yellow-100 text-yellow-800';
      case 'hard':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="text-4xl mb-4">🎨</div>
          <div className="text-gray-600">Loading levels...</div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center text-red-600">
          <div className="text-4xl mb-4">❌</div>
          <div>Error: {error}</div>
        </div>
      </div>
    );
  }

  if (levels.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center text-gray-600">
          <div className="text-4xl mb-4">📭</div>
          <div>No levels available yet</div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-4" style={{ paddingTop: 'calc(var(--safe-area-top, 0px) + 3rem)' }}>
      <div className="max-w-2xl mx-auto">
        <h1 className="text-3xl font-bold text-center mb-6 text-gray-800">
          🎨 Choose a Level
        </h1>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {levels.map((level) => (
            <button
              key={level.image_id}
              className="bg-white rounded-lg p-4 shadow-md hover:shadow-xl transition-all text-left border-2 border-transparent hover:border-blue-400"
              onClick={() => onLevelSelect(level.image_id)}
            >
              <h3 className="font-bold text-lg mb-2">{level.name}</h3>
              
              <div className="text-sm text-gray-600 space-y-1">
                <div>📏 Size: {level.width}×{level.height}</div>
                <div>🎨 Pixels: {level.total_pixels}</div>
              </div>
              
              {level.difficulty && (
                <div className="mt-2">
                  <span className={`inline-block px-3 py-1 rounded-full text-xs font-semibold ${getDifficultyColor(level.difficulty)}`}>
                    {level.difficulty.toUpperCase()}
                  </span>
                </div>
              )}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
