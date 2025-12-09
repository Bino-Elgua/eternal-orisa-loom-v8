#!/bin/bash
# akash/deploy.sh — Wallet-Funded Ignition
# Deploy to Akash H100 swarm for GPU scaling.

set -e

CHAIN_ID="akashnet-2"
RPC_URL="tcp://rpc.akashnet-2.com:443"
WALLET_NAME="eternal-orisa-wallet"

echo "🚀 Akash Deployment Script (Eternal Orisa Loom v8)"
echo "=================================================="

# 1. Check akash CLI
if ! command -v akash &> /dev/null; then
    echo "❌ akash CLI not found. Install: https://docs.akash.network/install"
    exit 1
fi

# 2. Create/import wallet
echo "1️⃣  Checking wallet..."
if ! akash keys show $WALLET_NAME &> /dev/null; then
    echo "   Creating new wallet: $WALLET_NAME"
    akash keys add $WALLET_NAME
    echo "   ⚠️  Save your seed phrase!"
else
    echo "   ✓ Wallet exists: $WALLET_NAME"
fi

WALLET_ADDR=$(akash keys show $WALLET_NAME -a)
echo "   Address: $WALLET_ADDR"

# 3. Check balance
echo ""
echo "2️⃣  Checking balance..."
BALANCE=$(akash query bank balances $WALLET_ADDR --chain-id $CHAIN_ID --node $RPC_URL | grep amount | head -1 | grep -oE '[0-9]+' | head -1)
echo "   Balance: ${BALANCE:-0} uakt"

if [ -z "$BALANCE" ] || [ "$BALANCE" -lt 5000000 ]; then
    echo "   ⚠️  Low balance. Send AKT to: $WALLET_ADDR"
    echo "   Need ~50 AKT for H100 deployments"
    exit 1
fi

# 4. Create deployment
echo ""
echo "3️⃣  Creating deployment..."
cd "$(dirname "$0")"  # akash/ dir

DEPLOYMENT=$(akash tx deployment create sdl.yaml \
    --from $WALLET_NAME \
    --chain-id $CHAIN_ID \
    --fees 5000uakt \
    --node $RPC_URL \
    -y | grep "txhash" | grep -oE '[a-zA-Z0-9]+$')

if [ -z "$DEPLOYMENT" ]; then
    echo "   ❌ Deployment creation failed"
    exit 1
fi

echo "   ✓ Deployment ID: $DEPLOYMENT"
echo "   (Wait ~30sec for chain confirmation)"

# 5. Wait for bids
echo ""
echo "4️⃣  Waiting for provider bids..."
sleep 30

BIDS=$(akash query market bid list --owner $WALLET_ADDR --chain-id $CHAIN_ID --node $RPC_URL 2>/dev/null || echo "")
echo "   Bids: $(echo $BIDS | grep -c '"bid"' || echo 0) providers bidding"

# 6. Accept first bid
echo ""
echo "5️⃣  Accepting first bid..."
PROVIDER=$(akash query market bid list --owner $WALLET_ADDR --chain-id $CHAIN_ID --node $RPC_URL | grep provider_address | head -1 | grep -oE 'akash1[a-z0-9]+' || true)

if [ -z "$PROVIDER" ]; then
    echo "   ⚠️  No bids yet. Check back in 1-2 minutes."
    echo "   Command: akash query market lease list --owner $WALLET_ADDR --chain-id $CHAIN_ID --node $RPC_URL"
    exit 0
fi

# Build SDL hash for bid acceptance
SDL_HASH=$(cat sdl.yaml | sha256sum | cut -d' ' -f1)

echo "   Provider: $PROVIDER"
echo "   Accepting bid..."

akash tx market lease create \
    --owner $WALLET_ADDR \
    --dseq $DEPLOYMENT \
    --gseq 1 \
    --oseq 1 \
    --provider $PROVIDER \
    --from $WALLET_NAME \
    --chain-id $CHAIN_ID \
    --fees 5000uakt \
    --node $RPC_URL \
    -y || echo "⚠️  Lease creation may be pending"

# 7. Wait for lease
echo ""
echo "6️⃣  Waiting for lease to be ready..."
sleep 15

LEASE=$(akash query market lease list --owner $WALLET_ADDR --chain-id $CHAIN_ID --node $RPC_URL 2>/dev/null | grep state | head -1)
echo "   Lease state: $LEASE"

echo ""
echo "✓ Deployment submitted!"
echo ""
echo "Monitor with:"
echo "  akash query market lease list --owner $WALLET_ADDR --chain-id $CHAIN_ID --node $RPC_URL"
echo ""
echo "Service URLs will appear in lease details after activation (2-5 min)."
