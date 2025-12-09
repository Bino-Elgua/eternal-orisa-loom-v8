#!/usr/bin/env python3
"""
work/launch_local.py — Safety-Gated Conductor
Orchestrates: beat → TTS → video → stitch → eternal loop.
Azure Content Safety gates every prompt.
"""

import os
import json
import time
import subprocess
import requests
import argparse
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, validator
from safety_guard import check_content_safety
from scroll_manager import load_scroll, save_scroll, update_tension, append_to_hash_chain, audit_safety
from beat_caller import generate_beat


class BeatSchema(BaseModel):
    """Validated beat structure with safety checks."""
    id: str
    dialogue: str
    prosody_rate: str
    prosody_pitch: str
    camera_move: str
    next_tension: int
    
    @validator('dialogue')
    def validate_dialogue(cls, v):
        """Azure Content Safety check on dialogue."""
        if check_content_safety(v):
            raise ValueError("Blocked: Harmful content detected")
        return v


def ensure_vllm_ready(timeout=60) -> bool:
    """Wait for vLLM to be ready at localhost:8080."""
    start = time.time()
    while time.time() - start < timeout:
        try:
            resp = requests.get("http://localhost:8080/health", timeout=2)
            if resp.status_code == 200:
                print("✓ vLLM ready")
                return True
        except:
            pass
        time.sleep(2)
    
    print("❌ vLLM not responding after 60sec")
    return False


def run_beat_cycle(beat_num: int) -> None:
    """
    Single beat generation cycle:
    1. Load scroll + generate beat via Hunyuan-Large
    2. TTS (Azure neural) with char counting
    3. HunyuanVideo I2V
    4. Stitch + append to eternal video
    5. Update scroll, log safety audit
    """
    
    print(f"\n⚡ === BEAT {beat_num} === {datetime.utcnow().isoformat()}")
    
    try:
        # 1. Load scroll & generate beat
        scroll = load_scroll()
        tension = scroll["story_arc"]["tension"]
        
        beat_data = generate_beat(scroll, tension)
        beat = BeatSchema(**beat_data)
        
        # Save beat to disk for downstream
        beat_file = "/data/beat.json"
        with open(beat_file, "w") as f:
            json.dump(beat.model_dump(), f, ensure_ascii=False)
        
        # 2. TTS (with char count ledger)
        print("2️⃣  TTS...")
        char_count = len(beat.dialogue)
        tts_cost = (16 / 1e6) * char_count
        print(f"   Dialogue: '{beat.dialogue}' ({char_count} chars)")
        print(f"   Cost: ${tts_cost:.6f} (neural, $16/1M chars)")
        
        subprocess.run(
            ["python", "/work/tts_glue.py", "--input", beat_file, "--output", "/data/audio.wav"],
            check=False
        )
        
        # 3. HunyuanVideo I2V
        print("3️⃣  HunyuanVideo I2V...")
        subprocess.run(
            ["python", "/work/video_glue.py", "--beat", beat_file, "--output", "/data/clip.mp4"],
            check=False
        )
        
        # 4. Stitch + eternal append
        print("4️⃣  Stitch...")
        subprocess.run(
            ["python", "/work/stitcher_flow.py", "/data/clip.mp4", "/data/audio.wav",
             "--output", "/data/stitched.mp4", "--eternal", "/output/eternal/eternal.mp4"],
            check=False
        )
        
        # 5. Update scroll & audit
        print("5️⃣  Update scroll...")
        update_tension(scroll, beat.next_tension - tension)
        append_to_hash_chain(scroll, beat.id, "/data/stitched.mp4")
        
        # Safety audit
        is_blocked = check_content_safety(beat.dialogue)
        audit_safety(scroll, beat.id, is_blocked, scroll["story_arc"]["tension"])
        
        save_scroll(scroll)
        
        # Escalation check
        if scroll["story_arc"]["tension"] > 85:
            print(f"⚠️  Tension {scroll['story_arc']['tension']} > 85: Escalate to /data/review/queue.json")
            os.makedirs("/data/review", exist_ok=True)
            with open("/data/review/queue.json", "a") as f:
                json.dump({"beat_id": beat.id, "tension": scroll["story_arc"]["tension"]}, f)
                f.write("\n")
        
        print(f"✓ Beat {beat_num} complete: tension={scroll['story_arc']['tension']}")
    
    except Exception as e:
        print(f"❌ Beat {beat_num} failed: {e}")
        import traceback
        traceback.print_exc()


def run_forever(beats: int = 1, loop: bool = False) -> None:
    """
    Main loop: generate beats eternally or up to N beats.
    """
    
    print("🚪 Loom initialized. Ẹ̀ṣọ̀ awaits.")
    
    # Ensure primer exists on startup
    print("🔨 Checking primer...")
    subprocess.run(["python", "/work/primer_updater.py"], check=False)
    
    # Wait for vLLM
    if not ensure_vllm_ready(timeout=60):
        print("❌ vLLM not ready. Start with: docker compose up")
        return
    
    beat_num = 0
    while True:
        beat_num += 1
        run_beat_cycle(beat_num)
        
        if not loop and beat_num >= beats:
            print(f"\n✓ Generated {beats} beat(s). Exiting.")
            break
        
        print(f"⏱️  Waiting 10sec before next beat...")
        time.sleep(10)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--beats", type=int, default=1, help="Number of beats to generate")
    parser.add_argument("--loop", default="false", help="'forever' or 'false'")
    parser.add_argument("--safety-gate", default="true", help="Enable content safety checks")
    args = parser.parse_args()
    
    loop_forever = args.loop.lower() == "forever"
    run_forever(beats=args.beats, loop=loop_forever)
