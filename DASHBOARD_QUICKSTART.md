# 🚪 Eternal Loom Dashboard — Quick Start

A beautiful web interface to generate infinite video clips from prompts.

---

## 🚀 Launch

```bash
cd eternal-orisa-loom-v8/work
python video_api_server.py
```

**Open in browser**: http://localhost:5555

---

## 📝 How It Works

1. **Write a Prompt** — Describe the scene (e.g., "a trickster god at a crossroads, ancient, mystical")
2. **Set Beats** — Choose how many 5-second clips to generate (1-20)
3. **Click Generate** — AI will:
   - Generate narrative beats using your LLM (Hunyuan, OpenAI, Claude, Ollama)
   - Convert each beat to speech using your TTS (Azure, Google, ElevenLabs, OpenAI)
   - Generate video clips from each beat
   - Stitch them together into one eternal video
4. **Download** — Get your video file once complete

---

## 🎨 Features

### Real-Time Progress
- Live log output as beats are generated
- Progress bar showing generation status
- Current beat counter (e.g., "3/5 beats...")

### Settings Panel
- **Switch LLM providers** — One click to switch between:
  - Hunyuan-Large (local, fast, free)
  - OpenAI GPT-4 (smart, expensive)
  - Anthropic Claude (balanced)
  - Ollama (local, open-source)
  
- **Switch TTS providers** — One click to switch between:
  - Azure Neural (default, $16/1M chars)
  - Google WaveNet (quality, $16/1M chars)
  - ElevenLabs (premium voices, $30/1M chars)
  - OpenAI TTS (fast, $30/1M chars)

### Job History
- See all previous generation jobs
- Click to view logs and download videos
- Track generation time and status

---

## 💻 API Endpoints

**Generate Video**
```bash
curl -X POST http://localhost:5555/api/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "describe your scene", "num_beats": 3}'
```

**Check Job Status**
```bash
curl http://localhost:5555/api/job/job-id-here
```

**List All Jobs**
```bash
curl http://localhost:5555/api/jobs
```

**Download Video**
```bash
curl -o video.mp4 http://localhost:5555/api/video/job-id-here
```

**Get Current Config**
```bash
curl http://localhost:5555/api/config
```

**Switch LLM**
```bash
curl -X POST http://localhost:5555/api/config/set-llm \
  -H "Content-Type: application/json" \
  -d '{"provider": "openai"}'
```

**Switch TTS**
```bash
curl -X POST http://localhost:5555/api/config/set-tts \
  -H "Content-Type: application/json" \
  -d '{"provider": "google-wavenet"}'
```

---

## ⚙️ Configuration

### First-Time Setup

Initialize default config:
```bash
cd work
python config_manager.py --init
python config_manager.py --show
```

### Set API Keys (if needed)

```bash
# For OpenAI
export OPENAI_API_KEY="sk-..."

# For Google Cloud
export GOOGLE_CLOUD_API_KEY="..."
export GOOGLE_CLOUD_PROJECT="my-project"

# For ElevenLabs
export ELEVENLABS_API_KEY="..."

# For Azure (if not using local models)
export SPEECH_KEY="..."
export SPEECH_REGION="eastus2"
```

### Switch Providers

**From dashboard**: Click provider buttons in the Settings panel

**From CLI**:
```bash
python config_manager.py --set-llm openai
python config_manager.py --set-tts google-wavenet
```

---

## 📊 Pricing Examples

### Local Setup (Free)
- LLM: Hunyuan-Large (local vLLM) = $0
- TTS: Azure Neural (free tier) = $0.0024/beat
- **Total**: ~$0.0024/beat (for 150-char clip)

### OpenAI Full Stack
- LLM: GPT-4 = $0.03/beat
- TTS: OpenAI = $0.002/beat
- **Total**: ~$0.032/beat

### Budget (Ollama + Azure)
- LLM: Ollama (local) = $0
- TTS: Azure Neural (free tier) = $0.0024/beat
- **Total**: ~$0.0024/beat

---

## 🔧 Troubleshooting

### Dashboard not loading
```bash
# Check if server is running
curl http://localhost:5555

# Check for errors
python video_api_server.py  # Run in foreground to see errors
```

### Generation stuck
- Check LLM provider is running (if local):
  - `curl http://localhost:8080/health` (for vLLM)
  - `curl http://localhost:11434` (for Ollama)
  
- Check API keys are set:
  - `echo $OPENAI_API_KEY`
  - `echo $SPEECH_KEY`

### Video not stitching
- Ensure FFmpeg is installed:
  ```bash
  ffmpeg -version
  ```

### Memory issues
- Reduce number of beats
- Use faster LLM (OpenAI vs local)
- Use lower resolution video

---

## 📁 Key Files

- **video_api_server.py** — Main dashboard API
- **config_manager.py** — Provider configuration
- **llm_factory.py** — LLM backends
- **tts_factory.py** — TTS backends
- **/data/loom_config.json** — Active configuration

---

## 🎬 Example Prompts

1. **Mystical**: "An ancient oracle in a temple, candlelight, mysterious shadows, whispered wisdom"
2. **Action**: "A warrior at dawn, sword gleaming, ready for battle, wind in the trees"
3. **Surreal**: "A floating city in clouds, impossible architecture, ethereal light, dreamlike"
4. **Narrative**: "A storyteller by a fire, gesturing dramatically, tales of old heroes and forgotten lands"
5. **Ritual**: "A ceremonial space, candles, robed figures, sacred objects, chanting"

---

## 🚪 The Loom Speaks

One prompt. Many voices. Infinite scenes. Thunder unbroken. ⚡

**"The crossroads call. Enter your words. Watch them unfold."**

---

## Questions?

See:
- **SETTINGS_README.md** — Full provider docs
- **CONFIGURATION_SUMMARY.md** — Config system overview
- **README.md** — Technical architecture
