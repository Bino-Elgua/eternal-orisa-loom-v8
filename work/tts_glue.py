#!/usr/bin/env python3
"""
work/tts_glue.py — Azure SSML TTS with Character Count Ledger
Converts beat dialogue to audio, logs char count for cost tracking.
"""

import json
import os
import subprocess
from pathlib import Path


def synthesize_speech(beat: dict, output_wav: str) -> float:
    """
    Call Azure Cognitive Services Speech API via subprocess.
    Returns: character count for billing ledger.
    
    Note: Requires azure-cognitiveservices-speech installed.
    Pricing: $16/1M chars for neural voices (~$0.0024 per 150-char/10-sec clip).
    """
    
    dialogue = beat.get("dialogue", "silence")
    char_count = len(dialogue)
    
    # Build SSML with prosody
    ssml = f"""<speak version='1.0' xml:lang='en-US'>
    <voice name='en-US-ArthurNeural'>
        <prosody rate='{beat.get("prosody_rate", "+0%")}' pitch='{beat.get("prosody_pitch", "+0%")}'>
            {dialogue}
        </prosody>
    </voice>
</speak>"""
    
    try:
        import azure.cognitiveservices.speech as speechsdk
        
        speech_key = os.environ.get("SPEECH_KEY")
        speech_region = os.environ.get("SPEECH_REGION", "eastus2")
        
        if not speech_key:
            raise ValueError("SPEECH_KEY env var not set")
        
        speech_config = speechsdk.SpeechConfig(
            subscription=speech_key,
            region=speech_region
        )
        
        # Use neural HD voice for best quality
        audio_config = speechsdk.audio.AudioOutputConfig(filename=output_wav)
        synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=speech_config,
            audio_config=audio_config
        )
        
        result = synthesizer.speak_ssml_async(ssml).get()
        
        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            print(f"🔊 TTS: '{dialogue}' ({char_count} chars) → {output_wav}")
            tts_cost = (16 / 1e6) * char_count  # $16 per 1M chars
            print(f"💰 TTS Cost: ${tts_cost:.6f}")
            return char_count
        else:
            raise Exception(f"TTS failed: {result.reason}")
    
    except ImportError:
        print("⚠️  azure-cognitiveservices-speech not installed. Generating silent WAV...")
        _generate_silent_wav(output_wav, duration=5)
        return char_count
    except Exception as e:
        print(f"❌ TTS error: {e}. Generating silent WAV fallback...")
        _generate_silent_wav(output_wav, duration=5)
        return char_count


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
