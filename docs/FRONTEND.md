# Frontend Documentation - Manim Video Generator

## Overview

Next.js 14+ application using the App Router, TypeScript, and Tailwind CSS. The frontend provides an intuitive interface for generating mathematical animations through natural language prompts.

## Tech Stack

- **Framework**: Next.js 14.2+ (App Router)
- **Language**: TypeScript 5.3+
- **Styling**: Tailwind CSS 3.4+
- **UI Components**: shadcn/ui
- **State Management**: 
  - React Query (TanStack Query) for server state
  - Zustand for client state
- **Forms**: React Hook Form + Zod validation
- **API Client**: Axios with interceptors
- **Video Player**: react-player
- **Code Editor**: Monaco Editor (VS Code editor)
- **Animations**: Framer Motion
- **Icons**: Lucide React
- **Testing**: Jest + React Testing Library + Playwright

## Project Structure

```
apps/web/
├── src/
│   ├── app/                          # Next.js App Router
│   │   ├── layout.tsx                # Root layout
│   │   ├── page.tsx                  # Home page
│   │   ├── generate/
│   │   │   ├── page.tsx              # Generation page
│   │   │   └── layout.tsx
│   │   ├── gallery/
│   │   │   ├── page.tsx              # Gallery page
│   │   │   └── [id]/
│   │   │       └── page.tsx          # Video detail page
│   │   ├── templates/
│   │   │   └── page.tsx              # Template library
│   │   ├── api/                      # API routes (if needed)
│   │   │   └── webhooks/
│   │   │       └── route.ts
│   │   └── globals.css               # Global styles
│   │
│   ├── components/                   # React components
│   │   ├── ui/                       # shadcn/ui components
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   ├── dialog.tsx
│   │   │   ├── input.tsx
│   │   │   ├── toast.tsx
│   │   │   └── ...
│   │   ├── editor/
│   │   │   ├── CodeEditor.tsx        # Monaco editor wrapper
│   │   │   ├── PromptInput.tsx       # Prompt input component
│   │   │   └── ExampleSelector.tsx   # Example prompts
│   │   ├── video/
│   │   │   ├── VideoPlayer.tsx       # Video playback
│   │   │   ├── VideoCard.tsx         # Video thumbnail card
│   │   │   └── VideoControls.tsx     # Custom controls
│   │   ├── generation/
│   │   │   ├── StatusIndicator.tsx   # Progress indicator
│   │   │   ├── GenerationForm.tsx    # Main form
│   │   │   └── ErrorDisplay.tsx      # Error messages
│   │   ├── gallery/
│   │   │   ├── VideoGrid.tsx         # Grid layout
│   │   │   ├── FilterBar.tsx         # Filters/sorting
│   │   │   └── SearchBar.tsx         # Search functionality
│   │   ├── layout/
│   │   │   ├── Header.tsx            # Site header
│   │   │   ├── Footer.tsx            # Site footer
│   │   │   ├── Sidebar.tsx           # Navigation sidebar
│   │   │   └── Container.tsx         # Content container
│   │   └── shared/
│   │       ├── LoadingSpinner.tsx
│   │       ├── ErrorBoundary.tsx
│   │       ├── Pagination.tsx
│   │       └── ThemeToggle.tsx
│   │
│   ├── hooks/                        # Custom React hooks
│   │   ├── useVideoGeneration.ts     # Video generation logic
│   │   ├── useWebSocket.ts           # WebSocket connection
│   │   ├── useDebounce.ts            # Debouncing
│   │   ├── useLocalStorage.ts        # Local storage sync
│   │   └── useInfiniteScroll.ts      # Infinite scrolling
│   │
│   ├── lib/                          # Utilities & configs
│   │   ├── api/
│   │   │   ├── client.ts             # Axios instance
│   │   │   ├── endpoints.ts          # API endpoints
│   │   │   └── interceptors.ts       # Request/response interceptors
│   │   ├── utils/
│   │   │   ├── cn.ts                 # className utility
│   │   │   ├── format.ts             # Formatting utilities
│   │   │   ├── validation.ts         # Validation helpers
│   │   │   └── constants.ts          # App constants
│   │   ├── query/
│   │   │   └── queryClient.ts        # React Query config
│   │   └── websocket/
│   │       └── client.ts             # WebSocket client
│   │
│   ├── services/                     # API service layer
│   │   ├── videoService.ts           # Video operations
│   │   ├── templateService.ts        # Template operations
│   │   └── statusService.ts          # Status polling
│   │
│   ├── store/                        # State management
│   │   ├── useGenerationStore.ts     # Generation state
│   │   ├── useUIStore.ts             # UI state
│   │   └── useUserStore.ts           # User state (future)
│   │
│   ├── types/                        # TypeScript types
│   │   ├── api.ts                    # API response types
│   │   ├── video.ts                  # Video types
│   │   ├── template.ts               # Template types
│   │   └── common.ts                 # Common types
│   │
│   └── config/                       # Configuration
│       ├── site.ts                   # Site metadata
│       └── env.ts                    # Environment variables
│
├── public/                           # Static assets
│   ├── images/
│   ├── icons/
│   └── fonts/
│
├── tests/                            # Tests
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
├── .env.local                        # Local environment variables
├── .env.example                      # Environment variables template
├── next.config.js                    # Next.js configuration
├── tailwind.config.ts                # Tailwind configuration
├── tsconfig.json                     # TypeScript configuration
├── components.json                   # shadcn/ui configuration
├── postcss.config.js                 # PostCSS configuration
├── package.json
└── README.md
```

