# web_ui.py
# -*- coding: utf-8 -*-
"""HTML/CSS/JS для веб-интерфейса Poor Code."""

WEB_HTML = r"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Poor Code</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
:root {
  --bg: #f7f7f8;
  --bg-side: #202123;
  --bg-side-hover: #2a2b2f;
  --bg-side-active: #343541;
  --bg-side-input: #2a2b2f;
  --bg-side-input-focus: #343541;
  --bg-card: #ffffff;
  --bg-user-bubble: #f0f0f0;
  --bg-tool: #ffffff;
  --border: #e5e5e5;
  --border-side: #2a2b2f;
  --text: #1a1a1a;
  --text-dim: #6e6e80;
  --text-side: #ececf1;
  --text-side-dim: #8e8ea0;
  --accent: #FF8C00;
  --accent-hover: #e07c00;
  --danger: #dc2626;
  --code-bg: #f0f0f0;
  --shadow: 0 1px 3px rgba(0,0,0,0.06);
  --scroll: #d0d0d5;
  --scroll-hover: #b0b0b5;
  --scroll-side: #3a3b43;
  --scroll-side-hover: #4a4b53;
  color-scheme: light;
}

[data-theme="dark"] {
  --bg: #1a1a1c;
  --bg-side: #0f0f10;
  --bg-side-hover: #1c1c1f;
  --bg-side-active: #26262b;
  --bg-side-input: #1c1c1f;
  --bg-side-input-focus: #26262b;
  --bg-card: #232326;
  --bg-user-bubble: #2c2c30;
  --bg-tool: #232326;
  --border: #33333a;
  --border-side: #1c1c1f;
  --text: #ececf1;
  --text-dim: #9a9aa8;
  --text-side: #ececf1;
  --text-side-dim: #8e8ea0;
  --accent: #FF8C00;
  --accent-hover: #ffa333;
  --danger: #ef4444;
  --code-bg: #2c2c30;
  --shadow: 0 1px 3px rgba(0,0,0,0.4);
  --scroll: #3a3a42;
  --scroll-hover: #4a4a52;
  --scroll-side: #2a2a30;
  --scroll-side-hover: #3a3a42;
  color-scheme: dark;
}

[data-theme="midnight"] {
  --bg: #0d1117;
  --bg-side: #010409;
  --bg-side-hover: #161b22;
  --bg-side-active: #1f2630;
  --bg-side-input: #161b22;
  --bg-side-input-focus: #1f2630;
  --bg-card: #161b22;
  --bg-user-bubble: #1f2630;
  --bg-tool: #161b22;
  --border: #30363d;
  --border-side: #161b22;
  --text: #c9d1d9;
  --text-dim: #8b949e;
  --text-side: #c9d1d9;
  --text-side-dim: #6e7681;
  --accent: #58a6ff;
  --accent-hover: #79b8ff;
  --danger: #f85149;
  --code-bg: #1f2630;
  --shadow: 0 1px 3px rgba(0,0,0,0.5);
  --scroll: #30363d;
  --scroll-hover: #484f58;
  --scroll-side: #21262d;
  --scroll-side-hover: #30363d;
  color-scheme: dark;
}

[data-theme="sepia"] {
  --bg: #f4ecd8;
  --bg-side: #3a2f28;
  --bg-side-hover: #4a3d34;
  --bg-side-active: #5a4a3e;
  --bg-side-input: #4a3d34;
  --bg-side-input-focus: #5a4a3e;
  --bg-card: #faf3e0;
  --bg-user-bubble: #e8dcc0;
  --bg-tool: #faf3e0;
  --border: #d4c5a0;
  --border-side: #4a3d34;
  --text: #3a2f28;
  --text-dim: #6b5a4a;
  --text-side: #f4ecd8;
  --text-side-dim: #b8a88a;
  --accent: #c87a1e;
  --accent-hover: #e08f2e;
  --danger: #b03030;
  --code-bg: #e8dcc0;
  --shadow: 0 1px 3px rgba(60,40,20,0.15);
  --scroll: #c8b890;
  --scroll-hover: #b0a070;
  --scroll-side: #5a4a3e;
  --scroll-side-hover: #6a5a4e;
  color-scheme: light;
}

[data-theme="sakura"] {
  --bg: #fff5f8;
  --bg-side: #3d1f2b;
  --bg-side-hover: #4d2a38;
  --bg-side-active: #5d3444;
  --bg-side-input: #4d2a38;
  --bg-side-input-focus: #5d3444;
  --bg-card: #ffffff;
  --bg-user-bubble: #ffe0ec;
  --bg-tool: #ffffff;
  --border: #f3c4d6;
  --border-side: #4d2a38;
  --text: #3d1f2b;
  --text-dim: #8a5a6e;
  --text-side: #fff0f5;
  --text-side-dim: #d4a4b8;
  --accent: #e91e63;
  --accent-hover: #f06292;
  --danger: #c2185b;
  --code-bg: #ffe0ec;
  --shadow: 0 1px 3px rgba(233,30,99,0.15);
  --scroll: #f3c4d6;
  --scroll-hover: #e8a8c0;
  --scroll-side: #5d3444;
  --scroll-side-hover: #6d4054;
  color-scheme: light;
}

[data-theme="winter"] {
  --bg: #f0f6fc;
  --bg-side: #1a2942;
  --bg-side-hover: #24365a;
  --bg-side-active: #2e4470;
  --bg-side-input: #24365a;
  --bg-side-input-focus: #2e4470;
  --bg-card: #ffffff;
  --bg-user-bubble: #dbeafe;
  --bg-tool: #ffffff;
  --border: #c8ddf0;
  --border-side: #24365a;
  --text: #1a2942;
  --text-dim: #5a7aa0;
  --text-side: #e6f0ff;
  --text-side-dim: #8aa6c8;
  --accent: #3b82f6;
  --accent-hover: #60a5fa;
  --danger: #dc2626;
  --code-bg: #dbeafe;
  --shadow: 0 1px 3px rgba(59,130,246,0.15);
  --scroll: #c8ddf0;
  --scroll-hover: #a8c4e0;
  --scroll-side: #2e4470;
  --scroll-side-hover: #3a5488;
  color-scheme: light;
}

