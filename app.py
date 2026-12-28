#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Poor Code — терминальный AI-агент + веб-интерфейс.
Запуск: py app.py
Зависимости: py -m pip install openai prompt_toolkit rich pillow flask httpx
"""

import os
import sys
import json
import time
import base64
import platform
import webbrowser
import subprocess
import urllib.request
import urllib.error
import urllib.parse
import re
import shutil
import hashlib
import socket
import argparse
import threading
import contextlib
from pathlib import Path
from datetime import datetime

try:
    from openai import OpenAI, APITimeoutError
except ImportError:
    print("Установи: py -m pip install openai prompt_toolkit rich pillow flask httpx")
    sys.exit(1)
try:
    import httpx
except ImportError:
    print("Установи: py -m pip install httpx")
    sys.exit(1)
try:
    from prompt_toolkit import PromptSession
    from prompt_toolkit.key_binding import KeyBindings
    from prompt_toolkit.formatted_text import ANSI
    from prompt_toolkit.completion import WordCompleter
except ImportError:
    print("Установи: py -m pip install prompt_toolkit")
    sys.exit(1)
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.syntax import Syntax
except ImportError:
    print("Установи: py -m pip install rich")
    sys.exit(1)


# ═════════════════════════════════════════════════════════════
#  КОНФИГ
# ═════════════════════════════════════════════════════════════

# Never put API keys in source code. Configure the provider with environment variables.
# Никогда не храните API-ключи в исходниках. Настройте провайдера через переменные окружения.
PROVIDER_CONFIG = {
    "anymodel": {"env": "ANYMODEL_API_KEY", "base_url": "https://anymodel.org/v1"},
    "openrouter": {"env": "OPENROUTER_API_KEY", "base_url": "https://openrouter.ai/api/v1"},
    "groq": {"env": "GROQ_API_KEY", "base_url": "https://api.groq.com/openai/v1"},
    "together": {"env": "TOGETHER_API_KEY", "base_url": "https://api.together.xyz/v1"},
    "cerebras": {"env": "CEREBRAS_API_KEY", "base_url": "https://api.cerebras.ai/v1"},
    "mistral": {"env": "MISTRAL_API_KEY", "base_url": "https://api.mistral.ai/v1"},
    "openai": {"env": "OPENAI_API_KEY", "base_url": "https://api.openai.com/v1"},
}

# Model IDs prefixed with "or:" are sent to OpenRouter without the prefix.
# Остальные специальные префиксы выбирают соответствующий OpenAI-compatible API.
MODEL_PROVIDERS = {
    "or:": "openrouter", "groq:": "groq", "together:": "together",
    "cerebras:": "cerebras", "mistral:": "mistral", "openai:": "openai",
}

def provider_for_model(model: str | None) -> str:
    model = model or ""
    for prefix, provider in MODEL_PROVIDERS.items():
        if model.startswith(prefix):
            return provider
    return "anymodel"

def api_model_id(model: str) -> str:
    for prefix in MODEL_PROVIDERS:
        if model.startswith(prefix):
            return model[len(prefix):]
    return model


def model_provider_label(model: str) -> str:
    return provider_for_model(model).title()

def provider_key(provider: str) -> str:
    return os.environ.get(PROVIDER_CONFIG[provider]["env"], "").strip()

BASE_URL = PROVIDER_CONFIG["anymodel"]["base_url"]
API_KEY = provider_key("anymodel")

# Backwards-compatible alias, but still no secrets in source.
if os.environ.get("ANYMODEL_API_KEY"):
    API_KEY = os.environ["ANYMODEL_API_KEY"].strip()

console = None

console = Console()
WORKSPACE = Path.cwd()
SCRIPT_DIR = Path(__file__).resolve().parent
CONTEXT_DIR = SCRIPT_DIR / "Context"
CONTEXT_DIR.mkdir(exist_ok=True)
GLOBAL_CTX_FILE = CONTEXT_DIR / "Global_Context.json"
SKILLS_DIR = SCRIPT_DIR / ".poorcode_skills"
CHECKPOINTS_DIR = SCRIPT_DIR / ".poorcode_checkpoints"
UPLOADS_DIR = CONTEXT_DIR / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)
INIT_FILE = WORKSPACE / "POORCODE.md"
LOG_FILE = SCRIPT_DIR / "poorcode.log"

ORANGE = "#FF8C00"

SKIP_DIRS = {
    "node_modules", ".git", ".venv", "__pycache__", "dist",
    ".poorcode_checkpoints", ".poorcode_skills", ".idea", ".vscode",
    "build", "target", ".next", ".nuxt", "coverage", "Context",
}

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
      "AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/122.0.0.0 Safari/537.36")

_CANCEL_FLAG = {"cancel": False}
_CHAT_LOCK = threading.Lock()
_CLIENTS = {}


def get_client(model: str | None = None) -> OpenAI:
    """Return a cached OpenAI-compatible client for the selected model."""
    provider = provider_for_model(model)
    key = provider_key(provider)
    if not key:
        raise RuntimeError(
            f"Missing {PROVIDER_CONFIG[provider]['env']}. "
            f"Set it in the environment before starting Poor Code."
        )
    cache_key = (provider, key)
    if cache_key not in _CLIENTS:
        _CLIENTS[cache_key] = OpenAI(
            api_key=key, base_url=PROVIDER_CONFIG[provider]["base_url"], timeout=120.0
        )
    return _CLIENTS[cache_key]


def log(msg: str) -> None:
    try:
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {msg}\n")
    except Exception:
        pass


# ─────────────────────────────────────────────────────────────
#  АРТ / СПИННЕРЫ
# ─────────────────────────────────────────────────────────────

BANNER = r"""
  ██████╗  ██████╗  ██████╗ ██████╗      ██████╗ ██████╗ ██████╗ ███████╗
  ██╔══██╗██╔═══██╗██╔═══██╗██╔══██╗    ██╔════╝██╔═══██╗██╔══██╗██╔════╝
  ██████╔╝██║   ██║██║   ██║██████╔╝    ██║     ██║   ██║██║  ██║█████╗
  ██╔═══╝ ██║   ██║██║   ██║██╔══██╗    ██║     ██║   ██║██║  ██║██╔══╝
  ██║     ╚██████╔╝╚██████╔╝██║  ██║    ╚██████╗╚██████╔╝██████╔╝███████╗
  ╚═╝      ╚═════╝  ╚═════╝ ╚═╝  ╚═╝     ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝
