#!/usr/bin/env python3
"""
work/beat_caller.py — vLLM Hunyuan-Large Prompt
Calls OpenAI-compatible endpoint to generate beat JSON.
"""

import json
import requests
from pydantic import BaseModel


class BeatSchema(BaseModel):
    """Beat JSON schema (OpenAI-compatible response format)."""
    id: str
    dialogue: str
    prosody_rate: str
    prosody_pitch: str
    camera_move: str
    next_tension: int


def generate_beat(scroll: dict, tension: int) -> dict:
    """
    Call vLLM Hunyuan-Large at localhost:8080
    Returns: parsed beat JSON
    """
    
    beat_prompt = f"""
You are a creative beat generator for an eternal video narrative about Ẹ̀ṣọ̀, a Yoruba trickster god.
Generate a single 5-second beat (one scene action). Respond ONLY with JSON, no markdown.

Story Context:
- Character: {scroll['character_dna']['name']}
- Setting: {scroll['world_dna']['setting']}
- Current Tension: {tension}
- Unresolved: {', '.join(scroll['story_arc']['unresolved'])}

Respond with this JSON structure only:
{{
    "id": "beat_{{timestamp}}",
    "dialogue": "what the character says (keep <20 words, no profanity)",
    "prosody_rate": "+0% or -10% etc (playback speed)",
    "prosody_pitch": "+0% or +15% (voice pitch)",
    "camera_move": "slow dolly forward, static, pan left, etc",
    "next_tension": {min(tension + 5, 100)}
}}
"""
    
    try:
        response = requests.post(
            "http://localhost:8080/v1/chat/completions",
            json={
                "model": "tencent/Tencent-Hunyuan-Large",
                "messages": [
                    {"role": "system", "content": "You are a JSON-generating AI. Respond ONLY with valid JSON."},
                    {"role": "user", "content": beat_prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 512
            },
            timeout=30
        )
        
        if response.status_code != 200:
            raise Exception(f"vLLM error: {response.status_code} {response.text}")
        
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        
        # Parse JSON from response (may have extra whitespace)
        beat_data = json.loads(content)
        beat = BeatSchema(**beat_data)
        
        print(f"⚡ Beat generated: {beat.id}")
        return beat.model_dump()
    
    except requests.exceptions.ConnectionError:
        raise Exception("❌ vLLM not running at localhost:8080. Start with: docker compose up")
    except json.JSONDecodeError as e:
        raise Exception(f"❌ vLLM response not valid JSON: {e}")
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
