#!/usr/bin/env python3
"""
work/settings_server.py — Web UI for Eternal Loom Settings
Flask-based dashboard to configure LLM & TTS providers.
"""

import json
import os
from pathlib import Path
from flask import Flask, render_template_string, request, jsonify
from config_manager import ConfigManager

app = Flask(__name__)
config_mgr = ConfigManager()


# HTML Template
TEMPLATE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>⚡ Eternal Loom Settings</title>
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
            padding: 2rem;
            min-height: 100vh;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        header {
            margin-bottom: 2rem;
            text-align: center;
        }
        
        h1 {
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        
        .subtitle {
            color: #aaa;
            font-size: 0.95rem;
        }
        
        .grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 2rem;
            margin-bottom: 2rem;
        }
        
        @media (max-width: 768px) {
            .grid {
                grid-template-columns: 1fr;
            }
        }
        
        .section {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 1.5rem;
            backdrop-filter: blur(10px);
        }
        
        .section h2 {
            font-size: 1.3rem;
            margin-bottom: 1rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        .icon {
            font-size: 1.5rem;
        }
        
        .provider-list {
            display: flex;
            flex-direction: column;
            gap: 0.8rem;
        }
        
        .provider-item {
            display: flex;
            align-items: center;
            gap: 1rem;
            padding: 1rem;
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        .provider-item:hover {
            background: rgba(255, 255, 255, 0.08);
            border-color: rgba(245, 87, 108, 0.5);
        }
        
        .provider-item.active {
            background: rgba(245, 87, 108, 0.15);
            border-color: rgba(245, 87, 108, 0.8);
            box-shadow: 0 0 10px rgba(245, 87, 108, 0.3);
        }
        
        .radio-wrapper {
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        input[type="radio"] {
            cursor: pointer;
            width: 1.2rem;
            height: 1.2rem;
            accent-color: #f5576c;
        }
        
        .provider-info {
            flex: 1;
        }
        
        .provider-name {
            font-weight: 600;
            margin-bottom: 0.3rem;
        }
        
        .provider-type {
            font-size: 0.85rem;
            color: #aaa;
        }
        
        .price-tag {
            background: rgba(240, 147, 251, 0.2);
            color: #f093fb;
            padding: 0.4rem 0.8rem;
            border-radius: 6px;
            font-size: 0.8rem;
            font-weight: 600;
        }
        
        .status {
            display: flex;
            gap: 0.5rem;
            align-items: center;
            padding: 1rem;
            background: rgba(0, 255, 100, 0.1);
            border: 1px solid rgba(0, 255, 100, 0.3);
            border-radius: 8px;
            margin-bottom: 1rem;
        }
        
        .status.error {
            background: rgba(255, 100, 100, 0.1);
            border-color: rgba(255, 100, 100, 0.3);
        }
        
        .status-indicator {
            width: 10px;
            height: 10px;
            background: #00ff64;
            border-radius: 50%;
            animation: pulse 2s infinite;
        }
        
        .status.error .status-indicator {
            background: #ff6464;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .button-group {
            display: flex;
            gap: 0.5rem;
            margin-top: 1rem;
        }
        
        button {
            padding: 0.6rem 1.2rem;
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 600;
            transition: all 0.3s ease;
            font-size: 0.9rem;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(245, 87, 108, 0.4);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        button.secondary {
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.2);
            color: #ddd;
        }
        
        button.secondary:hover {
            background: rgba(255, 255, 255, 0.15);
        }
        
        .alert {
            padding: 1rem;
            background: rgba(100, 200, 255, 0.1);
            border: 1px solid rgba(100, 200, 255, 0.3);
            border-radius: 8px;
            margin-bottom: 1rem;
            display: none;
        }
        
        .alert.show {
            display: block;
            animation: slideIn 0.3s ease;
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
        
        .config-file {
            background: rgba(0, 0, 0, 0.3);
            padding: 1rem;
            border-radius: 6px;
            margin-top: 1rem;
            font-family: 'Monaco', 'Courier New', monospace;
            font-size: 0.85rem;
            line-height: 1.4;
            color: #0f0;
            overflow-x: auto;
            max-height: 300px;
            overflow-y: auto;
        }
        
        footer {
            text-align: center;
            color: #666;
            font-size: 0.9rem;
            margin-top: 3rem;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>⚡ Eternal Loom Settings</h1>
            <p class="subtitle">Configure LLM & TTS Providers</p>
        </header>
        
        <div id="alert" class="alert"></div>
        
        <div class="grid">
            <!-- LLM Section -->
            <div class="section">
                <h2><span class="icon">🧠</span> LLM Provider</h2>
                
                <div class="status">
                    <div class="status-indicator"></div>
                    <span id="llm-active">Loading...</span>
                </div>
                
                <div class="provider-list" id="llm-providers">
                    <!-- Populated by JS -->
                </div>
                
                <button onclick="saveLLMProvider()" style="margin-top: 1rem;">Save Selection</button>
            </div>
            
            <!-- TTS Section -->
            <div class="section">
                <h2><span class="icon">🔊</span> TTS Provider</h2>
                
                <div class="status">
                    <div class="status-indicator"></div>
                    <span id="tts-active">Loading...</span>
                </div>
                
                <div class="provider-list" id="tts-providers">
                    <!-- Populated by JS -->
                </div>
                
                <button onclick="saveTTSProvider()" style="margin-top: 1rem;">Save Selection</button>
            </div>
        </div>
        
        <!-- Config Display -->
        <div class="section">
            <h2>📄 Current Configuration</h2>
            <p style="color: #aaa; margin-bottom: 1rem;">File: <code id="config-path">loading...</code></p>
            <div class="config-file" id="config-display"></div>
            <button onclick="exportConfig()" class="secondary">↓ Export Config</button>
            <button onclick="reloadConfig()" class="secondary">🔄 Reload</button>
        </div>
    </div>
    
    <footer>
        🚪 The crossroads call. Thunder unbroken. ⚡
    </footer>
    
    <script>
        let selectedLLM = null;
        let selectedTTS = null;
        
        async function loadConfig() {
            try {
                const resp = await fetch('/api/config');
                const data = await resp.json();
                
                // Update active displays
                document.getElementById('llm-active').textContent = `Active: ${data.active_llm}`;
                document.getElementById('tts-active').textContent = `Active: ${data.active_tts}`;
                document.getElementById('config-path').textContent = data.config_path;
                document.getElementById('config-display').textContent = JSON.stringify(data.config, null, 2);
                
                // Populate LLM providers
                let llmHTML = '';
                for (const [name, config] of Object.entries(data.config.llm_providers)) {
                    const isActive = name === data.active_llm;
                    llmHTML += `
                        <label class="provider-item ${isActive ? 'active' : ''}">
                            <div class="radio-wrapper">
                                <input type="radio" name="llm" value="${name}" ${isActive ? 'checked' : ''} onchange="selectedLLM = '${name}'">
                            </div>
                            <div class="provider-info">
                                <div class="provider-name">${name}</div>
                                <div class="provider-type">${config.type}</div>
                            </div>
                        </label>
                    `;
                }
                document.getElementById('llm-providers').innerHTML = llmHTML;
                selectedLLM = data.active_llm;
                
                // Populate TTS providers
                let ttsHTML = '';
                for (const [name, config] of Object.entries(data.config.tts_providers)) {
                    const isActive = name === data.active_tts;
                    const price = config.price_per_million_chars ? `$${config.price_per_million_chars / 1e6}` : 'Free';
                    ttsHTML += `
                        <label class="provider-item ${isActive ? 'active' : ''}">
                            <div class="radio-wrapper">
                                <input type="radio" name="tts" value="${name}" ${isActive ? 'checked' : ''} onchange="selectedTTS = '${name}'">
                            </div>
                            <div class="provider-info">
                                <div class="provider-name">${name}</div>
                                <div class="provider-type">${config.type}</div>
                            </div>
                            <div class="price-tag">${price}/1M chars</div>
                        </label>
                    `;
                }
                document.getElementById('tts-providers').innerHTML = ttsHTML;
                selectedTTS = data.active_tts;
            } catch (err) {
                showAlert('Failed to load config: ' + err.message, 'error');
            }
        }
        
        async function saveLLMProvider() {
            if (!selectedLLM) {
                showAlert('Please select an LLM provider', 'error');
                return;
            }
            
            try {
                const resp = await fetch('/api/set-llm', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({provider: selectedLLM})
                });
                const data = await resp.json();
                
                if (data.success) {
                    showAlert(`✓ LLM provider set to: ${selectedLLM}`);
                    loadConfig();
                } else {
                    showAlert('Failed: ' + data.error, 'error');
                }
            } catch (err) {
                showAlert('Error: ' + err.message, 'error');
            }
        }
        
        async function saveTTSProvider() {
            if (!selectedTTS) {
                showAlert('Please select a TTS provider', 'error');
                return;
            }
            
            try {
                const resp = await fetch('/api/set-tts', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({provider: selectedTTS})
                });
                const data = await resp.json();
                
                if (data.success) {
                    showAlert(`✓ TTS provider set to: ${selectedTTS}`);
                    loadConfig();
                } else {
                    showAlert('Failed: ' + data.error, 'error');
                }
            } catch (err) {
                showAlert('Error: ' + err.message, 'error');
            }
        }
        
        function exportConfig() {
            const config = document.getElementById('config-display').textContent;
            const blob = new Blob([config], {type: 'application/json'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'loom_config.json';
            a.click();
        }
        
        function reloadConfig() {
            loadConfig();
            showAlert('✓ Config reloaded');
        }
        
        function showAlert(msg, type = 'info') {
            const alert = document.getElementById('alert');
            alert.textContent = msg;
            alert.className = 'alert show ' + type;
            setTimeout(() => alert.classList.remove('show'), 5000);
        }
        
        // Load on startup
        loadConfig();
    </script>
</body>
</html>
"""


# API Routes
@app.route("/")
def dashboard():
    return render_template_string(TEMPLATE_HTML)


@app.route("/api/config", methods=["GET"])
def get_config():
    """Return current configuration."""
    active_llm, _ = config_mgr.get_active_llm()
    active_tts, _ = config_mgr.get_active_tts()
    
    return jsonify({
        "active_llm": active_llm,
        "active_tts": active_tts,
        "config": config_mgr.config,
        "config_path": config_mgr.config_path
    })


@app.route("/api/set-llm", methods=["POST"])
def set_llm():
    """Set active LLM provider."""
    try:
        data = request.get_json()
        provider = data.get("provider")
        config_mgr.set_active_llm(provider)
        return jsonify({"success": True, "provider": provider})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route("/api/set-tts", methods=["POST"])
def set_tts():
    """Set active TTS provider."""
    try:
        data = request.get_json()
        provider = data.get("provider")
        config_mgr.set_active_tts(provider)
        return jsonify({"success": True, "provider": provider})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route("/api/llm-providers", methods=["GET"])
def list_llm_providers():
    """List available LLM providers."""
    return jsonify({
        "providers": config_mgr.list_llm_providers(),
        "active": config_mgr.config.get("active_llm")
    })


@app.route("/api/tts-providers", methods=["GET"])
def list_tts_providers():
    """List available TTS providers."""
    return jsonify({
        "providers": config_mgr.list_tts_providers(),
        "active": config_mgr.config.get("active_tts")
    })


if __name__ == "__main__":
    print("""
    🚪 Eternal Loom Settings Server
    
    Open in browser: http://localhost:5000
    
    Press Ctrl+C to stop.
    """)
    
    app.run(host="0.0.0.0", port=5000, debug=True)