[data-theme="autumn"] {
  --bg: #fdf5e6;
  --bg-side: #3a2416;
  --bg-side-hover: #4a301e;
  --bg-side-active: #5a3c26;
  --bg-side-input: #4a301e;
  --bg-side-input-focus: #5a3c26;
  --bg-card: #fffaf0;
  --bg-user-bubble: #f5d9b8;
  --bg-tool: #fffaf0;
  --border: #e0c4a0;
  --border-side: #4a301e;
  --text: #3a2416;
  --text-dim: #8a6a4a;
  --text-side: #f5e6d0;
  --text-side-dim: #c4a888;
  --accent: #d97706;
  --accent-hover: #f59e0b;
  --danger: #b45309;
  --code-bg: #f5d9b8;
  --shadow: 0 1px 3px rgba(217,119,6,0.15);
  --scroll: #e0c4a0;
  --scroll-hover: #c8a878;
  --scroll-side: #5a3c26;
  --scroll-side-hover: #6a4a32;
  color-scheme: light;
}

[data-theme="forest"] {
  --bg: #f0f7f0;
  --bg-side: #1a2e1a;
  --bg-side-hover: #243e24;
  --bg-side-active: #2e4e2e;
  --bg-side-input: #243e24;
  --bg-side-input-focus: #2e4e2e;
  --bg-card: #ffffff;
  --bg-user-bubble: #d4ecd4;
  --bg-tool: #ffffff;
  --border: #b8d8b8;
  --border-side: #243e24;
  --text: #1a2e1a;
  --text-dim: #4a6e4a;
  --text-side: #e6f0e6;
  --text-side-dim: #8ab08a;
  --accent: #16a34a;
  --accent-hover: #22c55e;
  --danger: #b91c1c;
  --code-bg: #d4ecd4;
  --shadow: 0 1px 3px rgba(22,163,74,0.15);
  --scroll: #b8d8b8;
  --scroll-hover: #98c098;
  --scroll-side: #2e4e2e;
  --scroll-side-hover: #3a5e3a;
  color-scheme: light;
}

[data-theme="ocean"] {
  --bg: #f0f8fa;
  --bg-side: #0c2e3a;
  --bg-side-hover: #143e4e;
  --bg-side-active: #1c4e62;
  --bg-side-input: #143e4e;
  --bg-side-input-focus: #1c4e62;
  --bg-card: #ffffff;
  --bg-user-bubble: #c8e8f0;
  --bg-tool: #ffffff;
  --border: #a8d8e4;
  --border-side: #143e4e;
  --text: #0c2e3a;
  --text-dim: #4a7a8a;
  --text-side: #e0f4f8;
  --text-side-dim: #8ab8c8;
  --accent: #0891b2;
  --accent-hover: #06b6d4;
  --danger: #be123c;
  --code-bg: #c8e8f0;
  --shadow: 0 1px 3px rgba(8,145,178,0.15);
  --scroll: #a8d8e4;
  --scroll-hover: #88c0d0;
  --scroll-side: #1c4e62;
  --scroll-side-hover: #2a6078;
  color-scheme: light;
}

[data-theme="matrix"] {
  --bg: #0a0a0a;
  --bg-side: #000000;
  --bg-side-hover: #0f1a0f;
  --bg-side-active: #1a2e1a;
  --bg-side-input: #0f1a0f;
  --bg-side-input-focus: #1a2e1a;
  --bg-card: #0f1a0f;
  --bg-user-bubble: #1a2e1a;
  --bg-tool: #0f1a0f;
  --border: #1a4a1a;
  --border-side: #0f1a0f;
  --text: #33ff33;
  --text-dim: #1a8a1a;
  --text-side: #33ff33;
  --text-side-dim: #1a8a1a;
  --accent: #33ff33;
  --accent-hover: #66ff66;
  --danger: #ff3333;
  --code-bg: #0a1a0a;
  --shadow: 0 0 8px rgba(51,255,51,0.3);
  --scroll: #1a4a1a;
  --scroll-hover: #2a6a2a;
  --scroll-side: #1a2e1a;
  --scroll-side-hover: #2a4e2a;
  color-scheme: dark;
}

* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  height: 100%;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  font-size: 14px;
}
body {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background: var(--bg);
  color: var(--text);
  transition: background 0.2s, color 0.2s;
}

.sidebar {
  width: 280px;
  background: var(--bg-side);
  color: var(--text-side);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  position: relative;
  z-index: 2;
}
.sidebar-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 16px;
  border-bottom: 1px solid var(--border-side);
}
.logo { width: 28px; height: 28px; flex-shrink: 0; }
.project-name {
  font-weight: 700;
  font-size: 15px;
  letter-spacing: 0.2px;
}

.side-tabs {
  display: flex;
  border-bottom: 1px solid var(--border-side);
  padding: 0 8px;
}
.side-tab {
  flex: 1;
  padding: 10px 8px;
  background: none;
  border: none;
  color: var(--text-side-dim);
  font-family: inherit;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  border-bottom: 2px solid transparent;
  transition: color 0.15s, border-color 0.15s;
}
.side-tab:hover { color: var(--text-side); }
.side-tab.active {
  color: var(--text-side);
  border-bottom-color: var(--accent);
}

.side-panel { flex: 1; overflow-y: auto; display: flex; flex-direction: column; }
.side-panel.hidden { display: none; }

