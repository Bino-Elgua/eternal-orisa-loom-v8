# Eternal Orisa Loom v8 — Deployment Guide

Three paths to ignite the eternal loom. Choose your thunder.

---

## Path A: Local RTX 4090 (Zero Cost, Instant)

**Best for**: Development, testing, private/offline generation.

### Requirements
- GPU: RTX 4090 (24GB VRAM minimum) or similar high-end NVIDIA
- Docker + NVIDIA Container Runtime
- 100GB free disk (for model cache + outputs)
- Azure keys (free tier: 500K chars/mo Content Safety, $16/1M for TTS)

### Setup (5 minutes)

```bash
# 1. Clone repo
git clone <your-fork> eternal-orisa-loom-v8
cd eternal-orisa-loom-v8

# 2. Configure Azure keys
cp env.example .env
# Edit .env:
#   SPEECH_KEY=your_azure_speech_key_here
#   SPEECH_REGION=eastus2
#   CONTENT_SAFETY_KEY=your_content_safety_key_here

# 3. Build & launch
./QUICKSTART.sh
# Or manually:
docker compose up --build -d

# 4. Test
docker compose exec loom-conductor python /work/launch_local.py --beats 1

# 5. Watch eternal video grow
ffplay output/eternal/eternal.mp4
```

### Monitoring
```bash
# Logs
docker compose logs -f loom-conductor

# CPU/GPU usage
nvidia-smi watch -n 1

# Eternal video size
watch -n 5 'ls -lh output/eternal/eternal.mp4'

# Scroll state (tension, audit)
cat data/ashe_scroll.json | jq '.story_arc'
```

### Stop & Cleanup
```bash
docker compose down
docker image rm eternal-orisa-loom-v8:latest  # Free ~4GB
```

### Costs
- **Compute**: $0 (amortized GPU cost, e.g., $600/3yr RTX 4090 ≈ $0.05/beat if used 1000hr/yr)
- **Azure TTS**: $0.0024 per beat (150 chars, neural voice)
- **Azure Content Safety**: $0 (free tier)
- **Total**: ~$0.0024/beat + compute amortization

---

## Path B: Akash H100 Swarm ($0.03/beat, Decentralized)

**Best for**: Scaling, 24/7 uptime without local GPU, cost transparency.

### Requirements
- Akash CLI (`akash` binary)
- Akash wallet with ~50 AKT (cost: $22 at $0.44/AKT)
- Azure keys (same as Path A)

### Setup (10 minutes + blockchain confirmation)

#### 1. Install Akash CLI
```bash
# https://docs.akash.network/install
# macOS: brew install akash
# Linux: download from https://github.com/akashnetwork/akash/releases
```

#### 2. Create/Import Wallet
```bash
akash keys add eternal-orisa-wallet

# Or restore from seed:
akash keys add eternal-orisa-wallet --recover
# Paste mnemonic when prompted
```

#### 3. Fund Wallet
Get 50+ AKT from exchange → Send to wallet address:
```bash
akash keys show eternal-orisa-wallet -a
# Output: akash1xxxxxxxxxxxxx
```

#### 4. Deploy to Swarm
```bash
cd eternal-orisa-loom-v8/akash

# Edit deploy.sh if wallet name differs
WALLET_NAME="eternal-orisa-wallet"

# Launch
bash deploy.sh
```

Script does:
1. Checks wallet balance (needs ~50 AKT)
2. Creates deployment (SDL manifest)
3. Waits for provider bids
4. Accepts first H100 bid
5. Outputs service URLs when lease is active

#### 5. Monitor
```bash
akash query market lease list \
  --owner $(akash keys show eternal-orisa-wallet -a) \
  --chain-id akashnet-2 \
  --node tcp://rpc.akashnet-2.com:443
```

Service URLs (vLLM, HunyuanVideo APIs) appear in lease details → use them like local endpoints.

### Costs (Per Beat)
| Component | Cost |
|-----------|------|
| H100 compute (20sec @ 200 uakt/min) | ~$0.01 |
| vLLM warmup (first run) | ~$0.01 |
| Azure TTS (150 chars) | $0.0024 |
| **Total** | **~$0.01–$0.03** |

### Billing
- AKT deducted per minute of active lease
- Top-up anytime: add more AKT, update deployment bid
- Shutdown: cancel lease → AKT returned

---

## Path C: Azure Entra + M365 E5 ($57/mo, Enterprise)

**Best for**: Enterprise auditing, Zero Trust compliance, multi-tenant.

### Requirements
- Azure subscription with M365 E5 (or Entra ID P1+)
- Entra app registration with service principal

### Setup (20 minutes)

#### 1. Create App Registration
Azure Portal → Entra ID → App registrations → New
- Name: `eternal-orisa-loom`
- Redirect URI: `http://localhost:8080/callback` (ignored for service principal)

#### 2. Create Service Principal
In app registration → Certificates & secrets → New client secret
- Expiry: 24 months
- Copy: Client ID, Tenant ID, Secret value

#### 3. Grant Permissions
Azure Portal → Cognitive Services → Access Control (IAM)
- Add role assignment: Service principal → Cognitive Services User

#### 4. Update Code
In `work/launch_local.py`, replace requests with MSAL:

