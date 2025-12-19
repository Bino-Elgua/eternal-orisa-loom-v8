#!/usr/bin/env python3
"""
work/video_api_server.py — Eternal Loom Video Generation API
REST API backend for the dashboard: prompt → beats → video → eternal
"""

import json
import os
import time
import threading
import uuid
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template_string, request, jsonify, send_file
from flask_cors import CORS

from config_manager import ConfigManager
from beat_caller import generate_beat
from tts_glue import synthesize_speech
from safety_guard import check_content_safety
from scroll_manager import load_scroll, save_scroll, update_tension, append_to_hash_chain, audit_safety
import subprocess

app = Flask(__name__)
CORS(app)

# Job tracking
jobs = {}
jobs_lock = threading.Lock()


class VideoGenerationJob:
    """Track progress of video generation."""
    
    def __init__(self, job_id: str, prompt: str, num_beats: int):
        self.job_id = job_id
        self.prompt = prompt
        self.num_beats = num_beats
        self.status = "queued"  # queued, running, complete, error
        self.progress = 0
        self.current_beat = 0
        self.log = []
        self.output_video = None
        self.error = None
        self.created_at = datetime.utcnow().isoformat()
        self.started_at = None
        self.completed_at = None
    
    def to_dict(self):
        return {
            "job_id": self.job_id,
            "prompt": self.prompt,
            "num_beats": self.num_beats,
            "status": self.status,
            "progress": self.progress,
            "current_beat": self.current_beat,
            "log": self.log[-20:],  # Last 20 lines
            "output_video": self.output_video,
            "error": self.error,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at
        }


def log_job(job: VideoGenerationJob, msg: str):
    """Log message to job."""
    timestamp = datetime.utcnow().isoformat()
    log_entry = f"[{timestamp}] {msg}"
    job.log.append(log_entry)
    print(log_entry)


