"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional


class GenerateVideoRequest(BaseModel):
    """Request model for video generation endpoint."""
    
    prompt: str = Field(..., min_length=5, max_length=1000, description="Animation description")
    
    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "Create a blue circle that transforms into a red square"
            }
        }


class GenerateVideoResponse(BaseModel):
    """Response model for successful video generation."""
    
    id: str = Field(..., description="Unique video ID")
    video_url: str = Field(..., description="URL to download generated video")
    status: str = Field(default="completed", description="Generation status")
    message: str = Field(default="Video generated successfully", description="Status message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "abc123",
                "video_url": "/api/v1/videos/abc123/download",
                "status": "completed",
                "message": "Video generated successfully"
            }
        }


class ErrorResponse(BaseModel):
    """Response model for errors."""
    
    error: str = Field(..., description="Error message")
    details: Optional[str] = Field(None, description="Detailed error information")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "Invalid prompt",
                "details": "Prompt must be at least 5 characters"
            }
        }
