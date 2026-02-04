"""
Custom exceptions for the API.
"""


class ManimVideoGeneratorError(Exception):
    """Base exception for all API errors."""
    pass


class ValidationError(ManimVideoGeneratorError):
    """Raised when code validation fails."""
    pass


class CompilationError(ManimVideoGeneratorError):
    """Raised when Manim compilation fails."""
    pass


class AIGenerationError(ManimVideoGeneratorError):
    """Raised when AI code generation fails."""
    pass
