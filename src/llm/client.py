"""
LLM Client Wrapper - Unified interface for OpenAI and Anthropic models.
Includes retry logic, structured output, and error handling.
"""

import os
import json
import time
from typing import Dict, Any, Optional, List, Literal
from loguru import logger
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class LLMClient:
    """Unified client for interacting with LLMs (OpenAI, Anthropic, or Gemini)."""

    def __init__(
        self,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        max_retries: int = 3,
        timeout: int = 30
    ):
        """
        Initialize LLM client.

        Args:
            provider: 'openai', 'anthropic', or 'gemini' (defaults to env var LLM_PROVIDER)
            model: Model name (defaults to env var LLM_MODEL)
            max_retries: Maximum retry attempts
            timeout: Request timeout in seconds
        """
        self.provider = provider or os.getenv("LLM_PROVIDER", "openai")
        self.model = model or os.getenv("LLM_MODEL", "gpt-4o")
        self.max_retries = max_retries
        self.timeout = timeout

        # Validate and map Gemini model names
        original_model = self.model
        if self.provider == "gemini":
            self.model = self._validate_gemini_model(self.model)
            if original_model != self.model:
                logger.info(
                    f"Gemini model '{original_model}' was mapped to '{self.model}' during initialization."
                )

        # Initialize appropriate client
        if self.provider == "openai":
            self._init_openai()
        elif self.provider == "anthropic":
            self._init_anthropic()
        elif self.provider == "gemini":
            self._init_gemini()
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}. Use 'openai', 'anthropic', or 'gemini'")

        logger.info(f"LLM Client initialized: {self.provider} / {self.model}")

    def _init_openai(self):
        """Initialize OpenAI client."""
        try:
            from openai import OpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in environment")
            self.client = OpenAI(api_key=api_key, timeout=self.timeout)
            logger.debug("OpenAI client initialized")
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")

    def _init_anthropic(self):
        """Initialize Anthropic client."""
        try:
            from anthropic import Anthropic
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY not found in environment")
            self.client = Anthropic(api_key=api_key, timeout=self.timeout)
            logger.debug("Anthropic client initialized")
        except ImportError:
            raise ImportError("anthropic package not installed. Run: pip install anthropic")

    def _validate_gemini_model(self, model_name: str) -> str:
        """
        Validate and map Gemini model names to correct format.

        Args:
            model_name: Model name from config

        Returns:
            Validated model name

        Raises:
            ValueError: If model name is invalid
        """
        # Gemini model names - organized by tier availability
        valid_models = {
            # FREE TIER MODELS (Available without paid plan)
            "gemini-1.5-pro": "gemini-1.5-pro",  # Free tier: 50 requests/day
            "gemini-1.5-pro-001": "gemini-1.5-pro-001",  # Versioned
            "gemini-1.5-pro-002": "gemini-1.5-pro-002",  # Versioned (latest stable)
            "gemini-1.5-flash": "gemini-1.5-flash",  # Free tier: 15 req/min, 1M tokens/day
            "gemini-1.5-flash-001": "gemini-1.5-flash-001",  # Versioned
            "gemini-1.5-flash-002": "gemini-1.5-flash-002",  # Versioned (latest stable)
            "gemini-2.0-flash-exp": "gemini-2.0-flash-exp",  # Experimental, free during preview

            # PAID TIER MODELS (Require paid plan - NOT available on free tier)
            "gemini-2.0-flash": "gemini-2.0-flash",  # Paid tier stable version
            "gemini-3-pro-preview": "gemini-3-pro-preview",
            "gemini-3-flash-preview": "gemini-3-flash-preview",
            "gemini-2.5-pro": "gemini-2.5-pro",
            "gemini-2.5-flash": "gemini-2.5-flash",
            "gemini-2.5-flash-lite": "gemini-2.5-flash-lite",

            # Aliases - Map to versioned models for better stability
            "gemini-3-flash": "gemini-1.5-flash-002",  # Map to latest stable versioned model
            "gemini-3-pro": "gemini-1.5-pro-002",  # Map to latest stable versioned model
            "gemini-pro": "gemini-1.5-pro-002",  # Map to latest stable versioned model
            "gemini-flash": "gemini-1.5-flash-002",  # Map to latest stable versioned model
        }

        # Check if model is valid or can be mapped
        if model_name in valid_models:
            mapped_model = valid_models[model_name]
            if mapped_model != model_name:
                logger.info(
                    f"Gemini model alias '{model_name}' mapped to '{mapped_model}'"
                )
            return mapped_model
        else:
            # Allow any model name that starts with "gemini-" to pass through
            # This supports new models or versioned names not in our list
            if model_name.startswith("gemini-"):
                logger.info(
                    f"Using Gemini model '{model_name}' (not in validation list, passing through)"
                )
                return model_name

            # Default to stable versioned model if unknown
            logger.warning(
                f"Unknown model '{model_name}'. "
                f"Using default model 'gemini-1.5-flash-002'. "
                f"Recommended models: gemini-1.5-pro-002, gemini-1.5-flash-002, gemini-2.0-flash"
            )
            return "gemini-1.5-flash-002"  # Default to latest stable versioned model
    
    def _init_gemini(self):
        """Initialize Google Gemini client."""
        try:
            from google import genai
            from google.genai import types
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise ValueError("GOOGLE_API_KEY not found in environment")
            # Initialize with v1 API (stable) - required for paid tier models
            self.genai_client = genai.Client(
                api_key=api_key,
                http_options=types.HttpOptions(api_version='v1')
            )
            self.client = self.model  # Store model name for later use
            logger.debug(f"Gemini client initialized with model: {self.model}")
        except ImportError:
            raise ImportError("google-genai package not installed. Run: pip install google-genai")

    def chat(
        self,
        messages: List[Dict[str, str]],
        response_format: Optional[Literal["json", "text"]] = "text",
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> str:
        """
        Send chat completion request.

        Args:
            messages: List of message dicts with 'role' and 'content'
            response_format: 'json' for JSON mode, 'text' for regular text
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate

        Returns:
            Model response as string

        Raises:
            RuntimeError: If all retries fail
        """
        for attempt in range(self.max_retries):
            try:
                if self.provider == "openai":
                    response = self._chat_openai(
                        messages, response_format, temperature, max_tokens
                    )
                elif self.provider == "anthropic":
                    response = self._chat_anthropic(
                        messages, response_format, temperature, max_tokens
                    )
                else:  # gemini
                    response = self._chat_gemini(
                        messages, response_format, temperature, max_tokens
                    )

                logger.debug(
                    f"LLM response received (attempt {attempt + 1}): "
                    f"{len(response)} chars"
                )
                return response

            except Exception as e:
                error_msg = str(e)
                # Provide helpful error message for Gemini 404 errors
                if self.provider == "gemini" and "404" in error_msg and "not found" in error_msg.lower():
                    logger.error(
                        f"Gemini model '{self.model}' not found. "
                        f"Free tier models: gemini-1.5-pro, gemini-1.5-flash, gemini-2.0-flash-exp. "
                        f"Please update LLM_MODEL in your .env file."
                    )
                    raise ValueError(
                        f"Invalid Gemini model: '{self.model}'. "
                        f"Free tier models: gemini-1.5-pro, gemini-1.5-flash, gemini-2.0-flash-exp. "
                        f"Update LLM_MODEL in your .env file."
                    ) from e
                
                # Handle quota/rate limit errors (429)
                if self.provider == "gemini" and "429" in error_msg and "RESOURCE_EXHAUSTED" in error_msg:
                    if "free_tier" in error_msg.lower() and "limit: 0" in error_msg:
                        logger.error(
                            f"❌ Model '{self.model}' is NOT available on the FREE tier. "
                            f"It requires a paid plan.\n\n"
                            f"💡 Solution: Switch to a free-tier model in your .env file:\n"
                            f"   LLM_MODEL=gemini-1.5-flash  (fastest, recommended)\n"
                            f"   OR\n"
                            f"   LLM_MODEL=gemini-1.5-pro    (best quality)\n\n"
                            f"Free tier models: gemini-1.5-pro, gemini-1.5-flash, gemini-2.0-flash-exp"
                        )
                        raise ValueError(
                            f"Model '{self.model}' requires a paid plan. "
                            f"Use a free-tier model: gemini-1.5-flash or gemini-1.5-pro"
                        ) from e
                    else:
                        # Rate limit exceeded but model is available
                        retry_after = None
                        if "retry in" in error_msg.lower():
                            import re
                            match = re.search(r'retry in ([\d.]+)s', error_msg.lower())
                            if match:
                                retry_after = float(match.group(1))
                        
                        logger.warning(
                            f"⚠️  Rate limit exceeded for '{self.model}'. "
                            f"{f'Retry after {retry_after:.0f} seconds.' if retry_after else 'Please wait and try again.'}"
                        )
                        # Don't retry immediately for rate limits - let user know
                        if attempt == self.max_retries - 1:
                            raise RuntimeError(
                                f"Rate limit exceeded. "
                                f"{f'Please retry after {retry_after:.0f} seconds.' if retry_after else 'Please wait and try again later.'}"
                            ) from e
                
                logger.warning(
                    f"LLM request failed (attempt {attempt + 1}/{self.max_retries}): {e}"
                )
                if attempt < self.max_retries - 1:
                    # Exponential backoff
                    sleep_time = 2 ** attempt
                    logger.debug(f"Retrying in {sleep_time}s...")
                    time.sleep(sleep_time)
                else:
                    logger.error("All LLM retry attempts exhausted")
                    raise RuntimeError(f"LLM request failed after {self.max_retries} attempts") from e

    def _chat_openai(
        self,
        messages: List[Dict[str, str]],
        response_format: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """OpenAI-specific chat completion."""
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        # Add JSON mode if requested
        if response_format == "json":
            kwargs["response_format"] = {"type": "json_object"}

        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content

    def _chat_anthropic(
        self,
        messages: List[Dict[str, str]],
        response_format: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Anthropic-specific chat completion."""
        # Convert messages format (Anthropic uses system/user/assistant)
        system_message = None
        claude_messages = []

        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                claude_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

        kwargs = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": claude_messages
        }

        if system_message:
            kwargs["system"] = system_message

        # For JSON mode, add instruction to system message
        if response_format == "json":
            json_instruction = "\n\nIMPORTANT: Respond with valid JSON only."
            if kwargs.get("system"):
                kwargs["system"] += json_instruction
            else:
                kwargs["system"] = json_instruction.strip()

        response = self.client.messages.create(**kwargs)
        return response.content[0].text

    def _chat_gemini(
        self,
        messages: List[Dict[str, str]],
        response_format: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Google Gemini-specific chat completion."""
        from google.genai import types

        # Runtime validation: ensure model name is valid before making API call
        # This catches cases where singleton was created before validation fix
        validated_model = self._validate_gemini_model(self.model)
        if validated_model != self.model:
            logger.warning(
                f"Runtime model validation: '{self.model}' mapped to '{validated_model}'. "
                f"Consider restarting the application to use the correct model name."
            )
            self.model = validated_model
            self.client = validated_model  # Update stored model name

        # Convert messages to Gemini format
        # v1 API doesn't support system_instruction, so combine system + user messages
        system_message = None
        user_messages = []

        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            elif msg["role"] == "user":
                user_messages.append(msg["content"])
            elif msg["role"] == "assistant":
                # Skip assistant messages in simple conversion
                # (full conversation history not supported in this simple format)
                pass

        # Add JSON mode instruction if needed
        if response_format == "json":
            json_instruction = "\n\nIMPORTANT: Respond with valid JSON only. Do not include any other text."
            if system_message:
                system_message += json_instruction
            else:
                system_message = json_instruction.strip()

        # Combine system message and user messages (v1 API pattern)
        if system_message and user_messages:
            full_prompt = f"{system_message}\n\n{user_messages[-1]}"  # Use last user message
        elif user_messages:
            full_prompt = user_messages[-1]
        else:
            full_prompt = system_message or ""

        # Configure generation parameters (no system_instruction for v1 API)
        config = types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

        # Generate response using validated model name
        response = self.genai_client.models.generate_content(
            model=self.model,  # Use validated model name
            contents=full_prompt,  # Pass combined prompt as string
            config=config
        )

        return response.text

    def extract_json(self, response: str) -> Dict[str, Any]:
        """
        Parse JSON from LLM response.

        Args:
            response: LLM response string

        Returns:
            Parsed JSON dict

        Raises:
            ValueError: If response is not valid JSON
        """
        try:
            # Try direct parse first
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code blocks
            if "```json" in response:
                start = response.find("```json") + 7
                end = response.find("```", start)
                json_str = response[start:end].strip()
                return json.loads(json_str)
            elif "```" in response:
                start = response.find("```") + 3
                end = response.find("```", start)
                json_str = response[start:end].strip()
                return json.loads(json_str)
            else:
                raise ValueError(f"Response is not valid JSON: {response[:200]}...")


# Singleton instance
_llm_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """
    Get singleton LLM client instance.

    Returns:
        LLMClient instance
    """
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client


def reset_llm_client():
    """
    Reset the singleton LLM client instance.
    Useful when configuration changes or to force re-initialization.
    """
    global _llm_client
    _llm_client = None
    logger.info("LLM client singleton reset")


# For testing
if __name__ == "__main__":
    import sys

    print("Testing LLM Client...")
    print(f"Provider: {os.getenv('LLM_PROVIDER', 'openai')}")
    print(f"Model: {os.getenv('LLM_MODEL', 'gpt-4o')}")

    try:
        client = get_llm_client()

        # Simple test
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say 'Hello, World!' in exactly those words."}
        ]

        response = client.chat(messages)
        print(f"\nResponse: {response}")

        # JSON test
        json_messages = [
            {"role": "system", "content": "You are a JSON generator."},
            {"role": "user", "content": "Generate a JSON object with fields: name (string) and age (number)."}
        ]

        json_response = client.chat(json_messages, response_format="json")
        print(f"\nJSON Response: {json_response}")

        parsed = client.extract_json(json_response)
        print(f"Parsed: {parsed}")

        print("\n✓ LLM Client test successful!")
        sys.exit(0)

    except Exception as e:
        print(f"\n✗ LLM Client test failed: {e}")
        sys.exit(1)