.search-box { padding: 10px 12px 6px; }
.search-box input {
  width: 100%;
  background: var(--bg-side-input);
  border: none;
  color: var(--text-side);
  padding: 8px 12px;
  border-radius: 6px;
  font-family: inherit;
  font-size: 13px;
  outline: none;
}
.search-box input::placeholder { color: var(--text-side-dim); }
.search-box input:focus { background: var(--bg-side-input-focus); }

.new-chat-btn {
  margin: 6px 12px 8px;
  padding: 10px 12px;
  background: transparent;
  border: 1px solid var(--text-side-dim);
  color: var(--text-side);
  border-radius: 6px;
  cursor: pointer;
  font-family: inherit;
  font-size: 13px;
  text-align: left;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: background 0.15s;
}
.new-chat-btn:hover { background: var(--bg-side-hover); }
.new-chat-btn .plus { font-size: 16px; line-height: 1; }

.chats-section { flex: 1; overflow-y: auto; padding: 0 8px 8px; }
.section-title {
  font-size: 11px;
  text-transform: uppercase;
  color: var(--text-side-dim);
  padding: 12px 8px 6px;
  letter-spacing: 0.6px;
  font-weight: 600;
}
.chat-item {
  display: flex;
  align-items: center;
  padding: 9px 8px;
  border-radius: 6px;
  cursor: pointer;
  margin-bottom: 2px;
  gap: 8px;
  transition: background 0.15s;
}
.chat-item:hover { background: var(--bg-side-hover); }
.chat-item.active { background: var(--bg-side-active); }
.chat-item-main { flex: 1; min-width: 0; }
.chat-item-title {
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--text-side);
}
.chat-item-model {
  font-size: 11px;
  color: var(--text-side-dim);
  margin-top: 2px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.chat-item-actions {
  display: flex;
  gap: 2px;
  opacity: 0;
  transition: opacity 0.15s;
}
.chat-item:hover .chat-item-actions { opacity: 1; }
.chat-item-actions button {
  background: none;
  border: none;
  color: var(--text-side-dim);
  cursor: pointer;
  padding: 3px 5px;
  border-radius: 4px;
  font-size: 13px;
  line-height: 1;
}
.chat-item-actions button:hover {
  color: var(--text-side);
  background: var(--bg-side-active);
}
.chat-item.pinned .pin-btn { color: var(--accent); }

.settings-panel { padding: 12px; }
.settings-group { margin-bottom: 18px; }
.settings-label {
  font-size: 11px;
  text-transform: uppercase;
  color: var(--text-side-dim);
  letter-spacing: 0.6px;
  font-weight: 600;
  margin-bottom: 6px;
  display: block;
}
.settings-select, .settings-input {
  width: 100%;
  background: var(--bg-side-input);
  border: 1px solid var(--border-side);
  color: var(--text-side);
  padding: 7px 10px;
  border-radius: 6px;
  font-family: inherit;
  font-size: 13px;
  outline: none;
}
.settings-select:focus, .settings-input:focus { border-color: var(--accent); }
.settings-textarea {
  width: 100%;
  min-height: 120px;
  background: var(--bg-side-input);
  border: 1px solid var(--border-side);
  color: var(--text-side);
  padding: 8px 10px;
  border-radius: 6px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 12px;
  outline: none;
  resize: vertical;
  line-height: 1.5;
}
.settings-textarea:focus { border-color: var(--accent); }
.settings-btn {
  background: var(--accent);
  color: #fff;
  border: none;
  padding: 7px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-family: inherit;
  font-size: 12px;
  font-weight: 500;
  transition: background 0.15s;
}
.settings-btn:hover { background: var(--accent-hover); }
.settings-btn.ghost {
  background: transparent;
  border: 1px solid var(--text-side-dim);
  color: var(--text-side);
}
.settings-btn.ghost:hover { background: var(--bg-side-hover); }
.settings-row { display: flex; gap: 6px; margin-top: 6px; }
.settings-hint {
  font-size: 11px;
  color: var(--text-side-dim);
  margin-top: 4px;
  line-height: 1.4;
}
.skill-item {
  font-size: 12px;
  padding: 6px 8px;
  background: var(--bg-side-input);
  border-radius: 5px;
  margin-bottom: 4px;
  color: var(--text-side);
}
.skill-item .skill-name { font-weight: 600; color: var(--accent); }
.skill-item .skill-desc {
  font-size: 11px;
  color: var(--text-side-dim);
  margin-top: 2px;
}

.main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: var(--bg);
  min-width: 0;
  transition: background 0.2s;
  position: relative;
  z-index: 1;
}
.chat-header {
  padding: 12px 24px;
  border-bottom: 1px solid var(--border);
  background: var(--bg-card);
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
  transition: background 0.2s, border-color 0.2s;
}
.model-select {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 6px 10px;
  font-family: inherit;
  font-size: 13px;
  cursor: pointer;
  color: var(--text);
  outline: none;
}
.model-select:hover { border-color: var(--accent); }
.model-select option,
.model-select optgroup {
  background: var(--bg-card);
  color: var(--text);
}
.model-select optgroup {
  font-weight: 600;
  color: var(--accent);
}
.chat-title-display {
  flex: 1;
  font-size: 14px;
  font-weight: 500;
  color: var(--text);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.messages {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}
.message { max-width: 820px; margin: 0 auto; width: 100%; }
.message-user { display: flex; justify-content: flex-end; }
.message-user .bubble {
  background: var(--bg-user-bubble);
  padding: 12px 16px;
  border-radius: 16px;
  max-width: 75%;
  white-space: pre-wrap;
  line-height: 1.55;
  font-size: 15px;
}
.message-assistant .content {
  white-space: pre-wrap;
  line-height: 1.6;
  font-size: 15px;
  color: var(--text);
}
.message-assistant .content code {
  font-family: 'JetBrains Mono', monospace;
  font-size: 13px;
  background: var(--code-bg);
  padding: 1px 5px;
  border-radius: 4px;
}

.tool-block {
  background: var(--bg-tool);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 10px 12px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 12px;
  margin: 8px auto;
  max-width: 820px;
  width: 100%;
  transition: background 0.2s, border-color 0.2s;
}
.tool-name { color: var(--accent); font-weight: 600; }
.tool-args { color: var(--text-dim); margin-top: 4px; word-break: break-all; }
.tool-result {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid var(--border);
  white-space: pre-wrap;
  word-break: break-word;
  max-height: 280px;
  overflow-y: auto;
  color: var(--text);
  line-height: 1.5;
}

.input-area {
  padding: 16px 24px 24px;
  background: var(--bg-card);
  border-top: 1px solid var(--border);
  flex-shrink: 0;
  transition: background 0.2s, border-color 0.2s;
}
.input-wrap {
  max-width: 820px;
  margin: 0 auto;
  display: flex;
  gap: 8px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 8px;
  box-shadow: var(--shadow);
  transition: border-color 0.15s, background 0.2s;
}
.input-wrap:focus-within { border-color: var(--accent); }
.input-wrap textarea {
  flex: 1;
  border: none;
  outline: none;
  resize: none;
  font-family: inherit;
  font-size: 15px;
  padding: 8px;
  max-height: 200px;
  background: transparent;
  color: var(--text);
  line-height: 1.5;
}
.input-wrap button {
  background: var(--accent);
  border: none;
  color: white;
  padding: 8px 18px;
  border-radius: 8px;
  cursor: pointer;
  font-family: inherit;
  font-weight: 500;
  font-size: 13px;
  transition: background 0.15s;
  align-self: flex-end;
}
.input-wrap button:hover:not(:disabled) { background: var(--accent-hover); }
.input-wrap button:disabled { opacity: 0.5; cursor: not-allowed; }
.input-wrap button.cancel { background: var(--danger); }
.input-wrap button.cancel:hover { background: #b91c1c; }

.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  color: var(--text-dim);
  padding: 24px;
}
.empty-state h2 {
  font-weight: 700;
  font-size: 24px;
  color: var(--text);
  letter-spacing: -0.3px;
}
.empty-state p {
  font-size: 14px;
  max-width: 440px;
  text-align: center;
  line-height: 1.55;
}
.suggestions {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
  max-width: 560px;
  width: 100%;
  margin-top: 8px;
}
.suggestion {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 12px 14px;
  cursor: pointer;
  transition: border-color 0.15s, transform 0.1s;
  text-align: left;
}
.suggestion:hover { border-color: var(--accent); transform: translateY(-1px); }
.suggestion .sug-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--text);
  margin-bottom: 3px;
}
.suggestion .sug-desc {
  font-size: 12px;
  color: var(--text-dim);
  line-height: 1.4;
}

