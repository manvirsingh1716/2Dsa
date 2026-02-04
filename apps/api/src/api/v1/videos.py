"""
API routes for video generation.
Handles video generation requests and file downloads.
"""
from flask import Blueprint, request, jsonify, send_file
from src.schemas.video import GenerateVideoRequest, GenerateVideoResponse
from src.services.ai.gemini_service import GeminiService
from src.services.validator.code_validator import CodeValidator
from src.services.manim.compiler import ManimCompiler
from src.utils.exceptions import ManimVideoGeneratorError
import uuid
import os
from pathlib import Path


videos_bp = Blueprint('videos', __name__, url_prefix='/videos')


@videos_bp.route('/generate', methods=['POST'])
def generate_video():
    """
    Generate a video from a natural language prompt.
    
    POST /api/v1/videos/generate
    
    Request body:
        {
            "prompt": "Create a blue circle that transforms into a red square"
        }
    
    Returns:
        {
            "id": "unique-video-id",
            "video_url": "/api/v1/videos/{id}/download",
            "status": "completed",
            "message": "Video generated successfully"
        }
    """
    try:
        # Validate request body
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request body is required"}), 400
        
        video_req = GenerateVideoRequest(**data)
        
        # Generate unique ID for this generation
        video_id = str(uuid.uuid4())[:8]
        
        # Step 1: Generate Manim code from prompt using Gemini
        print(f"[{video_id}] Generating Manim code from prompt: {video_req.prompt}")
        gemini = GeminiService()
        manim_code = gemini.generate_manim_code(video_req.prompt)
        print(f"[{video_id}] Generated code:\n{manim_code}")
        
        # Step 2: Validate the generated code
        print(f"[{video_id}] Validating generated code")
        validator = CodeValidator()
        is_valid, errors = validator.validate(manim_code)
        
        if not is_valid:
            error_msg = "; ".join(errors)
            print(f"[{video_id}] Validation failed: {error_msg}")
            return jsonify({
                "error": "Generated code validation failed",
                "details": error_msg
            }), 400
        
        print(f"[{video_id}] Code validation passed")
        
        # Step 3: Compile and render the video
        print(f"[{video_id}] Compiling Manim code to video")
        compiler = ManimCompiler()
        video_path = compiler.compile(manim_code, filename=f"video_{video_id}")
        print(f"[{video_id}] Video compiled: {video_path}")
        
        # Step 4: Return success response
        return jsonify({
            "id": video_id,
            "video_url": f"/api/v1/videos/{video_id}/download",
            "status": "completed",
            "message": "Video generated successfully"
        }), 201
        
    except ManimVideoGeneratorError as e:
        print(f"Error: {str(e)}")
        return jsonify({
            "error": str(e),
            "type": type(e).__name__
        }), 400
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "details": str(e)
        }), 500


@videos_bp.route('/<video_id>/download', methods=['GET'])
def download_video(video_id: str):
    """
    Download a generated video file.
    
    GET /api/v1/videos/{video_id}/download
    
    Returns:
        Video file (mp4) or error response
    """
    try:
        # Look for video file in media directory
        media_dir = Path(os.getenv("MANIM_OUTPUT_DIR", "./media"))
        
        # Check for exact match
        video_file = media_dir / f"video_{video_id}.mp4"
        
        if not video_file.exists():
            # Check for numbered variants
            for file in media_dir.glob(f"video_{video_id}_*.mp4"):
                video_file = file
                break
        
        if not video_file or not video_file.exists():
            return jsonify({
                "error": "Video not found",
                "video_id": video_id
            }), 404
        
        # Return file for download
        return send_file(
            str(video_file),
            as_attachment=True,
            download_name=f"animation_{video_id}.mp4",
            mimetype="video/mp4"
        )
        
    except Exception as e:
        return jsonify({
            "error": "Failed to download video",
            "details": str(e)
        }), 500


@videos_bp.route('/<video_id>/view', methods=['GET'])
def view_video(video_id: str):
    """
    Stream a video for viewing in browser.
    
    GET /api/v1/videos/{video_id}/view
    
    Returns:
        Video file stream or error response
    """
    try:
        # Look for video file in media directory
        media_dir = Path(os.getenv("MANIM_OUTPUT_DIR", "./media"))
        
        # Check for exact match
        video_file = media_dir / f"video_{video_id}.mp4"
        
        if not video_file or not video_file.exists():
            return jsonify({
                "error": "Video not found",
                "video_id": video_id
            }), 404
        
        # Return file for streaming
        return send_file(
            str(video_file),
            mimetype="video/mp4"
        )
        
    except Exception as e:
        return jsonify({
            "error": "Failed to stream video",
            "details": str(e)
        }), 500