## Key Components

### 1. Generation Form Component

```typescript
// src/components/generation/GenerationForm.tsx
import { useState } from 'react';
import { useVideoGeneration } from '@/hooks/useVideoGeneration';
import { PromptInput } from '@/components/editor/PromptInput';
import { StatusIndicator } from '@/components/generation/StatusIndicator';
import { Button } from '@/components/ui/button';

export function GenerationForm() {
  const [prompt, setPrompt] = useState('');
  const { generate, status, progress, error } = useVideoGeneration();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await generate(prompt);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <PromptInput 
        value={prompt} 
        onChange={setPrompt}
        placeholder="Describe the animation you want to create..."
      />
      
      <Button 
        type="submit" 
        disabled={!prompt || status === 'generating'}
        className="w-full"
      >
        {status === 'generating' ? 'Generating...' : 'Generate Video'}
      </Button>

      {status === 'generating' && (
        <StatusIndicator progress={progress} />
      )}

      {error && (
        <ErrorDisplay error={error} />
      )}
    </form>
  );
}
```

### 2. Video Player Component

```typescript
// src/components/video/VideoPlayer.tsx
import ReactPlayer from 'react-player';
import { Card } from '@/components/ui/card';
import { VideoControls } from './VideoControls';
import type { Video } from '@/types/video';

interface VideoPlayerProps {
  video: Video;
  autoPlay?: boolean;
}

export function VideoPlayer({ video, autoPlay = false }: VideoPlayerProps) {
  const [playing, setPlaying] = useState(autoPlay);
  const [volume, setVolume] = useState(0.8);

  return (
    <Card className="overflow-hidden">
      <div className="relative aspect-video bg-black">
        <ReactPlayer
          url={video.videoUrl}
          playing={playing}
          volume={volume}
          width="100%"
          height="100%"
          controls={false}
        />
      </div>
      
      <VideoControls
        playing={playing}
        volume={volume}
        onPlayPause={() => setPlaying(!playing)}
        onVolumeChange={setVolume}
      />
      
      <div className="p-4">
        <h3 className="font-semibold text-lg">{video.prompt}</h3>
        <p className="text-sm text-muted-foreground mt-2">
          Generated {new Date(video.createdAt).toLocaleDateString()}
        </p>
      </div>
    </Card>
  );
}
```

### 3. Custom Hook - useVideoGeneration

```typescript
// src/hooks/useVideoGeneration.ts
import { useState, useCallback } from 'react';
import { useMutation } from '@tanstack/react-query';
import { videoService } from '@/services/videoService';
import { useWebSocket } from './useWebSocket';
import type { GenerationStatus } from '@/types/video';

export function useVideoGeneration() {
  const [status, setStatus] = useState<GenerationStatus>('idle');
  const [progress, setProgress] = useState(0);
  const [videoId, setVideoId] = useState<string | null>(null);

  const { subscribe, unsubscribe } = useWebSocket();

  const mutation = useMutation({
    mutationFn: videoService.generate,
    onSuccess: (data) => {
      setVideoId(data.id);
      setStatus('generating');
      
      // Subscribe to WebSocket updates
      subscribe(`video:${data.id}`, (message) => {
        if (message.type === 'progress') {
          setProgress(message.progress);
        } else if (message.type === 'completed') {
          setStatus('completed');
          setProgress(100);
        } else if (message.type === 'failed') {
          setStatus('failed');
        }
      });
    },
    onError: () => {
      setStatus('failed');
    },
  });

  const generate = useCallback(async (prompt: string) => {
    setStatus('idle');
    setProgress(0);
    await mutation.mutateAsync({ prompt });
  }, [mutation]);

  return {
    generate,
    status,
    progress,
    videoId,
    error: mutation.error,
  };
}
```