::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--scroll); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--scroll-hover); }
.sidebar ::-webkit-scrollbar-thumb { background: var(--scroll-side); }
.sidebar ::-webkit-scrollbar-thumb:hover { background: var(--scroll-side-hover); }

#particles {
  position: fixed;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}

@media (max-width: 720px) {
  .sidebar { width: 240px; }
  .message-user .bubble { max-width: 88%; }
  .suggestions { grid-template-columns: 1fr; }
}
</style>
</head>
<body data-theme="light">

<canvas id="particles"></canvas>

<aside class="sidebar">
  <div class="sidebar-header">
    <svg class="logo" viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg">
      <circle cx="16" cy="16" r="15" fill="#2a2b2f"/>
      <path d="M9 13 L14 16 L9 19" stroke="#FF8C00" stroke-width="2.5"
            fill="none" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="16" y1="19" x2="23" y2="19" stroke="#FF8C00" stroke-width="2.5"
            stroke-linecap="round"/>
    </svg>
    <span class="project-name">Poor Code</span>
  </div>

  <div class="side-tabs">
    <button class="side-tab active" data-tab="chats" onclick="switchTab('chats')">Чаты</button>
    <button class="side-tab" data-tab="settings" onclick="switchTab('settings')">Настройки</button>
  </div>

  <div class="side-panel" id="panel-chats">
    <div class="search-box">
      <input id="search" type="text" placeholder="Поиск по чатам…" autocomplete="off">
    </div>
    <button class="new-chat-btn" onclick="newChat()">
      <span class="plus">+</span> Новый чат
    </button>
    <div class="chats-section">
      <div class="section-title" id="pinned-title" style="display:none">📌 Закреплённые</div>
      <div id="pinned-list"></div>
      <div class="section-title">История</div>
      <div id="chats-list"></div>
    </div>
  </div>

  <div class="side-panel hidden" id="panel-settings">
    <div class="settings-panel">
      <div class="settings-group">
        <label class="settings-label">Тема</label>
        <select class="settings-select" id="set-theme" onchange="saveTheme(this.value)">
          <option value="light">Светлая (ChatGPT 2021)</option>
          <option value="dark">Тёмная</option>
          <option value="midnight">Полночь (GitHub Dark)</option>
          <option value="sepia">Сепия</option>
          <option value="sakura">Сакура 🌸</option>
          <option value="winter">Зима ❄️</option>
          <option value="autumn">Осень 🍂</option>
          <option value="forest">Лес 🌲</option>
          <option value="ocean">Океан 🌊</option>
          <option value="matrix">Матрица 🟢</option>
        </select>
      </div>

      <div class="settings-group">
        <label class="settings-label">Модель по умолчанию</label>
        <select class="settings-select" id="set-default-model"></select>
      </div>

      <div class="settings-group">
        <label class="settings-label">Язык</label>
        <input class="settings-input" id="set-language" type="text" placeholder="русский">
      </div>

      <div class="settings-group">
        <label class="settings-label">Стиль</label>
        <input class="settings-input" id="set-style" type="text" placeholder="кратко, по делу">
      </div>

      <div class="settings-group">
        <label class="settings-label">Системный промпт для модели</label>
        <select class="settings-select" id="prompt-model" onchange="loadModelPrompt()"></select>
        <textarea class="settings-textarea" id="prompt-text"
                  placeholder="Оставь пустым — будет использован базовый промпт"></textarea>
        <div class="settings-row">
          <button class="settings-btn" onclick="saveModelPrompt()">Сохранить</button>
          <button class="settings-btn ghost" onclick="resetModelPrompt()">Сбросить</button>
        </div>
        <div class="settings-hint">
          Промпт применяется к новым чатам с этой моделью и к текущему system-сообщению при смене модели.
        </div>
      </div>

      <div class="settings-group">
        <label class="settings-label">Скиллы</label>
        <div id="skills-list"></div>
        <div class="settings-hint">
          Установка: <code>/skills add owner/repo</code> в терминале.
        </div>
      </div>

      <div class="settings-group">
        <label class="settings-label">Окружение</label>
        <div id="doctor-info" class="settings-hint">загрузка…</div>
      </div>

      <div class="settings-row">
        <button class="settings-btn" onclick="saveGeneralSettings()">Сохранить настройки</button>
      </div>
    </div>
  </div>
