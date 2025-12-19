# ⚙️ Configuration System Summary

You now have a **pluggable, provider-agnostic settings system** for Eternal Loom. Switch LLMs and TTS services without touching code.

---

## What Was Added

### 1. **config_manager.py** — Central Configuration Hub
- Load/save `/data/loom_config.json`
- List available providers (LLM + TTS)
- Switch active provider with one command
- Add/update custom providers programmatically

### 2. **llm_factory.py** — LLM Abstraction
Supports:
- **vLLM** (Hunyuan-Large, Llama, Mistral locally)
- **OpenAI** (GPT-4, GPT-3.5)
- **Anthropic** (Claude 3)
- **Ollama** (Local open-source models)

### 3. **tts_factory.py** — TTS Abstraction
Supports:
- **Azure Neural** (default, $16/1M chars)
- **Google WaveNet** ($16/1M chars)
- **ElevenLabs** ($30/1M chars, premium voices)
- **OpenAI TTS** ($30/1M chars)

### 4. **settings_server.py** — Web Dashboard
- Beautiful dark UI at http://localhost:5000
- Switch providers with clicks (no CLI needed)
- View config file live
- Real-time provider list with pricing

### 5. **Updated Modules**
- **beat_caller.py** — Now uses LLM factory (any provider)
- **tts_glue.py** — Now uses TTS factory (any provider)

---

## Quick Start

### CLI Method

```bash
cd work

# 1. Initialize config
python config_manager.py --init

# 2. View current setup
python config_manager.py --show

# 3. Switch LLM (e.g., to OpenAI)
python config_manager.py --set-llm openai

# 4. Switch TTS (e.g., to Google)
python config_manager.py --set-tts google-wavenet
```

### Web Dashboard Method

```bash
cd work

# Start server
python settings_server.py

# Open browser → http://localhost:5000
# Click providers to switch, view live config
```

---

## Configuration File

Location: `/data/loom_config.json`

Default structure:
```json
{
  "active_llm": "hunyuan-large",
  "active_tts": "azure-neural",
  
  "llm_providers": {
    "hunyuan-large": { "type": "vllm", "endpoint": "...", ... },
    "openai": { "type": "openai", "model": "gpt-4", ... },
    "anthropic": { "type": "anthropic", "model": "claude-3-sonnet", ... },
    "llama-local": { "type": "ollama", "endpoint": "...", ... }
  },
  
  "tts_providers": {
    "azure-neural": { "type": "azure", "voice": "en-US-ArthurNeural", ... },
    "google-wavenet": { "type": "google", "voice": "en-US-Neural2-A", ... },
    "elevenlabs": { "type": "elevenlabs", "voice_id": "...", ... },
    "openai-tts": { "type": "openai", "model": "tts-1", "voice": "alloy", ... }
  }
}
```

---

## Usage in Code

The updated `beat_caller.py` and `tts_glue.py` automatically use the active provider:

```python
from beat_caller import generate_beat
from tts_glue import synthesize_speech

# No provider arguments needed—reads from config
beat = generate_beat(scroll, tension)

# No provider arguments needed—reads from config
char_count, cost = synthesize_speech(beat, output_wav)
```

---

## Costs Summary

| Scenario | LLM | TTS | Total/Beat |
|----------|-----|-----|-----------|
| **Default (Local + Azure)** | $0 | $0.0024 | $0.0024 |
| **OpenAI Full Stack** | $0.03 | $0.002 | $0.032 |
| **Local Everything** | $0 | $0 | $0 |
| **Budget (Ollama + Azure)** | $0 | $0.0024 | $0.0024 |

---

## Next: Setting Up Providers

### For OpenAI

```bash
export OPENAI_API_KEY="sk-..."
python config_manager.py --set-llm openai
python config_manager.py --set-tts openai-tts
```

### For Google Cloud

```bash
export GOOGLE_CLOUD_API_KEY="..."
export GOOGLE_CLOUD_PROJECT="my-project"
python config_manager.py --set-tts google-wavenet
```

### For Local Ollama

```bash
# Install Ollama, then:
ollama serve
# In another terminal:
python config_manager.py --set-llm llama-local
```

---

## Files Changed / Added

✅ **New files:**
- `work/config_manager.py` — Config hub
- `work/llm_factory.py` — LLM backends
- `work/tts_factory.py` — TTS backends
- `work/settings_server.py` — Web UI
- `SETTINGS_README.md` — Full documentation
- `CONFIGURATION_SUMMARY.md` — This file

✏️ **Modified files:**
- `work/beat_caller.py` — Uses LLM factory
- `work/tts_glue.py` — Uses TTS factory

---

## Design Philosophy

🎯 **No Vendor Lock-In**
- Switch providers anytime
- Config lives in `/data/`, portable
- All backends implement same interface

🧩 **Pluggable**
- Add new LLM/TTS provider in ~20 lines
- Factory pattern for extensibility
- Zero code changes needed to use new provider

🔒 **Secure**
- API keys via env vars (not hardcoded)
- Config file is JSON (readable, portable)
- No automatic cloud uploads

⚡ **Fast**
- No runtime overhead (factory pattern is zero-cost)
- Config loaded once per beat
- Direct API calls (no wrappers)

---

## Troubleshooting

**Config not found?**
```bash
python config_manager.py --init
```

**Provider not switching?**
```bash
# Verify it's in the list
python config_manager.py --list-llm
python config_manager.py --list-tts
```

**API key errors?**
```bash
# Check env vars
env | grep OPENAI_API_KEY
env | grep SPEECH_KEY
```

---

## What's Next?

1. ✅ Pluggable LLM/TTS system (done)
2. 📝 Consider: Cloud provider cost tracking dashboard
3. 🎨 Consider: Fallback provider if primary fails
4. 🔄 Consider: Caching responses to avoid re-calls

---

**The loom now speaks in many tongues. Choose your voice. ⚡🔊🧠**
