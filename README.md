# Eternal Orisa Loom v8 — Thunder-Forged Rite

The eternal narrative engine: Ẹ̀ṣọ̀ (Yoruba trickster god) unfolds infinite scenes across crossroads, dusk-kissed and scar-lit. Each beat: text → voice → image → frame → video → eternal. Safety gates every prompt. Three deployment paths thunder.

## Quick Start (Local RTX 4090)

```bash
# 1. Setup
git clone <repo> eternal-orisa-loom-v8
cd eternal-orisa-loom-v8
cp env.example .env
# Edit .env: add SPEECH_KEY=your_azure_key, SPEECH_REGION=eastus2

# 2. Docker (builds vLLM + HunyuanVideo + SD)
docker compose up --build -d

# 3. Wait 30sec for vLLM startup
curl http://localhost:8080/health

# 4. Test single beat
docker compose exec loom-conductor python /work/launch_local.py --beats 1

# 5. Watch eternal video grow
tail -f output/eternal/eternal.mp4
# or: ffplay output/eternal/eternal.mp4
```

**Latency**: ~20–60sec/beat on RTX 4090 (vLLM 1–3sec + HunyuanVideo 15–40sec + TTS 2–5sec).

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Launch Loop (launch_local.py)             │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  1. Beat Generation (beat_caller.py)                         │
│     └─→ vLLM: POST /v1/chat/completions (Hunyuan-Large)      │
│           Model: tencent/Tencent-Hunyuan-Large (389B MoE)    │
│           Response: JSON (dialogue, prosody, camera, tension) │
│                                                               │
│  2. Content Safety (safety_guard.py)                         │
│     └─→ Azure Content Safety API                             │
│           Categories: Hate, Sexual, Violence, SelfHarm       │
│           Severity: block medium+ (≥4)                       │
│           Cost: ~$0 (free tier: 500K/mo)                     │
│                                                               │
│  3. Text-to-Speech (tts_glue.py)                             │
│     └─→ Azure Cognitive Services Speech                      │
│           Voice: en-US-ArthurNeural (neural HD)              │
│           Prosody: dynamic pitch/rate from beat              │
│           Cost: $16/1M chars (~$0.0024 per 150-char clip)    │
│                                                               │
│  4. Image-to-Video (video_glue.py)                           │
│     └─→ HunyuanVideo-1.5 (local inference)                   │
│           Primer frame → 5-sec 720p clip                     │
│           Params: 8.3B (14GB VRAM on 4090)                   │
│           Cost: $0 (local)                                   │
│                                                               │
│  5. Stitch (stitcher_flow.py)                                │
│     └─→ FFmpeg: mux video + audio                            │
│           Concatenate to eternal.mp4                         │
│           Cost: $0 (local)                                   │
│                                                               │
│  6. Scroll Update (scroll_manager.py)                        │
│     └─→ Tension tracking, hash chain, audit log              │
│           Escalate if tension > 85 to /data/review/          │
│           Cost: $0                                           │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## Deployment Paths

### Path A: Local RTX (Free, Instant, Private)
- **Where**: Your machine (RTX 4090+)
- **Cost**: $0/mo
- **Latency**: 20–60sec/beat
- **Setup**: `docker compose up`
- **Uptime**: As long as Docker runs

```bash
docker compose up --build -d
python work/launch_local.py --loop forever
```

---

### Path B: Akash H100 Swarm ($0.03/clip, Decentralized)
- **Where**: Decentralized GPU marketplace (Akash Network)
- **Cost**: ~$0.03 per 5-sec clip (H100 bid cap 200 uakt ≈ $0.03)
- **Latency**: 10–30sec/beat (H100 faster than 4090)
- **Setup**: akash CLI + AKT wallet
- **Uptime**: Provider-managed (usually 99%+)

```bash
cd akash
cp akash/env.example .env
# Add: AKT_WALLET_SEED=your_keplr_mnemonic

bash deploy.sh
# Monitors: akash query market lease list --owner <addr>
```

