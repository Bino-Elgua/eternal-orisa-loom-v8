#!/usr/bin/env python3
"""
work/video_glue.py — HunyuanVideo-1.5 Image-to-Video Call
Converts primer frame + beat to 5-second video clip.
"""

import json
import os
import sys
import subprocess
from pathlib import Path


def call_hunyuan_video(primer_frame: str, beat: dict, output_video: str) -> None:
    """
    Call HunyuanVideo-1.5 inference to generate 5-second clip from frame.
    
    HunyuanVideo-1.5 setup (from cloned repo):
    - Model: tencent/HunyuanVideo-1.5 (8.3B params)
    - Inference: ~45sec on RTX 4090 for 5-sec clip
    - I2V: Takes frame + prompt, outputs MP4
    """
    
    # Build visual prompt from beat + world
    visual_prompt = f"""
Continuation: A {beat.get('dialogue', 'silent')} moment.
Camera: {beat.get('camera_move', 'static')}
Lighting: Crimson dusk, obsidian shadow, gold lightning flashes
Quality: cinematic, photorealistic, 720p, 5-second clip
"""
    
    try:
        # Check if primer exists
        if not os.path.exists(primer_frame):
            raise FileNotFoundError(f"Primer not found: {primer_frame}")
        
        print(f"🎬 HunyuanVideo: Generating 5-sec I2V from {primer_frame}")
        print(f"   Prompt: {visual_prompt.strip()}")
        
        # Call HunyuanVideo inference
        # Assumes the repo is cloned at /app/HunyuanVideo-1.5
        cmd = [
            "python", "/app/HunyuanVideo-1.5/inference.py",
            "--input_image", primer_frame,
            "--prompt", visual_prompt,
            "--output_path", output_video,
            "--num_inference_steps", "30",
            "--guidance_scale", "7.5"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0 and os.path.exists(output_video):
            size_mb = os.path.getsize(output_video) / (1024 * 1024)
            print(f"✓ Video: {output_video} ({size_mb:.1f}MB)")
        else:
            print(f"⚠️  HunyuanVideo inference failed or output missing.")
            print(f"   stdout: {result.stdout}")
            print(f"   stderr: {result.stderr}")
            _generate_blank_video(output_video, duration=5)
    
    except FileNotFoundError as e:
        print(f"❌ {e}")
        _generate_blank_video(output_video, duration=5)
    except subprocess.TimeoutExpired:
        print(f"⚠️  HunyuanVideo timeout. Generating blank fallback...")
        _generate_blank_video(output_video, duration=5)
    except Exception as e:
        print(f"❌ HunyuanVideo error: {e}")
        _generate_blank_video(output_video, duration=5)


def _generate_blank_video(output_path: str, duration: float = 5.0, width: int = 720, height: int = 480):
    """Generate a blank/test video using FFmpeg if HunyuanVideo fails."""
    try:
        subprocess.run([
            "ffmpeg",
            "-f", "lavfi",
            "-i", f"color=c=black:s={width}x{height}:d={duration}",
            "-f", "lavfi",
            "-i", f"anullsrc=r=44100:cl=mono:d={duration}",
            "-pix_fmt", "yuv420p",
            "-c:v", "libx264",
            "-c:a", "aac",
            output_path, "-y"
        ], check=True, capture_output=True, timeout=30)
        print(f"⚠️  Fallback: blank {width}x{height} video → {output_path}")
    except Exception as e:
        print(f"❌ Fallback video generation failed: {e}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--beat", required=True, help="Beat JSON path")
    parser.add_argument("--output", required=True, help="Output MP4 path")
    parser.add_argument("--primer", default="/data/primer/frame_0001.png", help="Primer frame")
    args = parser.parse_args()
    
    with open(args.beat, "r") as f:
        beat = json.load(f)
    
    call_hunyuan_video(args.primer, beat, args.output)
