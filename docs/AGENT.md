# AI Agent Documentation - Manim Video Generator

## Overview

This document describes the AI agent architecture using LangChain and Google Gemini API to generate Manim code from natural language prompts. The agent implements a retry mechanism with self-correction capabilities.

## Architecture

```
User Prompt → Prompt Engineer → LangChain Agent → Gemini API
                                       ↓
                                Generate Code
                                       ↓
                                  Validator
                                       ↓
                          ┌────────────┴────────────┐
                       Valid?                    Invalid
                          │                          │
                    Compile & Render            Extract Error
                          │                          │
                          ↓                     Retry Agent
                     Return Video              (max 3 times)
                                                     │
                                              Enhanced Prompt
                                                     │
                                              Back to Gemini
```

## Core Components

### 1. LangChain Agent Setup

The AI agent is built using LangChain with Google Gemini as the underlying LLM.

```python
# src/services/ai/langchain_agent.py
from langchain.agents import AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate
from langchain.tools import Tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.memory import ConversationBufferMemory
from typing import Dict, List, Optional
from src.core.config import settings

class ManimAgentBuilder:
    """Builds and manages the LangChain agent for Manim code generation."""
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.7,
            max_tokens=4096,
            convert_system_message_to_human=True
        )
        
        # Initialize memory for conversation context
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # Build tools
        self.tools = self._create_tools()
        
        # Create agent
        self.agent = self._create_agent()
    
    def _create_tools(self) -> List[Tool]:
        """Create tools for the agent to use."""
        return [
            Tool(
                name="ManimDocumentation",
                func=self._search_manim_docs,
                description="""Use this to search Manim documentation for specific 
                functions, classes, or concepts. Input should be a search query."""
            ),
            Tool(
                name="CodeValidator",
                func=self._validate_code,
                description="""Use this to validate generated Manim code before 
                returning it. Input should be Python code as a string."""
            ),
            Tool(
                name="ErrorAnalyzer",
                func=self._analyze_error,
                description="""Use this to analyze compilation or validation errors 
                and suggest fixes. Input should be the error message."""
            ),
        ]
    
    def _create_agent(self) -> AgentExecutor:
        """Create the main agent with ReAct prompting."""
        
        system_template = """You are an expert Manim (Mathematical Animation Engine) developer.
Your task is to generate high-quality, working Manim code based on user descriptions.

You have access to the following tools:
{tools}

CRITICAL RULES:
1. ONLY generate code using Manim Community Edition
2. ALL code must be complete, runnable Python
3. Every scene must inherit from Scene and implement construct()
4. Use only well-documented Manim objects and methods
5. Include proper animations (Create, FadeIn, Transform, etc.)
6. Test your logic before finalizing code
7. If validation fails, analyze the error and fix it
8. NEVER use deprecated Manim methods
9. Return ONLY the code, no explanations outside code comments

Use this format:
Thought: Consider what the user wants
Action: [tool name]
Action Input: [input to tool]
Observation: [tool output]
... (repeat Thought/Action/Observation as needed)
Thought: I have generated valid code
Final Answer: [complete Python code]

Previous conversation:
{chat_history}

User request: {input}

{agent_scratchpad}"""

        prompt = PromptTemplate(
            input_variables=["input", "chat_history", "agent_scratchpad", "tools"],
            template=system_template
        )
        
        agent = create_react_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            memory=self.memory,
            verbose=True,
            max_iterations=5,
            handle_parsing_errors=True
        )
    
    def _search_manim_docs(self, query: str) -> str:
        """Search Manim documentation (placeholder for RAG system)."""
        # TODO: Implement RAG with Manim documentation
        # For now, return common patterns
        
        common_docs = {
            "circle": "Circle(radius=1.0, color=WHITE, fill_opacity=0)",
            "square": "Square(side_length=2.0, color=BLUE)",
            "text": "Text('Hello', font_size=48)",
            "create": "self.play(Create(mobject))",
            "fadein": "self.play(FadeIn(mobject))",
            "transform": "self.play(Transform(mobject1, mobject2))",
            "wait": "self.wait(duration=1)",
        }
        
        query_lower = query.lower()
        for key, value in common_docs.items():
            if key in query_lower:
                return f"Documentation: {value}"
        
        return "No specific documentation found. Use standard Manim patterns."
    
    def _validate_code(self, code: str) -> str:
        """Validate code using the code validator."""
        from src.services.validator.code_validator import CodeValidator
        
        validator = CodeValidator()
        is_valid, errors = validator.validate(code)
        
        if is_valid:
            return "Code is valid ✓"
        else:
            return f"Validation errors: {'; '.join(errors)}"
    
    def _analyze_error(self, error: str) -> str:
        """Analyze error and suggest fixes."""
        error_patterns = {
            "NameError": "Import missing or undefined variable. Check imports.",
            "AttributeError": "Method/attribute doesn't exist. Check Manim version.",
            "SyntaxError": "Python syntax error. Check parentheses, colons, indentation.",
            "ImportError": "Import failed. Ensure using 'from manim import *'",
            "TypeError": "Wrong argument type. Check function signature.",
        }
        
        for pattern, suggestion in error_patterns.items():
            if pattern in error:
                return f"Analysis: {suggestion}"
        
        return "Generic error. Review code structure and Manim patterns."
    
    async def generate_code(
        self, 
        prompt: str, 
        context: Optional[Dict] = None
    ) -> str:
        """
        Generate Manim code using the agent.
        
        Args:
            prompt: User's description
            context: Additional context (errors, previous attempts)
            
        Returns:
            Generated Python/Manim code
        """
        # Enhance prompt with context if available
        if context:
            enhanced_prompt = self._enhance_prompt_with_context(prompt, context)
        else:
            enhanced_prompt = prompt
        
        # Run agent
        result = await self.agent.ainvoke({"input": enhanced_prompt})
        
        # Extract code from result
        code = self._extract_code_from_response(result['output'])
        
        return code
    
    def _enhance_prompt_with_context(
        self, 
        prompt: str, 
        context: Dict
    ) -> str:
        """Enhance prompt with error context for retries."""
        enhanced = prompt
        
        if context.get('previous_error'):
            enhanced += f"\n\nPREVIOUS ATTEMPT FAILED with error:\n{context['previous_error']}"
        
        if context.get('previous_code'):
            enhanced += f"\n\nPrevious code that failed:\n```python\n{context['previous_code']}\n```"
        
        enhanced += "\n\nPlease fix the issues and generate corrected code."
        
        return enhanced
    
    def _extract_code_from_response(self, response: str) -> str:
        """Extract Python code from agent response."""
        # Remove markdown code blocks
        if "```python" in response:
            code = response.split("```python")[1].split("```")[0]
        elif "```" in response:
            code = response.split("```")[1].split("```")[0]
        else:
            code = response
        
        return code.strip()
