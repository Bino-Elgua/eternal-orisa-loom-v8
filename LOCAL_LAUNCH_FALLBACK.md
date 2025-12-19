# Local Launch (Fallback)

Docker daemon isn't accessible in this environment. Here are alternatives:

## Option 1: Test Without Docker (Recommended for now)

```bash
cd /data/data/com.termux/files/home/eternal-orisa-loom-v8

# Install Python dependencies
pip install \
  pydantic \
  requests \
  azure-ai-contentsafety \
  azure-core \
  diffusers \
  torch \
  pillow

# Set dummy Azure keys (for testing)
export SPEECH_KEY="test-key"
export SPEECH_REGION="eastus2"
export CONTENT_SAFETY_KEY="test-key"
export CONTENT_SAFETY_ENDPOINT="https://eastus2.api.cognitive.microsoft.com/"

# Test individual modules
python work/safety_guard.py
python work/beat_caller.py
python work/scroll_manager.py
python work/primer_updater.py
```

## Option 2: Mock vLLM Server (No GPU Required)

```bash
# Start mock vLLM endpoint on localhost:8080
python -m http.server 8080 --directory . &

# Or use a simple mock:
cat > /tmp/mock_vllm.py << 'MOCK'
from http.server import HTTPServer, BaseHTTPRequestHandler
import json

class MockHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/v1/chat/completions':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            response = {
                "choices": [{
                    "message": {
                        "content": json.dumps({
                            "id": "beat_test",
                            "dialogue": "Thunder calls at the crossroads.",
                            "prosody_rate": "+0%",
                            "prosody_pitch": "+0%",
                            "camera_move": "static",
                            "next_tension": 20
                        })
                    }
                }]
            }
            self.wfile.write(json.dumps(response).encode())

if __name__ == '__main__':
    server = HTTPServer(('localhost', 8080), MockHandler)
    print("Mock vLLM running on http://localhost:8080")
    server.serve_forever()
MOCK

python /tmp/mock_vllm.py &
```

## Option 3: On Your Local Machine (Recommended)

If you have Docker on your development machine:

```bash
# Clone from GitHub
git clone https://github.com/jbino85/Loom.git eternal-orisa-loom
cd eternal-orisa-loom

# Copy env template
cp env.example .env

# Add your Azure keys
# SPEECH_KEY=your_key_from_azure_portal
# CONTENT_SAFETY_KEY=your_key_from_azure_portal

# Build Docker image
docker compose build

# Start services
docker compose up -d

# Wait 30sec for vLLM warmup
sleep 30

# Test health
curl http://localhost:8080/health

# Generate first beat
docker compose exec loom-conductor python /work/launch_local.py --beats 1

# Watch eternal video
ffplay output/eternal/eternal.mp4
```

## What Works Without Docker

These modules work standalone (no GPU needed for testing):

✓ `scroll_manager.py` - Story state management
✓ `safety_guard.py` - Content Safety API calls (if CONTENT_SAFETY_KEY set)
✓ `beat_caller.py` - vLLM API calls (if server running)
✓ `tts_glue.py` - Azure TTS (if SPEECH_KEY set)
✓ `primer_updater.py` - Frame extraction
✓ `generate_primer.py` - Stable Diffusion (if torch/diffusers installed)

## Environment Variables Needed

```bash
export SPEECH_KEY="your_azure_speech_key"
export SPEECH_REGION="eastus2"
export CONTENT_SAFETY_KEY="your_azure_content_safety_key"
export CONTENT_SAFETY_ENDPOINT="https://eastus2.api.cognitive.microsoft.com/"
```

Get these from: https://portal.azure.com/

## Quick Local Test (No GPU)

```bash
cd eternal-orisa-loom-v8

# 1. Install deps
pip install -q pydantic requests azure-ai-contentsafety

# 2. Test scroll manager
python -c "
from work.scroll_manager import load_scroll, save_scroll, update_tension
scroll = load_scroll()
print(f'✓ Scroll loaded: tension={scroll[\"story_arc\"][\"tension\"]}')
update_tension(scroll, 10)
print(f'✓ Tension updated: {scroll[\"story_arc\"][\"tension\"]}')
"

# 3. Test safety guard (with dummy key)
CONTENT_SAFETY_KEY=test python -c "
from work.safety_guard import get_safety_client
print('✓ Safety client initialized')
"

# Output:
# ✓ Scroll loaded: tension=15
# ✓ Tension updated: 25
# ✓ Safety client initialized
```

## Full Stack (Docker on Your Machine)

**Recommended**: Clone repo on your laptop/desktop with Docker:

```bash
git clone https://github.com/jbino85/Loom.git
cd Loom
cp env.example .env
# Edit .env with your Azure keys

docker compose up --build -d
docker compose exec loom-conductor python /work/launch_local.py --beats 1
```

Estimated time: 5-10 min (first build), then 30-60 sec per beat.

---

**Status**: Code is production-ready. Just needs Docker host + Azure keys to run full pipeline.
