"""
Main Flask application entry point.
Sets up routes, middleware, and error handlers.
"""
from flask import Flask, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
from src.core.config import settings
from src.api.v1.videos import videos_bp
from src.utils.exceptions import ManimVideoGeneratorError
import uuid
import os

# Load environment variables
load_dotenv()


def create_app():
    """
    Create and configure the Flask application.
    
    Returns:
        Configured Flask app instance
    """
    app = Flask(__name__)
    
    # Configuration
    app.config['DEBUG'] = settings.debug
    app.config['ENV'] = settings.flask_env
    app.config['JSON_SORT_KEYS'] = False
    
    # CORS
    allowed_origins = [origin.strip() for origin in settings.allowed_origins.split(',')]
    CORS(app, resources={
        r"/api/*": {
            "origins": allowed_origins,
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # Register blueprints
    app.register_blueprint(videos_bp, url_prefix="/api/v1")
    
    # Health check endpoint
    @app.get("/api/v1/health")
    def health():
        """Health check endpoint."""
        return jsonify({
            "status": "healthy",
            "app": settings.app_name,
            "version": "0.1.0"
        }), 200
    
    # Error handlers
    @app.errorhandler(ManimVideoGeneratorError)
    def handle_manim_error(error):
        """Handle custom application errors."""
        return jsonify({
            "error": str(error),
            "type": type(error).__name__
        }), 400
    
    @app.errorhandler(400)
    def handle_bad_request(error):
        """Handle bad requests."""
        return jsonify({
            "error": "Bad request",
            "details": str(error)
        }), 400
    
    @app.errorhandler(404)
    def handle_not_found(error):
        """Handle 404 errors."""
        return jsonify({
            "error": "Not found",
            "details": str(error)
        }), 404
    
    @app.errorhandler(500)
    def handle_internal_error(error):
        """Handle internal server errors."""
        return jsonify({
            "error": "Internal server error",
            "details": str(error)
        }), 500
    
    return app


# Create app instance
app = create_app()

if __name__ == "__main__":
    app.run(debug=settings.debug, host="0.0.0.0", port=5000)