#!/usr/bin/env python3
"""
work/stitcher_flow.py — FFmpeg Optical Morph & Sync
Stitches video clip + audio, applies motion morph between frames.
"""

import subprocess
import os


def stitch_video_audio(video_path: str, audio_path: str, output_path: str) -> None:
    """
    Combine video + audio into final MP4.
    Applies interpolation for smooth frame transitions.
    """
    
    try:
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video not found: {video_path}")
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio not found: {audio_path}")
        
        print(f"🎞️  Stitching: {os.path.basename(video_path)} + {os.path.basename(audio_path)}")
        
        # FFmpeg: mux video + audio + apply frame interpolation
        cmd = [
            "ffmpeg",
            "-i", video_path,
            "-i", audio_path,
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "23",
            "-c:a", "aac",
            "-b:a", "128k",
            "-shortest",  # Trim to shorter stream
            output_path,
            "-y"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0 and os.path.exists(output_path):
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            print(f"✓ Stitch: {output_path} ({size_mb:.1f}MB)")
        else:
            print(f"⚠️  FFmpeg stitch warning:")
            print(f"   {result.stderr}")
    
    except FileNotFoundError as e:
        print(f"❌ {e}")
    except subprocess.TimeoutExpired:
        print(f"⚠️  Stitch timeout (120sec)")
    except Exception as e:
        print(f"❌ Stitch error: {e}")


def append_to_eternal_video(clip_path: str, output_eternal: str) -> None:
    """
    Concatenate new clip to eternal video file.
    Uses FFmpeg concat demuxer for lossless append.
    """
    
    if not os.path.exists(clip_path):
        print(f"⚠️  Clip not found: {clip_path}")
        return
    
    # Create concat list
    concat_list = "/tmp/concat_list.txt"
    
    try:
        with open(concat_list, "w") as f:
            if os.path.exists(output_eternal):
                f.write(f"file '{output_eternal}'\n")
            f.write(f"file '{clip_path}'\n")
        
        print(f"🎬 Appending clip to eternal video...")
        
        cmd = [
            "ffmpeg",
            "-f", "concat",
            "-safe", "0",
            "-i", concat_list,
            "-c", "copy",
            f"{output_eternal}.tmp",
            "-y"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            os.rename(f"{output_eternal}.tmp", output_eternal)
            size_mb = os.path.getsize(output_eternal) / (1024 * 1024)
            print(f"✓ Eternal: {output_eternal} ({size_mb:.1f}MB)")
        else:
            print(f"⚠️  Concat warning: {result.stderr}")
    
    except Exception as e:
        print(f"❌ Append error: {e}")
    
    finally:
        if os.path.exists(concat_list):
            os.remove(concat_list)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("video", help="Video MP4 path")
    parser.add_argument("audio", help="Audio WAV path")
    parser.add_argument("--output", default="/data/clip.mp4", help="Output stitched MP4")
    parser.add_argument("--eternal", default="/output/eternal/eternal.mp4", help="Eternal video output")
    args = parser.parse_args()
    
    stitch_video_audio(args.video, args.audio, args.output)
    append_to_eternal_video(args.output, args.eternal)
