"""
Code validator for Manim code using AST parsing.
Ensures generated code is safe and follows Manim conventions.
"""
import ast
from typing import Tuple, List


class CodeValidator:
    """
    Validates generated Manim code for safety and correctness.
    Uses AST parsing to ensure code follows Manim conventions
    and doesn't contain dangerous operations.
    """
    
    # Blacklisted imports and functions
    DANGEROUS_IMPORTS = {
        'os', 'sys', 'subprocess', 'eval', 'exec',
        'compile', '__import__', 'open', 'file'
    }
    
    DANGEROUS_FUNCTIONS = {
        'eval', 'exec', 'compile', '__import__',
        'open', 'input', 'raw_input'
    }
    
    REQUIRED_IMPORTS = ['manim']
    
    def validate(self, code: str) -> Tuple[bool, List[str]]:
        """
        Validate Manim code.
        
        Args:
            code: Python code to validate
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check if code is not empty
        if not code or not code.strip():
            errors.append("Code is empty")
            return False, errors
        
        # Parse AST
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            errors.append(f"Syntax error: {str(e)}")
            return False, errors
        
        # Validate imports
        import_errors = self._validate_imports(tree)
        errors.extend(import_errors)
        
        # Check for dangerous code
        security_errors = self._check_security(tree)
        errors.extend(security_errors)
        
        # Validate Manim structure
        structure_errors = self._validate_manim_structure(tree)
        errors.extend(structure_errors)
        
        is_valid = len(errors) == 0
        return is_valid, errors
    
    def _validate_imports(self, tree: ast.AST) -> List[str]:
        """Validate that imports are safe and required imports are present."""
        errors = []
        imports = set()
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name.split('.')[0])
                    if alias.name in self.DANGEROUS_IMPORTS:
                        errors.append(f"Dangerous import detected: {alias.name}")
            
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    base_module = node.module.split('.')[0]
                    imports.add(base_module)
                    if base_module in self.DANGEROUS_IMPORTS:
                        errors.append(f"Dangerous import detected: {node.module}")
        
        # Check for required imports
        if 'manim' not in imports:
            errors.append("Missing required import: from manim import *")
        
        return errors
    
    def _check_security(self, tree: ast.AST) -> List[str]:
        """Check for dangerous function calls."""
        errors = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func_name = None
                
                if isinstance(node.func, ast.Name):
                    func_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    func_name = node.func.attr
                
                if func_name in self.DANGEROUS_FUNCTIONS:
                    errors.append(f"Dangerous function call detected: {func_name}")
        
        return errors
    
    def _validate_manim_structure(self, tree: ast.AST) -> List[str]:
        """Validate that code follows Manim structure requirements."""
        errors = []
        has_scene_class = False
        has_construct_method = False
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Check if class inherits from Scene
                for base in node.bases:
                    if isinstance(base, ast.Name) and 'Scene' in base.id:
                        has_scene_class = True
                        
                        # Check for construct method
                        for item in node.body:
                            if isinstance(item, ast.FunctionDef) and item.name == 'construct':
                                has_construct_method = True
        
        if not has_scene_class:
            errors.append("No Scene class found. Must inherit from Scene.")
        
        if not has_construct_method:
            errors.append("No construct() method found in Scene class.")
        
        return errors