### 4. WebSocket Hook

```typescript
// src/hooks/useWebSocket.ts
import { useEffect, useRef, useCallback } from 'react';

type MessageHandler = (message: any) => void;

export function useWebSocket() {
  const ws = useRef<WebSocket | null>(null);
  const handlers = useRef<Map<string, MessageHandler>>(new Map());

  useEffect(() => {
    const wsUrl = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:5000/ws';
    ws.current = new WebSocket(wsUrl);

    ws.current.onmessage = (event) => {
      const message = JSON.parse(event.data);
      const handler = handlers.current.get(message.channel);
      if (handler) {
        handler(message.data);
      }
    };

    ws.current.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    return () => {
      ws.current?.close();
    };
  }, []);

  const subscribe = useCallback((channel: string, handler: MessageHandler) => {
    handlers.current.set(channel, handler);
    ws.current?.send(JSON.stringify({ type: 'subscribe', channel }));
  }, []);

  const unsubscribe = useCallback((channel: string) => {
    handlers.current.delete(channel);
    ws.current?.send(JSON.stringify({ type: 'unsubscribe', channel }));
  }, []);

  return { subscribe, unsubscribe };
}
```

## State Management

### Zustand Store Example

```typescript
// src/store/useGenerationStore.ts
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { Video } from '@/types/video';

interface GenerationStore {
  recentVideos: Video[];
  addVideo: (video: Video) => void;
  removeVideo: (id: string) => void;
  clearHistory: () => void;
}

export const useGenerationStore = create<GenerationStore>()(
  persist(
    (set) => ({
      recentVideos: [],
      
      addVideo: (video) =>
        set((state) => ({
          recentVideos: [video, ...state.recentVideos].slice(0, 10),
        })),
      
      removeVideo: (id) =>
        set((state) => ({
          recentVideos: state.recentVideos.filter((v) => v.id !== id),
        })),
      
      clearHistory: () => set({ recentVideos: [] }),
    }),
    {
      name: 'generation-storage',
    }
  )
);
```

## API Service Layer

```typescript
// src/services/videoService.ts
import { apiClient } from '@/lib/api/client';
import type { Video, GenerateRequest, GenerateResponse } from '@/types/video';

export const videoService = {
  async generate(data: GenerateRequest): Promise<GenerateResponse> {
    const response = await apiClient.post('/videos/generate', data);
    return response.data;
  },

  async getVideo(id: string): Promise<Video> {
    const response = await apiClient.get(`/videos/${id}`);
    return response.data;
  },

  async listVideos(params?: { page?: number; limit?: number }): Promise<{
    videos: Video[];
    total: number;
    page: number;
  }> {
    const response = await apiClient.get('/videos', { params });
    return response.data;
  },

  async deleteVideo(id: string): Promise<void> {
    await apiClient.delete(`/videos/${id}`);
  },

  async rateVideo(id: string, rating: number): Promise<void> {
    await apiClient.post(`/videos/${id}/rate`, { rating });
  },
};
```

## Type Definitions

```typescript
// src/types/video.ts
export type GenerationStatus = 
  | 'idle' 
  | 'generating' 
  | 'completed' 
  | 'failed';

export interface Video {
  id: string;
  prompt: string;
  manimCode: string;
  videoUrl: string;
  status: GenerationStatus;
  errorMessage?: string;
  duration?: number;
  rating?: number;
  createdAt: string;
  updatedAt: string;
}

export interface GenerateRequest {
  prompt: string;
}

export interface GenerateResponse {
  id: string;
  status: GenerationStatus;
  message: string;
}

// src/types/template.ts
export interface Template {
  id: string;
  title: string;
  description: string;
  prompt: string;
  manimCode: string;
  category: string;
  thumbnailUrl?: string;
  usageCount: number;
}
```

## Environment Variables

```bash
# .env.example
NEXT_PUBLIC_API_URL=http://localhost:5000/api/v1
NEXT_PUBLIC_WS_URL=ws://localhost:5000/ws
NEXT_PUBLIC_APP_NAME="Manim Video Generator"
NEXT_PUBLIC_MAX_VIDEO_SIZE=50 # MB
NEXT_PUBLIC_ENABLE_ANALYTICS=false
```

## Styling Guidelines

