"""
Gemini API integration service for generating Manim code from prompts.
Uses Google Generative AI (Gemini) to convert natural language to Python code.
"""
from typing import Optional
import google.generativeai as genai
from src.core.config import settings
from src.utils.exceptions import AIGenerationError


class GeminiService:
    """
    Service for interacting with Google Gemini API to generate Manim code.
    
    This service handles the LLM communication, prompt engineering,
    and code extraction from Gemini responses.
    """
    
    def __init__(self):
        """Initialize Gemini API client with configuration."""
        if not settings.gemini_api_key:
            raise AIGenerationError("GEMINI_API_KEY not set in environment variables")
        
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-pro')
    
    def generate_manim_code(self, user_prompt: str, retry_count: int = 0) -> str:
        """
        Generate Manim code from a user prompt using Gemini API.
        
        Args:
            user_prompt: User's description of desired animation
            retry_count: Number of retry attempts (for enhanced prompts)
            
        Returns:
            Generated Python/Manim code
            
        Raises:
            AIGenerationError: If code generation fails
        """
        try:
            # Build the system prompt
            system_prompt = self._build_system_prompt(retry_count)
            
            # Combine system prompt with user prompt
            full_prompt = f"{system_prompt}\n\nUser Request: {user_prompt}"
            
            # Call Gemini API
            response = self.model.generate_content(full_prompt)
            
            # Extract and clean code from response
            code = self._extract_code(response.text)
            
            if not code:
                raise AIGenerationError("Failed to extract code from Gemini response")
            
            return code
            
        except Exception as e:
            raise AIGenerationError(f"Failed to generate code: {str(e)}")
    
    def _build_system_prompt(self, retry_count: int = 0) -> str:
        """
        Build the system prompt for Gemini.
        
        Args:
            retry_count: Number of retries (to provide guidance on retries)
            
        Returns:
            System prompt string
        """
        base_prompt = """You are an expert in Manim Community Edition, a Python library for creating mathematical animations.

CRITICAL REQUIREMENTS:
1. Output ONLY valid, runnable Python code - no explanations outside the code
2. Use ONLY Manim Community Edition imports: from manim import *
3. Create a class that inherits from Scene
4. Implement the construct() method where animations go
5. Use proper Manim objects: Circle, Square, Text, MathTex, Axes, etc.
6. Include animations: Create, FadeIn, Write, Transform, etc.
7. End with self.wait() for proper viewing
8. Code must be complete and executable
9. Do not use deprecated methods (use Create instead of ShowCreation)
10. Add helpful comments to explain complex animations

EXAMPLE STRUCTURE:
```python
from manim import *

class MyAnimation(Scene):
    def construct(self):
        # Create objects
        circle = Circle(color=BLUE)
        
        # Animate
        self.play(Create(circle))
        self.wait(1)
```

Return ONLY the Python code, no markdown blocks."""
        
        if retry_count > 0:
            base_prompt += f"\n\nNote: This is retry attempt {retry_count}. Please ensure the code is correct and complete."
        
        return base_prompt
    
    def _extract_code(self, response_text: str) -> str:
        """
        Extract Python code from Gemini's response.
        Handles markdown code blocks and plain text.
        
        Args:
            response_text: Raw response from Gemini
            
        Returns:
            Extracted Python code
        """
        # Remove markdown code blocks if present
        if "```python" in response_text:
            code = response_text.split("```python")[1].split("```")[0]
        elif "```" in response_text:
            code = response_text.split("```")[1].split("```")[0]
        else:
            code = response_text
        
        return code.strip()
