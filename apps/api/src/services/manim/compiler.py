"""
Manim compiler service for rendering animations to video.
Handles code execution, error handling, and video file management.
"""
import subprocess
import tempfile
import os
from pathlib import Path
from typing import Optional, Tuple
from src.core.config import settings
from src.utils.exceptions import CompilationError


class ManimCompiler:
    """
    Compiles and renders Manim code to video files.
    
    Executes Manim code in a temporary directory and returns
    the path to the generated video.
    """
    
    def __init__(self):
        """Initialize compiler with output directory configuration."""
        self.output_dir = Path(settings.manim_output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def compile(self, code: str, filename: str = "output") -> str:
        """
        Compile Manim code to a video file.
        
        Args:
            code: Valid Manim Python code
            filename: Base filename for output video (without extension)
            
        Returns:
            Path to generated video file
            
        Raises:
            CompilationError: If compilation or rendering fails
        """
        try:
            # Create temporary directory for compilation
            with tempfile.TemporaryDirectory() as tmpdir:
                # Write code to temporary file
                code_file = Path(tmpdir) / "animation.py"
                code_file.write_text(code)
                
                # Run manim command
                output_file = self._run_manim(code_file, tmpdir)
                
                # Copy output to persistent media directory
                final_path = self._move_to_media_dir(output_file, filename)
                
                return str(final_path)
                
        except Exception as e:
            raise CompilationError(f"Manim compilation failed: {str(e)}")
    
    def _run_manim(self, code_file: Path, tmpdir: str) -> Path:
        """
        Execute manim command to render the animation.
        
        Args:
            code_file: Path to Python file containing Manim code
            tmpdir: Temporary directory for output
            
        Returns:
            Path to generated video file
        """
        try:
            # Extract class name from code (assumes first Scene class)
            scene_class = self._extract_scene_class(code_file.read_text())
            
            # Run manim with low quality for faster testing
            cmd = [
                "manim",
                "-ql",  # Low quality for speed
                "-o", "output",  # Output filename
                str(code_file),
                scene_class
            ]
            
            # Execute manim
            result = subprocess.run(
                cmd,
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=120  # 2-minute timeout
            )
            
            if result.returncode != 0:
                error_msg = result.stderr or result.stdout
                raise CompilationError(f"Manim failed: {error_msg}")
            
            # Find generated video file
            video_file = self._find_video_file(Path(tmpdir))
            
            if not video_file or not video_file.exists():
                raise CompilationError("No video file was generated")
            
            return video_file
            
        except subprocess.TimeoutExpired:
            raise CompilationError("Manim compilation timed out (exceeded 120 seconds)")
        except Exception as e:
            raise CompilationError(f"Failed to run manim: {str(e)}")
    
    def _extract_scene_class(self, code: str) -> str:
        """
        Extract the first Scene class name from code.
        
        Args:
            code: Python code to analyze
            
        Returns:
            Scene class name
        """
        import ast
        
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    for base in node.bases:
                        if isinstance(base, ast.Name) and 'Scene' in base.id:
                            return node.name
        except:
            pass
        
        # Default fallback
        raise CompilationError("Could not find Scene class in code")
    
    def _find_video_file(self, directory: Path) -> Optional[Path]:
        """
        Find generated video file in manim output directory.
        
        Args:
            directory: Directory to search
            
        Returns:
            Path to video file or None
        """
        # Manim typically creates videos in media/videos subdirectory
        video_dir = directory / "media" / "videos" / "1080p30"
        
        if video_dir.exists():
            for mp4_file in video_dir.glob("*.mp4"):
                return mp4_file
        
        # Also check directly for any mp4
        for mp4_file in directory.rglob("*.mp4"):
            return mp4_file
        
        return None
    
    def _move_to_media_dir(self, src_file: Path, filename: str) -> Path:
        """
        Move generated video to persistent media directory.
        
        Args:
            src_file: Source video file path
            filename: Desired filename without extension
            
        Returns:
            Path to file in media directory
        """
        # Create unique filename
        dst_file = self.output_dir / f"{filename}.mp4"
        
        # Handle conflicts
        counter = 1
        base_path = self.output_dir / filename
        while dst_file.exists():
            dst_file = Path(f"{base_path}_{counter}.mp4")
            counter += 1
        
        # Copy file
        with open(src_file, 'rb') as src:
            with open(dst_file, 'wb') as dst:
                dst.write(src.read())
        
        return dst_file
