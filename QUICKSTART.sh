#!/bin/bash
# QUICKSTART.sh — Launch the eternal loom (RTX local path)

set -e

echo "🚪 ETERNAL ORISA LOOM v8 — QUICKSTART"
echo "====================================="
echo ""

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Install from https://docker.com"
    exit 1
fi

echo "✓ Docker ready"

# Check env file
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠️  .env not found. Creating from template..."
    cp env.example .env
    echo "📝 Edit .env with your Azure keys:"
    echo "   - SPEECH_KEY (from Azure Portal)"
    echo "   - SPEECH_REGION (e.g., eastus2)"
    echo "   - CONTENT_SAFETY_KEY"
    echo "   - CONTENT_SAFETY_ENDPOINT"
    echo ""
    echo "Then run this script again."
    exit 1
fi

echo "✓ .env configured"

# Check Docker Compose
if ! command -v docker-compose &> /dev/null; then
    # Try docker compose instead (newer Docker)
    if ! docker compose version &> /dev/null; then
        echo "❌ Docker Compose not found"
        exit 1
    fi
    COMPOSE="docker compose"
else
    COMPOSE="docker-compose"
fi

echo "✓ Docker Compose ready"
echo ""

# Build & start
echo "🏗️  Building Docker image (may take 5-10 min)..."
$COMPOSE up --build -d

echo ""
echo "⏱️  Waiting 30sec for vLLM to initialize..."
sleep 30

# Check vLLM health
echo ""
echo "🔍 Checking vLLM health..."
MAX_ATTEMPTS=10
ATTEMPT=0
while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
    if curl -s http://localhost:8080/health > /dev/null 2>&1; then
        echo "✓ vLLM ready"
        break
    fi
    ATTEMPT=$((ATTEMPT+1))
    if [ $ATTEMPT -lt $MAX_ATTEMPTS ]; then
        echo "   Attempt $ATTEMPT/$MAX_ATTEMPTS... retrying in 5sec"
        sleep 5
    fi
done

if [ $ATTEMPT -eq $MAX_ATTEMPTS ]; then
    echo "⚠️  vLLM not responding. Check logs:"
    $COMPOSE logs loom-conductor | tail -20
    exit 1
fi

echo ""
echo "✓ Initialization complete!"
echo ""
echo "🎬 Running first beat test..."
$COMPOSE exec loom-conductor python /work/launch_local.py --beats 1

echo ""
echo "✓ First beat generated!"
echo ""
echo "📺 Watch output:"
echo "   docker compose logs -f loom-conductor"
echo ""
echo "🎥 Check eternal video:"
echo "   ls -lh output/eternal/eternal.mp4"
echo ""
echo "🔄 Run continuous generation:"
echo "   docker compose exec loom-conductor python /work/launch_local.py --loop forever"
echo ""
echo "🛑 Stop container:"
echo "   docker compose down"
echo ""
echo "Ẹ̀ṣọ̀ awaits. Thunder unbroken. ⚡"
