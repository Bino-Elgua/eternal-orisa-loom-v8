#!/usr/bin/env python3
"""
work/tts_factory.py — Pluggable TTS Backend
Abstracts text-to-speech across Azure, Google, ElevenLabs, OpenAI, etc.
"""

import json
import os
import subprocess
from abc import ABC, abstractmethod
from typing import Dict, Tuple


class TTSBackend(ABC):
    """Base class for TTS backends."""
    
    @abstractmethod
    def synthesize(self, text: str, output_wav: str, prosody: Dict = None) -> Tuple[float, float]:
        """Synthesize speech. Returns (char_count, estimated_cost)."""
        pass


class AzureTTSBackend(TTSBackend):
    """Azure Cognitive Services Speech TTS."""
    
    def __init__(self, config: dict):
        self.voice = config.get("voice", "en-US-ArthurNeural")
        self.api_key = os.environ.get(config.get("api_key_env", "SPEECH_KEY"))
        self.region = os.environ.get(config.get("region_env", "SPEECH_REGION"), config.get("region_default", "eastus2"))
        self.price_per_million = config.get("price_per_million_chars", 16.0)
        
        if not self.api_key:
            raise ValueError("SPEECH_KEY not set")
    
    def synthesize(self, text: str, output_wav: str, prosody: Dict = None) -> Tuple[float, float]:
        """Synthesize using Azure neural TTS."""
        try:
            import azure.cognitiveservices.speech as speechsdk
            
            # Build SSML with optional prosody
            prosody = prosody or {}
            rate = prosody.get("rate", "+0%")
            pitch = prosody.get("pitch", "+0%")
            
            ssml = f"""<speak version='1.0' xml:lang='en-US'>
    <voice name='{self.voice}'>
        <prosody rate='{rate}' pitch='{pitch}'>
            {text}
        </prosody>
    </voice>
</speak>"""
            
            speech_config = speechsdk.SpeechConfig(
                subscription=self.api_key,
                region=self.region
            )
            
            audio_config = speechsdk.audio.AudioOutputConfig(filename=output_wav)
            synthesizer = speechsdk.SpeechSynthesizer(
                speech_config=speech_config,
                audio_config=audio_config
            )
            
            result = synthesizer.speak_ssml_async(ssml).get()
            
            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                char_count = len(text)
                cost = (self.price_per_million / 1e6) * char_count
                print(f"🔊 Azure TTS: '{text[:40]}...' ({char_count} chars) → {output_wav}")
                print(f"   Cost: ${cost:.6f}")
                return char_count, cost
            else:
                raise Exception(f"Azure TTS failed: {result.reason}")
        
        except ImportError:
            print("⚠️  azure-cognitiveservices-speech not installed. Generating silent WAV...")
            self._generate_silent_wav(output_wav, duration=5)
            char_count = len(text)
            return char_count, 0.0
        except Exception as e:
            print(f"❌ Azure TTS error: {e}. Generating silent WAV fallback...")
            self._generate_silent_wav(output_wav, duration=5)
            char_count = len(text)
            return char_count, 0.0
    
    @staticmethod
    def _generate_silent_wav(output_path: str, duration: float = 5.0):
        """Generate silent WAV using FFmpeg."""
        subprocess.run([
            "ffmpeg", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono",
            "-t", str(duration),
            "-q:a", "9", "-acodec", "libmp3lame",
            output_path, "-y"
        ], check=False, capture_output=True)


class GoogleWavenetTTSBackend(TTSBackend):
    """Google Cloud Text-to-Speech (WaveNet voices)."""
    
    def __init__(self, config: dict):
        self.voice = config.get("voice", "en-US-Neural2-A")
        self.api_key = os.environ.get(config.get("api_key_env", "GOOGLE_CLOUD_API_KEY"))
        self.project_id = os.environ.get(config.get("project_id_env", "GOOGLE_CLOUD_PROJECT"))
        self.price_per_million = config.get("price_per_million_chars", 16.0)
        
        if not self.api_key:
            raise ValueError("GOOGLE_CLOUD_API_KEY not set")
    
    def synthesize(self, text: str, output_wav: str, prosody: Dict = None) -> Tuple[float, float]:
        """Synthesize using Google WaveNet TTS."""
        try:
            from google.cloud import texttospeech
            
            # Parse voice (format: "en-US-Neural2-A")
            parts = self.voice.split("-")
            language_code = f"{parts[0]}-{parts[1]}"
            name = self.voice
            
            client = texttospeech.TextToSpeechClient(credentials=None)
            
            synthesis_input = texttospeech.SynthesisInput(text=text)
            voice = texttospeech.VoiceSelectionParams(
                language_code=language_code,
                name=name
            )
            
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3
            )
            
            response = client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )
            
            with open(output_wav, "wb") as out:
                out.write(response.audio_content)
            
            char_count = len(text)
            cost = (self.price_per_million / 1e6) * char_count
            print(f"🔊 Google TTS: '{text[:40]}...' ({char_count} chars) → {output_wav}")
            print(f"   Cost: ${cost:.6f}")
            return char_count, cost
        
        except ImportError:
            raise Exception("❌ google-cloud-texttospeech not installed. Run: pip install google-cloud-texttospeech")
        except Exception as e:
            raise Exception(f"❌ Google TTS error: {e}")