```python
from msal import PublicClientApplication
import requests

def get_azure_token():
    """Authenticate via service principal."""
    app = PublicClientApplication(
        client_id="your_client_id",
        authority="https://login.microsoftonline.com/your_tenant_id"
    )
    token = app.acquire_token_for_client(
        scopes=["https://cognitiveservices.azure.com/.default"]
    )
    return token["access_token"]

def call_azure_api(endpoint, token):
    """Use token for Content Safety / TTS."""
    headers = {"Authorization": f"Bearer {token}"}
    # ... rest of API call
```

#### 5. Deploy
Standard Docker setup with Entra token env var:

```bash
export AZURE_CLIENT_ID="..."
export AZURE_CLIENT_SECRET="..."
export AZURE_TENANT_ID="..."

docker compose up --build -d
```

### Audit Trail
- Entra Sign-in Logs: Track all API calls
- Conditional Access: Enforce device compliance
- Microsoft Defender: Threat detection
- Compliance: SOC 2, HIPAA, PCI-DSS audit logs

### Costs
- **M365 E5**: $57/user/mo (amortized to service principal)
- **Azure TTS**: $0.0024/beat
- **Compute**: Azure Container Instances ($0.02/vCPU/hr) or Kubernetes

---

## Path D: Hybrid (Local vLLM + Azure Safety)

**Best for**: Budget-conscious, offline LLM generation, cloud safety gates.

### Requirements
- GPU: RTX 3090+ (20GB VRAM)
- Azure Content Safety + Speech keys
- Docker

### Setup

```bash
# Same as Path A, but:
# - vLLM runs locally (free)
# - TTS + Safety via Azure cloud (metered)

docker compose up --build -d

# Monitor costs
echo "Beat cost = ($16/1M chars) × char_count"
echo "At 150 chars/beat: $0.0024/beat"
```

### Costs
- **Compute**: $0 (local GPU)
- **Azure TTS**: $0.0024/beat
- **Azure Safety**: $0 (free tier)
- **Total**: ~$0.0024/beat

---

## Decision Matrix

| Criterion | Path A (RTX) | Path B (Akash) | Path C (Entra) | Path D (Hybrid) |
|-----------|---|---|---|---|
| **Cost/beat** | $0.0024 | $0.01–$0.03 | $57/mo + $0.0024 | $0.0024 |
| **Latency** | 30–60sec | 10–30sec | 20–60sec | 30–90sec |
| **Setup time** | 5 min | 10 min | 20 min | 5 min |
| **GPU required** | Yes (RTX 4090) | No | No | Yes (RTX 3090+) |
| **24/7 uptime** | Manual | Provider-managed | Azure-managed | Manual |
| **Audit trail** | File-based | Akash blockchain | Entra logs | File-based |
| **Best for** | Local dev | Scaling | Enterprise | Budget local |

---

## Post-Deployment

### Monitor Eternal Video Growth
```bash
# Local
watch -n 10 'ls -lh output/eternal/eternal.mp4'

# Akash (download via lease endpoint)
curl https://<lease-domain>/output/eternal/eternal.mp4 > eternal.mp4
```

### Check Tension & Audit
```bash
# Local
cat data/ashe_scroll.json | jq '.story_arc.tension'
cat data/ashe_scroll.json | jq '.safety_audit_log | .[-3:]'

# Akash (SSH or download scroll)
```

### Escalation Queue
If tension > 85, beats are queued for review:
```bash
cat data/review/queue.json
```

### Scale Akash Deployment
Edit `akash/sdl.yaml`:
```yaml
workloads:
  - count: 3  # Run 3 parallel loom instances
```

Redeploy: `bash deploy.sh`

### Stop & Cleanup

**Path A (Local):**
```bash
docker compose down
docker system prune -a  # Free up GPU memory
```

**Path B (Akash):**
```bash
akash tx deployment close \
  --dseq <deployment_seq> \
  --from eternal-orisa-wallet \
  --chain-id akashnet-2 \
  --node tcp://rpc.akashnet-2.com:443
```

**Path C (Entra):**
```bash
# Keep running or schedule via Azure Logic Apps
```

---

## Troubleshooting

| Issue | Path A | Path B | Path C | Path D |
|-------|--------|--------|--------|--------|
| vLLM OOM | Reduce batch size, `--max-model-len 4096` | Increase H100 bid | Use lower-tier VM | Reduce to RTX 2080 |
| TTS quota exceeded | Azure free tier resets monthly | Pay-as-you-go | Included in E5 | Azure free tier |
| Safety gate too strict | Lower severity threshold to 3 | Same | Adjust policy | Same |
| Akash lease expires | N/A | Redeploy or top up AKT | N/A | N/A |
| Eternal video huge | Prune old beats, re-compress | Download & delete | Archive to blob | Local disk cleanup |

---

## Next Steps

1. **Choose path** → Run setup above
2. **Test** → Generate 1–5 beats, verify outputs
3. **Customize** → Edit `ashe_scroll.json` for your character/story
4. **Scale** → Deploy to production path (B/C)
5. **Monitor** → Track costs, tension, audit logs

Ẹ̀ṣọ̀ awaits the first prompt. Thunder unbroken. ⚡🚪♾️
