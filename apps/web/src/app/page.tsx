/**
 * Home page - Landing page with navigation to generator.
 */
'use client';

import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Navigation */}
      <nav className="bg-slate-900/50 backdrop-blur-sm border-b border-purple-500/20 px-8 py-4">
        <div className="max-w-6xl mx-auto flex justify-between items-center">
          <h1 className="text-2xl font-bold text-white">Manim Generator</h1>
          <Link href="/generate">
            <Button className="bg-purple-600 hover:bg-purple-700">
              Create Video
            </Button>
          </Link>
        </div>
      </nav>

      {/* Hero Section */}
      <div className="min-h-[calc(100vh-80px)] flex items-center justify-center px-8">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-6xl font-bold text-white mb-6">
            Create Mathematical Animations with AI
          </h2>
          <p className="text-xl text-gray-300 mb-8">
            Describe what you want to visualize, and our AI will generate stunning Manim animations instantly.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
            <Card className="bg-slate-800/50 border-purple-500/30 p-6">
              <div className="text-4xl mb-4">🤖</div>
              <h3 className="text-white font-bold mb-2">AI-Powered</h3>
              <p className="text-gray-400 text-sm">
                Uses Google Gemini to generate perfect Manim code
              </p>
            </Card>

            <Card className="bg-slate-800/50 border-purple-500/30 p-6">
              <div className="text-4xl mb-4">⚡</div>
              <h3 className="text-white font-bold mb-2">Lightning Fast</h3>
              <p className="text-gray-400 text-sm">
                Get your animation compiled and ready in seconds
              </p>
            </Card>

            <Card className="bg-slate-800/50 border-purple-500/30 p-6">
              <div className="text-4xl mb-4">🎨</div>
              <h3 className="text-white font-bold mb-2">Beautiful Output</h3>
              <p className="text-gray-400 text-sm">
                Professional-quality mathematical visualizations
              </p>
            </Card>
          </div>

          <Link href="/generate">
            <Button className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 text-white text-lg py-6 px-10 rounded-lg">
              Start Creating Now →
            </Button>
          </Link>

          {/* Example prompts */}
          <div className="mt-16">
            <h3 className="text-white text-lg font-semibold mb-6">Example Animations</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {[
                '📐 Visualize the Pythagorean theorem',
                '〰️ Animate a sine wave function',
                '🔄 Circle transforming into a square',
                '📝 Text that writes itself',
              ].map((example, i) => (
                <Card
                  key={i}
                  className="bg-slate-800/30 border-purple-500/20 p-4 text-gray-300 hover:text-white hover:border-purple-500 transition cursor-pointer"
                >
                  {example}
                </Card>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="bg-slate-900/50 border-t border-purple-500/20 px-8 py-8 mt-16">
        <div className="max-w-6xl mx-auto text-center text-gray-400 text-sm">
          <p>Manim Video Generator © 2025. Powered by Manim, LangChain, and Google Gemini.</p>
        </div>
      </footer>
    </div>
  );
}
