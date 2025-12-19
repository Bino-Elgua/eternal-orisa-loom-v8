#!/usr/bin/env python3
"""
work/beat_caller.py — Pluggable Beat Generator
Calls configured LLM (vLLM, OpenAI, Anthropic, Ollama) to generate narrative beats.
"""

import json
from pydantic import BaseModel
from config_manager import ConfigManager
from llm_factory import LLMFactory


class BeatSchema(BaseModel):
    """Beat JSON schema."""
    id: str
    dialogue: str
    prosody_rate: str
    prosody_pitch: str
    camera_move: str
    next_tension: int


def generate_beat(scroll: dict, tension: int, config_path: str = None) -> dict:
    """
    Call configured LLM backend to generate beat JSON.
    Supports: vLLM, OpenAI, Anthropic, Ollama
    
    Returns: parsed beat JSON
    """
    
    # Load config and get active LLM
    config_mgr = ConfigManager(config_path)
    provider_name, provider_config = config_mgr.get_active_llm()
    
    # Create LLM backend
    backend_type = provider_config.get("type")
    backend = LLMFactory.create(backend_type, provider_config)
    
    # Build prompt
    system_prompt = "You are a creative beat generator for an eternal video narrative about Ẹ̀ṣọ̀, a Yoruba trickster god. Respond ONLY with valid JSON, no markdown."
    
    beat_prompt = f"""
Generate a single 5-second beat (one scene action).

Story Context:
- Character: {scroll['character_dna']['name']}
- Setting: {scroll['world_dna']['setting']}
- Current Tension: {tension}
- Unresolved: {', '.join(scroll['story_arc']['unresolved'])}

Respond with ONLY this JSON (no extra text):
{{
    "id": "beat_{tension}_{len(scroll['story_arc']['unresolved'])}",
    "dialogue": "what the character says (keep <20 words, no profanity)",
    "prosody_rate": "+0%",
    "prosody_pitch": "+0%",
    "camera_move": "slow dolly forward",
    "next_tension": {min(tension + 5, 100)}
}}
"""
    
    try:
        # Call LLM backend
        response = backend.call(system_prompt, beat_prompt)
        
        # Parse JSON from response
        beat_data = json.loads(response)
        beat = BeatSchema(**beat_data)
        
        print(f"⚡ Beat generated via {provider_name}: {beat.id}")
        return beat.model_dump()
    
    except json.JSONDecodeError as e:
        raise Exception(f"❌ LLM response not valid JSON: {e}")
    except Exception as e:
        raise Exception(f"❌ Beat generation failed: {e}")


if __name__ == "__main__":
    # Test call
    scroll = {
        "character_dna": {"name": "Ẹ̀ṣọ̀ the Thunder-Bearer"},
        "world_dna": {"setting": "ancient Ọ̀yọ́ crossroads at dusk"},
        "story_arc": {"unresolved": ["stolen crown", "betrayed twin"]}
    }
    beat = generate_beat(scroll, 20)
    print(json.dumps(beat, indent=2, ensure_ascii=False))