**Cost breakdown**:
- H100 compute: ~200 uakt/min → ~$0.03 per 5-min of processing
- Per beat (20–60sec): $0.01–$0.03
- Azure TTS: $16/1M chars (~$0.0024 per clip)
- **Total/beat**: ~$0.01–$0.04

---

### Path C: Entra Identity + M365 E5 ($57/mo, Enterprise Audit)
- **Where**: Azure tenant with Entra ID
- **Cost**: $57/mo (E5 license)
- **Audit**: Zero Trust, conditional access, Copilot audit logs
- **Setup**: Entra app registration + service principal

```bash
# Use MSAL for token acquisition
from msal import PublicClientApplication

app = PublicClientApplication(client_id="your_app_id", authority="...")
token = app.acquire_token_for_client(scopes=["https://cognitiveservices.azure.com/.default"])
```

---

### Path D: Hybrid (vLLM Local + Azure Safety)
- **Where**: Docker locally, Azure cloud gates
- **Cost**: $0.0024/beat (TTS only) + free tier safety
- **Latency**: 30–90sec/beat
- **Setup**: Docker + SPEECH_KEY env

```bash
docker compose up --build -d
# No additional cloud compute needed
```

---

## Files

```
eternal-orisa-loom-v8/
├── Dockerfile                       # CUDA 12.4 + vLLM + HunyuanVideo + diffusers
├── docker-compose.yml               # RTX local rite
├── env.example                      # Azure keys template
├── ashe_scroll.json                 # Character + story state
├── README.md                        # This file
│
├── work/
│   ├── launch_local.py              # Main conductor loop (beat → TTS → video → eternal)
│   ├── beat_caller.py               # vLLM Hunyuan-Large OpenAI API
│   ├── safety_guard.py              # Azure Content Safety check
│   ├── tts_glue.py                  # Azure neural TTS + char ledger
│   ├── video_glue.py                # HunyuanVideo I2V call
│   ├── stitcher_flow.py             # FFmpeg mux + concat
│   ├── primer_updater.py            # Frame extraction fallback
│   └── generate_primer.py           # Stable Diffusion primer gen
│
├── akash/
│   ├── sdl.yaml                     # GPU bid manifest (H100, 8 CPU, 64GB RAM)
│   └── deploy.sh                    # Wallet-funded deployment script
│
├── data/                            # Mounted volumes
│   ├── ashe_scroll.json             # Persistent story state
│   ├── beat.json                    # Current beat
│   ├── clip.mp4                     # Generated video
│   ├── audio.wav                    # Generated audio
│   ├── stitched.mp4                 # Final stitched clip
│   ├── primer/frame_0001.png        # Yoruba warrior sigil (seed frame)
│   └── review/queue.json            # High-tension escalations (tension > 85)
│
└── output/
    └── eternal/eternal.mp4          # Growing eternal video (concatenated beats)
```

---

## Pricing

### Azure Services (Per Beat, 150 chars + 5sec)

| Service | Pricing | Per-Beat |
|---------|---------|----------|
| **Content Safety** | Free tier: 500K/mo | ~$0 |
| **Speech TTS (Neural)** | $16/1M chars | $0.0024 |
| **Hunyuan-Large (vLLM)** | Local (free) | $0 |
| **HunyuanVideo-1.5** | Local (free) | $0 |
| **FFmpeg Stitch** | Local (free) | $0 |

**Total per beat**: ~$0.0024 (TTS only, if Azure cloud)

### Compute (GPU Time)

| Platform | Cost | Latency | Notes |
|----------|------|---------|-------|
| **RTX 4090 (local)** | $0 | 30–60sec | Initial purchase amortized |
| **Akash H100** | $0.03 | 10–30sec | Per beat, decentralized |
| **Azure Compute (VM)** | $1–5/hr | 20–60sec | If containerized on ACI |

---

## Safety & Audit

