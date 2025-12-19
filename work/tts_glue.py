#!/usr/bin/env python3
"""
work/tts_glue.py — Pluggable TTS Backend
Converts beat dialogue to audio using configured provider (Azure, Google, ElevenLabs, OpenAI).
Logs char count for cost tracking.
"""

import json
import subprocess
from config_manager import ConfigManager
from tts_factory import TTSFactory


def synthesize_speech(beat: dict, output_wav: str, config_path: str = None) -> tuple:
    """
    Call configured TTS backend to synthesize speech.
    Supports: Azure, Google, ElevenLabs, OpenAI
    
    Returns: (character_count, estimated_cost)
    """
    
    # Load config and get active TTS
    config_mgr = ConfigManager(config_path)
    provider_name, provider_config = config_mgr.get_active_tts()
    
    # Create TTS backend
    backend_type = provider_config.get("type")
    backend = TTSFactory.create(backend_type, provider_config)
    
    dialogue = beat.get("dialogue", "silence")
    prosody = {
        "rate": beat.get("prosody_rate", "+0%"),
        "pitch": beat.get("prosody_pitch", "+0%")
    }
    
    try:
        # Call TTS backend
        char_count, cost = backend.synthesize(dialogue, output_wav, prosody)
        print(f"✓ TTS via {provider_name}: {char_count} chars, ${cost:.6f}")
        return char_count, cost
    
    except Exception as e:
        print(f"❌ TTS error: {e}. Generating silent WAV fallback...")
        _generate_silent_wav(output_wav, duration=5)
        char_count = len(dialogue)
        return char_count, 0.0


def _generate_silent_wav(output_path: str, duration: float = 5.0):
    """Generate a silent WAV file using FFmpeg."""
    try:
        subprocess.run([
            "ffmpeg", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono",
            "-t", str(duration),
            "-q:a", "9", "-acodec", "libmp3lame",
            output_path, "-y"
        ], check=True, capture_output=True)
    except Exception as e:
        print(f"⚠️  Silent WAV generation failed: {e}")


if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Input beat.json path")
    parser.add_argument("--output", required=True, help="Output WAV path")
    args = parser.parse_args()
    
    with open(args.input, "r") as f:
        beat = json.load(f)
    
    char_count = synthesize_speech(beat, args.output)
    print(f"✓ TTS complete: {char_count} chars processed")
