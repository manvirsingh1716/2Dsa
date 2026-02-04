"""
API client service layer for frontend communication.
All API calls go through here.
"""
import requests
from typing import Optional, Dict, Any

# Backend API URL
API_BASE_URL = "http://localhost:5000/api/v1"


class APIClient:
    """Client for communicating with backend API."""
    
    def __init__(self, base_url: str = API_BASE_URL):
        """Initialize API client with base URL."""
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json"
        })
    
    def generate_video(self, prompt: str) -> Dict[str, Any]:
        """
        Send a prompt to backend for video generation.
        
        Args:
            prompt: User's animation description
            
        Returns:
            Response containing video ID and URL
            
        Raises:
            Exception: If API call fails
        """
        url = f"{self.base_url}/videos/generate"
        
        response = self.session.post(
            url,
            json={"prompt": prompt}
        )
        
        response.raise_for_status()
        return response.json()
    
    def get_video_download_url(self, video_id: str) -> str:
        """
        Get download URL for a generated video.
        
        Args:
            video_id: ID of the video
            
        Returns:
            Full URL to download the video
        """
        return f"{self.base_url}/videos/{video_id}/download"
    
    def get_video_view_url(self, video_id: str) -> str:
        """
        Get streaming URL for a generated video.
        
        Args:
            video_id: ID of the video
            
        Returns:
            Full URL to stream the video
        """
        return f"{self.base_url}/videos/{video_id}/view"
    
    def health_check(self) -> bool:
        """
        Check if API is healthy.
        
        Returns:
            True if API is healthy, False otherwise
        """
        try:
            url = f"{self.base_url}/health"
            response = self.session.get(url)
            return response.status_code == 200
        except:
            return False


# Create global API client instance
api_client = APIClient()