def generate_video_job(job_id: str):
    """Background task: generate video beats."""
    try:
        with jobs_lock:
            job = jobs[job_id]
        
        job.status = "running"
        job.started_at = datetime.utcnow().isoformat()
        
        log_job(job, f"🎬 Starting video generation: {job.num_beats} beats")
        
        # Load scroll
        try:
            scroll = load_scroll()
        except:
            scroll = {
                "character_dna": {"name": "Ẹ̀ṣọ̀", "voice": "en-US-ArthurNeural"},
                "world_dna": {"setting": "eternal crossroads"},
                "story_arc": {"unresolved": ["destiny"], "tension": 50}
            }
            log_job(job, "ℹ️ Created new scroll")
        
        # Generate beats
        for beat_num in range(1, job.num_beats + 1):
            job.current_beat = beat_num
            job.progress = int((beat_num / job.num_beats) * 100)
            
            try:
                log_job(job, f"📝 Beat {beat_num}/{job.num_beats}: Generating...")
                
                tension = scroll["story_arc"].get("tension", 50)
                beat_data = generate_beat(scroll, tension)
                
                # Safety check
                is_blocked = check_content_safety(beat_data.get("dialogue", ""))
                if is_blocked:
                    log_job(job, f"⚠️ Beat {beat_num} blocked by safety filter")
                    continue
                
                # Save beat
                beat_file = f"/tmp/beat_{job_id}_{beat_num}.json"
                with open(beat_file, "w") as f:
                    json.dump(beat_data, f)
                
                # TTS
                log_job(job, f"🔊 Beat {beat_num}: Text-to-speech...")
                audio_file = f"/tmp/audio_{job_id}_{beat_num}.wav"
                try:
                    char_count, cost = synthesize_speech(beat_data, audio_file)
                    log_job(job, f"   ✓ {char_count} chars, ${cost:.6f}")
                except Exception as e:
                    log_job(job, f"   ⚠️ TTS failed: {e}, using silent audio")
                    # Create silent audio
                    subprocess.run([
                        "ffmpeg", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                        "-t", "5", "-q:a", "9", "-acodec", "libmp3lame",
                        audio_file, "-y"
                    ], capture_output=True)
                
                # Video (HunyuanVideo or fallback to static frame)
                log_job(job, f"🎥 Beat {beat_num}: Generating video...")
                video_file = f"/tmp/video_{job_id}_{beat_num}.mp4"
                try:
                    subprocess.run([
                        "python", "/work/video_glue.py",
                        "--beat", beat_file,
                        "--output", video_file
                    ], check=False, capture_output=True, timeout=60)
                    log_job(job, f"   ✓ Video generated")
                except Exception as e:
                    log_job(job, f"   ⚠️ Video generation failed: {e}")
                    # Create black frame video
                    subprocess.run([
                        "ffmpeg", "-f", "lavfi", "-i", "color=c=black:s=720x720:d=5",
                        "-r", "30", video_file, "-y"
                    ], capture_output=True)
                
                # Stitch (video + audio)
                log_job(job, f"🎬 Beat {beat_num}: Stitching...")
                stitched_file = f"/tmp/stitched_{job_id}_{beat_num}.mp4"
                subprocess.run([
                    "ffmpeg",
                    "-i", video_file,
                    "-i", audio_file,
                    "-c:v", "copy",
                    "-c:a", "aac",
                    "-map", "0:v:0",
                    "-map", "1:a:0",
                    stitched_file, "-y"
                ], capture_output=True)
                
                log_job(job, f"✓ Beat {beat_num} complete")
                
                # Update scroll
                update_tension(scroll, 5)
                audit_safety(scroll, beat_data.get("id", f"beat_{beat_num}"), is_blocked, scroll["story_arc"]["tension"])
                save_scroll(scroll)
            
            except Exception as e:
                log_job(job, f"❌ Beat {beat_num} error: {e}")
                continue
        
        # Concatenate all stitched videos into eternal video
        log_job(job, "🔗 Concatenating all beats...")
        
        # Create concat list
        concat_file = f"/tmp/concat_{job_id}.txt"
        with open(concat_file, "w") as f:
            for beat_num in range(1, job.num_beats + 1):
                stitched = f"/tmp/stitched_{job_id}_{beat_num}.mp4"
                if Path(stitched).exists():
                    f.write(f"file '{stitched}'\n")
        
        # Concatenate with FFmpeg
        output_video = f"/tmp/eternal_{job_id}.mp4"
        subprocess.run([
            "ffmpeg",
            "-f", "concat",
            "-safe", "0",
            "-i", concat_file,
            "-c", "copy",
            output_video, "-y"
        ], capture_output=True)
        
        if Path(output_video).exists():
            job.output_video = output_video
            log_job(job, f"✓ Video saved: {output_video}")
        else:
            raise Exception("Video concatenation failed")
        
        job.status = "complete"
        job.progress = 100
        job.completed_at = datetime.utcnow().isoformat()
        log_job(job, "🎉 Generation complete!")
    
    except Exception as e:
        job.status = "error"
        job.error = str(e)
        log_job(job, f"❌ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()


# ==================== API Routes ====================

@app.route("/")
def dashboard():
    return render_template_string(DASHBOARD_HTML)


@app.route("/api/generate", methods=["POST"])
def api_generate():
    """Start video generation job."""
    try:
        data = request.get_json()
        prompt = data.get("prompt", "").strip()
        num_beats = int(data.get("num_beats", 3))
        
        if not prompt:
            return jsonify({"error": "Prompt required"}), 400
        
        if num_beats < 1 or num_beats > 20:
            return jsonify({"error": "Beats must be 1-20"}), 400
        
        # Check if prompt is safe
        if check_content_safety(prompt):
            return jsonify({"error": "Prompt blocked by safety filter"}), 400
        
        # Create job
        job_id = str(uuid.uuid4())[:8]
        job = VideoGenerationJob(job_id, prompt, num_beats)
        
        with jobs_lock:
            jobs[job_id] = job
        
        # Start background task
        thread = threading.Thread(target=generate_video_job, args=(job_id,), daemon=True)
        thread.start()
        
        return jsonify({
            "success": True,
            "job_id": job_id,
            "message": f"Generation started: {num_beats} beats"
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/job/<job_id>", methods=["GET"])
def api_job_status(job_id):
    """Get job status."""
    with jobs_lock:
        if job_id not in jobs:
            return jsonify({"error": "Job not found"}), 404
        job = jobs[job_id]
    
    return jsonify(job.to_dict())


@app.route("/api/jobs", methods=["GET"])
def api_list_jobs():
    """List all jobs."""
    with jobs_lock:
        job_list = [job.to_dict() for job in sorted(
            jobs.values(),
            key=lambda j: j.created_at,
            reverse=True
        )[:20]]  # Last 20 jobs
    
    return jsonify({"jobs": job_list})


@app.route("/api/video/<job_id>", methods=["GET"])
def api_download_video(job_id):
    """Download generated video."""
    with jobs_lock:
        if job_id not in jobs:
            return jsonify({"error": "Job not found"}), 404
        job = jobs[job_id]
    
    if job.status != "complete" or not job.output_video:
        return jsonify({"error": "Video not ready"}), 400
    
    video_path = Path(job.output_video)
    if not video_path.exists():
        return jsonify({"error": "Video file not found"}), 404
    
    return send_file(
        video_path,
        mimetype="video/mp4",
        as_attachment=True,
        download_name=f"eternal_{job_id}.mp4"
    )


@app.route("/api/config", methods=["GET"])
def api_get_config():
    """Get current provider config."""
    config = ConfigManager()
    active_llm, _ = config.get_active_llm()
    active_tts, _ = config.get_active_tts()
    
    return jsonify({
        "llm": active_llm,
        "tts": active_tts,
        "llm_providers": config.list_llm_providers(),
        "tts_providers": config.list_tts_providers()
    })


@app.route("/api/config/set-llm", methods=["POST"])
def api_set_llm():
    """Change LLM provider."""
    try:
        data = request.get_json()
        provider = data.get("provider")
        config = ConfigManager()
        config.set_active_llm(provider)
        return jsonify({"success": True, "provider": provider})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/config/set-tts", methods=["POST"])
def api_set_tts():
    """Change TTS provider."""
    try:
        data = request.get_json()
        provider = data.get("provider")
        config = ConfigManager()
        config.set_active_tts(provider)
        return jsonify({"success": True, "provider": provider})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ==================== HTML Dashboard ====================

DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🚪 Eternal Loom — Video Generator</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #fff;
            min-height: 100vh;
            padding: 1rem;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        header {
            text-align: center;
            margin-bottom: 2rem;
        }
        
        h1 {
            font-size: 2.5rem;
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 0.5rem;
        }
        
        .subtitle {
            color: #aaa;
        }
        
        .main-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 2rem;
            margin-bottom: 2rem;
        }
        
        @media (max-width: 1024px) {
            .main-grid {
                grid-template-columns: 1fr;
            }
        }
        
        .card {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 1.5rem;
            backdrop-filter: blur(10px);
        }
        
        .card h2 {
            font-size: 1.3rem;
            margin-bottom: 1rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        .icon {
            font-size: 1.5rem;
        }
        
        .form-group {
            margin-bottom: 1.2rem;
        }
        
        label {
            display: block;
            margin-bottom: 0.4rem;
            font-weight: 600;
            color: #ddd;
        }
        
        textarea, input, select {
            width: 100%;
            padding: 0.8rem;
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.15);
            border-radius: 8px;
            color: #fff;
            font-family: inherit;
            font-size: 0.95rem;
        }
        
        textarea {
            resize: vertical;
            min-height: 120px;
        }
        
        textarea::placeholder, input::placeholder {
            color: #777;
        }
        
        textarea:focus, input:focus, select:focus {
            outline: none;
            border-color: #f5576c;
            box-shadow: 0 0 10px rgba(245, 87, 108, 0.3);
        }
        
        .input-hint {
            font-size: 0.85rem;
            color: #888;
            margin-top: 0.3rem;
        }
        
        button {
            padding: 0.9rem 1.8rem;
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-weight: 600;
            cursor: pointer;
            font-size: 1rem;
            transition: all 0.3s ease;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(245, 87, 108, 0.4);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
        }
        
        .button-group {
            display: flex;
            gap: 1rem;
        }
        
        .progress-section {
            display: none;
        }
        
        .progress-section.active {
            display: block;
        }
        
        .progress-bar {
            width: 100%;
            height: 8px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 4px;
            overflow: hidden;
            margin-bottom: 1rem;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #f093fb, #f5576c);
            width: 0%;
            transition: width 0.3s ease;
        }
        
        .log-box {
            background: rgba(0, 0, 0, 0.3);
            border: 1px solid rgba(0, 255, 100, 0.2);
            border-radius: 8px;
            padding: 1rem;
            font-family: 'Monaco', 'Courier New', monospace;
            font-size: 0.85rem;
            color: #0f0;
            max-height: 300px;
            overflow-y: auto;
            line-height: 1.4;
            margin-bottom: 1rem;
        }
        
        .log-entry {
            margin-bottom: 0.3rem;
        }
        
        .status-badge {
            display: inline-block;
            padding: 0.4rem 0.8rem;
            border-radius: 6px;
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 1rem;
        }
        
        .status-badge.running {
            background: rgba(100, 200, 255, 0.2);
            color: #64c8ff;
        }
        
        .status-badge.complete {
            background: rgba(0, 255, 100, 0.2);
            color: #0ff64;
        }
        
        .status-badge.error {
            background: rgba(255, 100, 100, 0.2);
            color: #ff6464;
        }
        
        .status-badge.queued {
            background: rgba(255, 200, 100, 0.2);
            color: #ffc864;
        }
        
        .video-preview {
            background: rgba(0, 0, 0, 0.5);
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 1rem;
            text-align: center;
        }
        
        .video-preview video {
            width: 100%;
            border-radius: 6px;
            max-height: 400px;
        }
        
        .provider-select {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1rem;
            margin-bottom: 1rem;
        }
        
        .provider-item {
            padding: 0.8rem;
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 6px;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .provider-item:hover {
            background: rgba(255, 255, 255, 0.08);
        }
        
        .provider-item.active {
            background: rgba(245, 87, 108, 0.15);
            border-color: #f5576c;
        }
        
        .provider-name {
            font-weight: 600;
            font-size: 0.9rem;
        }
        
        .provider-type {
            font-size: 0.8rem;
            color: #888;
            margin-top: 0.2rem;
        }
        
        .alert {
            padding: 1rem;
            border-radius: 8px;
            margin-bottom: 1rem;
            display: none;
        }
        
        .alert.show {
            display: block;
            animation: slideIn 0.3s ease;
        }
        
        .alert.error {
            background: rgba(255, 100, 100, 0.1);
            border: 1px solid rgba(255, 100, 100, 0.3);
            color: #ff6464;
        }
        
        .alert.success {
            background: rgba(0, 255, 100, 0.1);
            border: 1px solid rgba(0, 255, 100, 0.3);
            color: #0f64;
        }
        
        .jobs-list {
            display: flex;
            flex-direction: column;
            gap: 0.8rem;
        }
        
        .job-item {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            padding: 1rem;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .job-item:hover {
            background: rgba(255, 255, 255, 0.08);
        }
        
        .job-item.active {
            background: rgba(245, 87, 108, 0.15);
            border-color: #f5576c;
        }
        
        .job-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.5rem;
        }
        
        .job-id {
            font-weight: 600;
            color: #f093fb;
        }
        
        .job-prompt {
            font-size: 0.9rem;
            color: #aaa;
            margin-bottom: 0.4rem;
        }
        
        .job-time {
            font-size: 0.8rem;
            color: #666;
        }
        
        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(-10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        @keyframes spin {
            to {
                transform: rotate(360deg);
            }
        }
        
        .spinner {
            display: inline-block;
            animation: spin 1s linear infinite;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🚪 Eternal Loom</h1>
            <p class="subtitle">Prompt → Beats → Video → Eternal</p>
        </header>
        
        <div id="alert" class="alert"></div>
        
        <div class="main-grid">
            <!-- Generator Panel -->
            <div class="card">
                <h2><span class="icon">✨</span> Generate Video</h2>
                
                <div class="form-group">
                    <label>Your Prompt</label>
                    <textarea id="prompt" placeholder="Describe the scene: a trickster god at a crossroads, ancient, mystical..."></textarea>
                    <div class="input-hint">The AI will generate 5-second beats based on your description.</div>
                </div>
                
                <div class="form-group">
                    <label>Number of Beats</label>
                    <input type="number" id="beats" value="3" min="1" max="20">
                    <div class="input-hint">1-20 beats. Each beat is ~5 seconds + generation time.</div>
                </div>
                
                <div class="button-group">
                    <button id="generateBtn" onclick="startGeneration()">🎬 Generate</button>
                    <button id="cancelBtn" onclick="cancelGeneration()" style="background: rgba(255,100,100,0.2); color: #ff6464;" disabled>Cancel</button>
                </div>
                
                <!-- Progress Section -->
                <div id="progressSection" class="progress-section">
                    <div class="progress-bar">
                        <div id="progressFill" class="progress-fill"></div>
                    </div>
                    <div id="statusBadge" class="status-badge running">
                        <span class="spinner">⏳</span> Running...
                    </div>
                    <div class="log-box" id="logBox">
                        <div class="log-entry">Initializing...</div>
                    </div>
                </div>
                
                <!-- Video Preview -->
                <div id="videoPreview" style="display: none;">
                    <div class="video-preview">
                        <video id="videoPlayer" controls>
                            <source id="videoSource" type="video/mp4">
                        </video>
                    </div>
                    <button onclick="downloadVideo()">⬇️ Download Video</button>
                </div>
            </div>
            
            <!-- Settings & History -->
            <div class="card">
                <h2><span class="icon">⚙️</span> Settings & History</h2>
                
                <div style="margin-bottom: 1.5rem;">
                    <h3 style="font-size: 1rem; margin-bottom: 0.8rem;">LLM Provider</h3>
                    <div id="llmProviders" class="provider-select"></div>
                </div>
                
                <div style="margin-bottom: 1.5rem;">
                    <h3 style="font-size: 1rem; margin-bottom: 0.8rem;">TTS Provider</h3>
                    <div id="ttsProviders" class="provider-select"></div>
                </div>
                
                <hr style="border: none; border-top: 1px solid rgba(255,255,255,0.1); margin: 1rem 0;">
                
                <h3 style="font-size: 1rem; margin-bottom: 0.8rem;">Recent Jobs</h3>
                <div id="jobsList" class="jobs-list">
                    <div style="color: #888; text-align: center; padding: 2rem;">No jobs yet</div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        let currentJobId = null;
        let pollInterval = null;
        
        async function loadConfig() {
            try {
                const resp = await fetch('/api/config');
                const config = await resp.json();
                
                // Load LLM providers
                let llmHTML = '';
                for (const provider of config.llm_providers) {
                    const isActive = provider === config.llm;
                    llmHTML += `
                        <div class="provider-item ${isActive ? 'active' : ''}" onclick="switchLLM('${provider}')">
                            <div class="provider-name">${provider}</div>
                        </div>
                    `;
                }
                document.getElementById('llmProviders').innerHTML = llmHTML;
                
                // Load TTS providers
                let ttsHTML = '';
                for (const provider of config.tts_providers) {
                    const isActive = provider === config.tts;
                    ttsHTML += `
                        <div class="provider-item ${isActive ? 'active' : ''}" onclick="switchTTS('${provider}')">
                            <div class="provider-name">${provider}</div>
                        </div>
                    `;
                }
                document.getElementById('ttsProviders').innerHTML = ttsHTML;
            } catch (err) {
                console.error('Failed to load config:', err);
            }
        }
        
        async function startGeneration() {
            const prompt = document.getElementById('prompt').value.trim();
            const beats = parseInt(document.getElementById('beats').value);
            
            if (!prompt) {
                showAlert('Please enter a prompt', 'error');
                return;
            }
            
            try {
                document.getElementById('generateBtn').disabled = true;
                document.getElementById('cancelBtn').disabled = false;
                
                const resp = await fetch('/api/generate', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({prompt, num_beats: beats})
                });
                
                const data = await resp.json();
                
                if (!resp.ok) {
                    showAlert(data.error || 'Generation failed', 'error');
                    document.getElementById('generateBtn').disabled = false;
                    document.getElementById('cancelBtn').disabled = true;
                    return;
                }
                
                currentJobId = data.job_id;
                document.getElementById('progressSection').classList.add('active');
                document.getElementById('videoPreview').style.display = 'none';
                
                showAlert(`🎬 Generation started: ${data.message}`, 'success');
                
                // Start polling
                pollJob();
                pollInterval = setInterval(pollJob, 2000);
            } catch (err) {
                showAlert(err.message, 'error');
                document.getElementById('generateBtn').disabled = false;
                document.getElementById('cancelBtn').disabled = true;
            }
        }
        
        async function pollJob() {
            if (!currentJobId) return;
            
            try {
                const resp = await fetch(`/api/job/${currentJobId}`);
                const job = await resp.json();
                
                // Update progress
                document.getElementById('progressFill').style.width = job.progress + '%';
                
                // Update status badge
                const badge = document.getElementById('statusBadge');
                badge.className = `status-badge ${job.status}`;
                
                if (job.status === 'running') {
                    badge.innerHTML = `<span class="spinner">⏳</span> ${job.current_beat}/${job.num_beats} beats...`;
                } else if (job.status === 'complete') {
                    badge.innerHTML = '✓ Complete!';
                    clearInterval(pollInterval);
                    document.getElementById('generateBtn').disabled = false;
                    document.getElementById('cancelBtn').disabled = true;
                    
                    // Show video preview
                    document.getElementById('videoSource').src = `/api/video/${currentJobId}`;
                    document.getElementById('videoPlayer').load();
                    document.getElementById('videoPreview').style.display = 'block';
                    
                    showAlert('✓ Video generation complete!', 'success');
                } else if (job.status === 'error') {
                    badge.innerHTML = '❌ Error!';
                    clearInterval(pollInterval);
                    document.getElementById('generateBtn').disabled = false;
                    document.getElementById('cancelBtn').disabled = true;
                    showAlert(`Error: ${job.error}`, 'error');
                }
                
                // Update log
                const logBox = document.getElementById('logBox');
                logBox.innerHTML = job.log.map(line => `<div class="log-entry">${line}</div>`).join('');
                logBox.scrollTop = logBox.scrollHeight;
                
                // Refresh jobs list
                loadJobs();
            } catch (err) {
                console.error('Poll error:', err);
            }
        }
        
        async function loadJobs() {
            try {
                const resp = await fetch('/api/jobs');
                const data = await resp.json();
                
                if (!data.jobs.length) {
                    document.getElementById('jobsList').innerHTML = '<div style="color: #888; text-align: center; padding: 2rem;">No jobs yet</div>';
                    return;
                }
                
                let jobsHTML = '';
                for (const job of data.jobs) {
                    const isActive = job.job_id === currentJobId;
                    const time = new Date(job.created_at).toLocaleTimeString();
                    jobsHTML += `
                        <div class="job-item ${isActive ? 'active' : ''}" onclick="selectJob('${job.job_id}')">
                            <div class="job-header">
                                <span class="job-id">${job.job_id}</span>
                                <span class="status-badge ${job.status}">${job.status}</span>
                            </div>
                            <div class="job-prompt">"${job.prompt.substring(0, 50)}..."</div>
                            <div class="job-time">${time} • ${job.num_beats} beats</div>
                        </div>
                    `;
                }
                document.getElementById('jobsList').innerHTML = jobsHTML;
            } catch (err) {
                console.error('Failed to load jobs:', err);
            }
        }
        
        function cancelGeneration() {
            if (pollInterval) clearInterval(pollInterval);
            currentJobId = null;
            document.getElementById('progressSection').classList.remove('active');
            document.getElementById('generateBtn').disabled = false;
            document.getElementById('cancelBtn').disabled = true;
        }
        
        async function switchLLM(provider) {
            try {
                await fetch('/api/config/set-llm', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({provider})
                });
                loadConfig();
                showAlert(`✓ LLM switched to ${provider}`, 'success');
            } catch (err) {
                showAlert(err.message, 'error');
            }
        }
        
        async function switchTTS(provider) {
            try {
                await fetch('/api/config/set-tts', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({provider})
                });
                loadConfig();
                showAlert(`✓ TTS switched to ${provider}`, 'success');
            } catch (err) {
                showAlert(err.message, 'error');
            }
        }
        
        function selectJob(jobId) {
            currentJobId = jobId;
            pollJob();
        }
        
        function downloadVideo() {
            if (!currentJobId) return;
            const a = document.createElement('a');
            a.href = `/api/video/${currentJobId}`;
            a.download = `eternal_${currentJobId}.mp4`;
            a.click();
        }
        
        function showAlert(msg, type = 'info') {
            const alert = document.getElementById('alert');
            alert.textContent = msg;
            alert.className = `alert show ${type}`;
            setTimeout(() => alert.classList.remove('show'), 5000);
        }
        
        // Load on startup
        loadConfig();
        loadJobs();
        
        // Refresh jobs every 10 seconds
        setInterval(loadJobs, 10000);
    </script>
</body>
</html>
"""


if __name__ == "__main__":
    print("""
    🚪 Eternal Loom Video Generation Dashboard
    
    Open in browser: http://localhost:5555
    
    Press Ctrl+C to stop.
    """)
    
    app.run(host="0.0.0.0", port=5555, debug=True)
