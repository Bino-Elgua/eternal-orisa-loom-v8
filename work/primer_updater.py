#!/usr/bin/env python3
"""
work/primer_updater.py — Frame Extraction + Fallback Generation
Extracts first frame from video for next iteration, or generates via Stable Diffusion.
"""

import os
import subprocess
from pathlib import Path


def extract_first_frame(video_path: str, output_frame: str) -> bool:
    """
    Extract first frame from video using FFmpeg.
    Used to seed next beat's visual continuity.
    """
    
    try:
        if not os.path.exists(video_path):
            print(f"⚠️  Video not found: {video_path}")
            return False
        
        os.makedirs(os.path.dirname(output_frame), exist_ok=True)
        
        print(f"📸 Extracting frame from {os.path.basename(video_path)}...")
        
        cmd = [
            "ffmpeg",
            "-i", video_path,
            "-vf", "fps=1",
            "-vframes", "1",
            output_frame,
            "-y"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0 and os.path.exists(output_frame):
            size_kb = os.path.getsize(output_frame) / 1024
            print(f"✓ Frame: {output_frame} ({size_kb:.1f}KB)")
            return True
        else:
            print(f"⚠️  Frame extraction failed: {result.stderr}")
            return False
    
    except subprocess.TimeoutExpired:
        print(f"⚠️  Frame extraction timeout")
        return False
    except Exception as e:
        print(f"❌ Frame extraction error: {e}")
        return False


def generate_primer_fallback(output_frame: str) -> bool:
    """
    Generate primer frame via Stable Diffusion if extraction fails.
    Fallback ensures loop never stalls on missing visuals.
    """
    
    try:
        print(f"⚡ Primer generation via Stable Diffusion...")
        
        os.makedirs(os.path.dirname(output_frame), exist_ok=True)
        
        # Call Stable Diffusion via subprocess
        cmd = ["python", "/work/generate_primer.py"]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0 and os.path.exists(output_frame):
            print(f"✓ Primer forged: {output_frame}")
            return True
        else:
            print(f"⚠️  Primer generation failed")
            return False
    
    except subprocess.TimeoutExpired:
        print(f"⚠️  Primer generation timeout (300sec)")
        return False
    except Exception as e:
        print(f"❌ Primer error: {e}")
        return False


def ensure_primer_exists(primer_path: str = "/data/primer/frame_0001.png") -> str:
    """
    Ensure primer frame exists. Try extraction from video, fallback to gen.
    Returns: path to primer frame (or creates one).
    """
    
    if os.path.exists(primer_path):
        print(f"⚓ Primer exists: {primer_path}")
        return primer_path
    
    # Try extracting from recent clip
    clip_path = "/data/clip.mp4"
    if os.path.exists(clip_path):
        if extract_first_frame(clip_path, primer_path):
            return primer_path
    
    # Fallback: generate via SD
    if generate_primer_fallback(primer_path):
        return primer_path
    
    # Last resort: create blank image
    print(f"⚠️  Creating blank primer fallback...")
    try:
        from PIL import Image
        img = Image.new("RGB", (512, 512), color=(32, 0, 0))  # Crimson-dark
        img.save(primer_path)
        print(f"✓ Blank primer: {primer_path}")
        return primer_path
    except Exception as e:
        print(f"❌ Primer creation failed: {e}")
        return primer_path


if __name__ == "__main__":
    import sys
    
    video = sys.argv[1] if len(sys.argv) > 1 else "/data/clip.mp4"
    frame = sys.argv[2] if len(sys.argv) > 2 else "/data/primer/frame_0002.png"
    
    success = extract_first_frame(video, frame)
    if not success:
        generate_primer_fallback(frame)