</aside>

<main class="main">
  <div class="chat-header">
    <select class="model-select" id="model-select"></select>
    <div class="chat-title-display" id="chat-title"></div>
  </div>
  <div class="messages" id="messages"></div>
  <div class="input-area">
    <div class="input-wrap">
      <textarea id="input" rows="1" placeholder="Напиши сообщение…"></textarea>
      <button id="send-btn" onclick="sendMessage()">Отправить</button>
    </div>
  </div>
</main>

<script>
// ── частицы ──
const PARTICLES = {
  sakura: {
    count: 55,
    colors: ['#ffb7d5', '#ff9ec7', '#ffc4dc', '#ffd6e7', '#f8a5c2'],
    sizeMin: 5, sizeMax: 10,
    vxMin: -0.35, vxMax: 0.35,
    vyMin: 0.5, vyMax: 1.5,
    swayAmp: 28, swayFreq: 0.0008,
    rotSpeed: 0.5,
    shape: 'petal',
  },
  winter: {
    count: 80,
    colors: ['#ffffff', '#e8f4ff', '#d0e8ff', '#f0f8ff'],
    sizeMin: 2, sizeMax: 5,
    vxMin: -0.25, vxMax: 0.25,
    vyMin: 0.4, vyMax: 1.3,
    swayAmp: 14, swayFreq: 0.0012,
    rotSpeed: 0.15,
    shape: 'circle',
  },
  autumn: {
    count: 35,
    colors: ['#d97706', '#b45309', '#f59e0b', '#c2410c', '#ea580c'],
    sizeMin: 7, sizeMax: 14,
    vxMin: -0.5, vxMax: 0.5,
    vyMin: 0.7, vyMax: 1.6,
    swayAmp: 38, swayFreq: 0.0006,
    rotSpeed: 0.9,
    shape: 'leaf',
  },
};

const canvas = document.getElementById('particles');
const ctx = canvas.getContext('2d');
let particles = [];
let animId = null;
let activeTheme = null;

function resizeCanvas() {
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
}
window.addEventListener('resize', resizeCanvas);
resizeCanvas();

function rand(min, max) { return Math.random() * (max - min) + min; }

function makeParticle(cfg, anywhere) {
  return {
    x: rand(0, canvas.width),
    y: anywhere ? rand(0, canvas.height) : rand(-canvas.height, 0),
    size: rand(cfg.sizeMin, cfg.sizeMax),
    color: cfg.colors[Math.floor(Math.random() * cfg.colors.length)],
    vx: rand(cfg.vxMin, cfg.vxMax),
    vy: rand(cfg.vyMin, cfg.vyMax),
    swayAmp: rand(cfg.swayAmp * 0.4, cfg.swayAmp),
    swayFreq: rand(cfg.swayFreq * 0.6, cfg.swayFreq * 1.4),
    swayPhase: rand(0, Math.PI * 2),
    rot: rand(0, Math.PI * 2),
    rotSpeed: rand(-cfg.rotSpeed, cfg.rotSpeed),
    shape: cfg.shape,
  };
}