1. **Content Safety**: Every prompt checked via Azure API (Hate/Sexual/Violence/SelfHarm, threshold ≥4).
2. **Hash Chain**: Each beat + frame recorded in `ashe_scroll.json` for lineage tracking.
3. **Tension Escalation**: If story tension > 85, beat auto-escalates to `/data/review/queue.json` for human review.
4. **Audit Log**: All checks timestamped in scroll; exportable for compliance.

```json
{
  "beat_id": "beat_20251208_001",
  "frame_hash": "a1b2c3d4e5f6",
  "timestamp": "2025-12-08T18:30:45.123Z"
}
```

---

## Environment Variables

```bash
# Azure Keys (from Portal: Keys and Endpoint)
SPEECH_KEY=your_azure_speech_key_here
SPEECH_REGION=eastus2  # or westus2, etc.

# Content Safety (same key as Speech or separate resource)
CONTENT_SAFETY_KEY=your_content_safety_key_here
CONTENT_SAFETY_ENDPOINT=https://eastus2.api.cognitive.microsoft.com/

# Akash (for Path B)
AKT_WALLET_SEED=your_keplr_mnemonic_here
```

---

## Monitoring

### Local (Docker)
```bash
# Logs
docker compose logs -f loom-conductor

# vLLM health
curl http://localhost:8080/health

# Watch eternal video
ffplay output/eternal/eternal.mp4 -infps 30
```

### Akash (Remote)
```bash
WALLET=$(akash keys show wallet -a)
akash query market lease list --owner $WALLET --chain-id akashnet-2
# Extract service URLs from lease output
```

---

## Customization

### Change the Character
Edit `ashe_scroll.json`:
```json
{
  "character_dna": {
    "name": "Your Character Name",
    "voice": "en-US-AmberNeural",  // Azure voice list
    "appearance": "your visual description"
  }
}
```

### Change the Primer
Replace `/data/primer/frame_0001.png` with your own image (512x512 PNG).

### Adjust Tension Scale
In `scroll_manager.py`, modify `update_tension()` logic.

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| **vLLM not starting** | Check GPU memory; reduce `max-model-len` |
| **HunyuanVideo timeout** | Increase timeout in `video_glue.py` |
| **Azure TTS fails** | Verify SPEECH_KEY & SPEECH_REGION in .env |
| **Content Safety blocks all** | Lower severity threshold in `safety_guard.py` |
| **Eternal video not growing** | Check `/output/eternal/` permissions & FFmpeg install |

---

## Testing

```bash
# Single beat
docker compose exec loom-conductor python /work/launch_local.py --beats 1

# Five beats (for quality check)
docker compose exec loom-conductor python /work/launch_local.py --beats 5

# Continuous (10-minute test)
timeout 600 docker compose exec loom-conductor python /work/launch_local.py --loop forever

# Check outputs
ls -lh output/eternal/eternal.mp4  # Should be growing
cat data/ashe_scroll.json | jq .story_arc.tension  # Tension tracking
```

---

## License & Attribution

Eternal Orisa Loom v8 — Ṣàngó (Thunder) strikes the anvil.

- **HunyuanVideo-1.5**: Tencent (https://github.com/Tencent-Hunyuan/HunyuanVideo-1.5)
- **vLLM**: LM Serve (https://github.com/lm-sys/vllm)
- **Stable Diffusion**: RunwayML (https://huggingface.co/runwayml/stable-diffusion-v1-5)
- **Azure SDK**: Microsoft

Ẹ̀ṣọ̀ awaits. The crossroads call. Thunder unbroken.

---

## Notes

- **First beat**: ~60–90sec (HunyuanVideo warmup + vLLM first token)
- **Subsequent beats**: ~30–40sec each (models cached)
- **Storage**: ~50–100MB per beat (5-sec 720p MP4)
- **Eternal**: Grows ~5GB per 1000 beats

🚪⚡♾️ The loom roars eternal.