### Tailwind Configuration

```typescript
// tailwind.config.ts
import type { Config } from 'tailwindcss';

const config: Config = {
  darkMode: ['class'],
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        border: 'hsl(var(--border))',
        input: 'hsl(var(--input))',
        ring: 'hsl(var(--ring))',
        background: 'hsl(var(--background))',
        foreground: 'hsl(var(--foreground))',
        primary: {
          DEFAULT: 'hsl(var(--primary))',
          foreground: 'hsl(var(--primary-foreground))',
        },
        // ... shadcn/ui theme
      },
      keyframes: {
        'pulse-slow': {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.5' },
        },
      },
      animation: {
        'pulse-slow': 'pulse-slow 2s ease-in-out infinite',
      },
    },
  },
  plugins: [require('tailwindcss-animate')],
};

export default config;
```

## Testing

### Unit Test Example

```typescript
// tests/unit/components/GenerationForm.test.tsx
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { GenerationForm } from '@/components/generation/GenerationForm';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

const queryClient = new QueryClient();

const Wrapper = ({ children }: { children: React.ReactNode }) => (
  <QueryClientProvider client={queryClient}>
    {children}
  </QueryClientProvider>
);

describe('GenerationForm', () => {
  it('renders prompt input', () => {
    render(<GenerationForm />, { wrapper: Wrapper });
    expect(screen.getByPlaceholderText(/describe the animation/i)).toBeInTheDocument();
  });

  it('disables button when prompt is empty', () => {
    render(<GenerationForm />, { wrapper: Wrapper });
    const button = screen.getByRole('button', { name: /generate video/i });
    expect(button).toBeDisabled();
  });

  it('enables button when prompt is entered', () => {
    render(<GenerationForm />, { wrapper: Wrapper });
    const input = screen.getByPlaceholderText(/describe the animation/i);
    const button = screen.getByRole('button', { name: /generate video/i });

    fireEvent.change(input, { target: { value: 'Create a sine wave' } });
    expect(button).toBeEnabled();
  });
});
```

## Performance Optimization

### Code Splitting

```typescript
// Lazy load heavy components
import dynamic from 'next/dynamic';

const CodeEditor = dynamic(() => import('@/components/editor/CodeEditor'), {
  loading: () => <LoadingSpinner />,
  ssr: false, // Monaco doesn't work with SSR
});

const VideoPlayer = dynamic(() => import('@/components/video/VideoPlayer'), {
  loading: () => <div className="aspect-video bg-muted animate-pulse" />,
});
```

### Image Optimization

```typescript
import Image from 'next/image';

<Image
  src={video.thumbnailUrl}
  alt={video.prompt}
  width={640}
  height={360}
  className="object-cover"
  loading="lazy"
  placeholder="blur"
  blurDataURL={video.blurHash}
/>
```

## Accessibility

- Use semantic HTML elements
- Provide proper ARIA labels
- Ensure keyboard navigation
- Maintain color contrast ratios
- Support screen readers
- Provide loading states and error messages

## Development Commands

```bash
# Install dependencies
pnpm install

# Run development server
pnpm dev

# Build for production
pnpm build

# Start production server
pnpm start

# Run tests
pnpm test

# Run linting
pnpm lint

# Type checking
pnpm type-check

# Format code
pnpm format
```

## Deployment

### Vercel Deployment

```bash
# Install Vercel CLI
pnpm add -g vercel

# Deploy to preview
vercel

# Deploy to production
vercel --prod
```

### Docker Deployment

```dockerfile
# Dockerfile
FROM node:20-alpine AS base

FROM base AS deps
WORKDIR /app
COPY package.json pnpm-lock.yaml ./
RUN corepack enable pnpm && pnpm install --frozen-lockfile

FROM base AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN pnpm build

FROM base AS runner
WORKDIR /app
ENV NODE_ENV production
COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static

EXPOSE 3000
CMD ["node", "server.js"]
```

## Best Practices

1. **Component Organization**: Keep components small and focused
2. **Type Safety**: Use TypeScript strictly, avoid `any`
3. **Error Handling**: Always handle errors gracefully
4. **Loading States**: Show loading indicators for async operations
5. **Accessibility**: Follow WCAG 2.1 AA standards
6. **Performance**: Use React.memo, useMemo, useCallback wisely
7. **Code Quality**: Use ESLint, Prettier, and Husky
8. **Documentation**: Comment complex logic
9. **Testing**: Write tests for critical paths
10. **Security**: Sanitize user inputs, use CSP headers