function drawPetal(p) {
  ctx.save();
  ctx.translate(p.x, p.y);
  ctx.rotate(p.rot);
  ctx.fillStyle = p.color;
  ctx.beginPath();
  ctx.ellipse(0, 0, p.size * 0.55, p.size, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

function drawSnow(p) {
  ctx.save();
  ctx.fillStyle = p.color;
  ctx.globalAlpha = 0.85;
  ctx.beginPath();
  ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

function drawLeaf(p) {
  ctx.save();
  ctx.translate(p.x, p.y);
  ctx.rotate(p.rot);
  ctx.fillStyle = p.color;
  ctx.beginPath();
  ctx.ellipse(0, 0, p.size * 0.45, p.size, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

function stopParticles() {
  if (animId) {
    cancelAnimationFrame(animId);
    animId = null;
  }
  particles = [];
  ctx.clearRect(0, 0, canvas.width, canvas.height);
}

function startParticles(theme) {
  stopParticles();
  const cfg = PARTICLES[theme];
  if (!cfg) return;
  activeTheme = theme;
  for (let i = 0; i < cfg.count; i++) {
    particles.push(makeParticle(cfg, true));
  }
  let t = 0;

  function step() {
    if (activeTheme !== theme) return;
    t += 16;
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    for (const p of particles) {
      p.y += p.vy;
      p.x += p.vx + Math.sin(t * p.swayFreq + p.swayPhase) * p.swayAmp * 0.02;
      p.rot += p.rotSpeed * 0.02;

      if (p.y - p.size > canvas.height) {
        p.y = -p.size;
        p.x = rand(0, canvas.width);
      }
      if (p.x < -p.size * 2) p.x = canvas.width + p.size;
      if (p.x > canvas.width + p.size * 2) p.x = -p.size;

      if (p.shape === 'petal') drawPetal(p);
      else if (p.shape === 'circle') drawSnow(p);
      else if (p.shape === 'leaf') drawLeaf(p);
    }

    animId = requestAnimationFrame(step);
  }
  animId = requestAnimationFrame(step);
}

// ── темы ──
const THEME_KEY = 'poorcode_theme';

function applyTheme(theme) {
  theme = theme || 'light';
  document.body.setAttribute('data-theme', theme);
  localStorage.setItem(THEME_KEY, theme);
  const sel = $('set-theme');
  if (sel) sel.value = theme;
  if (PARTICLES[theme]) startParticles(theme);
  else stopParticles();
}

function saveTheme(theme) {
  applyTheme(theme);
  fetch('/api/settings', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({theme})
  }).catch(() => {});
}

// ── состояние ──
let currentChat = null;
let chats = [];
let models = [];
let settings = {};
let sending = false;
let searchQuery = '';

const $ = (id) => document.getElementById(id);

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({
    '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'
  }[c]));
}

function switchTab(tab) {
  document.querySelectorAll('.side-tab').forEach(t => {
    t.classList.toggle('active', t.dataset.tab === tab);
  });
  $('panel-chats').classList.toggle('hidden', tab !== 'chats');
  $('panel-settings').classList.toggle('hidden', tab !== 'settings');
  if (tab === 'settings') loadSettings();
}

async function init() {
  const local = localStorage.getItem(THEME_KEY);
  if (local) {
    applyTheme(local);
  } else {
    try {
      const r = await fetch('/api/settings');
      const s = await r.json();
      applyTheme(s.theme || 'light');
    } catch (e) { applyTheme('light'); }
  }
  await loadModels();
  await loadChats();
  await loadSettings();
  renderEmpty();
}

async function loadModels() {
  try {
    const r = await fetch('/api/models');
    models = await r.json();
    const sel = $('model-select');
    const defSel = $('set-default-model');
    const promptSel = $('prompt-model');
    [sel, defSel, promptSel].forEach(s => { if (s) s.innerHTML = ''; });

    const grouped = {};
    models.forEach(m => {
      if (!grouped[m.provider]) grouped[m.provider] = [];
      grouped[m.provider].push(m);
    });

    for (const prov in grouped) {
      const grp = document.createElement('optgroup');
      grp.label = prov;
      grouped[prov].forEach(m => {
        const opt = document.createElement('option');
        opt.value = m.id;
        opt.textContent = m.name + ' — ' + m.tags;
        grp.appendChild(opt);
      });
      if (sel) sel.appendChild(grp);
      if (defSel) defSel.appendChild(grp.cloneNode(true));
      if (promptSel) promptSel.appendChild(grp.cloneNode(true));
    }

    if (sel) sel.onchange = () => changeModel(sel.value);
  } catch (e) { console.error(e); }
}

async function loadSettings() {
  try {
    const r = await fetch('/api/settings');
    settings = await r.json();
    if ($('set-theme')) $('set-theme').value = settings.theme || 'light';
    if ($('set-default-model')) $('set-default-model').value = settings.default_model || '';
    if ($('set-language')) $('set-language').value = settings.language || '';
    if ($('set-style')) $('set-style').value = settings.style || '';

    const skillsBox = $('skills-list');
    if (skillsBox) {
      if (settings.skills && settings.skills.length) {
        skillsBox.innerHTML = settings.skills.map(s =>
          `<div class="skill-item">
             <div class="skill-name">${escapeHtml(s.name || '?')}</div>
             <div class="skill-desc">${escapeHtml(s.description || '')}</div>
           </div>`).join('');
      } else {
        skillsBox.innerHTML = '<div class="settings-hint">Скиллов нет</div>';
      }
    }

    loadModelPrompt();
    loadDoctor();
  } catch (e) { console.error(e); }
}

async function loadModelPrompt() {
  const model = $('prompt-model').value;
  if (!model) return;
  try {
    const r = await fetch('/api/model_prompt?model=' + encodeURIComponent(model));
    const data = await r.json();
    $('prompt-text').value = data.prompt || '';
    $('prompt-text').placeholder = data.prompt
      ? ''
      : 'Базовый промпт (оставь пустым — использовать его)';
  } catch (e) { console.error(e); }
}

async function saveModelPrompt() {
  const model = $('prompt-model').value;
  const prompt = $('prompt-text').value;
  if (!model) return;
  await fetch('/api/model_prompt', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({model, prompt})
  });
  flash('Промпт сохранён для ' + model);
  loadSettings();
}

async function resetModelPrompt() {
  const model = $('prompt-model').value;
  if (!model) return;
  await fetch('/api/model_prompt', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({model, prompt: ''})
  });
  $('prompt-text').value = '';
  flash('Промпт сброшен');
  loadSettings();
}

async function saveGeneralSettings() {
  const payload = {
    theme: $('set-theme').value,
    default_model: $('set-default-model').value,
    language: $('set-language').value,
    style: $('set-style').value
  };
  await fetch('/api/settings', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(payload)
  });
  applyTheme(payload.theme);
  flash('Настройки сохранены');
}

