#!/usr/bin/env python3
"""
work/llm_factory.py — Pluggable LLM Backend
Abstracts LLM calls across vLLM, OpenAI, Anthropic, Ollama, etc.
"""

import json
import os
import requests
from abc import ABC, abstractmethod
from typing import Dict, Any


class LLMBackend(ABC):
    """Base class for LLM backends."""
    
    @abstractmethod
    def call(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
        """Call LLM and return response text."""
        pass


class vLLMBackend(LLMBackend):
    """vLLM OpenAI-compatible backend (local Hunyuan, Llama, etc.)."""
    
    def __init__(self, config: dict):
        self.endpoint = config.get("endpoint", "http://localhost:8080")
        self.model = config.get("model", "tencent/Tencent-Hunyuan-Large")
        self.temperature = config.get("temperature", 0.7)
        self.max_tokens = config.get("max_tokens", 512)
        self.timeout = config.get("timeout", 30)
    
    def call(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
        """Call vLLM via OpenAI-compatible API."""
        try:
            response = requests.post(
                f"{self.endpoint}/v1/chat/completions",
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": kwargs.get("temperature", self.temperature),
                    "max_tokens": kwargs.get("max_tokens", self.max_tokens)
                },
                timeout=self.timeout
            )
            
            if response.status_code != 200:
                raise Exception(f"vLLM error: {response.status_code} {response.text}")
            
            data = response.json()
            return data["choices"][0]["message"]["content"]
        
        except requests.exceptions.ConnectionError:
            raise Exception(f"❌ vLLM not running at {self.endpoint}")
        except Exception as e:
            raise Exception(f"❌ vLLM call failed: {e}")


class OpenAIBackend(LLMBackend):
    """OpenAI API backend."""
    
    def __init__(self, config: dict):
        self.api_key = os.environ.get(config.get("api_key_env", "OPENAI_API_KEY"))
        self.model = config.get("model", "gpt-4")
        self.temperature = config.get("temperature", 0.7)
        self.max_tokens = config.get("max_tokens", 512)
        self.timeout = config.get("timeout", 30)
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set")
    
    def call(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
        """Call OpenAI API."""
        try:
            import openai
            
            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=kwargs.get("temperature", self.temperature),
                max_tokens=kwargs.get("max_tokens", self.max_tokens)
            )
            
            return response.choices[0].message.content
        
        except ImportError:
            raise Exception("❌ openai library not installed. Run: pip install openai")
        except Exception as e:
            raise Exception(f"❌ OpenAI API call failed: {e}")


class AnthropicBackend(LLMBackend):
    """Anthropic Claude API backend."""
    
    def __init__(self, config: dict):
        self.api_key = os.environ.get(config.get("api_key_env", "ANTHROPIC_API_KEY"))
        self.model = config.get("model", "claude-3-sonnet-20240229")
        self.temperature = config.get("temperature", 0.7)
        self.max_tokens = config.get("max_tokens", 512)
        
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not set")
    
    def call(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
        """Call Claude API."""
        try:
            from anthropic import Anthropic
            
            client = Anthropic(api_key=self.api_key)
            response = client.messages.create(
                model=self.model,
                max_tokens=kwargs.get("max_tokens", self.max_tokens),
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )
            
            return response.content[0].text
        
        except ImportError:
            raise Exception("❌ anthropic library not installed. Run: pip install anthropic")
        except Exception as e:
            raise Exception(f"❌ Anthropic API call failed: {e}")


class OllamaBackend(LLMBackend):
    """Ollama local model backend."""
    
    def __init__(self, config: dict):
        self.endpoint = config.get("endpoint", "http://localhost:11434")
        self.model = config.get("model", "llama2")
        self.temperature = config.get("temperature", 0.7)
        self.timeout = config.get("timeout", 30)
    
    def call(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
        """Call Ollama API."""
        try:
            # Combine system + user for Ollama
            full_prompt = f"{system_prompt}\n\n{user_prompt}"
            
            response = requests.post(
                f"{self.endpoint}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "temperature": kwargs.get("temperature", self.temperature),
                    "stream": False
                },
                timeout=self.timeout
            )
            
            if response.status_code != 200:
                raise Exception(f"Ollama error: {response.status_code}")
            
            return response.json().get("response", "")
        
        except requests.exceptions.ConnectionError:
            raise Exception(f"❌ Ollama not running at {self.endpoint}")
        except Exception as e:
            raise Exception(f"❌ Ollama call failed: {e}")


class LLMFactory:
    """Factory for creating LLM backends."""
    
    BACKENDS = {
        "vllm": vLLMBackend,
        "openai": OpenAIBackend,
        "anthropic": AnthropicBackend,
        "ollama": OllamaBackend
    }
    
    @staticmethod
    def create(backend_type: str, config: dict) -> LLMBackend:
        """Create LLM backend by type."""
        backend_class = LLMFactory.BACKENDS.get(backend_type)
        
        if not backend_class:
            raise ValueError(f"Unknown backend type: {backend_type}. Available: {list(LLMFactory.BACKENDS.keys())}")
        
        return backend_class(config)


if __name__ == "__main__":
    # Test: vLLM
    config = {
        "endpoint": "http://localhost:8080",
        "model": "tencent/Tencent-Hunyuan-Large",
        "temperature": 0.7,
        "max_tokens": 128
    }
    
    backend = LLMFactory.create("vllm", config)
    
    try:
        response = backend.call(
            "You are a JSON generator.",
            "Generate a beat: {\"id\": \"beat_001\", \"dialogue\": \"hello\"}"
        )
        print("Response:", response)
    except Exception as e:
        print(f"Error: {e}")
