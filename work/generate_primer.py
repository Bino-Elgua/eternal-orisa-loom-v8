#!/usr/bin/env python3
"""
work/generate_primer.py — Stable Diffusion Primer Summon
Generates the first frame (Yoruba warrior sigil) via diffusers lib.
Fallback if base64 embed or extraction fails.
"""

import os
import torch
from pathlib import Path


def generate_primer():
    """
    Generate Ẹ̀ṣọ̀'s sigil frame via Stable Diffusion.
    Prompt: tall Yoruba warrior, crimson dusk, lightning scar, tribal markings.
    Output: 512x512 PNG to /data/primer/frame_0001.png
    """
    
    os.makedirs("/data/primer", exist_ok=True)
    
    try:
        from diffusers import StableDiffusionPipeline
        
        print("🎨 Initializing Stable Diffusion...")
        
        # Load SD v1.5 (runwayml community model)
        pipe = StableDiffusionPipeline.from_pretrained(
            "runwayml/stable-diffusion-v1-5",
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
        )
        
        # Move to GPU if available
        if torch.cuda.is_available():
            pipe = pipe.to("cuda")
            print("⚡ GPU available—accelerating generation")
        else:
            print("⚠️  GPU not available—using CPU (slow)")
        
        # The sacred prompt: Ẹ̀ṣọ̀ at the crossroads
        prompt = (
            "tall Yoruba warrior in crimson beads and red-black attire, "
            "lightning scar glowing across bare chest, broken double-axe at feet, "
            "ancient Ọ̀yọ́ crossroads at golden-hour dusk, storm clouds boiling, "
            "detailed tribal markings, fierce unblinking gaze, dramatic rim lighting, "
            "photorealistic, high detail, 8k, cinematic composition"
        )
        
        negative_prompt = (
            "blurry, lowres, deformed, extra limbs, text, watermark"
        )
        
        print(f"📜 Prompt: {prompt[:60]}...")
        print("🔨 Generating (20 steps, may take 1-3 min)...")
        
        image = pipe(
            prompt,
            negative_prompt=negative_prompt,
            num_inference_steps=20,
            guidance_scale=7.5
        ).images[0]
        
        # Save to primer directory
        output_path = "/data/primer/frame_0001.png"
        image.save(output_path)
        
        size_kb = os.path.getsize(output_path) / 1024
        print(f"⚡ Primer forged: {output_path} ({size_kb:.1f}KB)")
        print(f"   Ẹ̀ṣọ̀ stands ready at the crossroads.")
        
        return output_path
    
    except ImportError:
        print("⚠️  diffusers not installed. Install: pip install diffusers")
        return None
    except torch.cuda.OutOfMemoryError:
        print("❌ GPU out of memory—reduce resolution or use CPU")
        return None
    except Exception as e:
        print(f"❌ Primer generation failed: {e}")
        return None


if __name__ == "__main__":
    result = generate_primer()
    if result:
        print(f"✓ Primer ready: {result}")
    else:
        print("✗ Primer generation failed")