async function loadDoctor() {
  try {
    const r = await fetch('/api/doctor');
    const d = await r.json();
    const env = d.env || {};
    $('doctor-info').innerHTML =
      `OS: ${escapeHtml(env.os || '?')} · Python: ${escapeHtml(env.python || '?')}<br>` +
      `git: ${d.git ? '✓' : '✗'} · node: ${d.node ? '✓' : '✗'} · npm: ${d.npm ? '✓' : '✗'}<br>` +
      `скиллов: ${d.skills} · чекпоинтов: ${d.checkpoints}`;
  } catch (e) { console.error(e); }
}

function flash(msg) {
  const div = document.createElement('div');
  div.style.cssText = 'position:fixed;top:16px;left:50%;transform:translateX(-50%);' +
    'background:var(--accent);color:#fff;padding:8px 16px;border-radius:8px;' +
    'font-size:13px;z-index:9999;box-shadow:var(--shadow);';
  div.textContent = msg;
  document.body.appendChild(div);
  setTimeout(() => div.remove(), 1800);
}

async function loadChats() {
  try {
    const r = await fetch('/api/chats');
    chats = await r.json();
    renderSidebar();
  } catch (e) { console.error(e); }
}

function renderSidebar() {
  const q = searchQuery.toLowerCase();
  const filtered = chats.filter(c => {
    if (!q) return true;
    const hay = (c.title || '') + ' ' + (c.model || '') + ' ' + (c.tags || []).join(' ');
    return hay.toLowerCase().includes(q);
  });
  const pinned = filtered.filter(c => c.is_pinned);
  const normal = filtered.filter(c => !c.is_pinned);

  const pinnedTitle = $('pinned-title');
  const pinnedList = $('pinned-list');
  const chatsList = $('chats-list');

  pinnedTitle.style.display = pinned.length ? 'block' : 'none';
  pinnedList.innerHTML = '';
  chatsList.innerHTML = '';

  pinned.forEach(c => pinnedList.appendChild(chatItem(c)));
  normal.forEach(c => chatsList.appendChild(chatItem(c)));

  if (filtered.length === 0) {
    chatsList.innerHTML = '<div style="color:var(--text-side-dim);font-size:12px;padding:12px 8px;">Ничего не найдено</div>';
  }
}

function chatItem(c) {
  const div = document.createElement('div');
  div.className = 'chat-item' + (currentChat === c.n ? ' active' : '') +
                  (c.is_pinned ? ' pinned' : '');
  const title = c.title || ('Чат #' + c.n);
  const tagsHtml = (c.tags && c.tags.length)
    ? `<div class="chat-item-model">${c.tags.map(t => '#' + escapeHtml(t)).join(' ')}</div>`
    : '';
  div.innerHTML = `
    <div class="chat-item-main">
      <div class="chat-item-title">${escapeHtml(title)}</div>
      <div class="chat-item-model">${escapeHtml(c.model)} · ${c.messages} msgs</div>
      ${tagsHtml}
    </div>
    <div class="chat-item-actions">
      <button class="pin-btn" title="Закрепить">★</button>
      <button class="del-btn" title="Удалить">✕</button>
    </div>`;
  div.onclick = (e) => {
    if (e.target.closest('button')) return;
    openChat(c.n);
  };
  div.querySelector('.pin-btn').onclick = (e) => {
    e.stopPropagation();
    pinChat(c.n);
  };
  div.querySelector('.del-btn').onclick = (e) => {
    e.stopPropagation();
    deleteChat(c.n);
  };
  return div;
}

async function pinChat(n) {
  await fetch('/api/chats/' + n + '/pin', {method: 'POST'});
  await loadChats();
}

async function deleteChat(n) {
  if (!confirm('Удалить чат #' + n + '?')) return;
  await fetch('/api/chats/' + n, {method: 'DELETE'});
  if (currentChat === n) {
    currentChat = null;
    renderEmpty();
  }
  await loadChats();
}

async function newChat() {
  const model = $('model-select').value || (settings.default_model) ||
                (models[0] && models[0].id) || '';
  const r = await fetch('/api/chats/new', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({model})
  });
  const data = await r.json();
  await loadChats();
  await openChat(data.n);
}

async function openChat(n) {
  currentChat = n;
  renderSidebar();
  try {
    const r = await fetch('/api/chats/' + n);
    const data = await r.json();
    if (data.error) {
      renderEmpty();
      return;
    }
    if (data.model && $('model-select')) {
      $('model-select').value = data.model;
    }
    $('chat-title').textContent = data.title || ('Чат #' + n);
    renderMessages(data.messages || []);
  } catch (e) { console.error(e); }
}

function renderEmpty() {
  $('chat-title').textContent = '';
  const suggestions = [
    {title: 'Прочитай app.py', desc: 'Показать содержимое и краткое описание'},
    {title: 'Сделай ревью git diff', desc: 'Найти баги и предложить фиксы'},
    {title: 'Поставь скилл', desc: 'skill_install owner/repo'},
    {title: 'Структура проекта', desc: 'list_dir . depth=3'}
  ];
  $('messages').innerHTML = `
    <div class="empty-state">
      <h2>Poor Code</h2>
      <p>Напиши задачу — агент прочитает файлы, вызовет тулзы и сделает всё сам.</p>
      <div class="suggestions">
        ${suggestions.map((s, i) => `
          <div class="suggestion" onclick="useSuggestion(${i})">
            <div class="sug-title">${s.title}</div>
            <div class="sug-desc">${s.desc}</div>
          </div>`).join('')}
      </div>
    </div>`;
}

function useSuggestion(i) {
  const texts = [
    'Прочитай app.py и опиши, что он делает',
    'Сделай ревью текущих изменений в git и предложи фиксы',
    'Установи скилл: skill_install(handle="owner/repo")',
    'Покажи структуру проекта: list_dir depth=3'
  ];
  $('input').value = texts[i] || '';
  $('input').focus();
}

