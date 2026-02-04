'use client';

import { useState, FormEvent, ChangeEvent } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card } from '@/components/ui/card';

interface GenerationState {
  prompt: string;
  loading: boolean;
  error: string | null;
  videoUrl: string | null;
  videoId: string | null;
}

export default function GeneratePage() {
  const [state, setState] = useState<GenerationState>({
    prompt: '',
    loading: false,
    error: null,
    videoUrl: null,
    videoId: null,
  });

  const handlePromptChange = (e: ChangeEvent<HTMLTextAreaElement>) => {
    setState(prev => ({ ...prev, prompt: e.target.value }));
  };

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    
    if (!state.prompt.trim()) {
      setState(prev => ({ ...prev, error: 'Please enter a prompt' }));
      return;
    }

    setState(prev => ({ ...prev, loading: true, error: null, videoUrl: null }));

    try {
      const response = await fetch('http://localhost:5000/api/v1/videos/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ prompt: state.prompt }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to generate video');
      }

      const data = await response.json();
      const videoUrl = `http://localhost:5000${data.video_url}`;

      setState(prev => ({
        ...prev,
        videoId: data.id,
        videoUrl,
        loading: false,
      }));
    } catch (error) {
      setState(prev => ({
        ...prev,
        error: error instanceof Error ? error.message : 'An error occurred',
        loading: false,
      }));
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 p-8">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-white mb-4">
            Manim Video Generator
          </h1>
          <p className="text-xl text-gray-300">
            Create stunning mathematical animations with AI
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Form Section */}
          <Card className="bg-slate-800 border-purple-500 p-8">
            <form onSubmit={handleSubmit} className="space-y-6">
              <div>
                <label className="block text-white text-lg font-semibold mb-3">
                  Describe Your Animation
                </label>
                <textarea
                  value={state.prompt}
                  onChange={handlePromptChange}
                  placeholder="e.g., Create a blue circle that transforms into a red square"
                  className="w-full h-32 p-4 bg-slate-700 text-white border border-purple-400 rounded-lg focus:border-purple-500 focus:outline-none focus:ring-2 focus:ring-purple-500 placeholder-gray-400"
                  disabled={state.loading}
                />
              </div>

              <div className="flex gap-4">
                <Button
                  type="submit"
                  disabled={state.loading}
                  className="flex-1 bg-purple-600 hover:bg-purple-700 text-white font-bold py-3 rounded-lg transition disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {state.loading ? 'Generating...' : 'Generate Video'}
                </Button>
                <Button
                  type="button"
                  onClick={() =>
                    setState({
                      prompt: '',
                      loading: false,
                      error: null,
                      videoUrl: null,
                      videoId: null,
                    })
                  }
                  disabled={state.loading}
                  className="flex-1 bg-slate-700 hover:bg-slate-600 text-white font-bold py-3 rounded-lg transition disabled:opacity-50"
                >
                  Clear
                </Button>
              </div>

              {state.error && (
                <div className="p-4 bg-red-900/50 border border-red-500 text-red-200 rounded-lg">
                  <p className="font-semibold">Error</p>
                  <p className="text-sm mt-1">{state.error}</p>
                </div>
              )}

              {state.loading && (
                <div className="p-4 bg-blue-900/50 border border-blue-500 text-blue-200 rounded-lg flex items-center gap-3">
                  <div className="animate-spin h-5 w-5 border-2 border-blue-400 border-t-blue-200 rounded-full"></div>
                  <p>Generating your animation...</p>
                </div>
              )}
            </form>
          </Card>

          {/* Video Display Section */}
          <Card className="bg-slate-800 border-purple-500 p-8">
            <h2 className="text-white text-lg font-semibold mb-4">Generated Video</h2>
            
            {state.videoUrl ? (
              <div className="space-y-4">
                <div className="aspect-video bg-slate-900 rounded-lg overflow-hidden border border-purple-400">
                  <video
                    controls
                    autoPlay
                    className="w-full h-full"
                  >
                    <source src={state.videoUrl} type="video/mp4" />
                    Your browser does not support the video tag.
                  </video>
                </div>

                <div className="space-y-2">
                  <p className="text-gray-300 text-sm">
                    <span className="font-semibold">Video ID:</span> {state.videoId}
                  </p>
                  <a
                    href={state.videoUrl}
                    download={`animation_${state.videoId}.mp4`}
                    className="inline-block w-full text-center bg-green-600 hover:bg-green-700 text-white font-bold py-2 rounded-lg transition"
                  >
                    Download Video
                  </a>
                </div>
              </div>
            ) : (
              <div className="aspect-video bg-slate-900 rounded-lg flex items-center justify-center border-2 border-dashed border-purple-400">
                <div className="text-center">
                  <p className="text-gray-400 text-lg">
                    {state.loading ? 'Rendering...' : 'Your video will appear here'}
                  </p>
                  {state.loading && (
                    <div className="mt-4 flex justify-center">
                      <div className="animate-spin h-8 w-8 border-3 border-purple-400 border-t-purple-200 rounded-full"></div>
                    </div>
                  )}
                </div>
              </div>
            )}
          </Card>
        </div>

        {/* Examples Section */}
        <Card className="bg-slate-800 border-purple-500 p-8 mt-8">
          <h3 className="text-white text-lg font-semibold mb-4">Example Prompts</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {[
              'Create a blue circle that fades in',
              'Show a sine wave function on a graph',
              'Visualize the Pythagorean theorem with colored shapes',
              'Animate text that writes itself letter by letter',
            ].map((example, i) => (
              <button
                key={i}
                onClick={() => setState(prev => ({ ...prev, prompt: example }))}
                className="text-left p-3 bg-slate-700 hover:bg-slate-600 text-gray-300 hover:text-white rounded-lg transition border border-purple-400/30 hover:border-purple-400"
              >
                {example}
              </button>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
}
