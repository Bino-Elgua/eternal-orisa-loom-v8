# ⚙️ Eternal Loom Settings & Provider Configuration

A pluggable configuration system for swapping LLM and TTS providers without code changes.

---

## 🎯 Quick Start

### 1. Initialize Default Configuration

```bash
cd eternal-orisa-loom-v8/work
python config_manager.py --init
```

This creates `/data/loom_config.json` with:
- **LLM**: Hunyuan-Large (default, local vLLM)
- **TTS**: Azure Neural (default)

### 2. View Current Configuration

```bash
python config_manager.py --show
```

Output:
```
=== Eternal Loom Configuration ===

📝 Active Providers:
  LLM: hunyuan-large
  TTS: azure-neural

🧠 LLM Providers:
  [✓] hunyuan-large
  [ ] openai
  [ ] anthropic
  [ ] llama-local

🔊 TTS Providers:
  [✓] azure-neural
  [ ] google-wavenet
  [ ] elevenlabs
  [ ] openai-tts

📂 Config file: /data/loom_config.json
```

### 3. Switch Providers (CLI)

```bash
# Switch to OpenAI for LLM
python config_manager.py --set-llm openai

# Switch to Google WaveNet for TTS
python config_manager.py --set-tts google-wavenet

# View updated config
python config_manager.py --show
```

---

## 🌐 Web Dashboard

Launch the web-based settings UI:

```bash
cd eternal-orisa-loom-v8/work
python settings_server.py
```

Open in browser: **http://localhost:5000**

Features:
- 🎨 Beautiful dark theme with real-time config viewer
- 🧠 Switch LLM providers with one click
- 🔊 Switch TTS providers with pricing display
- 📥 Export/import configuration
- 🔄 Live reload

---

## 📋 Available LLM Providers

### **Hunyuan-Large** (Default, Local)
- **Type**: vLLM
- **Cost**: $0 (local inference)
- **Setup**: `docker compose up`
- **Model**: Tencent Hunyuan-Large (389B MoE, 52B active)
- **Speed**: 30–60sec/beat on RTX 4090
- **Config**:
  ```json
  {
    "endpoint": "http://localhost:8080",
    "model": "tencent/Tencent-Hunyuan-Large",
    "temperature": 0.7,
    "max_tokens": 512,
    "timeout": 30
  }
  ```

### **OpenAI** (GPT-4, GPT-3.5)
- **Type**: OpenAI API
- **Cost**: $0.03–0.06 per beat (depending on model)
- **Setup**: Set `OPENAI_API_KEY` env var
- **Model**: `gpt-4` or `gpt-3.5-turbo`
- **Speed**: 5–15sec/beat (fast)
- **Config**:
  ```json
  {
    "model": "gpt-4",
    "api_key_env": "OPENAI_API_KEY",
    "temperature": 0.7,
    "max_tokens": 512,
    "timeout": 30
  }
  ```

### **Anthropic** (Claude 3)
- **Type**: Anthropic API
- **Cost**: $0.003–0.03 per beat
- **Setup**: Set `ANTHROPIC_API_KEY` env var
- **Model**: `claude-3-sonnet-20240229` or `claude-3-opus`
- **Speed**: 8–20sec/beat
- **Config**:
  ```json
  {
    "model": "claude-3-sonnet-20240229",
    "api_key_env": "ANTHROPIC_API_KEY",
    "temperature": 0.7,
    "max_tokens": 512
  }
  ```

### **Ollama** (Local, Open Source)
- **Type**: Ollama local models
- **Cost**: $0 (local inference)
- **Setup**: `ollama serve` (requires Ollama installed)
- **Model**: `llama2`, `mistral`, `neural-chat`, etc.
- **Speed**: 10–90sec/beat (varies by model/GPU)
- **Config**:
  ```json
  {
    "endpoint": "http://localhost:11434",
    "model": "mistral",
    "temperature": 0.7,
    "max_tokens": 512,
    "timeout": 60
  }
  ```

---

## 📋 Available TTS Providers

### **Azure Neural** (Default)
- **Type**: Azure Cognitive Services
- **Cost**: $16/1M characters (~$0.0024 per beat)
- **Setup**: Set `SPEECH_KEY` + `SPEECH_REGION` env vars
- **Voices**: `en-US-ArthurNeural`, `en-US-AmberNeural`, etc. (50+ voices)
- **Quality**: Excellent neural quality
- **Config**:
  ```json
  {
    "voice": "en-US-ArthurNeural",
    "api_key_env": "SPEECH_KEY",
    "region_env": "SPEECH_REGION",
    "region_default": "eastus2",
    "price_per_million_chars": 16.0
  }
  ```

### **Google WaveNet**
- **Type**: Google Cloud Text-to-Speech
- **Cost**: $16/1M characters
- **Setup**: Set `GOOGLE_CLOUD_API_KEY` + `GOOGLE_CLOUD_PROJECT` env vars
- **Voices**: 45+ voices, 10+ languages
- **Quality**: Excellent neural quality
- **Config**:
  ```json
  {
    "voice": "en-US-Neural2-A",
    "api_key_env": "GOOGLE_CLOUD_API_KEY",
    "project_id_env": "GOOGLE_CLOUD_PROJECT",
    "price_per_million_chars": 16.0
  }
  ```

### **ElevenLabs**
- **Type**: ElevenLabs API
- **Cost**: $30/1M characters (approximate)
- **Setup**: Set `ELEVENLABS_API_KEY` env var
- **Voices**: 30+ premium voices with emotion/tone control
- **Quality**: High-quality, natural-sounding
- **Config**:
  ```json
  {
    "voice_id": "21m00Tcm4TlvDq8ikWAM",
    "api_key_env": "ELEVENLABS_API_KEY",
    "price_per_million_chars": 30.0
  }
  ```