class ElevenLabsTTSBackend(TTSBackend):
    """ElevenLabs TTS API."""
    
    def __init__(self, config: dict):
        self.voice_id = config.get("voice_id", "21m00Tcm4TlvDq8ikWAM")
        self.api_key = os.environ.get(config.get("api_key_env", "ELEVENLABS_API_KEY"))
        self.price_per_million = config.get("price_per_million_chars", 30.0)
        
        if not self.api_key:
            raise ValueError("ELEVENLABS_API_KEY not set")
    
    def synthesize(self, text: str, output_wav: str, prosody: Dict = None) -> Tuple[float, float]:
        """Synthesize using ElevenLabs API."""
        try:
            import requests
            
            response = requests.post(
                f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice_id}",
                headers={"xi-api-key": self.api_key},
                json={"text": text, "model_id": "eleven_monolingual_v1"},
                timeout=30
            )
            
            if response.status_code != 200:
                raise Exception(f"ElevenLabs error: {response.status_code} {response.text}")
            
            with open(output_wav, "wb") as f:
                f.write(response.content)
            
            char_count = len(text)
            cost = (self.price_per_million / 1e6) * char_count
            print(f"🔊 ElevenLabs TTS: '{text[:40]}...' ({char_count} chars) → {output_wav}")
            print(f"   Cost: ${cost:.6f}")
            return char_count, cost
        
        except Exception as e:
            raise Exception(f"❌ ElevenLabs TTS error: {e}")


class OpenAITTSBackend(TTSBackend):
    """OpenAI TTS API."""
    
    def __init__(self, config: dict):
        self.model = config.get("model", "tts-1")
        self.voice = config.get("voice", "alloy")
        self.api_key = os.environ.get(config.get("api_key_env", "OPENAI_API_KEY"))
        self.price_per_million = config.get("price_per_million_chars", 30.0)
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set")
    
    def synthesize(self, text: str, output_wav: str, prosody: Dict = None) -> Tuple[float, float]:
        """Synthesize using OpenAI TTS."""
        try:
            from openai import OpenAI
            
            client = OpenAI(api_key=self.api_key)
            
            response = client.audio.speech.create(
                model=self.model,
                voice=self.voice,
                input=text
            )
            
            with open(output_wav, "wb") as f:
                f.write(response.content)
            
            char_count = len(text)
            cost = (self.price_per_million / 1e6) * char_count
            print(f"🔊 OpenAI TTS: '{text[:40]}...' ({char_count} chars) → {output_wav}")
            print(f"   Cost: ${cost:.6f}")
            return char_count, cost
        
        except ImportError:
            raise Exception("❌ openai library not installed. Run: pip install openai")
        except Exception as e:
            raise Exception(f"❌ OpenAI TTS error: {e}")


class TTSFactory:
    """Factory for creating TTS backends."""
    
    BACKENDS = {
        "azure": AzureTTSBackend,
        "google": GoogleWavenetTTSBackend,
        "elevenlabs": ElevenLabsTTSBackend,
        "openai": OpenAITTSBackend
    }
    
    @staticmethod
    def create(backend_type: str, config: dict) -> TTSBackend:
        """Create TTS backend by type."""
        backend_class = TTSFactory.BACKENDS.get(backend_type)
        
        if not backend_class:
            raise ValueError(f"Unknown backend type: {backend_type}. Available: {list(TTSFactory.BACKENDS.keys())}")
        
        return backend_class(config)


if __name__ == "__main__":
    # Test: Azure
    config = {
        "voice": "en-US-ArthurNeural",
        "api_key_env": "SPEECH_KEY",
        "region_env": "SPEECH_REGION",
        "price_per_million_chars": 16.0
    }
    
    try:
        backend = TTSFactory.create("azure", config)
        char_count, cost = backend.synthesize(
            "Hello, this is a test.",
            "/tmp/test.wav"
        )
        print(f"Generated audio: {char_count} chars, ${cost:.6f}")
    except Exception as e:
        print(f"Error: {e}")