"""

SPINNERS = {
    "think": "dots",
    "tool": "line",
    "skill": "bouncingBar",
    "api": "aesthetic",
    "cmd": "simpleDotsScrolling",
}


@contextlib.contextmanager
def timed_action(label: str, spinner: str = "dots", color: str = ORANGE,
                 silent: bool = False):
    start = time.time()
    if silent:
        yield
    else:
        with console.status(f"[{color}]{label}…[/{color}]", spinner=spinner):
            yield
    elapsed = time.time() - start
    if not silent:
        console.print(f"[dim]⏱ {label}: {elapsed:.2f}с[/dim]")


# ─────────────────────────────────────────────────────────────
#  КАТАЛОГ МОДЕЛЕЙ (топ + новые + дубли путей)
# ─────────────────────────────────────────────────────────────

PROVIDERS = {
    "1": {"name": "OpenRouter / OpenRouter", "color": "#7C3AED", "models": [
        ("or:openai/gpt-4o-mini", "OpenAI GPT-4o mini", "Tokens · General · Vision"),
        ("or:google/gemini-2.0-flash-001", "Google Gemini 2.0 Flash", "Tokens · Fast · Vision"),
        ("or:deepseek/deepseek-chat-v3-0324", "DeepSeek V3", "Tokens · Coding · Cheap"),
        ("or:meta-llama/llama-3.3-70b-instruct", "Llama 3.3 70B", "Tokens · Coding · Text"),
        ("or:qwen/qwen-2.5-coder-32b-instruct", "Qwen 2.5 Coder 32B", "Tokens · Coding · Cheap"),
    ]},
    "2": {"name": "Топ / Top (AnyModel)", "color": ORANGE, "models": [
        ("cc/claude-opus-5-6",                   "Claude Opus 5.6",     "#1 · Exp · Fire · Coding · Text · Agent"),
        ("cc/claude-fable-5-2",                  "Claude Fable 5.2",    "#2 · Exp · Coding · Text · Agent"),
        ("cx/gpt-6.3-astra",                     "GPT-6.3 Astra",       "#3 · Exp · Eco · Fire · Coding · Text · Agent"),
        ("cc/claude-sonnet-5-6",                 "Claude Sonnet 5.6",   "#5 · Exp · Fire · Coding · Text · Agent"),
        ("cx/gpt-6.2-astra",                     "GPT-6.2 Astra",       "#7 · Eco · Coding · Text · Agent"),
        ("cc/claude-opus-5-5",                   "Claude Opus 5.5",     "#9 · Exp · Coding · Text · Agent"),
        ("cx/gpt-6.2-sol",                       "GPT-6.2 Sol",         "#11 · Eco · Fire · Coding · Text · Agent"),
        ("cc/claude-sonnet-5-5",                 "Claude Sonnet 5.5",   "#13 · Eco · Coding · Text · Agent"),
        ("cx/gpt-6-astra",                       "GPT-6 Astra",         "#15 · Eco · Coding · Text · Agent"),
        ("cc/claude-opus-5",                     "Claude Opus 5",       "#17 · Exp · Coding · Text · Agent"),
        ("cx/gpt-6.1-sol",                       "GPT-6.1 Sol",         "#19 · Eco · Coding · Text · Agent"),
        ("qwen/qwen4-max",                       "Qwen4 Max",           "#21 · Eco · Coding · Text · Agent"),
        ("cc/claude-sonnet-5",                   "Claude Sonnet 5",     "#23 · Eco · Coding · Text"),
        ("cx/gpt-6.1-terra",                     "GPT-6.1 Terra",       "#25 · Eco · Coding · Text"),
        ("kmc/k3.1-pro",                         "Kimi K3.1 Pro",       "#27 · Eco · Coding · Text · Agent"),
        ("muse/muse-ember-1.1",                  "Muse Ember 1.1",      "#30 · Eco · Fire · Coding · Text"),
        ("ds/deepseek-v4.1-flash",               "DeepSeek V4.1 Flash", "#34 · Eco · Fire · Coding · Text · Agent"),
        ("cc/claude-opus-4-8",                   "Claude Opus 4.8",     "#36 · Eco · Coding · Text"),
        ("ds/deepseek-v4-pro",                   "DeepSeek V4 Pro",     "#39 · Eco · Coding · Text"),
        ("glm/glm-5.4",                          "GLM-5.4",             "#41 · Eco · Coding · Text · Agent"),
        ("aws/amazon-ergo",                      "Amazon Ergo",         "#44 · Eco · Coding · Text"),
        ("cx/gpt-6-luna",                        "GPT-6 Luna",          "#47 · Eco · Fire · Coding · Text"),
        ("glm/glm-5.3",                          "GLM-5.3",             "#50 · Eco · Coding · Text"),
        ("cc/claude-opus-4-7",                   "Claude Opus 4.7",     "#53 · Eco · Coding · Text"),
        ("qwen/qwen3.8-max",                     "Qwen3.8 Max",         "#56 · Eco · Coding · Text"),
        ("ds/deepseek-v4.1-flash-uncensored",    "DeepSeek V4.1 Unc",   "#59 · Eco · Fire · Coding · Text · Unc"),
        ("ds/deepseek-v4-flash-vision",          "DeepSeek V4 FVision", "#61 · Eco · Vision · Coding · Text"),
        ("glm/glm-5.3-flash-uncensored",         "GLM-5.3 Flash Unc",   "#64 · Eco · Fire · Coding · Text · Unc"),
        ("cc/claude-sonnet-4-5-20250929",        "Claude Sonnet 4.5",   "#67 · Eco · Coding · Text"),
        ("cc/claude-opus-4-6",                   "Claude Opus 4.6",     "#70 · Eco · Coding · Text"),
        ("glm/glm-5.2",                          "GLM-5.2",             "#74 · Eco · Coding · Text"),
        ("qwen/qwen3.7-max",                     "Qwen3.7 Max",         "#78 · Eco · Coding · Text"),
        ("cc/claude-haiku-5-5",                  "Claude Haiku 5.5",    "#82 · Eco · Fire · Coding · Text"),
        ("cc/claude-opus-4-5-20251101",          "Claude Opus 4.5",     "#86 · Eco · Coding · Text"),
        ("qwen/qwen3.7-plus",                    "Qwen3.7 Plus",        "#92 · Eco · Coding · Text"),
        ("glm/glm-5",                            "GLM-5",               "#98 · Eco · Coding · Text"),
        ("am/nemotron-3-ultra-550b-a55b",        "Nemotron 3 Ultra",    "#126 · Eco · Coding · Text · Free"),
    ]},
    "3": {"name": "Grok / Grok", "color": "#9CA3AF", "models": [
        ("gcli/grok-4.7",                        "Grok 4.7 (gcli)",     "Eco · Coding · Text · Agent"),
        ("aws/grok-4.7",                         "Grok 4.7 (aws)",      "Eco · Coding · Text · Agent"),
        ("xai/grok-4.6",                         "Grok 4.6",            "Eco · Coding · Text"),
        ("xai/grok-4.5",                         "Grok 4.5",            "Eco · Coding · Text"),
    ]},
    "4": {"name": "Прочее / Other (AnyModel)", "color": "#FBBF24", "models": [
        ("aws/glm-5",                            "GLM-5 (aws)",         "Eco · Coding · Text"),
        ("uncensored/orcacyber-zero-1.5",        "OrcaCyber Zero 1.5",  "Unc · Coding · Text"),
        ("uncensored/qwen-4-35b-a3b-uncensored", "Qwen4 35B Unc",       "Unc · Coding · Text"),
        ("am/nemotron-3-nano-omni-30b-a3b-reasoning", "Nemotron Nano",  "Free · Coding · Text"),
    ]},
}


def model_display(model_id: str) -> str:
    for p in PROVIDERS.values():
        for mid, mname, _ in p["models"]:
            if mid == model_id:
                return mname
    return model_id


def model_color(model_id: str) -> str:
    for p in PROVIDERS.values():
        if any(m[0] == model_id for m in p["models"]):
            return p["color"]
    return ORANGE


def _tags_list(tags_str: str) -> list[str]:
    parts = [t.strip().lower() for t in tags_str.split("·") if t.strip()]
    out = []
    for p in parts:
        if p.startswith("#"):
            continue
        out.append(p)
    return out


def all_models_flat() -> list[dict]:
    out = []
    for prov in PROVIDERS.values():
        for mid, mname, tags in prov["models"]:
            out.append({
                "id": mid,
                "name": mname,
                "tags": _tags_list(tags),
                "tags_raw": tags,
                "provider": prov["name"],
                "color": prov["color"],
            })
    return out


# ─────────────────────────────────────────────────────────────
#  КОМАНДЫ
# ─────────────────────────────────────────────────────────────

COMMANDS = {
    "/help":        "показать команды",
    "/tools":       "вкл/выкл tool-calls: /tools on|off",
    "/models":      "показать модели из /v1/models",
    "/settings":    "настройки (язык, стиль, авто-режимы)",
    "/new":         "начать новый чат",
    "/cstart":      "продолжить чат: /cstart 3",
    "/chats":       "список сохранённых чатов",
    "/model":       "сменить модель",
    "/save":        "сохранить чат",
    "/rename":      "переименовать чат: /rename N Заголовок",
    "/title":       "заголовок текущего чата",
    "/delete":      "удалить чат: /delete N",
    "/stats":       "статистика",
    "/tokens":      "usage текущего чата",
    "/global":      "глобальный контекст",
    "/lang":        "сменить язык",
    "/style":       "сменить стиль",
    "/system":      "системный промпт",
    "/export":      "экспорт чата: /export md|json",
    "/import":      "импорт текста",
    "/undo":        "откатить последний ход",
    "/retry":       "переотправить запрос",
    "/continue":    "продолжить генерацию",
    "/compact":     "сжать историю",
    "/pin":         "закрепить сообщение",
    "/search":      "поиск по чатам",
    "/clear":       "очистить экран",
    "/exit":        "выход",
    "/init":        "просканировать проект → POORCODE.md",
    "/diff":        "git diff / изменения",
    "/commit":      "git commit с сообщением",
    "/review":      "код-ревью текущих изменений",
    "/rewind":      "откатить файлы к последнему чекпоинту",
    "/checkpoints": "список чекпоинтов",
    "/restore":     "восстановить чекпоинт: /restore ID",
    "/fork":        "ответвить диалог в новый чат",
    "/clone":       "клонировать текущий чат в новый",
    "/merge":       "влить чат: /merge N",
    "/tag":         "добавить тег: /tag имя",
    "/skills":      "список скиллов",
    "/skills add":  "установить скилл с GitHub",
    "/doctor":      "диагностика окружения",
    "/cost":        "расход токенов",
    "/context":     "анализ контекста",
    "/cancel":      "прервать текущий поток",
    "/maxtokens":   "макс. токенов: /maxtokens 4000",
    "/temp":        "temperature: /temp 0.7",
    "/tree":        "дерево проекта: /tree [path]",
    "/find":        "поиск файлов: /find *.py",
}

COMPLETER = WordCompleter(list(COMMANDS.keys()), ignore_case=True, sentence=False)


# ─────────────────────────────────────────────────────────────
#  ГЛОБАЛЬНЫЙ КОНТЕКСТ
# ─────────────────────────────────────────────────────────────

DEFAULT_GLOBAL = {
    "style": "кратко, по делу, без воды",
    "language": "русский",
    "main_requests": [],
    "preferences": {},
    "skills": [],
    "auto_continue": True,
    "auto_compact": True,
    "max_steps": 50,
    "max_empty_retries": 3,
    "fallback_after_failures": 3,
    "compact_threshold_chars": 80000,
    "stream_idle_timeout": 90,
    "max_step_seconds": 600,
    "theme": "light",
    "default_model": "or:openai/gpt-4o-mini",
    "model_system_prompts": {},
}


def load_global_ctx() -> dict:
    if GLOBAL_CTX_FILE.exists():
        try:
            data = {**DEFAULT_GLOBAL, **json.loads(GLOBAL_CTX_FILE.read_text("utf-8"))}
            data.setdefault("model_system_prompts", {})
            return data
        except Exception:
            pass
    save_global_ctx(DEFAULT_GLOBAL)
    return dict(DEFAULT_GLOBAL)


def save_global_ctx(ctx: dict) -> None:
    CONTEXT_DIR.mkdir(exist_ok=True)
    GLOBAL_CTX_FILE.write_text(json.dumps(ctx, ensure_ascii=False, indent=2), "utf-8")


def global_prompt() -> str:
    g = load_global_ctx()
    lines = [
        f"Язык: {g.get('language', 'русский')}.",
        f"Стиль: {g.get('style', 'по делу')}.",
    ]
    if g.get("main_requests"):
        lines.append("Частые просьбы: " + "; ".join(g["main_requests"][-8:]))
    skills = g.get("skills", [])
    if skills:
        lines.append("Установленные скиллы (можно вызвать через skill_run):")
        for s in skills:
            lines.append(f"  • {s.get('name', '?')}: {s.get('description', '')[:100]}")
    return "\n".join(lines)


def base_system_prompt() -> str:
    base = (
        "Ты — Poor Code, агент для разработки в терминале.\n"
        f"Workspace: {WORKSPACE}\n\n"
        + global_prompt() + "\n\n"
        "ПРАВИЛА:\n"
        "• Перед правкой читай файл (read_file).\n"
        "• Для новых файлов — write_file, для правок — edit_file или patch.\n"
        "• Нужен shell — run_shell.\n"
        "• Новый проект — scaffold(kind=...), затем install_packages, затем check_project.\n"
        "• Сначала ищи информацию (read_file/list_dir/grep/find_files), потом пиши код.\n"
        "• Не выдумывай содержимое файлов.\n"
        "• Скриншот — screenshot(). Картинку модели — read_image(path).\n"
        "• HTTP — http_request(method, url, headers, body).\n"
        "• Установка скилла — skill_install(handle='owner/repo'). Список — skill_list().\n"
        "• Вызов скилла — skill_run(name='skill-name', task='...').\n"
        "• Если задача подходит под установленный скилл — САМ вызывай "
        "skill_run(name='...', task='...'). Не спрашивай разрешения. "
        "Сначала проверь skill_list(), потом вызывай.\n"
        "• Если задача большая — разбивай на шаги, после каждого шага проверяй (check_project, run_shell).\n"
    )
    if INIT_FILE.exists():
        base += f"\n=== POORCODE.md ===\n{INIT_FILE.read_text('utf-8', errors='replace')[:3000]}\n"
    return base


def system_prompt(model_id: str | None = None) -> str:
    g = load_global_ctx()
    msp = g.get("model_system_prompts", {}) or {}
    if model_id and model_id in msp and msp[model_id].strip():
        return msp[model_id]
    return base_system_prompt()


# ─────────────────────────────────────────────────────────────
#  КОНТЕКСТЫ ЧАТОВ
# ─────────────────────────────────────────────────────────────

def chat_file(n: int) -> Path:
    return CONTEXT_DIR / f"Chat_{n}_Context.json"


def list_chats() -> list[dict]:
    out = []
    for f in sorted(CONTEXT_DIR.glob("Chat_*_Context.json")):
        try:
            data = json.loads(f.read_text("utf-8"))
            out.append({
                "n": int(f.stem.split("_")[1]),
                "model": data.get("model", "?"),
                "title": data.get("title", ""),
                "messages": len(data.get("messages", [])),
                "updated": data.get("updated", ""),
                "tokens": data.get("tokens", {"in": 0, "out": 0}),
                "is_pinned": data.get("is_pinned", False),
                "tags": data.get("tags", []),
            })
        except Exception:
            continue
    return out


def next_chat_number() -> int:
    nums = [c["n"] for c in list_chats()]
    return (max(nums) + 1) if nums else 1


def save_chat(n: int, model: str, messages: list, extra: dict | None = None) -> None:
    with _CHAT_LOCK:
        CONTEXT_DIR.mkdir(exist_ok=True)
        f = chat_file(n)
        old = {}
        if f.exists():
            try:
                old = json.loads(f.read_text("utf-8"))
            except Exception:
                old = {}
        data = dict(old)
        data.update({
            "chat": n,
            "model": model,
            "updated": time.strftime("%Y-%m-%d %H:%M:%S"),
            "messages": messages,
        })
        data.setdefault("title", "")
        data.setdefault("tokens", {"in": 0, "out": 0})
        data.setdefault("pinned", [])
        if extra:
            data.update(extra)
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf-8")


def load_chat(n: int) -> dict | None:
    f = chat_file(n)
    if not f.exists():
        return None
    try:
        return json.loads(f.read_text("utf-8"))
    except Exception:
        return None


# ─────────────────────────────────────────────────────────────
#  СКИЛЛЫ
# ─────────────────────────────────────────────────────────────

def skills_root() -> Path:
    SKILLS_DIR.mkdir(exist_ok=True)
    return SKILLS_DIR


def skill_install(handle: str) -> str:
    parts = handle.strip().split("/")
    if len(parts) < 2:
        return "[error] формат: owner/repo или owner/repo/skill-name"
    owner, repo = parts[0], parts[1]
    target_name = parts[2] if len(parts) >= 3 else None

    dest_root = skills_root()
    clone_dir = dest_root / f"_tmp_clone_{int(time.time())}"
    if clone_dir.exists():
        shutil.rmtree(clone_dir, ignore_errors=True)

    url = f"https://github.com/{owner}/{repo}.git"
    rc, out = _run(f'git clone --depth 1 "{url}" "{clone_dir}"', WORKSPACE, 180)
    if rc != 0:
        shutil.rmtree(clone_dir, ignore_errors=True)
        return f"[error] clone failed:\n{out[:500]}"

    all_skills = list(clone_dir.rglob("SKILL.md"))
    if not all_skills:
        shutil.rmtree(clone_dir, ignore_errors=True)
        return f"[error] SKILL.md не найден в {owner}/{repo}"

    if target_name:
        exact = [p for p in all_skills if p.parent.name == target_name]
        rel = [p for p in all_skills
               if str(p.parent.relative_to(clone_dir)).replace("\\", "/") == target_name]
        all_skills = exact or rel
        if not all_skills:
            avail = ", ".join(sorted({p.parent.name for p in clone_dir.rglob("SKILL.md")}))
            shutil.rmtree(clone_dir, ignore_errors=True)
            return f"[error] скилл «{target_name}» не найден.\nДоступные:\n{avail[:1500]}"

    installed = []
    g = load_global_ctx()
    skills = g.get("skills", [])

    for found in all_skills:
        try:
            raw = found.read_bytes()
            text = raw.decode("utf-8-sig", errors="replace")
        except Exception as e:
            installed.append(f"  ✗ {found.parent.name}: {e}")
            continue

        name = found.parent.name
        desc = ""
        m = re.match(r"^\ufeff?---\s*\n(.*?)\n---", text, re.DOTALL)
        if m:
            for line in m.group(1).splitlines():
                low = line.strip()
                if low.startswith("name:"):
                    nm = low.split(":", 1)[1].strip().strip('"').strip("'")
                    if nm:
                        name = nm
                elif low.startswith("description:"):
                    desc = low.split(":", 1)[1].strip().strip('"').strip("'")

        skill_dir = dest_root / name
        if skill_dir.exists():
            shutil.rmtree(skill_dir, ignore_errors=True)
        try:
            shutil.copytree(found.parent, skill_dir)
        except Exception as e:
            installed.append(f"  ✗ {name}: copy {e}")
            continue

        skills = [s for s in skills if s.get("name") != name]
        skills.append({
            "name": name,
            "description": desc,
            "path": str(skill_dir),
            "source": f"{owner}/{repo}" + (f"/{name}" if target_name else ""),
        })
        installed.append(f"  ✓ {name}" + (f" — {desc[:100]}" if desc else ""))

    shutil.rmtree(clone_dir, ignore_errors=True)

    g["skills"] = skills
    save_global_ctx(g)

    if not installed:
        return f"[error] ничего не установлено из {owner}/{repo}"
    return f"[ok] установлено {len(installed)} скилл(ов) из {owner}/{repo}:\n" + "\n".join(installed)


def skill_list() -> str:
    g = load_global_ctx()
    skills = g.get("skills", [])
    if not skills:
        return "нет установленных скиллов. /skills add owner/repo"
    lines = []
    for s in skills:
        lines.append(f"• {s.get('name', '?')}  [{s.get('source', '?')}]")
        if s.get("description"):
            lines.append(f"    {s['description'][:150]}")
    return "\n".join(lines)


def skill_run(name: str, task: str = "") -> str:
    start = time.time()
    g = load_global_ctx()
    for s in g.get("skills", []):
        if s.get("name") == name:
            p = Path(s.get("path", "")) / "SKILL.md"
            if not p.exists():
                return f"[error] SKILL.md пропал: {p}"
            body = p.read_text("utf-8", errors="replace")
            elapsed = time.time() - start
            if len(body) > 12000:
                SKILLS_DIR.mkdir(exist_ok=True)
                tmp = SKILLS_DIR / f".skill_{name}.md"
                tmp.write_text(body, "utf-8")
                return (f"[ok] скилл «{name}» ({len(body)} симв.) сохранён в {tmp}\n"
                        f"[⏱ {elapsed:.2f}с]\n"
                        f"первые 2000 симв.:\n{body[:2000]}\n\n"
                        f"=== TASK ===\n{task or '(нет)'}")
            return (f"=== SKILL: {name} ===\n{body}\n\n"
                    f"=== TASK ===\n{task or '(нет)'}\n[⏱ {elapsed:.2f}с]")
    return f"[error] скилл «{name}» не найден"


# ─────────────────────────────────────────────────────────────
#  ЧЕКПОИНТЫ
# ─────────────────────────────────────────────────────────────

def checkpoint_create(label: str = "", changed: str = "") -> str:
    CHECKPOINTS_DIR.mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    cid = f"{ts}_{label or 'auto'}"
    snap_dir = CHECKPOINTS_DIR / cid
    snap_dir.mkdir(parents=True, exist_ok=True)
    manifest = {}
    if changed:
        try:
            p = _safe_path(changed)
            if p.exists():
                rel = str(p.relative_to(WORKSPACE))
                raw = p.read_bytes()
                manifest[rel] = hashlib.md5(raw).hexdigest()
                (snap_dir / "content.bin").write_bytes(raw)
        except Exception:
            pass
    (snap_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), "utf-8")
    return cid


def checkpoint_restore(cid: str | None = None) -> str:
    if not CHECKPOINTS_DIR.exists():
        return "[error] нет чекпоинтов"
    dirs = sorted([d for d in CHECKPOINTS_DIR.iterdir() if d.is_dir()])
    if not dirs:
        return "[error] нет чекпоинтов"
    if cid:
        target = CHECKPOINTS_DIR / cid
        if not target.exists():
            return f"[error] чекпоинт {cid} не найден"
    else:
        target = dirs[-1]
    manifest_f = target / "manifest.json"
    if not manifest_f.exists():
        return f"[error] битый чекпоинт {target.name}"
    old = json.loads(manifest_f.read_text("utf-8"))
    restored = 0
    for rel in old:
        try:
            p = _safe_path(rel)
            if p.exists():
                continue
            content_f = target / "content.bin"
            if content_f.exists() and len(old) == 1:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(content_f.read_bytes())
                restored += 1
        except Exception:
            continue
    return f"[ok] чекпоинт {target.name}: восстановлено {restored} файл(ов)"


# ─────────────────────────────────────────────────────────────
#  ИНСТРУМЕНТЫ
# ─────────────────────────────────────────────────────────────

TOOLS = [
    {"type": "function", "function": {"name": "read_file",
        "description": "Прочитать файл из workspace.",
        "parameters": {"type": "object",
            "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "write_file",
        "description": "Записать файл (создаёт папки).",
        "parameters": {"type": "object",
            "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
            "required": ["path", "content"]}}},
    {"type": "function", "function": {"name": "edit_file",
        "description": "Заменить подстроку в файле.",
        "parameters": {"type": "object",
            "properties": {"path": {"type": "string"}, "old": {"type": "string"},
                           "new": {"type": "string"}}, "required": ["path", "old", "new"]}}},
    {"type": "function", "function": {"name": "patch",
        "description": "Несколько замен в одном файле за раз.",
        "parameters": {"type": "object",
            "properties": {"path": {"type": "string"},
                           "changes": {"type": "array", "items": {"type": "object",
                               "properties": {"old": {"type": "string"}, "new": {"type": "string"}},
                               "required": ["old", "new"]}}},
            "required": ["path", "changes"]}}},
    {"type": "function", "function": {"name": "grep",
        "description": "Поиск строк по regex в workspace.",
        "parameters": {"type": "object",
            "properties": {"pattern": {"type": "string"}, "path": {"type": "string"},
                           "max_results": {"type": "integer"}}, "required": ["pattern"]}}},
    {"type": "function", "function": {"name": "list_dir",
        "description": "Содержимое папки рекурсивно.",
        "parameters": {"type": "object",
            "properties": {"path": {"type": "string"}, "depth": {"type": "integer"}}}}},
    {"type": "function", "function": {"name": "find_files",
        "description": "Поиск файлов по маске/содержимому.",
        "parameters": {"type": "object",
            "properties": {"pattern": {"type": "string"}, "path": {"type": "string"},
                           "content": {"type": "string"}, "max_results": {"type": "integer"}}}}},
    {"type": "function", "function": {"name": "run_shell",
        "description": "Shell-команда в workspace.",
        "parameters": {"type": "object",
            "properties": {"command": {"type": "string"}, "timeout": {"type": "integer"}},
            "required": ["command"]}}},
    {"type": "function", "function": {"name": "screenshot",
        "description": "Скриншот экрана.",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "read_image",
        "description": "Изображение как data URL.",
        "parameters": {"type": "object",
            "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "clipboard_get",
        "description": "Текст из буфера обмена.",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "clipboard_set",
        "description": "Текст в буфер обмена.",
        "parameters": {"type": "object",
            "properties": {"text": {"type": "string"}}, "required": ["text"]}}},
    {"type": "function", "function": {"name": "open_url",
        "description": "Открыть URL.",
        "parameters": {"type": "object",
            "properties": {"url": {"type": "string"}}, "required": ["url"]}}},
    {"type": "function", "function": {"name": "web_search",
        "description": "Поиск в интернете.",
        "parameters": {"type": "object",
            "properties": {"query": {"type": "string"}, "max_results": {"type": "integer"}},
            "required": ["query"]}}},
    {"type": "function", "function": {"name": "web_fetch",
        "description": "Скачать страницу.",
        "parameters": {"type": "object",
            "properties": {"url": {"type": "string"}}, "required": ["url"]}}},
    {"type": "function", "function": {"name": "http_request",
        "description": "HTTP-запрос.",
        "parameters": {"type": "object",
            "properties": {"method": {"type": "string"}, "url": {"type": "string"},
                           "headers": {"type": "object"}, "body": {"type": "string"}},
            "required": ["method", "url"]}}},
    {"type": "function", "function": {"name": "install_packages",
        "description": "pip или npm install.",
        "parameters": {"type": "object",
            "properties": {"manager": {"type": "string", "enum": ["pip", "npm"]},
                           "packages": {"type": "array", "items": {"type": "string"}},
                           "cwd": {"type": "string"}},
            "required": ["manager", "packages"]}}},
    {"type": "function", "function": {"name": "scaffold",
        "description": "Заготовка проекта.",
        "parameters": {"type": "object",
            "properties": {"kind": {"type": "string",
                "enum": ["python", "node", "vite", "telegram", "roblox", "three"]},
                           "dir": {"type": "string"}}, "required": ["kind"]}}},
    {"type": "function", "function": {"name": "check_project",
        "description": "Проверить синтаксис/сборку.",
        "parameters": {"type": "object",
            "properties": {"dir": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "env_info",
        "description": "Инфо об ОС, Python, env.",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "git",
        "description": "git действия.",
        "parameters": {"type": "object",
            "properties": {"action": {"type": "string",
                "enum": ["status", "diff", "log", "add", "commit", "branch", "init"]},
                "args": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "zip_dir",
        "description": "ZIP папки.",
        "parameters": {"type": "object",
            "properties": {"src": {"type": "string"}, "out": {"type": "string"}},
            "required": ["src"]}}},
    {"type": "function", "function": {"name": "skill_install",
        "description": "Установить скилл с GitHub (owner/repo или owner/repo/skill).",
        "parameters": {"type": "object",
            "properties": {"handle": {"type": "string"}}, "required": ["handle"]}}},
    {"type": "function", "function": {"name": "skill_list",
        "description": "Список установленных скиллов.",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "skill_run",
        "description": "Выполнить скилл (подгружает SKILL.md).",
        "parameters": {"type": "object",
            "properties": {"name": {"type": "string"}, "task": {"type": "string"}},
            "required": ["name"]}}},
]


def _safe_path(p: str) -> Path:
    root = WORKSPACE.resolve()
    path = (root / p).resolve()
    try:
        path.relative_to(root)
    except ValueError:
        raise ValueError(f"Путь вне workspace: {p}")
    return path


def _run(cmd: str, cwd: Path, timeout: int = 120) -> tuple[int, str]:
    try:
        r = subprocess.run(
            cmd, shell=True, cwd=cwd, capture_output=True,
            text=True, encoding="utf-8", errors="replace",
            timeout=timeout,
        )
        return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()
    except subprocess.TimeoutExpired:
        return 124, f"[timeout {timeout}s]"
    except Exception as e:
        return 1, f"[error] {e}"


def _iter_files(root: Path, max_depth: int = 10):
    root_depth = len(root.parts)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        depth = len(Path(dirpath).parts) - root_depth
        if depth > max_depth:
            dirnames[:] = []
            continue
        for fn in filenames:
            yield Path(dirpath) / fn


def _auth_headers(extra: dict | None = None, provider: str = "anymodel") -> dict:
    h = {
        "Authorization": f"Bearer {provider_key(provider)}",
        "User-Agent": UA,
        "Accept": "application/json",
    }
    if extra:
        h.update(extra)
    return h


def tool_read_file(path: str) -> str:
    try:
        return _safe_path(path).read_text("utf-8", errors="replace")
    except Exception as e:
        return f"[error] {e}"


def tool_write_file(path: str, content: str) -> str:
    try:
        checkpoint_create("write", changed=path)
        p = _safe_path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"[ok] {len(content)} симв. -> {path}"
    except Exception as e:
        return f"[error] {e}"


def tool_edit_file(path: str, old: str, new: str) -> str:
    try:
        checkpoint_create("edit", changed=path)
        p = _safe_path(path)
        text = p.read_text("utf-8")
        if old not in text:
            return "[error] подстрока не найдена"
        p.write_text(text.replace(old, new, 1), encoding="utf-8")
        return f"[ok] заменено в {path}"
    except Exception as e:
        return f"[error] {e}"


def tool_patch(path: str, changes: list[dict]) -> str:
    try:
        checkpoint_create("patch", changed=path)
        p = _safe_path(path)
        text = p.read_text("utf-8")
        done = 0
        for ch in changes:
            old, new = ch.get("old", ""), ch.get("new", "")
            if old in text:
                text = text.replace(old, new, 1)
                done += 1
        p.write_text(text, encoding="utf-8")
        return f"[ok] применено {done}/{len(changes)} замен в {path}"
    except Exception as e:
        return f"[error] {e}"


def tool_grep(pattern: str, path: str = ".", max_results: int = 50) -> str:
    try:
        root = _safe_path(path)
        rx = re.compile(pattern)
        hits = []
        for f in _iter_files(root):
            try:
                if f.stat().st_size > 2 * 1024 * 1024:
                    continue
                for i, line in enumerate(f.read_text("utf-8", errors="ignore").splitlines(), 1):
                    if rx.search(line):
                        hits.append(f"{f.relative_to(root)}:{i}: {line[:200]}")
                        if len(hits) >= max_results:
                            break
            except Exception:
                continue
            if len(hits) >= max_results:
                break
        return "\n".join(hits) or "[nothing]"
    except Exception as e:
        return f"[error] {e}"


def tool_list_dir(path: str = ".", depth: int = 2) -> str:
    try:
        root = _safe_path(path)
        lines = []

        def walk(d: Path, prefix: str, lvl: int):
            if lvl > depth:
                return
            try:
                entries = sorted(d.iterdir(), key=lambda x: (x.is_file(), x.name))
            except PermissionError:
                return
            for i, e in enumerate(entries):
                last = i == len(entries) - 1
                if e.name in SKIP_DIRS:
                    lines.append(prefix + ("└── " if last else "├── ") + e.name + "/ …")
                    continue
                lines.append(prefix + ("└── " if last else "├── ") + e.name
                             + ("/" if e.is_dir() else ""))
                if e.is_dir():
                    walk(e, prefix + ("    " if last else "│   "), lvl + 1)

        walk(root, "", 1)
        return "\n".join(lines) or "[empty]"
    except Exception as e:
        return f"[error] {e}"


def tool_find_files(pattern: str = "*", path: str = ".", content: str = "",
                    max_results: int = 100) -> str:
    try:
        root = _safe_path(path)
        hits = []
        for f in _iter_files(root):
            if not f.match(pattern):
                continue
            if content:
                try:
                    if content in f.read_text("utf-8", errors="ignore"):
                        hits.append(str(f.relative_to(root)))
                except Exception:
                    continue
            else:
                hits.append(str(f.relative_to(root)))
            if len(hits) >= max_results:
                break
        return "\n".join(hits) or "[nothing]"
    except Exception as e:
        return f"[error] {e}"


def tool_run_shell(command: str, timeout: int = 30) -> str:
    try:
        r = subprocess.run(
            command, shell=True, cwd=WORKSPACE,
            capture_output=True, text=True,
            encoding="utf-8", errors="replace",
            timeout=timeout,
        )
        out = ((r.stdout or "") + (r.stderr or "")).strip()
        return out or f"[exit {r.returncode}]"
    except subprocess.TimeoutExpired:
        return "[error] timeout"
    except Exception as e:
        return f"[error] {e}"


def tool_screenshot() -> str:
    out = WORKSPACE / f"screenshot_{int(time.time())}.png"
    errors = []
    try:
        from PIL import ImageGrab
        img = ImageGrab.grab(all_screens=True)
        img.save(out)
        return f"[ok] {out.name} ({img.size[0]}x{img.size[1]}, {out.stat().st_size} байт)"
    except Exception as e:
        errors.append(f"PIL: {e}")
    if platform.system() == "Windows":
        ps = (
            "Add-Type -AssemblyName System.Windows.Forms,System.Drawing;"
            "$b=[System.Windows.Forms.SystemInformation]::VirtualScreen;"
            "$bmp=New-Object System.Drawing.Bitmap $b.Width,$b.Height;"
            "$g=[System.Drawing.Graphics]::FromImage($bmp);"
            "$g.CopyFromScreen($b.Left,$b.Top,0,0,$bmp.Size);"
            f"$bmp.Save('{out}');"
        )
        try:
            r = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=20)
            if r.returncode == 0 and out.exists():
                return f"[ok] {out.name} (PowerShell, {out.stat().st_size} байт)"
            errors.append(f"powershell: {(r.stderr or '').strip()[:200]}")
        except Exception as e:
            errors.append(f"powershell: {e}")
    for cmd in (["scrot", str(out)], ["gnome-screenshot", "-f", str(out)],
                ["import", "-window", "root", str(out)], ["screencapture", "-x", str(out)]):
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=10)
            if out.exists():
                return f"[ok] {out.name} ({cmd[0]}, {out.stat().st_size} байт)"
        except Exception:
            continue
    return "[error] скриншот не удался:\n" + "\n".join(errors)


def tool_read_image(path: str) -> str:
    try:
        p = _safe_path(path)
        if not p.exists():
            return f"[error] нет файла {path}"
        if p.stat().st_size > 20 * 1024 * 1024:
            return "[error] файл больше 20 MB"
        ext = p.suffix.lower().lstrip(".")
        mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
                "gif": "image/gif", "webp": "image/webp"}.get(ext, "application/octet-stream")
        b64 = base64.b64encode(p.read_bytes()).decode()
        return f"[ok] {path} ({len(b64)} симв. base64)\ndata:{mime};base64,{b64[:300]}…"
    except Exception as e:
        return f"[error] {e}"


def tool_clipboard_get() -> str:
    try:
        if platform.system() == "Windows":
            r = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=10)
            return (r.stdout or "").strip() or "[empty]"
        for cmd in (["pbpaste"], ["xclip", "-selection", "clipboard", "-o"],
                    ["xsel", "--clipboard", "--output"]):
            try:
                r = subprocess.run(cmd, capture_output=True, text=True,
                                   encoding="utf-8", errors="replace", timeout=10)
                return r.stdout or "[empty]"
            except Exception:
                continue
        return "[error] нет clipboard-утилиты"
    except Exception as e:
        return f"[error] {e}"


def tool_clipboard_set(text: str) -> str:
    try:
        if platform.system() == "Windows":
            r = subprocess.run(["powershell", "-NoProfile", "-Command", "$input | Set-Clipboard"],
                               input=text, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=10)
            return f"[ok] {len(text)} симв. в буфер" if r.returncode == 0 else f"[error] {r.stderr}"
        for cmd in (["pbcopy"], ["xclip", "-selection", "clipboard"],
                    ["xsel", "--clipboard", "--input"]):
            try:
                subprocess.run(cmd, input=text.encode(), timeout=10)
                return f"[ok] {len(text)} симв. в буфер"
            except Exception:
                continue
        return "[error] нет clipboard-утилиты"
    except Exception as e:
        return f"[error] {e}"


def tool_open_url(url: str) -> str:
    try:
        if not url.startswith(("http://", "https://", "file://")):
            return "[error] нужен http(s)/file URL"
        webbrowser.open(url)
        return f"[ok] открыт {url}"
    except Exception as e:
        return f"[error] {e}"


def tool_web_search(query: str, max_results: int = 5) -> str:
    try:
        url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
        req = urllib.request.Request(url, headers={
            "User-Agent": UA,
            "Accept": "text/html",
        })
        with urllib.request.urlopen(req, timeout=30) as r:
            html = r.read().decode("utf-8", errors="replace")
        results = []
        for m in re.finditer(
                r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>',
                html, re.DOTALL):
            href, title = m.group(1), re.sub(r"<[^>]+>", "", m.group(2)).strip()
            if href.startswith("//duckduckgo.com/l/?uddg="):
                href = urllib.parse.unquote(href.split("uddg=", 1)[1].split("&", 1)[0])
            results.append({"title": title, "url": href})
            if len(results) >= max_results:
                break
        if results:
            return json.dumps(results, ensure_ascii=False, indent=2)[:8000]
        provider = provider_for_model(load_global_ctx().get("default_model"))
        req2 = urllib.request.Request(
            f"{PROVIDER_CONFIG[provider]['base_url']}/search",
            data=json.dumps({"query": query, "max_results": max_results}).encode(),
            headers=_auth_headers({"Content-Type": "application/json"}, provider),
            method="POST")
        with urllib.request.urlopen(req2, timeout=30) as r2:
            data = json.loads(r2.read())
        return json.dumps(data.get("results") or data.get("data") or data,
                          ensure_ascii=False)[:8000]
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:300]
        return f"[error {e.code}] {body}"
    except Exception as e:
        return f"[error] {e}"


def tool_web_fetch(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
        })
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read().decode("utf-8", errors="replace")[:12000]
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:300]
        return f"[error {e.code}] {body}"
    except Exception as e:
        return f"[error] {e}"


def tool_http_request(method: str, url: str, headers: dict | None = None,
                      body: str = "") -> str:
    try:
        h = dict(headers or {})
        h.setdefault("User-Agent", UA)
        for provider, cfg in PROVIDER_CONFIG.items():
            if url.startswith(cfg["base_url"]) and "Authorization" not in h:
                h["Authorization"] = f"Bearer {provider_key(provider)}"
                break
        data = body.encode() if body else None
        req = urllib.request.Request(url, data=data, headers=h, method=method.upper())
        with urllib.request.urlopen(req, timeout=30) as r:
            return f"[{r.status}]\n" + r.read().decode("utf-8", errors="replace")[:8000]
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:4000]
        return f"[{e.code}]\n{body}"
    except Exception as e:
        return f"[error] {e}"


def tool_install_packages(manager: str, packages: list[str], cwd: str = ".") -> str:
    d = _safe_path(cwd)
    if manager == "pip":
        rc, out = _run(f"{sys.executable} -m pip install {' '.join(packages)}", d, 300)
    elif manager == "npm":
        rc, out = _run(f"npm install {' '.join(packages)}", d, 300)
    else:
        return f"[error] неизвестный manager {manager}"
    return f"rc={rc}\n{out[:3000]}"


def tool_scaffold(kind: str, dir: str = "") -> str:
    d = _safe_path(dir or kind)
    d.mkdir(parents=True, exist_ok=True)
    if kind == "python":
        (d / "main.py").write_text('def main():\n    print("hello")\n\nif __name__ == "__main__":\n    main()\n', "utf-8")
        (d / "requirements.txt").write_text("", "utf-8")
    elif kind == "node":
        (d / "package.json").write_text(json.dumps(
            {"name": d.name, "version": "1.0.0", "type": "module",
             "scripts": {"dev": "vite", "build": "vite build"}}, indent=2), "utf-8")
    elif kind == "vite":
        rc, out = _run("npm create vite@latest . -- --template vanilla", d, 180)
        return f"rc={rc}\n{out[:2000]}"
    elif kind == "telegram":
        (d / "main.py").write_text(
            'import asyncio, os\nfrom aiogram import Bot, Dispatcher\n'
            'from aiogram.filters import Command\nfrom aiogram.types import Message\n\n'
            'dp = Dispatcher()\n\n@dp.message(Command("start"))\n'
            'async def start(m: Message): await m.answer("ok")\n\n'
            'async def main():\n    bot = Bot(os.environ["BOT_TOKEN"])\n'
            '    await dp.start_polling(bot)\n\n'
            'if __name__ == "__main__": asyncio.run(main())\n', "utf-8")
        (d / "requirements.txt").write_text("aiogram>=3.0\n", "utf-8")
    elif kind == "roblox":
        (d / "default.project.json").write_text(json.dumps(
            {"name": "Game", "tree": {"$className": "DataModel"}}, indent=2), "utf-8")
        (d / "Main.server.lua").write_text('print("hello roblox")\n', "utf-8")
    elif kind == "three":
        (d / "index.html").write_text(
            '<!doctype html><meta charset="utf-8"><body style="margin:0">'
            '<script type="module" src="/src/main.js"></script></body>', "utf-8")
        (d / "src").mkdir(exist_ok=True)
        (d / "src" / "main.js").write_text(
            "import * as THREE from 'three';\n"
            "const s=new THREE.Scene();const c=new THREE.PerspectiveCamera(60,innerWidth/innerHeight,.1,100);c.position.z=4;\n"
            "const r=new THREE.WebGLRenderer();r.setSize(innerWidth,innerHeight);document.body.appendChild(r.domElement);\n"
            "const m=new THREE.Mesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshStandardMaterial({color:0x4f8bff}));s.add(m);\n"
            "s.add(new THREE.AmbientLight(0xffffff,.8));\n"
            "(function t(x){m.rotation.y=x*0.001;r.render(s,c);requestAnimationFrame(t);})(0);\n", "utf-8")
        (d / "package.json").write_text(json.dumps(
            {"name": "three-app", "type": "module", "dependencies": {"three": "^0.161.0"},
             "devDependencies": {"vite": "^5.0.0"}}, indent=2), "utf-8")
    return f"[ok] заготовка {kind} -> {d}"


def tool_check_project(dir: str = ".") -> str:
    d = _safe_path(dir)
    out = []
    for f in _iter_files(d, 6):
        suf = f.suffix.lower()
        if suf == ".py":
            rc, o = _run(f"{sys.executable} -m py_compile {f}", d, 20)
            if rc != 0:
                out.append(f"[py] {f.relative_to(d)}: {o[:400]}")
        elif suf == ".js":
            rc, o = _run(f"node --check {f}", d, 20)
            if rc != 0:
                out.append(f"[js] {f.relative_to(d)}: {o[:400]}")
        elif suf == ".lua":
            rc, o = _run(f"luac -p {f}", d, 10)
            if rc != 0:
                out.append(f"[lua] {f.relative_to(d)}: {o[:400]}")
    return "\n".join(out) or "[ok] ошибок не найдено"


def tool_env_info() -> str:
    safe_keys = ("PATH", "HOME", "USERPROFILE", "SHELL", "PWD", "LANG", "OS")
    env = {k: v for k, v in os.environ.items()
           if k in safe_keys or k.startswith("PYTHON")}
    return json.dumps({
        "os": platform.system(), "release": platform.release(),
        "python": sys.version.split()[0], "cwd": str(WORKSPACE),
        "shell": os.environ.get("SHELL") or os.environ.get("COMSPEC", ""),
        "env": env,
    }, ensure_ascii=False, indent=2)


def tool_git(action: str = "status", args: str = "") -> str:
    cmds = {
        "status": "git status --short",
        "diff": f"git diff {args}".strip(),
        "log": f"git log --oneline -20 {args}".strip(),
        "add": f"git add {args}".strip(),
        "commit": f'git commit -m "{args}"' if args else "git commit",
        "branch": f"git branch {args}".strip(),
        "init": "git init",
    }
    cmd = cmds.get(action)
    if not cmd:
        return f"[error] action: {list(cmds)}"
    rc, out = _run(cmd, WORKSPACE, 60)
    return f"rc={rc}\n{out[:3000]}"


def tool_zip_dir(src: str, out: str = "") -> str:
    try:
        s = _safe_path(src)
        if not s.exists():
            return f"[error] нет папки {src}"
        out_path = _safe_path(out or f"{s.name}.zip")
        shutil.make_archive(str(out_path.with_suffix("")), "zip", s)
        return f"[ok] {out_path.name} ({out_path.stat().st_size} байт)"
    except Exception as e:
        return f"[error] {e}"


def tool_list_models() -> str:
    try:
        provider = provider_for_model(load_global_ctx().get("default_model"))
        base_url = PROVIDER_CONFIG[provider]["base_url"]
        req = urllib.request.Request(f"{base_url}/models",
                                     headers=_auth_headers(provider=provider))
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read())
        items = data.get("data", [])
        lines = [f"Всего: {len(items)}"]
        for m in items[:200]:
            lines.append(f"{m.get('id', '?')}  [{m.get('kind', 'text')}]")
        return "\n".join(lines)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:300]
        return f"[error {e.code}] {body}"
    except Exception as e:
        return f"[error] {e}"


def dispatch(name: str, args: dict) -> str:
    try:
        return {
            "read_file": tool_read_file,
            "write_file": tool_write_file,
            "edit_file": tool_edit_file,
            "patch": tool_patch,
            "grep": tool_grep,
            "list_dir": tool_list_dir,
            "find_files": tool_find_files,
            "run_shell": tool_run_shell,
            "screenshot": lambda **_: tool_screenshot(),
            "read_image": tool_read_image,
            "clipboard_get": lambda **_: tool_clipboard_get(),
            "clipboard_set": tool_clipboard_set,
            "open_url": tool_open_url,
            "web_search": tool_web_search,
            "web_fetch": tool_web_fetch,
            "http_request": tool_http_request,
            "install_packages": tool_install_packages,
            "scaffold": tool_scaffold,
            "check_project": tool_check_project,
            "env_info": lambda **_: tool_env_info(),
            "git": tool_git,
            "zip_dir": tool_zip_dir,
            "skill_install": skill_install,
            "skill_list": lambda **_: skill_list(),
            "skill_run": skill_run,
        }[name](**args)
    except TypeError as e:
        return f"[error] аргументы {name}: {e}"
    except Exception as e:
        return f"[error] {name}: {e}"


# ─────────────────────────────────────────────────────────────
#  ВЫЗОВ API С РЕТРАЯМИ
# ─────────────────────────────────────────────────────────────

def _create_with_retry(client, **kwargs):
    max_attempts = 5
    delay = 1.0
    retry_keywords = (
        "connection", "timeout", "timed out", "reset", "aborted", "eof",
        "502", "503", "504", "rate limit", "rate_limit", "too many",
        "temporarily", "unavailable", "bad gateway", "gateway timeout",
        "network", "broken pipe", "ssl", "handshake", "refused",
    )
    non_retryable = ("content_blocked", "pii_detected", "jailbreak_detected",
                     "guardrails_check_too_large", "pii_check_too_large",
                     "unsatisfiable_response_format")
    last_err = None
    for attempt in range(1, max_attempts + 1):
        try:
            return client.chat.completions.create(**kwargs)
        except KeyboardInterrupt:
            raise
        except Exception as e:
            msg = str(e).lower()
            if any(k in msg for k in non_retryable):
                raise
            retryable = (
                isinstance(e, (ConnectionError, TimeoutError, socket.timeout, APITimeoutError))
                or any(k in msg for k in retry_keywords)
            )
            if not retryable:
                raise
            last_err = e
            if attempt == max_attempts:
                raise
            console.print(
                f"[yellow]сеть/сервер: {str(e)[:120]} — повтор {attempt}/{max_attempts - 1}[/yellow]")
            for s in range(int(delay), 0, -1):
                console.print(f"\r[yellow]ретрай через {s}с…[/yellow]", end="")
                time.sleep(1)
            console.print()
            delay = min(delay * 2, 16)
    raise last_err


# ─────────────────────────────────────────────────────────────
#  UI (терминал)
# ─────────────────────────────────────────────────────────────

_ASK_SESSION: PromptSession | None = None


def ask(prompt: str) -> str:
    global _ASK_SESSION
    if _ASK_SESSION is None:
        _ASK_SESSION = PromptSession(multiline=False)
    return _ASK_SESSION.prompt(f"{prompt} ").strip()


def print_banner():
    console.clear()
    for line in BANNER.splitlines():
        console.print(line, style=f"bold {ORANGE}")
    console.print(Panel.fit(
        "[bold]Poor Code[/bold] · терминальный AI-агент\n"
        f"[dim]workspace: {WORKSPACE}[/dim]",
        border_style=ORANGE))


def show_commands():
    t = Table(title="Команды", border_style=ORANGE, header_style=f"bold {ORANGE}")
    t.add_column("Команда", style=ORANGE)
    t.add_column("Описание")
    for k, v in COMMANDS.items():
        t.add_row(k, v)
    console.print(t)


def show_tools():
    t = Table(title="Инструменты", border_style=ORANGE)
    t.add_column("Имя", style=ORANGE)
    t.add_column("Описание")
    for tool in TOOLS:
        fn = tool["function"]
        t.add_row(fn["name"], fn.get("description", "")[:80])
    console.print(t)


def show_chats():
    chats = list_chats()
    if not chats:
        console.print("[dim]нет сохранённых чатов[/dim]")
        return
    t = Table(title="Чаты", border_style=ORANGE)
    t.add_column("#", style=ORANGE)
    t.add_column("Модель")
    t.add_column("Заголовок")
    t.add_column("Сообщений")
    t.add_column("Токены", style="dim")
    t.add_column("Обновлён", style="dim")
    for c in chats:
        tk = c.get("tokens", {})
        pin = "📌 " if c.get("is_pinned") else ""
        t.add_row(str(c["n"]), c["model"], pin + (c.get("title", "—") or "—"),
                  str(c["messages"]),
                  f"{tk.get('in', 0)}/{tk.get('out', 0)}",
                  c["updated"])
    console.print(t)
    console.print("[dim]продолжить: /cstart N · переименовать: /rename N имя[/dim]")


def show_settings():
    g = load_global_ctx()
    t = Table(title="Settings", border_style=ORANGE, header_style=f"bold {ORANGE}")
    t.add_column("Ключ", style=ORANGE)
    t.add_column("Значение")
    keys = ("language", "style", "theme", "default_model", "auto_continue",
            "auto_compact", "max_steps", "max_empty_retries",
            "fallback_after_failures", "compact_threshold_chars",
            "stream_idle_timeout", "max_step_seconds")
    for k in keys:
        t.add_row(k, str(g.get(k, "")))
    console.print(t)
    console.print("[dim]изменить: /settings set key value · сбросить: /settings reset[/dim]")


def choose_model() -> tuple[str, str] | None:
    while True:
        t = Table(title="Провайдеры", border_style=ORANGE, header_style=f"bold {ORANGE}")
        t.add_column("#", style=ORANGE, width=3)
        t.add_column("Провайдер")
        for k, v in PROVIDERS.items():
            t.add_row(k, f"[{v['color']}]{v['name']}[/{v['color']}]")
        t.add_row("s", "[dim]settings[/dim]")
        t.add_row("b", "[dim]назад / выход[/dim]")
        console.print(t)

        pick = ask("Провайдер:")
        if pick in ("b", "B", "back", "q", "quit", "exit"):
            return None
        if pick in ("s", "S", "/settings"):
            show_settings()
            continue
        if pick == "/help":
            show_commands()
            continue
        if pick == "/tools":
            show_tools()
            continue
        if pick == "/chats":
            show_chats()
            continue
        if pick == "/skills":
            console.print(Panel(skill_list(), title="Скиллы", border_style=ORANGE))
            continue
        if pick.startswith("/skills add"):
            parts = pick.split(maxsplit=2)
            if len(parts) == 3:
                console.print(skill_install(parts[2]))
            else:
                console.print("[red]формат: /skills add owner/repo[/red]")
            continue
        if pick == "/models":
            console.print(Panel(tool_list_models(), title="/v1/models", border_style=ORANGE))
            continue
        if pick.startswith("/cstart"):
            parts = pick.split()
            if len(parts) == 2 and parts[1].isdigit():
                return ("__resume__", parts[1])
            console.print("[red]формат: /cstart 3[/red]")
            continue
        if pick not in PROVIDERS:
            console.print("[red]введи 1–3, s, b или /cstart N[/red]")
            continue

        prov = PROVIDERS[pick]
        while True:
            mt = Table(title=f"[{prov['color']}]{prov['name']}[/{prov['color']}]",
                       border_style=prov["color"], header_style=f"bold {prov['color']}")
            mt.add_column("#", width=3)
            mt.add_column("ID")
            mt.add_column("Название")
            mt.add_column("Метки", style="dim")
            for i, (mid, mname, tags) in enumerate(prov["models"], 1):
                mt.add_row(str(i), mid, mname, tags)
            mt.add_row("s", "[dim]settings[/dim]", "", "")
            mt.add_row("b", "[dim]назад[/dim]", "", "")
            console.print(mt)

            idx = ask("Модель:")
            if idx in ("b", "B", "back"):
                break
            if idx in ("s", "S", "/settings"):
                show_settings()
                continue
            if idx == "/help":
                show_commands()
                continue
            if idx == "/tools":
                show_tools()
                continue
            if idx == "/skills":
                console.print(Panel(skill_list(), title="Скиллы", border_style=ORANGE))
                continue
            if idx.startswith("/skills add"):
                parts = idx.split(maxsplit=2)
                if len(parts) == 3:
                    console.print(skill_install(parts[2]))
                else:
                    console.print("[red]формат: /skills add owner/repo[/red]")
                continue
            if idx == "/models":
                console.print(Panel(tool_list_models(), title="/v1/models", border_style=ORANGE))
                continue
            if idx.isdigit() and 1 <= int(idx) <= len(prov["models"]):
                mid, mname, _ = prov["models"][int(idx) - 1]
                return (mid, mname)
            console.print("[red]неверный номер[/red]")


# ─────────────────────────────────────────────────────────────
#  ВВОД
# ─────────────────────────────────────────────────────────────

PASTED: list[str] = []


def make_session() -> PromptSession:
    kb = KeyBindings()

    @kb.add("c-c")
    def _(event):
        buf = event.current_buffer
        if buf.text.strip():
            PASTED.append(buf.text)
            buf.text = f"[pasted text #{len(PASTED)}]"
            buf.cursor_position = len(buf.text)
        else:
            event.app.exit(exception=KeyboardInterrupt)

    @kb.add("escape", "enter")
    def _(event):
        event.current_buffer.insert_text("\n")

    return PromptSession(key_bindings=kb, multiline=False, completer=COMPLETER)


def expand_pasted(text: str) -> str:
    def repl(m):
        n = int(m.group(1))
        return PASTED[n - 1] if 1 <= n <= len(PASTED) else m.group(0)
    return re.sub(r"\[pasted text #(\d+)\]", repl, text)


# ─────────────────────────────────────────────────────────────
#  АВТО-КОМПАКТ / ФОЛБЭК
# ─────────────────────────────────────────────────────────────

def maybe_compact(history: list) -> tuple[list, bool]:
    g = load_global_ctx()
    if not g.get("auto_compact", True):
        return history, False
    threshold = int(g.get("compact_threshold_chars", 80000))
    total = sum(len(str(m)) for m in history)
    if total < threshold:
        return history, False
    sys_msg = history[0] if history and history[0].get("role") == "system" else None
    tail = history[-6:]
    body = history[1:-6] if sys_msg else history[:-6]
    summary = "\n".join(
        f"[{m.get('role')}] {(m.get('content') or '')[:300]}"
        for m in body if m.get("content"))
    new_history = ([sys_msg] if sys_msg else []) + \
                  [{"role": "system", "content": f"Раньше было: {summary}"}] + \
                  tail
    return new_history, True


def fallback_model(current: str) -> str | None:
    for prov in PROVIDERS.values():
        ids = [m[0] for m in prov["models"]]
        if current in ids:
            idx = ids.index(current)
            if idx + 1 < len(ids):
                return ids[idx + 1]
    return None


# ─────────────────────────────────────────────────────────────
#  ОСНОВНОЙ ЦИКЛ
# ─────────────────────────────────────────────────────────────

def run_chat(client: OpenAI, model: str, display: str, color: str,
             chat_n: int, history: list, auto: bool = False):
    save_chat(chat_n, model, history)
    log(f"start chat #{chat_n} model={model} auto={auto}")
    console.print(Panel(
        f"Чат [bold]#{chat_n}[/bold] · модель [bold {color}]{display}[/bold {color}]"
        + (" · [yellow]АВТО[/yellow]" if auto else "") + "\n"
        f"[dim]/help · /settings · /skills · /init · /diff · /review · /rewind · /continue · /exit[/dim]",
        border_style=ORANGE))
    if not auto:
        console.print("[dim]Enter — отправить · Alt+Enter — новая строка · "
                      "Ctrl+C — [pasted text] · Ctrl+C пусто — выход[/dim]\n")

    session = make_session()
    max_steps = int(load_global_ctx().get("max_steps", 50))
    step_count = 0
    consecutive_failures = 0
    empty_retries = 0

    while True:
        if auto:
            if step_count >= max_steps:
                console.print(f"[red]исчерпано {max_steps} ходов — задача не выполнена[/red]")
                log("auto: max_steps reached")
                break
            if history and history[-1].get("role") == "assistant":
                console.print("[dim]авто: модель закончила[/dim]")
                log("auto: done")
                break
            user_in = ""
        else:
            try:
                user_in = session.prompt(
                    ANSI(f"\x1b[1;38;2;255;140;0m{display} ❯ \x1b[0m"))
            except (KeyboardInterrupt, EOFError):
                console.print("[dim]выход[/dim]")
                log("exit")
                return None
            if not user_in.strip():
                continue

        if not auto:
            if user_in.strip() == "/continue":
                if not history or len(history) < 2:
                    console.print("[red]нечего продолжать[/red]")
                    continue
                history.append({"role": "user",
                                "content": "Продолжи с того места, где остановился. Не повторяй уже сказанное."})
            elif user_in.startswith("/"):
                cmd = user_in.strip()

                if cmd in ("/exit", "/quit"):
                    console.print("[dim]выход[/dim]")
                    log("exit")
                    return None
                if cmd == "/help":
                    show_commands()
                    continue
                if cmd == "/tools":
                    data = load_chat(chat_n) or {}
                    console.print(f"[dim]tools_enabled = {data.get('tools_enabled', True)}[/dim]")
                    continue
                if cmd.startswith("/tools "):
                    parts = cmd.split()
                    if len(parts) == 2 and parts[1].lower() in ("on", "off"):
                        v = parts[1].lower() == "on"
                        save_chat(chat_n, model, history, {"tools_enabled": v})
                        console.print(f"[ok] tools = {'on' if v else 'off'}")
                    else:
                        console.print("[red]формат: /tools on|off[/red]")
                    continue
                if cmd == "/chats":
                    show_chats()
                    continue
                if cmd == "/settings":
                    show_settings()
                    continue
                if cmd.startswith("/settings"):
                    parts = cmd.split(maxsplit=2)
                    if len(parts) >= 3 and parts[1] == "set":
                        g = load_global_ctx()
                        rest = parts[2]
                        k, v = rest.split(maxsplit=1) if " " in rest else (rest, "")
                        try:
                            if v.lower() in ("true", "false"):
                                v = v.lower() == "true"
                            elif v.isdigit():
                                v = int(v)
                        except Exception:
                            pass
                        g[k] = v
                        save_global_ctx(g)
                        console.print(f"[ok] {k} = {v}")
                    elif len(parts) >= 2 and parts[1] == "reset":
                        save_global_ctx(DEFAULT_GLOBAL)
                        console.print("[ok] settings сброшены")
                    else:
                        console.print("[red]формат: /settings set key value · /settings reset[/red]")
                    continue
                if cmd == "/clear":
                    console.clear()
                    continue
                if cmd == "/models":
                    console.print(Panel(tool_list_models(), title="/v1/models", border_style=ORANGE))
                    continue
                if cmd == "/new":
                    return "new"
                if cmd == "/skills":
                    console.print(Panel(skill_list(), title="Скиллы", border_style=ORANGE))
                    continue
                if cmd.startswith("/skills add"):
                    parts = cmd.split(maxsplit=2)
                    if len(parts) == 3:
                        console.print(skill_install(parts[2]))
                    else:
                        console.print("[red]формат: /skills add owner/repo[/red]")
                    continue
                if cmd == "/doctor":
                    info = tool_env_info()
                    git = "да" if shutil.which("git") else "нет"
                    node = "да" if shutil.which("node") else "нет"
                    npm = "да" if shutil.which("npm") else "нет"
                    skills_n = len(load_global_ctx().get("skills", []))
                    cps = len(list(CHECKPOINTS_DIR.glob("*"))) if CHECKPOINTS_DIR.exists() else 0
                    console.print(Panel(
                        f"{info}\n\ngit: {git} · node: {node} · npm: {npm}\n"
                        f"скиллов: {skills_n}\nчекпоинтов: {cps}",
                        title="Doctor", border_style=ORANGE))
                    continue
                if cmd == "/cost":
                    data = load_chat(chat_n) or {}
                    tk = data.get("tokens", {"in": 0, "out": 0})
                    console.print(f"[dim]in={tk.get('in',0)} out={tk.get('out',0)}[/dim]")
                    continue
                if cmd == "/context":
                    total = sum(len(str(m)) for m in history)
                    top = sorted(history, key=lambda m: len(str(m)), reverse=True)[:5]
                    lines = [f"символов в истории: {total}",
                             f"сообщений: {len(history)}", "", "топ-5 жирных:"]
                    for m in top:
                        lines.append(f"  [{m.get('role')}] {len(str(m))} симв: {str(m.get('content',''))[:80]}")
                    console.print(Panel("\n".join(lines), title="Context", border_style=ORANGE))
                    continue
                if cmd == "/init":
                    console.print("[dim]сканирую проект…[/dim]")
                    listing = tool_list_dir(".", 2)
                    prompt = (f"Проанализируй структуру проекта и напиши краткое описание "
                              f"(2-3 абзаца): что это, стек, ключевые файлы, как запустить.\n\n"
                              f"Структура:\n{listing[:4000]}")
                    try:
                        r = _create_with_retry(get_client(model), model=api_model_id(model),
                            messages=[{"role": "user", "content": prompt}], max_tokens=800)
                        desc = r.choices[0].message.content or ""
                        INIT_FILE.write_text(
                            f"# Проект\n\n{desc}\n\n## Структура\n\n```\n{listing[:3000]}\n```\n", "utf-8")
                        console.print(f"[ok] POORCODE.md создан ({len(desc)} симв.)")
                    except Exception as e:
                        console.print(f"[red]init error:[/red] {e}")
                    continue
                if cmd == "/diff":
                    rc, out = _run("git diff --stat", WORKSPACE, 20)
                    if rc != 0:
                        console.print("[dim]не git-репозиторий, показываю изменённые файлы[/dim]")
                        files = sorted([f for f in _iter_files(WORKSPACE)],
                                       key=lambda f: f.stat().st_mtime, reverse=True)
                        for f in files[:20]:
                            console.print(f"  {f.relative_to(WORKSPACE)}")
                    else:
                        console.print(Panel(out or "[no changes]", title="git diff --stat",
                                            border_style=ORANGE))
                    continue
                if cmd.startswith("/commit"):
                    parts = cmd.split(maxsplit=1)
                    msg = parts[1] if len(parts) == 2 else "update"
                    rc1, o1 = _run("git add -A", WORKSPACE, 30)
                    rc2, o2 = _run(f'git commit -m "{msg}"', WORKSPACE, 30)
                    console.print(Panel(f"add: rc={rc1}\ncommit: rc={rc2}\n{o2[:1000]}",
                                        title="commit", border_style=ORANGE))
                    continue
                if cmd == "/review":
                    rc, diff = _run("git diff", WORKSPACE, 30)
                    if rc != 0 or not diff.strip():
                        console.print("[dim]нет изменений для review[/dim]")
                        continue
                    console.print("[dim]review…[/dim]")
                    try:
                        r = _create_with_retry(get_client(model), model=api_model_id(model),
                            messages=[{"role": "user", "content":
                                f"Сделай код-ревью этих изменений. Найди баги, проблемы, "
                                f"предложи фиксы. Кратко.\n\n```diff\n{diff[:8000]}\n```"}],
                            max_tokens=1500)
                        console.print(Panel(r.choices[0].message.content or "",
                                            title="Review", border_style=ORANGE))
                    except Exception as e:
                        console.print(f"[red]review error:[/red] {e}")
                    continue
                if cmd == "/rewind":
                    console.print(checkpoint_restore())
                    continue
                if cmd == "/checkpoints":
                    if not CHECKPOINTS_DIR.exists():
                        console.print("[dim]нет чекпоинтов[/dim]")
                    else:
                        dirs = sorted([d for d in CHECKPOINTS_DIR.iterdir() if d.is_dir()],
                                      reverse=True)
                        lines = [d.name for d in dirs[:50]]
                        console.print(Panel("\n".join(lines) or "[empty]",
                                            title=f"чекпоинты ({len(dirs)})",
                                            border_style=ORANGE))
                    continue
                if cmd.startswith("/restore"):
                    parts = cmd.split(maxsplit=1)
                    if len(parts) == 2:
                        console.print(checkpoint_restore(parts[1].strip()))
                    else:
                        console.print(checkpoint_restore())
                    continue
                if cmd == "/fork":
                    new_n = next_chat_number()
                    save_chat(new_n, model, history)
                    console.print(f"[ok] форк → чат #{new_n}")
                    return "new"
                if cmd == "/clone":
                    new_n = next_chat_number()
                    save_chat(new_n, model, list(history))
                    console.print(f"[ok] клон → чат #{new_n}")
                    continue
                if cmd.startswith("/merge"):
                    parts = cmd.split()
                    if len(parts) == 2 and parts[1].isdigit():
                        n = int(parts[1])
                        data = load_chat(n)
                        if data:
                            added = 0
                            for m in data.get("messages", []):
                                if m.get("role") != "system":
                                    history.append(m)
                                    added += 1
                            save_chat(chat_n, model, history)
                            console.print(f"[ok] влито {added} сообщений из чата #{n}")
                        else:
                            console.print(f"[red]чат #{n} не найден[/red]")
                    else:
                        console.print("[red]формат: /merge N[/red]")
                    continue
                if cmd.startswith("/tag"):
                    parts = cmd.split(maxsplit=1)
                    if len(parts) == 2:
                        data = load_chat(chat_n) or {}
                        tags = data.get("tags", [])
                        if parts[1] not in tags:
                            tags.append(parts[1])
                        save_chat(chat_n, model, history, {"tags": tags})
                        console.print(f"[ok] тег «{parts[1]}» добавлен")
                    else:
                        data = load_chat(chat_n) or {}
                        console.print(f"[dim]теги: {data.get('tags', [])}[/dim]")
                    continue
                if cmd == "/save":
                    save_chat(chat_n, model, history)
                    console.print(f"[ok] чат #{chat_n} сохранён")
                    continue
                if cmd == "/stats":
                    chats = list_chats()
                    total_msgs = sum(c["messages"] for c in chats)
                    console.print(Panel(
                        f"Чатов: {len(chats)}\nСообщений: {total_msgs}\n"
                        f"Текущий: #{chat_n}, {len(history)}",
                        title="Статистика", border_style=ORANGE))
                    continue
                if cmd == "/tokens":
                    data = load_chat(chat_n) or {}
                    tk = data.get("tokens", {"in": 0, "out": 0})
                    console.print(f"[dim]in={tk.get('in',0)} out={tk.get('out',0)}[/dim]")
                    continue
                if cmd == "/global":
                    console.print(Panel(json.dumps(load_global_ctx(), ensure_ascii=False, indent=2),
                                        title="Global_Context", border_style=ORANGE))
                    continue
                if cmd.startswith("/lang"):
                    parts = cmd.split(maxsplit=1)
                    if len(parts) == 2:
                        g = load_global_ctx()
                        g["language"] = parts[1]
                        save_global_ctx(g)
                        console.print(f"[ok] язык → {parts[1]}")
                    else:
                        console.print("[red]формат: /lang английский[/red]")
                    continue
                if cmd.startswith("/style"):
                    parts = cmd.split(maxsplit=1)
                    if len(parts) == 2:
                        g = load_global_ctx()
                        g["style"] = parts[1]
                        save_global_ctx(g)
                        console.print(f"[ok] стиль → {parts[1]}")
                    else:
                        console.print("[red]формат: /style кратко[/red]")
                    continue
                if cmd == "/system":
                    console.print(Panel(history[0]["content"] if history else "—",
                                        title="system prompt", border_style=ORANGE))
                    continue
                if cmd == "/export" or cmd.startswith("/export "):
                    parts = cmd.split()
                    fmt = parts[1] if len(parts) > 1 else "md"
                    if fmt == "json":
                        out = CONTEXT_DIR / f"Chat_{chat_n}_export.json"
                        out.write_text(json.dumps(
                            {"chat": chat_n, "model": model, "messages": history},
                            ensure_ascii=False, indent=2), "utf-8")
                    else:
                        out = CONTEXT_DIR / f"Chat_{chat_n}_export.md"
                        lines = [f"# Chat #{chat_n} · {display}", ""]
                        for m in history:
                            if m.get("content"):
                                lines.append(f"### {m.get('role', '?')}\n\n{m['content']}\n")
                        out.write_text("\n".join(lines), "utf-8")
                    console.print(f"[ok] экспорт → {out.name}")
                    continue
                if cmd.startswith("/import"):
                    parts = cmd.split(maxsplit=1)
                    if len(parts) == 2:
                        f = _safe_path(parts[1])
                        if f.exists():
                            history.append({"role": "user",
                                            "content": f.read_text("utf-8", errors="replace")})
                            save_chat(chat_n, model, history)
                            console.print(f"[ok] импортировано из {parts[1]}")
                        else:
                            console.print(f"[red]нет файла {parts[1]}[/red]")
                    else:
                        console.print("[red]формат: /import file.txt[/red]")
                    continue
                if cmd == "/undo":
                    while history and history[-1]["role"] in ("assistant", "tool"):
                        history.pop()
                    if history and history[-1]["role"] == "user":
                        history.pop()
                    save_chat(chat_n, model, history)
                    console.print(f"[ok] откат, сообщений: {len(history)}")
                    continue
                if cmd == "/retry":
                    if len(history) >= 2 and history[-1]["role"] == "assistant":
                        while history and history[-1]["role"] in ("assistant", "tool"):
                            history.pop()
                        console.print("[ok] переотправляю…")
                    else:
                        console.print("[red]нечего переотправлять[/red]")
                        continue
                if cmd == "/compact":
                    if len(history) > 4:
                        sys_msg = history[0]
                        tail = history[-4:]
                        summary = "\n".join(
                            f"[{m['role']}] {(m.get('content') or '')[:200]}"
                            for m in history[1:-4] if m.get("content"))
                        history = [sys_msg,
                                   {"role": "system", "content": f"Раньше: {summary}"},
                                   *tail]
                        save_chat(chat_n, model, history)
                        console.print(f"[ok] сжато, сообщений: {len(history)}")
                    else:
                        console.print("[dim]нечего сжимать[/dim]")
                    continue
                if cmd == "/pin":
                    if len(history) >= 2:
                        data = load_chat(chat_n) or {}
                        pinned = data.get("pinned", [])
                        pinned.append(history[-1])
                        save_chat(chat_n, model, history, {"pinned": pinned})
                        console.print("[ok] закреплено")
                    continue
                if cmd.startswith("/title"):
                    parts = cmd.split(maxsplit=1)
                    if len(parts) == 2:
                        save_chat(chat_n, model, history, {"title": parts[1]})
                        console.print(f"[ok] заголовок → {parts[1]}")
                    else:
                        console.print("[red]формат: /title Мой чат[/red]")
                    continue
                if cmd.startswith("/rename"):
                    parts = cmd.split(maxsplit=2)
                    if len(parts) >= 3 and parts[1].isdigit():
                        n = int(parts[1])
                        title = parts[2]
                        data = load_chat(n)
                        if data:
                            data["title"] = title
                            chat_file(n).write_text(
                                json.dumps(data, ensure_ascii=False, indent=2), "utf-8")
                            console.print(f"[ok] чат #{n} → «{title}»")
                        else:
                            console.print(f"[red]чат #{n} не найден[/red]")
                    else:
                        console.print("[red]формат: /rename 3 Новое имя[/red]")
                    continue
                if cmd.startswith("/delete"):
                    parts = cmd.split()
                    if len(parts) == 2 and parts[1].isdigit():
                        n = int(parts[1])
                        f = chat_file(n)
                        if f.exists():
                            f.unlink()
                            console.print(f"[ok] чат #{n} удалён")
                        else:
                            console.print(f"[red]чат #{n} не найден[/red]")
                    else:
                        console.print("[red]формат: /delete 3[/red]")
                    continue
                if cmd.startswith("/search"):
                    parts = cmd.split(maxsplit=1)
                    if len(parts) == 2:
                        q = parts[1].lower()
                        hits = []
                        for c in list_chats():
                            data = load_chat(c["n"]) or {}
                            for m in data.get("messages", []):
                                txt = (m.get("content") or "")
                                if q in txt.lower():
                                    hits.append(f"#{c['n']} [{m.get('role')}]: {txt[:120]}")
                        console.print(Panel("\n".join(hits[:50]) or "[nothing]",
                                            title=f"поиск: {q}", border_style=ORANGE))
                    else:
                        console.print("[red]формат: /search текст[/red]")
                    continue
                if cmd == "/model":
                    new = choose_model()
                    if new and new[0] != "__resume__":
                        model, display = new[0], new[1]
                        color = model_color(model)
                        save_chat(chat_n, model, history)
                        console.print(f"[ok] модель → [bold {color}]{display}[/bold {color}]")
                    continue
                if cmd == "/cancel":
                    _CANCEL_FLAG["cancel"] = True
                    console.print("[yellow]флаг отмены выставлен[/yellow]")
                    continue
                if cmd.startswith("/temp"):
                    parts = cmd.split()
                    if len(parts) == 2:
                        try:
                            t = float(parts[1])
                            save_chat(chat_n, model, history, {"temperature": t})
                            console.print(f"[ok] temperature = {t}")
                        except ValueError:
                            console.print("[red]формат: /temp 0.7[/red]")
                    else:
                        data = load_chat(chat_n) or {}
                        console.print(f"[dim]temperature = {data.get('temperature', 'default')}[/dim]")
                    continue
                if cmd.startswith("/maxtokens"):
                    parts = cmd.split()
                    if len(parts) == 2:
                        try:
                            t = int(parts[1])
                            save_chat(chat_n, model, history, {"max_tokens": t})
                            console.print(f"[ok] max_tokens = {t}")
                        except ValueError:
                            console.print("[red]формат: /maxtokens 4000[/red]")
                    else:
                        data = load_chat(chat_n) or {}
                        console.print(f"[dim]max_tokens = {data.get('max_tokens', 'default')}[/dim]")
                    continue
                if cmd == "/tree" or cmd.startswith("/tree "):
                    parts = cmd.split(maxsplit=1)
                    path = parts[1] if len(parts) == 2 else "."
                    console.print(Panel(tool_list_dir(path, 3), title=f"tree: {path}",
                                        border_style=ORANGE))
                    continue
                if cmd.startswith("/find"):
                    parts = cmd.split(maxsplit=1)
                    mask = parts[1] if len(parts) == 2 else "*"
                    console.print(Panel(tool_find_files(mask, "."), title=f"find: {mask}",
                                        border_style=ORANGE))
                    continue
                console.print("[red]неизвестная команда[/red]")
                continue
            else:
                history.append({"role": "user", "content": expand_pasted(user_in)})

        while True:
            step_count += 1
            history, compacted = maybe_compact(history)
            if compacted:
                console.print("[dim]история сжата автоматически[/dim]")
                log("auto-compact")
                save_chat(chat_n, model, history)

            finish_reason = None
            content_parts, tool_calls, usage = [], {}, None
            text_started = False

            chat_data = load_chat(chat_n) or {}
            api_kwargs = {"model": api_model_id(model), "messages": history, "stream": True}
            if chat_data.get("tools_enabled", True):
                api_kwargs["tools"] = TOOLS
                api_kwargs["tool_choice"] = "auto"
            if "temperature" in chat_data:
                api_kwargs["temperature"] = chat_data["temperature"]
            if "max_tokens" in chat_data:
                api_kwargs["max_tokens"] = chat_data["max_tokens"]

            try:
                t_api = time.time()
                with console.status(f"[{ORANGE}]{display} думает…[/{ORANGE}]",
                                    spinner=SPINNERS["think"]):
                    stream = _create_with_retry(get_client(model), **api_kwargs)
                console.print(f"[dim]⏱ API connect: {time.time() - t_api:.2f}с[/dim]")

                last_chunk = time.time()
                step_start = time.time()
                first_chunk_ts = None
                g = load_global_ctx()
                idle_to = int(g.get("stream_idle_timeout", 90))
                max_step = int(g.get("max_step_seconds", 600))

                for chunk in stream:
                    if _CANCEL_FLAG["cancel"]:
                        _CANCEL_FLAG["cancel"] = False
                        console.print("[yellow]отменено[/yellow]")
                        break
                    if first_chunk_ts is None:
                        first_chunk_ts = time.time()
                        console.print(f"[dim]⏱ первый chunk: {first_chunk_ts - t_api:.2f}с[/dim]")
                    if time.time() - last_chunk > idle_to:
                        console.print(f"[yellow]стрим молчит >{idle_to}с, прерываю[/yellow]")
                        log("stream idle timeout")
                        break
                    last_chunk = time.time()
                    if time.time() - step_start > max_step:
                        console.print(f"[yellow]ход >{max_step}с, прерываю[/yellow]")
                        log("step timeout")
                        break
                    if chunk.usage:
                        usage = chunk.usage
                    if chunk.choices:
                        fr = chunk.choices[0].finish_reason
                        if fr:
                            finish_reason = fr
                    if not chunk.choices:
                        continue
                    delta = chunk.choices[0].delta
                    if delta.content:
                        if not text_started:
                            console.print(f"[bold {color}]{display} ❯[/bold {color}] ", end="")
                            text_started = True
                        content_parts.append(delta.content)
                        console.print(delta.content, end="", markup=False, highlight=False)
                    if delta.tool_calls:
                        if not text_started:
                            text_started = True
                        for tc in delta.tool_calls:
                            slot = tool_calls.setdefault(tc.index,
                                {"id": "", "name": "", "arguments": ""})
                            if tc.id:
                                slot["id"] = tc.id
                            if tc.function:
                                if tc.function.name:
                                    slot["name"] += tc.function.name
                                if tc.function.arguments:
                                    slot["arguments"] += tc.function.arguments
                if text_started:
                    console.print()
                if first_chunk_ts is not None:
                    console.print(f"[dim]⏱ stream total: {time.time() - first_chunk_ts:.2f}с[/dim]")
            except KeyboardInterrupt:
                console.print("\n[yellow]прервано[/yellow]")
                if history and history[-1]["role"] == "user":
                    history.pop()
                break
            except Exception as e:
                msg = str(e)
                if "404" in msg or "not configured" in msg.lower():
                    console.print(Panel(
                        f"[bold red]404 model not configured[/bold red]\n\n"
                        f"ID [cyan]{model}[/cyan] отсутствует в каталоге.\n"
                        f"Введи [bold]/models[/bold].\n\n[dim]{msg}[/dim]",
                        border_style="red"))
                else:
                    console.print(f"[red]ошибка API:[/red] {msg}")
                log(f"api error: {msg[:200]}")
                consecutive_failures += 1
                if history and history[-1]["role"] == "user":
                    history.pop()
                if consecutive_failures >= int(load_global_ctx().get("fallback_after_failures", 3)):
                    new_model = fallback_model(model)
                    if new_model:
                        console.print(f"[yellow]фолбэк: {model} → {new_model}[/yellow]")
                        log(f"fallback {model} -> {new_model}")
                        model = new_model
                        display = model_display(model)
                        color = model_color(model)
                        consecutive_failures = 0
                        continue
                break

            consecutive_failures = 0

            msg = {"role": "assistant"}
            if content_parts:
                msg["content"] = "".join(content_parts)
            if tool_calls:
                msg["tool_calls"] = [
                    {"id": v["id"] or f"call_{i}", "type": "function",
                     "function": {"name": v["name"], "arguments": v["arguments"] or "{}"}}
                    for i, v in sorted(tool_calls.items())]
            if msg.get("content") or msg.get("tool_calls"):
                history.append(msg)

            data = load_chat(chat_n) or {}
            tk = data.get("tokens", {"in": 0, "out": 0})
            if usage:
                tk["in"] += usage.prompt_tokens
                tk["out"] += usage.completion_tokens
                save_chat(chat_n, model, history, {"tokens": tk})
                console.print(f"[dim]tokens: in={usage.prompt_tokens} out={usage.completion_tokens}[/dim]")
            else:
                save_chat(chat_n, model, history)

            if tool_calls:
                for i, v in sorted(tool_calls.items()):
                    name = v["name"]
                    try:
                        args = json.loads(v["arguments"] or "{}")
                    except json.JSONDecodeError:
                        args = {}
                    console.print(f"[bold {ORANGE}]⚙ {name}[/bold {ORANGE}] [dim]{args}[/dim]")
                    log(f"tool {name} {str(args)[:120]}")
                    t_tool = time.time()
                    result = dispatch(name, args)
                    t_tool_el = time.time() - t_tool
                    preview = result if len(result) < 1200 else result[:1200] + "…"
                    console.print(Syntax(preview, "text", theme="monokai",
                                         line_numbers=False, word_wrap=True))
                    console.print(f"[dim]⏱ {name}: {t_tool_el:.2f}с[/dim]")
                    history.append({"role": "tool", "tool_call_id": v["id"] or f"call_{i}",
                                    "content": result})
                save_chat(chat_n, model, history)
                log(f"tools done, history len={len(history)}")
                continue

            g = load_global_ctx()
            if finish_reason == "tool_calls":
                console.print("[yellow]finish_reason=tool_calls, но tool_calls пуст — продолжаю[/yellow]")
                log("finish=tool_calls but empty")
                history.append({"role": "user", "content": "Продолжи."})
                continue
            if finish_reason == "length" and g.get("auto_continue", True):
                console.print("[yellow]ответ обрезан (length) — продолжаю[/yellow]")
                log("auto-continue length")
                history.append({"role": "user",
                                "content": "Продолжи ровно с того места, где остановился. Не повторяй уже сказанное."})
                continue
            if not content_parts and not msg.get("tool_calls"):
                if empty_retries < int(g.get("max_empty_retries", 3)):
                    empty_retries += 1
                    console.print(f"[yellow]пустой ответ — попытка {empty_retries}[/yellow]")
                    log(f"empty retry {empty_retries}")
                    history.append({"role": "user", "content": "Продолжи. Ответь на задачу."})
                    continue
                console.print("[yellow]модель 3 раза вернула пустой ответ — сдаюсь[/yellow]")
                save_chat(chat_n, model, history)
                break
            empty_retries = 0
            save_chat(chat_n, model, history)
            if auto:
                if history and history[-1].get("role") == "assistant":
                    console.print("[dim]авто: модель закончила[/dim]")
                    log("auto: done")
                    break
            break


# ─────────────────────────────────────────────────────────────
#  ВЕБ-СЕРВЕР + HTML
# ─────────────────────────────────────────────────────────────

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
  flex-wrap: wrap;
}
.model-search {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 6px 10px;
  font-family: inherit;
  font-size: 13px;
  color: var(--text);
  outline: none;
  min-width: 180px;
}
.model-search:focus { border-color: var(--accent); }
.model-tag-filter {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 6px 10px;
  font-family: inherit;
  font-size: 13px;
  color: var(--text);
  outline: none;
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
  flex: 1;
  min-width: 260px;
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
.message-user .attachments {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-top: 6px;
  justify-content: flex-end;
}
.message-user .attachments img {
  max-width: 160px;
  max-height: 160px;
  border-radius: 8px;
  border: 1px solid var(--border);
}
.message-user .attachments .file-chip {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 4px 8px;
  font-size: 11px;
  font-family: 'JetBrains Mono', monospace;
  color: var(--text-dim);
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
.attachments-preview {
  max-width: 820px;
  margin: 0 auto 6px;
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}
.attach-chip {
  display: flex;
  align-items: center;
  gap: 6px;
  background: var(--bg-user-bubble);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 4px 8px;
  font-size: 12px;
  color: var(--text);
  font-family: 'JetBrains Mono', monospace;
}
.attach-chip img {
  width: 28px;
  height: 28px;
  object-fit: cover;
  border-radius: 4px;
}
.attach-chip .remove {
  cursor: pointer;
  color: var(--danger);
  font-weight: 700;
  padding: 0 3px;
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
.input-wrap .btn-icon {
  background: transparent;
  border: 1px solid var(--border);
  color: var(--text-dim);
  border-radius: 8px;
  cursor: pointer;
  padding: 6px 10px;
  font-size: 16px;
  align-self: flex-end;
  transition: border-color 0.15s, color 0.15s;
}
.input-wrap .btn-icon:hover { border-color: var(--accent); color: var(--accent); }
.input-wrap button.send-btn {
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
.input-wrap button.send-btn:hover:not(:disabled) { background: var(--accent-hover); }
.input-wrap button.send-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.input-wrap button.send-btn.cancel { background: var(--danger); }
.input-wrap button.send-btn.cancel:hover { background: #b91c1c; }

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
    <button class="side-tab active" data-tab="chats" onclick="switchTab('chats')" data-i18n="chats">Чаты / Chats</button>
    <button class="side-tab" data-tab="settings" onclick="switchTab('settings')" data-i18n="settings">Настройки / Settings</button>
  </div>

  <div class="side-panel" id="panel-chats">
    <div class="search-box">
      <input id="search" type="text" placeholder="Поиск по чатам / Search chats…" autocomplete="off">
    </div>
    <button class="new-chat-btn" onclick="newChat()">
      <span class="plus">+</span> <span data-i18n="newChat">Новый чат / New chat</span>
    </button>
    <div class="chats-section">
      <div class="section-title" id="pinned-title" style="display:none">📌 Закреплённые</div>
      <div id="pinned-list"></div>
      <div class="section-title" data-i18n="history">История / History</div>
      <div id="chats-list"></div>
    </div>
  </div>

  <div class="side-panel hidden" id="panel-settings">
    <div class="settings-panel">
      <div class="settings-group">
        <label class="settings-label" data-i18n="theme">Тема / Theme</label>
        <select class="settings-select" id="set-theme" onchange="saveTheme(this.value)">
          <option value="light">Light / Светлая</option>
          <option value="dark">Dark / Тёмная</option>
          <option value="midnight">Midnight / Полночь</option>
          <option value="sepia">Sepia / Сепия</option>
          <option value="sakura">Sakura / Сакура 🌸</option>
          <option value="winter">Winter / Зима ❄️</option>
          <option value="autumn">Autumn / Осень 🍂</option>
          <option value="forest">Forest / Лес 🌲</option>
          <option value="ocean">Ocean / Океан 🌊</option>
          <option value="matrix">Matrix / Матрица 🟢</option>
        </select>
      </div>

      <div class="settings-group">
        <label class="settings-label" data-i18n="defaultModel">Модель по умолчанию / Default model</label>
        <select class="settings-select" id="set-default-model"></select>
      </div>

      <div class="settings-group">
        <label class="settings-label" data-i18n="language">Язык / Language</label>
        <select class="settings-select" id="set-language">
          <option value="русский">Русский</option>
          <option value="english">English</option>
        </select>
      </div>

      <div class="settings-group">
        <label class="settings-label" data-i18n="style">Стиль / Style</label>
        <input class="settings-input" id="set-style" type="text" placeholder="кратко, по делу">
      </div>

      <div class="settings-group">
        <label class="settings-label" data-i18n="modelPrompt">Системный промпт / Model system prompt</label>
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
        <label class="settings-label" data-i18n="skills">Скиллы / Skills</label>
        <div id="skills-list"></div>
        <div class="settings-hint">
          Установка: <code>/skills add owner/repo</code> в терминале.
        </div>
      </div>

      <div class="settings-group">
        <label class="settings-label" data-i18n="environment">Окружение / Environment</label>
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
    <input class="model-search" id="model-search" type="text" placeholder="Поиск модели…">
    <select class="model-tag-filter" id="model-tag-filter" onchange="renderModelSelect()">
      <option value="">Все теги</option>
    </select>
    <select class="model-select" id="model-select"></select>
    <div class="chat-title-display" id="chat-title"></div>
  </div>
  <div class="messages" id="messages"></div>
  <div class="input-area">
    <div class="attachments-preview" id="attachments-preview"></div>
    <div class="input-wrap">
      <button class="btn-icon" title="Прикрепить файл" onclick="document.getElementById('file-input').click()">📎</button>
      <input type="file" id="file-input" multiple style="display:none" onchange="handleFiles(this.files)">
      <textarea id="input" rows="1" placeholder="Напиши сообщение / Write a message… (Ctrl+V — image)"></textarea>
      <button class="send-btn" id="send-btn" onclick="sendMessage()" data-i18n="send">Отправить / Send</button>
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
let pendingAttachments = [];

const $ = (id) => document.getElementById(id);

const I18N = {
  ru: {chats:'Чаты', settings:'Настройки', newChat:'Новый чат', history:'История', theme:'Тема', defaultModel:'Модель по умолчанию', language:'Язык', style:'Стиль', modelPrompt:'Системный промпт для модели', skills:'Скиллы', environment:'Окружение', send:'Отправить', searchChats:'Поиск по чатам…', write:'Напиши сообщение… (Ctrl+V — вставить изображение)', empty:'Напиши задачу — агент прочитает файлы, вызовет инструменты и выполнит работу.'},
  en: {chats:'Chats', settings:'Settings', newChat:'New chat', history:'History', theme:'Theme', defaultModel:'Default model', language:'Language', style:'Style', modelPrompt:'Model system prompt', skills:'Skills', environment:'Environment', send:'Send', searchChats:'Search chats…', write:'Write a message… (Ctrl+V — paste image)', empty:'Describe a task — the agent will read files, call tools, and do the work.'}
};
function langKey() { return (settings.language || 'русский').toLowerCase().startsWith('en') ? 'en' : 'ru'; }
function t(key) { return I18N[langKey()][key] || key; }
function applyLanguage() {
  document.querySelectorAll('[data-i18n]').forEach(el => { el.textContent = t(el.dataset.i18n); });
  if ($('search')) $('search').placeholder = t('searchChats');
  if ($('input')) $('input').placeholder = t('write');
  document.documentElement.lang = langKey();
}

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
    const tagSet = new Set();
    models.forEach(m => (m.tags || []).forEach(t => tagSet.add(t)));
    const tagSel = $('model-tag-filter');
    if (tagSel) {
      tagSel.innerHTML = '<option value="">Все теги</option>';
      [...tagSet].sort().forEach(t => {
        const o = document.createElement('option');
        o.value = t;
        o.textContent = t;
        tagSel.appendChild(o);
      });
    }
    renderModelSelect();
    renderSettingsModelSelects();
  } catch (e) { console.error(e); }
}

function renderModelSelect() {
  const sel = $('model-select');
  if (!sel) return;
  const prevValue = sel.value;
  const q = ($('model-search')?.value || '').toLowerCase().trim();
  const tagFilter = $('model-tag-filter')?.value || '';
  sel.innerHTML = '';

  const grouped = {};
  models.forEach(m => {
    if (q && !(m.name.toLowerCase().includes(q) || m.id.toLowerCase().includes(q))) return;
    if (tagFilter && !(m.tags || []).includes(tagFilter)) return;
    if (!grouped[m.provider]) grouped[m.provider] = [];
    grouped[m.provider].push(m);
  });

  for (const prov in grouped) {
    const grp = document.createElement('optgroup');
    grp.label = prov;
    grouped[prov].forEach(m => {
      const opt = document.createElement('option');
      opt.value = m.id;
      opt.textContent = m.name + ' — ' + m.tags_raw;
      grp.appendChild(opt);
    });
    sel.appendChild(grp);
  }
  if (prevValue && [...sel.options].some(o => o.value === prevValue)) {
    sel.value = prevValue;
  }
  sel.onchange = () => changeModel(sel.value);
}

function renderSettingsModelSelects() {
  const defSel = $('set-default-model');
  const promptSel = $('prompt-model');
  [defSel, promptSel].forEach(s => { if (s) s.innerHTML = ''; });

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
      opt.textContent = m.name + ' — ' + m.tags_raw;
      grp.appendChild(opt);
    });
    if (defSel) defSel.appendChild(grp.cloneNode(true));
    if (promptSel) promptSel.appendChild(grp.cloneNode(true));
  }
}

async function loadSettings() {
  try {
    const r = await fetch('/api/settings');
    settings = await r.json();
    if ($('set-theme')) $('set-theme').value = settings.theme || 'light';
    if ($('set-default-model')) $('set-default-model').value = settings.default_model || '';
    if ($('set-language')) $('set-language').value = settings.language || '';
    if ($('set-style')) $('set-style').value = settings.style || '';
    applyLanguage();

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
  settings = {...settings, ...payload};
  applyTheme(payload.theme);
  applyLanguage();
  flash(langKey() === 'en' ? 'Settings saved' : 'Настройки сохранены');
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
    {title: langKey() === 'en' ? 'Read app.py' : 'Прочитай app.py', desc: langKey() === 'en' ? 'Show contents and summary' : 'Показать содержимое и описание'},
    {title: langKey() === 'en' ? 'Review git diff' : 'Сделай ревью git diff', desc: langKey() === 'en' ? 'Find bugs and suggest fixes' : 'Найти баги и предложить фиксы'},
    {title: langKey() === 'en' ? 'Install a skill' : 'Поставь скилл', desc: 'skill_install owner/repo'},
    {title: langKey() === 'en' ? 'Project structure' : 'Структура проекта', desc: 'list_dir . depth=3'}
  ];
  $('messages').innerHTML = `
    <div class="empty-state">
      <h2>Poor Code</h2>
      <p>${t('empty')}<br>
      Прикрепляй файлы 📎 или вставляй изображения Ctrl+V.</p>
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
    let bubble = `<div class="bubble">${escapeHtml(m.content || '')}</div>`;
    if (m.attachments && m.attachments.length) {
      const imgs = m.attachments
        .filter(a => a.type && a.type.startsWith('image/'))
        .map(a => `<img src="${a.data_url}" alt="${escapeHtml(a.name || '')}">`)
        .join('');
      const files = m.attachments
        .filter(a => !(a.type && a.type.startsWith('image/')))
        .map(a => `<span class="file-chip">📎 ${escapeHtml(a.name || 'file')}</span>`)
        .join('');
      bubble += `<div class="attachments">${imgs}${files}</div>`;
    }
    div.innerHTML = bubble;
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
  btn.textContent = v ? 'Stop / Стоп' : t('send');
  btn.className = v ? 'send-btn cancel' : 'send-btn';
  btn.onclick = v ? cancelSend : sendMessage;
}

async function cancelSend() {
  try {
    await fetch('/api/cancel', {method: 'POST'});
  } catch (e) { console.error(e); }
}

// ── вложения ──
function handleFiles(fileList) {
  for (const f of fileList) {
    const reader = new FileReader();
    reader.onload = (ev) => {
      pendingAttachments.push({
        name: f.name,
        type: f.type,
        size: f.size,
        data_url: ev.target.result,
      });
      renderAttachmentsPreview();
    };
    reader.readAsDataURL(f);
  }
}

function removeAttachment(idx) {
  pendingAttachments.splice(idx, 1);
  renderAttachmentsPreview();
}

function renderAttachmentsPreview() {
  const box = $('attachments-preview');
  if (!box) return;
  box.innerHTML = pendingAttachments.map((a, i) => {
    const isImg = a.type && a.type.startsWith('image/');
    const thumb = isImg ? `<img src="${a.data_url}" alt="">` : '📎';
    return `<div class="attach-chip">
      ${thumb}
      <span>${escapeHtml(a.name || 'file')}</span>
      <span class="remove" onclick="removeAttachment(${i})">✕</span>
    </div>`;
  }).join('');
}

document.addEventListener('paste', (e) => {
  if (!e.clipboardData) return;
  const items = e.clipboardData.items;
  let added = false;
  for (const item of items) {
    if (item.type && item.type.startsWith('image/')) {
      const f = item.getAsFile();
      if (f) {
        handleFiles([f]);
        added = true;
      }
    }
  }
  if (added) e.preventDefault();
});

const inputEl = $('input');
if (inputEl) {
  inputEl.addEventListener('dragover', (e) => { e.preventDefault(); });
  inputEl.addEventListener('drop', (e) => {
    e.preventDefault();
    if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) {
      handleFiles(e.dataTransfer.files);
    }
  });
}

async function sendMessage() {
  const input = $('input');
  const text = input.value.trim();
  if ((!text && pendingAttachments.length === 0) || sending) return;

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

  const attachments = pendingAttachments.slice();
  pendingAttachments = [];
  renderAttachmentsPreview();

  input.value = '';
  input.style.height = 'auto';
  setSending(true);

  appendMessage({role: 'user', content: text, attachments});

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
      body: JSON.stringify({
        chat_n: currentChat,
        message: text,
        attachments: attachments.map(a => ({
          name: a.name,
          type: a.type,
          data_url: a.data_url,
        })),
      })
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

$('model-search').addEventListener('input', () => renderModelSelect());
$('model-tag-filter').addEventListener('change', () => renderModelSelect());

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


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def start_web_server(port: int = 5000):
    try:
        from flask import Flask, request, jsonify, Response
    except ImportError:
        console.print("[yellow]flask не установлен: py -m pip install flask[/yellow]")
        return

    import logging
    logging.getLogger('werkzeug').disabled = True

    web_app = Flask(__name__)
    web_app.logger.disabled = True

    @web_app.route('/')
    def index():
        return Response(WEB_HTML, mimetype='text/html')

    @web_app.route('/api/models')
    def api_models():
        return jsonify(all_models_flat())

    @web_app.route('/api/settings', methods=['GET'])
    def api_settings_get():
        g = load_global_ctx()
        return jsonify({
            "theme": g.get("theme", "light"),
            "language": g.get("language", "русский"),
            "style": g.get("style", ""),
            "default_model": g.get("default_model", "or:openai/gpt-4o-mini"),
            "model_system_prompts": g.get("model_system_prompts", {}),
            "skills": g.get("skills", []),
        })

    @web_app.route('/api/settings', methods=['POST'])
    def api_settings_set():
        payload = request.get_json() or {}
        g = load_global_ctx()
        for k in ("theme", "language", "style", "default_model"):
            if k in payload:
                g[k] = payload[k]
        if "model_system_prompts" in payload and isinstance(payload["model_system_prompts"], dict):
            g["model_system_prompts"] = payload["model_system_prompts"]
        save_global_ctx(g)
        return jsonify({"ok": True})

    @web_app.route('/api/model_prompt', methods=['GET', 'POST'])
    def api_model_prompt():
        if request.method == 'GET':
            model = request.args.get('model', '')
            g = load_global_ctx()
            return jsonify({
                "model": model,
                "prompt": g.get("model_system_prompts", {}).get(model, ""),
                "default": base_system_prompt(),
            })
        payload = request.get_json() or {}
        model = payload.get('model', '')
        prompt = payload.get('prompt', '')
        g = load_global_ctx()
        msp = g.get("model_system_prompts", {}) or {}
        if prompt.strip():
            msp[model] = prompt
        else:
            msp.pop(model, None)
        g["model_system_prompts"] = msp
        save_global_ctx(g)
        return jsonify({"ok": True})

    @web_app.route('/api/chats')
    def api_chats():
        return jsonify(list_chats())

    @web_app.route('/api/chats/new', methods=['POST'])
    def api_new_chat():
        data = request.get_json() or {}
        g = load_global_ctx()
        model = data.get('model') or g.get("default_model") or "or:openai/gpt-4o-mini"
        n = next_chat_number()
        history = [{"role": "system", "content": system_prompt(model)}]
        save_chat(n, model, history)
        return jsonify({"n": n, "model": model})

    @web_app.route('/api/chats/<int:n>')
    def api_get_chat(n):
        data = load_chat(n)
        if not data:
            return jsonify({"error": "not found"}), 404
        return jsonify(data)

    @web_app.route('/api/chats/<int:n>', methods=['DELETE'])
    def api_delete_chat(n):
        f = chat_file(n)
        if f.exists():
            f.unlink()
        return jsonify({"ok": True})

    @web_app.route('/api/chats/<int:n>/pin', methods=['POST'])
    def api_pin_chat(n):
        data = load_chat(n)
        if not data:
            return jsonify({"error": "not found"}), 404
        data["is_pinned"] = not data.get("is_pinned", False)
        chat_file(n).write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf-8")
        return jsonify({"is_pinned": data["is_pinned"]})

    @web_app.route('/api/chats/<int:n>/model', methods=['POST'])
    def api_chat_model(n):
        data = load_chat(n)
        if not data:
            return jsonify({"error": "not found"}), 404
        payload = request.get_json() or {}
        model = payload.get("model")
        if model:
            data["model"] = model
            msgs = data.get("messages", [])
            if msgs and msgs[0].get("role") == "system":
                msgs[0]["content"] = system_prompt(model)
            data["messages"] = msgs
            chat_file(n).write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf-8")
        return jsonify({"ok": True})

    @web_app.route('/api/cancel', methods=['POST'])
    def api_cancel():
        _CANCEL_FLAG["cancel"] = True
        return jsonify({"ok": True})

    @web_app.route('/api/doctor')
    def api_doctor():
        return jsonify({
            "env": json.loads(tool_env_info()),
            "git": bool(shutil.which("git")),
            "node": bool(shutil.which("node")),
            "npm": bool(shutil.which("npm")),
            "skills": len(load_global_ctx().get("skills", [])),
            "checkpoints": len(list(CHECKPOINTS_DIR.glob("*"))) if CHECKPOINTS_DIR.exists() else 0,
        })

    @web_app.route('/api/chat/send', methods=['POST'])
    def api_send():
        payload = request.get_json() or {}
        chat_n = payload.get('chat_n')
        message = (payload.get('message') or '').strip()
        attachments = payload.get('attachments') or []
        if not chat_n or (not message and not attachments):
            return jsonify({"error": "bad request"}), 400

        data = load_chat(chat_n)
        if not data:
            return jsonify({"error": "chat not found"}), 404

        model = data.get("model", "or:openai/gpt-4o-mini")

        def build_user_content(text: str, atts: list):
            if not atts:
                return text
            parts = []
            if text:
                parts.append({"type": "text", "text": text})
            for a in atts:
                dtype = (a.get("type") or "").lower()
                name = a.get("name") or "file"
                data_url = a.get("data_url") or ""
                if dtype.startswith("image/") and data_url.startswith("data:"):
                    parts.append({"type": "image_url",
                                  "image_url": {"url": data_url}})
                else:
                    text_body = data_url
                    if data_url.startswith("data:"):
                        try:
                            header, b64 = data_url.split(",", 1)
                            text_body = base64.b64decode(b64).decode("utf-8", errors="replace")
                        except Exception:
                            text_body = "[binary file]"
                    parts.append({"type": "text",
                                  "text": f"[file: {name}]\n{text_body[:4000]}"})
            return parts

        def generate():
            try:
                history = data.get("messages", [])
                if not history:
                    history = [{"role": "system", "content": system_prompt(model)}]
                content = build_user_content(message, attachments)
                history.append({"role": "user", "content": content})
                save_chat(chat_n, model, history)
                yield _sse("user", {"content": message,
                                     "attachments": attachments})

                for _loop in range(30):
                    if _CANCEL_FLAG["cancel"]:
                        _CANCEL_FLAG["cancel"] = False
                        yield _sse("cancelled", {})
                        return

                    chat_data = load_chat(chat_n) or {}
                    api_kwargs = {
                        "model": api_model_id(model),
                        "messages": history,
                        "stream": True,
                    }
                    if chat_data.get("tools_enabled", True):
                        api_kwargs["tools"] = TOOLS
                        api_kwargs["tool_choice"] = "auto"
                    if "temperature" in chat_data:
                        api_kwargs["temperature"] = chat_data["temperature"]
                    if "max_tokens" in chat_data:
                        api_kwargs["max_tokens"] = chat_data["max_tokens"]

                    try:
                        stream = _create_with_retry(get_client(model), **api_kwargs)
                    except Exception as e:
                        yield _sse("error", {"message": str(e)})
                        return

                    content_parts = []
                    tool_calls = {}
                    finish_reason = None
                    for chunk in stream:
                        if _CANCEL_FLAG["cancel"]:
                            _CANCEL_FLAG["cancel"] = False
                            yield _sse("cancelled", {})
                            return
                        if chunk.choices:
                            fr = chunk.choices[0].finish_reason
                            if fr:
                                finish_reason = fr
                        if not chunk.choices:
                            continue
                        delta = chunk.choices[0].delta
                        if delta.content:
                            content_parts.append(delta.content)
                            yield _sse("delta", {"content": delta.content})
                        if delta.tool_calls:
                            for tc in delta.tool_calls:
                                slot = tool_calls.setdefault(tc.index,
                                    {"id": "", "name": "", "arguments": ""})
                                if tc.id:
                                    slot["id"] = tc.id
                                if tc.function:
                                    if tc.function.name:
                                        slot["name"] += tc.function.name
                                    if tc.function.arguments:
                                        slot["arguments"] += tc.function.arguments

                    msg = {"role": "assistant"}
                    if content_parts:
                        msg["content"] = "".join(content_parts)
                    if tool_calls:
                        msg["tool_calls"] = [
                            {"id": v["id"] or f"call_{i}", "type": "function",
                             "function": {"name": v["name"],
                                          "arguments": v["arguments"] or "{}"}}
                            for i, v in sorted(tool_calls.items())]
                    if msg.get("content") or msg.get("tool_calls"):
                        history.append(msg)

                    if tool_calls:
                        for i, v in sorted(tool_calls.items()):
                            name = v["name"]
                            try:
                                args = json.loads(v["arguments"] or "{}")
                            except Exception:
                                args = {}
                            yield _sse("tool_call", {"name": name, "args": args})
                            result = dispatch(name, args)
                            preview = result if len(result) < 1500 else result[:1500] + "…"
                            yield _sse("tool_result", {"name": name, "result": preview})
                            history.append({
                                "role": "tool",
                                "tool_call_id": v["id"] or f"call_{i}",
                                "content": result,
                            })
                        save_chat(chat_n, model, history)
                        continue

                    save_chat(chat_n, model, history)
                    yield _sse("done", {"finish_reason": finish_reason})
                    return

                yield _sse("error", {"message": "слишком много шагов"})
            except Exception as e:
                log(f"web error: {e}")
                yield _sse("error", {"message": str(e)})

        return Response(generate(), mimetype='text/event-stream')

    def run():
        try:
            web_app.run(host='127.0.0.1', port=port, debug=False,
                        use_reloader=False, threaded=True)
        except OSError as e:
            console.print(f"[red]web: порт {port} занят: {e}[/red]")
        except Exception as e:
            console.print(f"[red]web: ошибка: {e}[/red]")

    t = threading.Thread(target=run, daemon=True)
    t.start()
    console.print(f"[green]web: http://127.0.0.1:{port}[/green]")


# ─────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Poor Code — bilingual AI agent / двуязычный AI-агент")
    parser.add_argument("--auto", action="store_true", help="автономный режим")
    parser.add_argument("--task", type=str, default="", help="задача для --auto")
    parser.add_argument("--model", type=str, default="", help="модель для --auto")
    parser.add_argument("--no-web", action="store_true", help="не запускать веб-сервер")
    parser.add_argument("--port", type=int, default=5000, help="порт веб-сервера")
    args = parser.parse_args()

    print_banner()
    log("start")

    if not args.no_web:
        start_web_server(args.port)

    if args.auto:
        task = args.task
        if not task:
            task_file = WORKSPACE / "task.txt"
            if task_file.exists():
                task = task_file.read_text("utf-8").strip()
        if not task:
            console.print("[red]--auto: нужна задача (--task или task.txt)[/red]")
            return
        model = args.model or load_global_ctx().get("default_model", "or:openai/gpt-4o-mini")
        display = model_display(model)
        color = model_color(model)
        n = next_chat_number()
        history = [{"role": "system", "content": system_prompt(model)},
                   {"role": "user", "content": task}]
        console.print(f"[dim]авто: задача={task[:80]}… модель={model}[/dim]")
        run_chat(get_client(model), model, display, color, n, history, auto=True)
        console.print("[dim]авто: завершено[/dim]")
        log("auto: finished")
        return

    while True:
        choice = choose_model()
        if choice is None:
            console.print("[dim]до встречи[/dim]")
            return

        if choice[0] == "__resume__":
            n = int(choice[1])
            data = load_chat(n)
            if not data:
                console.print(f"[red]чат #{n} не найден[/red]")
                continue
            model = data["model"]
            history = data.get("messages", [])
            display = model_display(model)
            color = model_color(model)
            console.clear()
            console.print(f"[bold {ORANGE}]возобновляю чат #{n}[/bold {ORANGE}] · {display}")
            result = run_chat(get_client(model), model, display, color, n, history)
            if result == "new":
                continue
            console.print("[dim]до встречи[/dim]")
            return

        model, display = choice
        color = model_color(model)
        console.clear()
        n = next_chat_number()
        history = [{"role": "system", "content": system_prompt(model)}]
        result = run_chat(get_client(model), model, display, color, n, history)
        if result == "new":
            continue
        console.print("[dim]до встречи[/dim]")
        return


if __name__ == "__main__":
    main()