```

### 2. Prompt Engineering System

```python
# src/services/ai/prompt_builder.py
from typing import Dict, List, Optional
from dataclasses import dataclass

@dataclass
class PromptExample:
    """Example prompt-code pair for few-shot learning."""
    description: str
    code: str
    category: str

class PromptEngineer:
    """Builds optimized prompts for Manim code generation."""
    
    def __init__(self):
        self.examples = self._load_examples()
        self.system_instructions = self._load_system_instructions()
    
    def _load_system_instructions(self) -> str:
        """Load base system instructions."""
        return """You are an expert in Manim Community Edition, a Python library for 
creating mathematical animations.

CRITICAL REQUIREMENTS:
1. Output ONLY valid, runnable Python code
2. Use ONLY Manim Community Edition syntax
3. Every animation must have a Scene class with construct() method
4. Import statement must be: from manim import *
5. Include proper animations (Create, FadeIn, Write, Transform, etc.)
6. Code should be self-contained and complete
7. Add comments to explain complex parts
8. Use proper Manim naming conventions
9. Ensure all referenced objects are created before use
10. End animations with self.wait() for proper viewing

NEVER:
- Use deprecated methods (ShowCreation → Create, TextMobject → Text)
- Leave code incomplete
- Add explanatory text outside of code
- Use imports other than manim (unless absolutely necessary)
- Create syntax errors or undefined variables
"""
    
    def _load_examples(self) -> List[PromptExample]:
        """Load few-shot examples for in-context learning."""
        return [
            PromptExample(
                description="Create a blue circle that fades in",
                code="""from manim import *

class SimpleCircle(Scene):
    def construct(self):
        circle = Circle(color=BLUE)
        self.play(FadeIn(circle))
        self.wait()""",
                category="basic"
            ),
            
            PromptExample(
                description="Show a square transforming into a circle",
                code="""from manim import *

class SquareToCircle(Scene):
    def construct(self):
        square = Square(color=RED)
        circle = Circle(color=BLUE)
        
        self.play(Create(square))
        self.wait()
        self.play(Transform(square, circle))
        self.wait()""",
                category="transformation"
            ),
            
            PromptExample(
                description="Display the Pythagorean theorem with text",
                code="""from manim import *

class PythagoreanTheorem(Scene):
    def construct(self):
        theorem = MathTex(r"a^2 + b^2 = c^2")
        theorem.scale(2)
        
        self.play(Write(theorem))
        self.wait(2)""",
                category="math"
            ),
            
            PromptExample(
                description="Animate a sine wave function",
                code="""from manim import *

class SineWave(Scene):
    def construct(self):
        axes = Axes(
            x_range=[0, 10, 1],
            y_range=[-1.5, 1.5, 0.5],
        )
        
        sine_graph = axes.plot(lambda x: np.sin(x), color=BLUE)
        
        self.play(Create(axes))
        self.play(Create(sine_graph), run_time=2)
        self.wait()""",
                category="graph"
            ),
        ]
    
    def build_prompt(
        self, 
        user_description: str,
        context: Optional[Dict] = None,
        include_examples: bool = True
    ) -> str:
        """
        Build a complete prompt for the LLM.
        
        Args:
            user_description: User's request
            context: Error context, previous attempts
            include_examples: Whether to include few-shot examples
            
        Returns:
            Complete engineered prompt
        """
        prompt_parts = [self.system_instructions]
        
        # Add few-shot examples
        if include_examples:
            prompt_parts.append("\nHERE ARE SOME EXAMPLES:\n")
            
            # Select relevant examples based on user description
            relevant_examples = self._select_relevant_examples(user_description)
            
            for i, example in enumerate(relevant_examples, 1):
                prompt_parts.append(f"\nExample {i}:")
                prompt_parts.append(f"Request: {example.description}")
                prompt_parts.append(f"Code:\n{example.code}\n")
        
        # Add error context if this is a retry
        if context and context.get('previous_error'):
            prompt_parts.append("\n⚠️ PREVIOUS ATTEMPT FAILED:")
            prompt_parts.append(f"Error: {context['previous_error']}")
            
            if context.get('previous_code'):
                prompt_parts.append(f"\nFailed code:\n```python\n{context['previous_code']}\n```")
            
            prompt_parts.append("\nPlease fix the errors and generate corrected code.\n")
        
        # Add user's request
        prompt_parts.append(f"\nNOW GENERATE CODE FOR THIS REQUEST:")
        prompt_parts.append(f"{user_description}")
        prompt_parts.append("\nGenerate ONLY the Python code, nothing else:")
        
        return "\n".join(prompt_parts)
    
    def _select_relevant_examples(
        self, 
        user_description: str, 
        max_examples: int = 2
    ) -> List[PromptExample]:
        """Select most relevant examples based on user description."""
        # Simple keyword matching (could be enhanced with embeddings)
        description_lower = user_description.lower()
        
        # Score examples by keyword overlap
        scored_examples = []
        for example in self.examples:
            score = 0
            example_words = set(example.description.lower().split())
            user_words = set(description_lower.split())
            overlap = example_words & user_words
            score = len(overlap)
            scored_examples.append((score, example))
        
        # Sort by score and return top examples
        scored_examples.sort(reverse=True, key=lambda x: x[0])
        return [ex for _, ex in scored_examples[:max_examples]]
