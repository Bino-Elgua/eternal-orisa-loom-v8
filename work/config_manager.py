#!/usr/bin/env python3
"""
work/config_manager.py — Pluggable LLM & TTS Provider Configuration
Manages settings for multiple LLM and voice synthesis backends.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional


class ProviderConfig:
    """Base provider configuration."""
    
    def __init__(self, name: str, provider_type: str, **kwargs):
        self.name = name
        self.provider_type = provider_type  # "llm" or "tts"
        self.config = kwargs
    
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": self.provider_type,
            **self.config
        }


class ConfigManager:
    """Load, manage, and validate LLM + TTS provider settings."""
    
    DEFAULT_CONFIG = {
        "active_llm": "hunyuan-large",
        "active_tts": "azure-neural",
        
        "llm_providers": {
            "hunyuan-large": {
                "type": "vllm",
                "endpoint": "http://localhost:8080",
                "model": "tencent/Tencent-Hunyuan-Large",
                "temperature": 0.7,
                "max_tokens": 512,
                "timeout": 30
            },
            "openai": {
                "type": "openai",
                "endpoint": "https://api.openai.com/v1",
                "model": "gpt-4",
                "api_key_env": "OPENAI_API_KEY",
                "temperature": 0.7,
                "max_tokens": 512,
                "timeout": 30
            },
            "anthropic": {
                "type": "anthropic",
                "endpoint": None,
                "model": "claude-3-sonnet",
                "api_key_env": "ANTHROPIC_API_KEY",
                "temperature": 0.7,
                "max_tokens": 512,
                "timeout": 30
            },
            "llama-local": {
                "type": "ollama",
                "endpoint": "http://localhost:11434",
                "model": "llama2",
                "temperature": 0.7,
                "max_tokens": 512,
                "timeout": 30
            }
        },
        
        "tts_providers": {
            "azure-neural": {
                "type": "azure",
                "voice": "en-US-ArthurNeural",
                "api_key_env": "SPEECH_KEY",
                "region_env": "SPEECH_REGION",
                "region_default": "eastus2",
                "price_per_million_chars": 16.0
            },
            "google-wavenet": {
                "type": "google",
                "voice": "en-US-Neural2-A",
                "api_key_env": "GOOGLE_CLOUD_API_KEY",
                "project_id_env": "GOOGLE_CLOUD_PROJECT",
                "price_per_million_chars": 16.0
            },
            "elevenlabs": {
                "type": "elevenlabs",
                "voice_id": "21m00Tcm4TlvDq8ikWAM",  # Rachel
                "api_key_env": "ELEVENLABS_API_KEY",
                "price_per_million_chars": 30.0  # Approximate
            },
            "openai-tts": {
                "type": "openai",
                "model": "tts-1",
                "voice": "alloy",
                "api_key_env": "OPENAI_API_KEY",
                "price_per_million_chars": 30.0  # Approximate
            }
        }
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize config manager. Use default or load from path."""
        self.config_path = config_path or "/data/loom_config.json"
        self.config = self._load_config()
    
    def _load_config(self) -> dict:
        """Load config from file or use defaults."""
        if Path(self.config_path).exists():
            try:
                with open(self.config_path, "r") as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Failed to load {self.config_path}: {e}. Using defaults.")
        
        return self.DEFAULT_CONFIG.copy()
    
    def save_config(self) -> None:
        """Persist config to disk."""
        os.makedirs(Path(self.config_path).parent, exist_ok=True)
        with open(self.config_path, "w") as f:
            json.dump(self.config, f, indent=2)
        print(f"✓ Config saved to {self.config_path}")
    
    def get_active_llm(self) -> tuple[str, dict]:
        """Return (provider_name, provider_config)."""
        provider_name = self.config.get("active_llm")
        provider_config = self.config["llm_providers"].get(provider_name)
        
        if not provider_config:
            raise ValueError(f"Active LLM '{provider_name}' not found in config")
        
        return provider_name, provider_config
    
    def get_active_tts(self) -> tuple[str, dict]:
        """Return (provider_name, provider_config)."""
        provider_name = self.config.get("active_tts")
        provider_config = self.config["tts_providers"].get(provider_name)
        
        if not provider_config:
            raise ValueError(f"Active TTS '{provider_name}' not found in config")
        
        return provider_name, provider_config
    
    def set_active_llm(self, provider_name: str) -> None:
        """Switch active LLM provider."""
        if provider_name not in self.config["llm_providers"]:
            raise ValueError(f"LLM provider '{provider_name}' not found")
        self.config["active_llm"] = provider_name
        self.save_config()
        print(f"✓ Active LLM set to: {provider_name}")
    
    def set_active_tts(self, provider_name: str) -> None:
        """Switch active TTS provider."""
        if provider_name not in self.config["tts_providers"]:
            raise ValueError(f"TTS provider '{provider_name}' not found")
        self.config["active_tts"] = provider_name
        self.save_config()
        print(f"✓ Active TTS set to: {provider_name}")
    
    def list_llm_providers(self) -> List[str]:
        """List all available LLM providers."""
        return list(self.config["llm_providers"].keys())
    
    def list_tts_providers(self) -> List[str]:
        """List all available TTS providers."""
        return list(self.config["tts_providers"].keys())
    
    def add_llm_provider(self, name: str, provider_type: str, **config) -> None:
        """Add a new LLM provider to config."""
        self.config["llm_providers"][name] = {
            "type": provider_type,
            **config
        }
        self.save_config()
        print(f"✓ Added LLM provider: {name}")
    
    def add_tts_provider(self, name: str, provider_type: str, **config) -> None:
        """Add a new TTS provider to config."""
        self.config["tts_providers"][name] = {
            "type": provider_type,
            **config
        }
        self.save_config()
        print(f"✓ Added TTS provider: {name}")
    
    def update_llm_config(self, provider_name: str, **updates) -> None:
        """Update specific settings for an LLM provider."""
        if provider_name not in self.config["llm_providers"]:
            raise ValueError(f"LLM provider '{provider_name}' not found")
        self.config["llm_providers"][provider_name].update(updates)
        self.save_config()
        print(f"✓ Updated LLM provider: {provider_name}")
    
    def update_tts_config(self, provider_name: str, **updates) -> None:
        """Update specific settings for a TTS provider."""
        if provider_name not in self.config["tts_providers"]:
            raise ValueError(f"TTS provider '{provider_name}' not found")
        self.config["tts_providers"][provider_name].update(updates)
        self.save_config()
        print(f"✓ Updated TTS provider: {provider_name}")
    
    def print_summary(self) -> None:
        """Print current configuration."""
        print("\n=== Eternal Loom Configuration ===\n")
        
        print("📝 Active Providers:")
        active_llm, _ = self.get_active_llm()
        active_tts, _ = self.get_active_tts()
        print(f"  LLM: {active_llm}")
        print(f"  TTS: {active_tts}")
        
        print("\n🧠 LLM Providers:")
        for name in self.list_llm_providers():
            marker = "✓" if name == active_llm else " "
            print(f"  [{marker}] {name}")
        
        print("\n🔊 TTS Providers:")
        for name in self.list_tts_providers():
            marker = "✓" if name == active_tts else " "
            print(f"  [{marker}] {name}")
        
        print(f"\n📂 Config file: {self.config_path}\n")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Eternal Loom Configuration Manager")
    parser.add_argument("--show", action="store_true", help="Show current config")
    parser.add_argument("--set-llm", type=str, help="Set active LLM provider")
    parser.add_argument("--set-tts", type=str, help="Set active TTS provider")
    parser.add_argument("--list-llm", action="store_true", help="List LLM providers")
    parser.add_argument("--list-tts", action="store_true", help="List TTS providers")
    parser.add_argument("--init", action="store_true", help="Initialize default config")
    parser.add_argument("--config", type=str, help="Config file path")
    
    args = parser.parse_args()
    
    config = ConfigManager(args.config)
    
    if args.show:
        config.print_summary()
    elif args.set_llm:
        config.set_active_llm(args.set_llm)
        config.print_summary()
    elif args.set_tts:
        config.set_active_tts(args.set_tts)
        config.print_summary()
    elif args.list_llm:
        print("Available LLM providers:")
        for name in config.list_llm_providers():
            print(f"  - {name}")
    elif args.list_tts:
        print("Available TTS providers:")
        for name in config.list_tts_providers():
            print(f"  - {name}")
    elif args.init:
        config.save_config()
        config.print_summary()
    else:
        config.print_summary()