function renderMessages(msgs) {
  const box = $('messages');
  box.innerHTML = '';
  let hasContent = false;
  msgs.forEach(m => {
    if (m.role === 'system') return;
    hasContent = true;
    appendMessage(m);
  });
  if (!hasContent) {
    renderEmpty();
    return;
  }
  scrollBottom();
}

function appendMessage(m) {
  const box = $('messages');
  const empty = box.querySelector('.empty-state');
  if (empty) empty.remove();

  if (m.role === 'user') {
    const div = document.createElement('div');
    div.className = 'message message-user';
    div.innerHTML = `<div class="bubble">${escapeHtml(m.content || '')}</div>`;
    box.appendChild(div);
  } else if (m.role === 'assistant') {
    if (m.content) {
      const div = document.createElement('div');
      div.className = 'message message-assistant';
      div.innerHTML = `<div class="content">${escapeHtml(m.content)}</div>`;
      box.appendChild(div);
    }
    if (m.tool_calls) {
      m.tool_calls.forEach(tc => {
        const fn = tc.function || {};
        let args = '';
        try { args = JSON.stringify(JSON.parse(fn.arguments || '{}')); }
        catch (e) { args = fn.arguments || ''; }
        appendToolBlock(fn.name || '?', args, null);
      });
    }
  }
  scrollBottom();
}

function appendToolBlock(name, args, result) {
  const box = $('messages');
  const div = document.createElement('div');
  div.className = 'tool-block';
  div.innerHTML = `<div class="tool-name">⚙ ${escapeHtml(name)}</div>
    <div class="tool-args">${escapeHtml(args || '')}</div>
    <div class="tool-result" style="display:${result ? 'block' : 'none'}">${escapeHtml(result || '')}</div>`;
  box.appendChild(div);
  scrollBottom();
  return div;
}

function scrollBottom() {
  const box = $('messages');
  box.scrollTop = box.scrollHeight;
}

function setSending(v) {
  sending = v;
  const btn = $('send-btn');
  btn.textContent = v ? 'Стоп' : 'Отправить';
  btn.className = v ? 'cancel' : '';
  btn.onclick = v ? cancelSend : sendMessage;
}

async function cancelSend() {
  try {
    await fetch('/api/cancel', {method: 'POST'});
  } catch (e) { console.error(e); }
}

async function sendMessage() {
  const input = $('input');
  const text = input.value.trim();
  if (!text || sending) return;

  if (!currentChat) {
    const model = $('model-select').value || settings.default_model ||
                  (models[0] && models[0].id) || '';
    const r = await fetch('/api/chats/new', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({model})
    });
    const data = await r.json();
    currentChat = data.n;
    await loadChats();
  }

  input.value = '';
  input.style.height = 'auto';
  setSending(true);

  appendMessage({role: 'user', content: text});

  const box = $('messages');
  const empty = box.querySelector('.empty-state');
  if (empty) empty.remove();

  const assistantDiv = document.createElement('div');
  assistantDiv.className = 'message message-assistant';
  const contentDiv = document.createElement('div');
  contentDiv.className = 'content';
  assistantDiv.appendChild(contentDiv);
  box.appendChild(assistantDiv);

  let currentToolDiv = null;

  try {
    const resp = await fetch('/api/chat/send', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({chat_n: currentChat, message: text})
    });

    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const {done, value} = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, {stream: true});

      let idx;
      while ((idx = buffer.indexOf('\n\n')) !== -1) {
        const chunk = buffer.slice(0, idx);
        buffer = buffer.slice(idx + 2);
        handleSSE(chunk, contentDiv,
          (name, args) => { currentToolDiv = appendToolBlock(name, args, null); },
          (result) => {
            if (currentToolDiv) {
              const rdiv = currentToolDiv.querySelector('.tool-result');
              rdiv.style.display = 'block';
              rdiv.textContent = result;
            }
          });
      }
      scrollBottom();
    }
  } catch (e) {
    contentDiv.textContent += '\n[ошибка: ' + e + ']';
  } finally {
    setSending(false);
    await loadChats();
    if (currentChat) {
      const r = await fetch('/api/chats/' + currentChat);
      const data = await r.json();
      if (data.title) $('chat-title').textContent = data.title;
    }
  }
}

function handleSSE(chunk, contentDiv, onTool, onToolResult) {
  const lines = chunk.split('\n');
  let event = 'message';
  let data = '';
  for (const line of lines) {
    if (line.startsWith('event: ')) event = line.slice(7);
    else if (line.startsWith('data: ')) data += line.slice(6);
  }
  if (!data) return;
  let payload;
  try { payload = JSON.parse(data); } catch (e) { return; }

  if (event === 'delta') {
    contentDiv.textContent += payload.content || '';
  } else if (event === 'tool_call') {
    onTool(payload.name, JSON.stringify(payload.args || {}));
  } else if (event === 'tool_result') {
    onToolResult(payload.result || '');
  } else if (event === 'error') {
    contentDiv.textContent += '\n[ошибка: ' + (payload.message || '?') + ']';
  } else if (event === 'cancelled') {
    contentDiv.textContent += '\n[отменено]';
  }
}

async function changeModel(model) {
  if (!currentChat || !model) return;
  await fetch('/api/chats/' + currentChat + '/model', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({model})
  });
}

$('search').addEventListener('input', (e) => {
  searchQuery = e.target.value;
  renderSidebar();
});

$('input').addEventListener('input', (e) => {
  const el = e.target;
  el.style.height = 'auto';
  el.style.height = Math.min(el.scrollHeight, 200) + 'px';
});

$('input').addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

init();
</script>
</body>
</html>
"""