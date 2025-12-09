#!/usr/bin/env python3
"""
work/scroll_manager.py — Audited Oracle (Hash-Locked v7)
Manages ashe_scroll.json state, tension tracking, frame lineage.
"""

import json
import os
import hashlib
from datetime import datetime
from pathlib import Path


SCROLL_PATH = "/data/ashe_scroll.json"
BEAT_PATH = "/data/beat.json"


def load_scroll():
    """Load the eternal scroll from disk."""
    if os.path.exists(SCROLL_PATH):
        with open(SCROLL_PATH, "r") as f:
            return json.load(f)
    
    # Default v8 scroll if missing
    return {
        "version": "v8",
        "character_dna": {
            "name": "Ẹ̀ṣọ̀ the Thunder-Bearer",
            "appearance": "tall Yoruba warrior, red-black beads, lightning scar across chest",
            "voice": "en-US-ArthurNeural",
            "emotion_baseline": 60,
            "rage_pitch": "+15%",
            "whisper_rate": "-20%"
        },
        "world_dna": {
            "setting": "ancient Ọ̀yọ́ crossroads at dusk",
            "palette": "crimson, obsidian, gold lightning",
            "camera_grammar": "slow dolly, dutch angles when angry"
        },
        "story_arc": {
            "tension": 15,
            "unresolved": ["stolen crown", "betrayed twin", "final storm"],
            "chekhov_guns": ["broken double-axe", "blood oath drum"]
        },
        "last_frames": "/data/primer/frame_0001.png",
        "hash_chain": [],
        "safety_audit_log": []
    }


def save_scroll(scroll):
    """Persist scroll to disk with timestamp."""
    scroll["last_updated"] = datetime.utcnow().isoformat()
    with open(SCROLL_PATH, "w") as f:
        json.dump(scroll, f, indent=2, ensure_ascii=False)
    print(f"📜 Scroll saved: {SCROLL_PATH}")


def update_tension(scroll, delta: int):
    """Increment tension (clamped 0-100)."""
    current = scroll["story_arc"]["tension"]
    new_tension = max(0, min(100, current + delta))
    scroll["story_arc"]["tension"] = new_tension
    print(f"📊 Tension: {current} → {new_tension}")
    return new_tension


def hash_frame(frame_path: str) -> str:
    """Hash a frame file for lineage tracking."""
    try:
        with open(frame_path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()[:16]
    except:
        return "unknown"


def append_to_hash_chain(scroll, beat_id: str, frame_path: str):
    """Record beat + frame hash for auditing."""
    entry = {
        "beat_id": beat_id,
        "frame_hash": hash_frame(frame_path),
        "timestamp": datetime.utcnow().isoformat()
    }
    scroll["hash_chain"].append(entry)
    if len(scroll["hash_chain"]) > 1000:
        scroll["hash_chain"] = scroll["hash_chain"][-1000:]
    print(f"⛓️  Hash chain: {entry['beat_id']} → {entry['frame_hash']}")


def audit_safety(scroll, beat_id: str, check_result: bool, tension: int):
    """Log safety checks to audit trail."""
    entry = {
        "beat_id": beat_id,
        "blocked": check_result,
        "tension": tension,
        "timestamp": datetime.utcnow().isoformat()
    }
    scroll["safety_audit_log"].append(entry)
    if len(scroll["safety_audit_log"]) > 5000:
        scroll["safety_audit_log"] = scroll["safety_audit_log"][-5000:]
    print(f"🔐 Audit: {beat_id} {'blocked' if check_result else 'cleared'}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--update":
        if len(sys.argv) > 2:
            beat_file = sys.argv[2]
            if os.path.exists(beat_file):
                with open(beat_file, "r") as f:
                    beat = json.load(f)
                scroll = load_scroll()
                update_tension(scroll, beat.get("next_tension", 5))
                append_to_hash_chain(scroll, beat.get("id", "unknown"), "/data/clip.mp4")
                save_scroll(scroll)