### **OpenAI TTS**
- **Type**: OpenAI API
- **Cost**: $30/1M characters (approximate)
- **Setup**: Set `OPENAI_API_KEY` env var
- **Models**: `tts-1` (fast), `tts-1-hd` (quality)
- **Voices**: `alloy`, `echo`, `fable`, `onyx`, `nova`, `shimmer`
- **Config**:
  ```json
  {
    "model": "tts-1",
    "voice": "alloy",
    "api_key_env": "OPENAI_API_KEY",
    "price_per_million_chars": 30.0
  }
  ```

---

## 🔧 Advanced Configuration

### Edit Configuration File Directly

Config is stored in `/data/loom_config.json`:

```bash
cat /data/loom_config.json
```

Edit manually or programmatically:

```python
from config_manager import ConfigManager

config = ConfigManager()

# Add a custom OpenAI provider with GPT-3.5
config.add_llm_provider(
    "openai-gpt35",
    "openai",
    model="gpt-3.5-turbo",
    api_key_env="OPENAI_API_KEY",
    temperature=0.7,
    max_tokens=512
)

# Update existing provider settings
config.update_llm_config(
    "hunyuan-large",
    temperature=0.9,
    max_tokens=1024
)

# Switch to new provider
config.set_active_llm("openai-gpt35")
```

### Using Config in Code

```python
from config_manager import ConfigManager
from beat_caller import generate_beat
from tts_glue import synthesize_speech

# Load config
config = ConfigManager()
config.print_summary()

# Use active providers in beat generation
beat = generate_beat(scroll, tension)

# Use active provider in TTS
char_count, cost = synthesize_speech(beat, output_wav)
```

---

## 💰 Cost Comparison

| Provider | LLM Cost | TTS Cost | Total/Beat |
|----------|----------|----------|-----------|
| **Hunyuan (local)** | $0 | $0.0024 (Azure) | $0.0024 |
| **OpenAI (GPT-4)** | $0.03 | $0.0024 (Azure) | $0.0324 |
| **Anthropic (Claude)** | $0.01 | $0.0024 (Azure) | $0.0124 |
| **Ollama (local)** | $0 | $0 (local) | $0 |

---

## 🚀 Examples

### Example 1: Use Local LLM + Local TTS

```bash
# Switch to Ollama for LLM (if installed)
python config_manager.py --set-llm llama-local

# You'll need a local TTS provider (e.g., via festival, pico2wave)
# For now, Azure TTS remains free tier

python config_manager.py --show
```

### Example 2: Use OpenAI for Everything

```bash
# Set OpenAI for LLM
python config_manager.py --set-llm openai

# Set OpenAI for TTS
python config_manager.py --set-tts openai-tts

# Ensure env vars are set
export OPENAI_API_KEY="sk-..."
```

### Example 3: Hybrid (Local LLM + Google TTS)

```bash
# Keep local LLM
python config_manager.py --set-llm hunyuan-large

# Switch to Google for better voice quality
python config_manager.py --set-tts google-wavenet

# Set Google credentials
export GOOGLE_CLOUD_API_KEY="..."
export GOOGLE_CLOUD_PROJECT="your-project"
```

---

## 🔌 Adding New Providers

### Add Custom LLM Provider

```python
from config_manager import ConfigManager

config = ConfigManager()

# Example: Groq API (fast inference)
config.add_llm_provider(
    "groq",
    "openai",  # Groq has OpenAI-compatible API
    endpoint="https://api.groq.com/openai/v1",
    model="mixtral-8x7b-32768",
    api_key_env="GROQ_API_KEY",
    temperature=0.7,
    max_tokens=512,
    timeout=30
)

config.set_active_llm("groq")
```

### Add Custom TTS Provider

```python
from config_manager import ConfigManager

config = ConfigManager()

# Example: Nuance (if you extend tts_factory.py)
config.add_tts_provider(
    "nuance",
    "nuance",
    voice="US_English_Male_News",
    api_key_env="NUANCE_API_KEY",
    price_per_million_chars=20.0
)

config.set_active_tts("nuance")
```

Then extend `tts_factory.py` to add `NuanceTTSBackend`.

---

## 🐛 Troubleshooting

### Config File Not Found
```bash
# Reinitialize
python config_manager.py --init
```

### Provider Not Working
```bash
# Verify config
python config_manager.py --show

# Check environment variables
echo $OPENAI_API_KEY
echo $SPEECH_KEY
```

### Slow LLM Calls
- Check vLLM is running: `curl http://localhost:8080/health`
- For cloud APIs, check latency: `python -m timeit "requests.get('...')"`
- Consider switching to faster provider (OpenAI > Anthropic > Local)

### TTS Timeout
- Increase timeout in config: `config.update_tts_config("azure-neural", timeout=60)`
- Check internet connection
- Verify API keys are valid

---

## 📚 Files

- **config_manager.py** — Configuration management
- **llm_factory.py** — LLM backend abstraction
- **tts_factory.py** — TTS backend abstraction
- **settings_server.py** — Web dashboard
- **/data/loom_config.json** — Active configuration

---

## 🚪 Next Steps

1. Run `python config_manager.py --init` to create default config
2. Open web dashboard: `python settings_server.py` → http://localhost:5000
3. Configure your preferred LLM & TTS providers
4. Run beats with `python launch_local.py --beats 1`
5. Monitor costs and quality in config

Thunder purifies. Settings unite. The loom roars eternal. ⚡🔧♾️