```

### 3. Retry Handler with Self-Correction

```python
# src/services/ai/retry_handler.py
from typing import Dict, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@dataclass
class RetryAttempt:
    """Record of a single retry attempt."""
    attempt_number: int
    generated_code: str
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)
    success: bool = False

class RetryHandler:
    """Manages retry logic with progressive prompt enhancement."""
    
    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries
        self.attempts: List[RetryAttempt] = []
    
    async def execute_with_retry(
        self,
        agent,
        prompt: str,
        validator,
        compiler
    ) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Execute code generation with automatic retry on failure.
        
        Args:
            agent: The LangChain agent
            prompt: User's prompt
            validator: Code validator
            compiler: Manim compiler
            
        Returns:
            Tuple of (success, code, error_message)
        """
        context = {}
        
        for attempt_num in range(1, self.max_retries + 1):
            logger.info(f"Generation attempt {attempt_num}/{self.max_retries}")
            
            try:
                # Generate code
                code = await agent.generate_code(prompt, context)
                
                # Validate code
                is_valid, validation_errors = validator.validate(code)
                
                if not is_valid:
                    error_msg = "; ".join(validation_errors)
                    logger.warning(f"Validation failed: {error_msg}")
                    
                    # Record attempt
                    self.attempts.append(RetryAttempt(
                        attempt_number=attempt_num,
                        generated_code=code,
                        error=error_msg,
                        success=False
                    ))
                    
                    # Enhance context for next attempt
                    context = self._build_retry_context(
                        code, 
                        error_msg, 
                        "validation"
                    )
                    continue
                
                # Try to compile
                try:
                    video_path, logs = await compiler.compile(code)
                    
                    # Success!
                    self.attempts.append(RetryAttempt(
                        attempt_number=attempt_num,
                        generated_code=code,
                        success=True
                    ))
                    
                    return True, code, None
                    
                except Exception as e:
                    error_msg = str(e)
                    logger.warning(f"Compilation failed: {error_msg}")
                    
                    # Record attempt
                    self.attempts.append(RetryAttempt(
                        attempt_number=attempt_num,
                        generated_code=code,
                        error=error_msg,
                        success=False
                    ))
                    
                    # Enhance context for next attempt
                    context = self._build_retry_context(
                        code, 
                        error_msg, 
                        "compilation"
                    )
                    continue
                    
            except Exception as e:
                logger.error(f"Unexpected error in attempt {attempt_num}: {e}")
                context = self._build_retry_context(
                    context.get('previous_code', ''),
                    str(e),
                    "generation"
                )
                continue
        
        # All attempts failed
        last_attempt = self.attempts[-1] if self.attempts else None
        error_msg = f"Failed after {self.max_retries} attempts"
        
        if last_attempt:
            error_msg += f": {last_attempt.error}"
        
        return False, None, error_msg
    
    def _build_retry_context(
        self, 
        code: str, 
        error: str, 
        error_type: str
    ) -> Dict:
        """Build enhanced context for retry."""
        context = {
            'previous_code': code,
            'previous_error': error,
            'error_type': error_type,
            'attempt_count': len(self.attempts)
        }
        
        # Add specific guidance based on error type
        if error_type == "validation":
            context['guidance'] = self._get_validation_guidance(error)
        elif error_type == "compilation":
            context['guidance'] = self._get_compilation_guidance(error)
        
        return context
    
    def _get_validation_guidance(self, error: str) -> str:
        """Get specific guidance for validation errors."""
        if "import" in error.lower():
            return "Fix imports: Use 'from manim import *' only"
        elif "scene" in error.lower():
            return "Ensure class inherits from Scene with construct() method"
        elif "dangerous" in error.lower():
            return "Remove any system calls, file operations, or unsafe code"
        else:
            return "Review code structure and fix validation errors"
    
    def _get_compilation_guidance(self, error: str) -> str:
        """Get specific guidance for compilation errors."""
        if "NameError" in error:
            return "Check for undefined variables or missing imports"
        elif "AttributeError" in error:
            return "Check method names - may be using deprecated Manim syntax"
        elif "TypeError" in error:
            return "Check function arguments and types"
        else:
            return "Review Manim syntax and method calls"
    
    def get_attempt_summary(self) -> Dict:
        """Get summary of all attempts."""
        return {
            'total_attempts': len(self.attempts),
            'successful': any(a.success for a in self.attempts),
            'attempts': [
                {
                    'attempt_number': a.attempt_number,
                    'success': a.success,
                    'error': a.error,
                    'timestamp': a.timestamp.isoformat()
                }
                for a in self.attempts
            ]
        }
```

### 4. Advanced Features: RAG for Manim Documentation

```python
# src/services/ai/rag_system.py
from langchain.embeddings import GoogleGenerativeAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List, Dict

class ManimDocRAG:
    """Retrieval Augmented Generation system for Manim documentation."""
    
    def __init__(self):
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=settings.GEMINI_API_KEY
        )
        self.vectorstore = None
        self._initialize_vectorstore()
    
    def _initialize_vectorstore(self):
        """Initialize vector store with Manim documentation."""
        # Load Manim documentation
        docs = self._load_manim_docs()
        
        # Split into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        splits = text_splitter.split_documents(docs)
        
        # Create vector store
        self.vectorstore = FAISS.from_documents(
            documents=splits,
            embedding=self.embeddings
        )
    
    def _load_manim_docs(self) -> List[Document]:
        """Load Manim documentation (placeholder)."""
        # TODO: Implement actual documentation loading
        # Could scrape from manim.community or use pre-processed docs
        
        from langchain.schema import Document
        
        # Example documentation chunks
        docs = [
            Document(
                page_content="Circle: Creates a circular shape. Parameters: radius (float), color (str), fill_opacity (float)",
                metadata={"type": "shape", "category": "basic"}
            ),
            Document(
                page_content="Create: Animation that creates a mobject. Usage: self.play(Create(mobject))",
                metadata={"type": "animation", "category": "basic"}
            ),
            # Add more documentation...
        ]
        
        return docs
    
    def search(self, query: str, k: int = 3) -> List[Dict]:
        """
        Search for relevant documentation.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of relevant documentation chunks
        """
        if not self.vectorstore:
            return []
        
        results = self.vectorstore.similarity_search(query, k=k)
        
        return [
            {
                'content': doc.page_content,
                'metadata': doc.metadata
            }
            for doc in results
        ]
```

### 5. Integration Example

```python
# src/services/video_service.py
from src.services.ai.langchain_agent import ManimAgentBuilder
from src.services.ai.retry_handler import RetryHandler
from src.services.validator.code_validator import CodeValidator
from src.services.manim.compiler import ManimCompiler

class VideoGenerationOrchestrator:
    """Orchestrates the entire video generation pipeline."""
    
    def __init__(self):
        self.agent = ManimAgentBuilder()
        self.validator = CodeValidator()
        self.compiler = ManimCompiler()
    
    async def generate(self, prompt: str) -> Dict:
        """
        Generate video from prompt with full retry logic.
        
        Args:
            prompt: User's description
            
        Returns:
            Result dictionary with video path or error
        """
        retry_handler = RetryHandler(max_retries=3)
        
        success, code, error = await retry_handler.execute_with_retry(
            agent=self.agent,
            prompt=prompt,
            validator=self.validator,
            compiler=self.compiler
        )
        
        if success:
            return {
                'status': 'success',
                'code': code,
                'attempts': retry_handler.get_attempt_summary()
            }
        else:
            return {
                'status': 'failed',
                'error': error,
                'attempts': retry_handler.get_attempt_summary()
            }
```

## Prompt Templates

### Base Template
```
System: You are an expert Manim developer...
[System instructions]

Examples:
[Few-shot examples]

User Request: {prompt}

Generate Python code using Manim...
```

### Retry Template
```
System: [Same instructions]

Previous Attempt Failed:
Error: {error}
Failed Code: {previous_code}

Specific Guidance: {guidance}

User Request: {prompt}

Fix the errors and generate corrected code...
```

## Future Enhancements

1. **Fine-tuning**: Create custom Gemini model fine-tuned on Manim code
2. **Advanced RAG**: Full Manim documentation embedding
3. **Multi-agent System**: Separate agents for different animation types
4. **Reinforcement Learning**: Learn from user ratings
5. **Code Explanation**: Generate natural language explanations
6. **Interactive Refinement**: Chat-based code improvement
7. **Style Transfer**: Learn user's preferred animation styles

## Monitoring & Metrics

Track these metrics:
- Success rate per attempt
- Average attempts before success
- Common error patterns
- Token usage
- Generation time
- User satisfaction ratings

## Testing

```python
# tests/test_agent.py
import pytest
from src.services.ai.langchain_agent import ManimAgentBuilder

@pytest.mark.asyncio
async def test_simple_generation():
    agent = ManimAgentBuilder()
    code = await agent.generate_code("Create a blue circle")
    
    assert "from manim import *" in code
    assert "Circle" in code
    assert "Scene" in code
    assert "construct" in code
```

## Best Practices

1. **Prompt Engineering**: Continuously refine prompts based on results
2. **Error Analysis**: Log all errors for pattern detection
3. **Context Management**: Maintain conversation history
4. **Resource Limits**: Set timeouts and token limits
5. **Graceful Degradation**: Handle API failures gracefully
6. **Caching**: Cache successful prompt-code pairs
7. **Version Control**: Track prompt template versions
