#!/usr/bin/env python3
"""
BeeServer - LLM Proxy multi-backend

Espone un endpoint OpenAI-compatible (/v1/chat/completions) usato dagli
honeypot per generare risposte mimetiche credibili.

Supporta molteplici backend LLM:
  - deepseek-api : DeepSeek API diretta (api.deepseek.com)
  - openai       : OpenAI ufficiale (api.openai.com)
  - anthropic    : Anthropic Claude (api.anthropic.com)
  - groq         : Groq Cloud ultra-rapido (api.groq.com)
  - openrouter   : Gateway multi-provider (openrouter.ai)
  - mistral      : Mistral AI (api.mistral.ai)
  - ollama       : Ollama locale self-hosted (localhost:11434)
  - custom       : Qualsiasi endpoint OpenAI-compatible (LM Studio, vLLM, LocalAI)
  - pi           : Subprocess CLI pi (fallback legacy)

Include protezione Rate Limiting per prevenire Denial of Wallet / DoS.
"""
import collections
import json
import os
import subprocess
import threading
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
import uvicorn


# ============================================================
# Caricamento .env (senza dipendere da python-dotenv)
# ============================================================
def _load_dotenv():
    candidates = [
        Path(__file__).resolve().parent.parent / ".env",
        Path.cwd() / ".env",
    ]
    for env_path in candidates:
        if not env_path.is_file():
            continue
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ.setdefault(key, value)
        return str(env_path)
    return None


_ENV_FILE = _load_dotenv()

# --- Config Generale ---
PORT = int(os.getenv("LLM_PROXY_PORT", "9099"))
BACKEND = os.getenv("LLM_BACKEND", "deepseek-api").strip().lower()
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "30"))
RATE_LIMIT_RPM = int(os.getenv("LLM_RATE_LIMIT_RPM", "60"))

# --- Backend Configs ---
# 1. DeepSeek
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1").rstrip("/")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

# 2. OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# 3. Anthropic
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com/v1").rstrip("/")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest")

# 4. Groq
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

# 5. OpenRouter
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.3-70b-instruct")

# 6. Mistral
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
MISTRAL_BASE_URL = os.getenv("MISTRAL_BASE_URL", "https://api.mistral.ai/v1").rstrip("/")
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "mistral-small-latest")

# 7. Ollama
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "phi4")

# 8. Custom OpenAI-compatible
CUSTOM_API_KEY = os.getenv("CUSTOM_API_KEY", "")
CUSTOM_BASE_URL = os.getenv("CUSTOM_BASE_URL", "http://localhost:1234/v1").rstrip("/")
CUSTOM_MODEL = os.getenv("CUSTOM_MODEL", "local-model")

# 9. pi CLI
PI_MODEL = os.getenv("PI_MODEL", "deepseek-chat")
PI_PROVIDER = os.getenv("PI_PROVIDER", "deepseek-web")
_DEFAULT_PI = (r"C:\Users\nicol\AppData\Roaming\npm\pi.ps1"
               if os.name == "nt" else "pi")
PI_BIN = os.getenv("PI_BIN", _DEFAULT_PI)
PI_TIMEOUT = int(os.getenv("PI_TIMEOUT", "180"))

# --- Rate Limiter per protezione Denial of Wallet / DoS ---
_rate_limit_window = collections.deque()
_rate_limit_lock = threading.Lock()


def check_rate_limit():
    """Impedisce la saturazione o l'esaurimento del credito API."""
    now = time.time()
    with _rate_limit_lock:
        while _rate_limit_window and _rate_limit_window[0] < now - 60:
            _rate_limit_window.popleft()
        if len(_rate_limit_window) >= RATE_LIMIT_RPM:
            raise HTTPException(status_code=429, detail="Rate limit LLM superato (protezione DoS/Denial of Wallet)")
        _rate_limit_window.append(now)


app = FastAPI(title="BeeServer LLM Proxy", version="2.5.0")


# ============================================================
# Client Generico per API OpenAI-compatible
# ============================================================
def call_openai_compatible(base_url: str, api_key: str, model: str, messages: list, provider_name: str) -> str:
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "temperature": 0.7,
        "max_tokens": 1500,
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    url = f"{base_url}/chat/completions"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=LLM_TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:500]
        raise HTTPException(status_code=502, detail=f"{provider_name} HTTP {e.code}: {body}")
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"{provider_name} error: {e}")

    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as e:
        raise HTTPException(status_code=502, detail=f"Risposta {provider_name} non valida: {e} | {data}")


# ============================================================
# Client Dedicato Anthropic Claude (Messages API)
# ============================================================
def call_anthropic(messages: list) -> str:
    if not ANTHROPIC_API_KEY:
        raise HTTPException(status_code=500, detail="ANTHROPIC_API_KEY non configurata")

    system_prompt = ""
    anthropic_messages = []
    for m in messages:
        role = m.get("role", "user")
        content = m.get("content", "")
        if role == "system":
            system_prompt = content
        else:
            anthropic_messages.append({"role": role, "content": content})

    if not anthropic_messages:
        anthropic_messages = [{"role": "user", "content": "Hello"}]

    payload = {
        "model": ANTHROPIC_MODEL,
        "messages": anthropic_messages,
        "max_tokens": 1500,
    }
    if system_prompt:
        payload["system"] = system_prompt

    headers = {
        "Content-Type": "application/json",
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
    }
    url = f"{ANTHROPIC_BASE_URL}/messages"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=LLM_TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:500]
        raise HTTPException(status_code=502, detail=f"Anthropic HTTP {e.code}: {body}")
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Anthropic error: {e}")

    try:
        return data["content"][0]["text"]
    except (KeyError, IndexError) as e:
        raise HTTPException(status_code=502, detail=f"Risposta Anthropic inattesa: {e} | {data}")


# ============================================================
# Backend: pi CLI (fallback)
# ============================================================
def _extract_content_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
            elif isinstance(block, str):
                parts.append(block)
        return "".join(parts)
    return ""


def invoke_pi(messages: list, system_prompt: str | None = None) -> str:
    prompt_parts = []
    for m in messages:
        role = m.get("role", "user")
        content = m.get("content", "")
        if isinstance(content, list):
            content = "\n".join(b.get("text", "") for b in content if isinstance(b, dict))
        prompt_parts.append(f"[{role.upper()}]\n{content}")
    prompt = "\n\n".join(prompt_parts)

    import shutil as _shutil
    pi_path = _shutil.which(PI_BIN) or PI_BIN
    flags = ["--print", "--mode", "json", "--no-session", "--no-tools",
             "--provider", PI_PROVIDER, "--model", PI_MODEL]
    if system_prompt:
        flags += ["--system-prompt", system_prompt]
    flags += ["--", prompt]

    is_windows = os.name == "nt"
    if is_windows:
        ps_args = " ".join("'" + str(a).replace("'", "''") + "'" for a in flags)
        cmd = ["powershell", "-NoProfile", "-NonInteractive", "-Command",
               f"& '{pi_path}' {ps_args}"]
    else:
        cmd = [pi_path] + flags

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=PI_TIMEOUT, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="pi agent timeout")
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail=f"pi binary non trovato: {PI_BIN}")

    if proc.returncode != 0:
        raise HTTPException(status_code=500,
                            detail=f"pi exit {proc.returncode}: {proc.stderr[:500]}")

    raw = proc.stdout.strip()
    if not raw:
        return ""

    deltas: list = []
    final_text: str | None = None
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            evt = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(evt, dict):
            continue
        etype = evt.get("type")
        if etype == "message_update":
            ame = evt.get("assistantMessageEvent") or {}
            if ame.get("type") == "text_delta" and "delta" in ame:
                deltas.append(ame["delta"])
            elif ame.get("type") == "text_end" and "content" in ame:
                final_text = ame["content"]
        elif etype == "message_end":
            msg = evt.get("message") or {}
            if msg.get("role") == "assistant":
                txt = _extract_content_text(msg.get("content"))
                if txt:
                    final_text = txt
        elif etype == "agent_end":
            for msg in evt.get("messages", []):
                if isinstance(msg, dict) and msg.get("role") == "assistant":
                    txt = _extract_content_text(msg.get("content"))
                    if txt:
                        final_text = txt

    if final_text:
        return final_text.strip()
    if deltas:
        return "".join(deltas).strip()
    return raw


# ============================================================
# Dispatcher
# ============================================================
def generate(messages: list) -> str:
    check_rate_limit()

    if BACKEND == "deepseek-api":
        if not DEEPSEEK_API_KEY:
            raise HTTPException(status_code=500, detail="DEEPSEEK_API_KEY non configurata")
        return call_openai_compatible(DEEPSEEK_BASE_URL, DEEPSEEK_API_KEY, DEEPSEEK_MODEL, messages, "DeepSeek")

    if BACKEND == "openai":
        if not OPENAI_API_KEY:
            raise HTTPException(status_code=500, detail="OPENAI_API_KEY non configurata")
        return call_openai_compatible(OPENAI_BASE_URL, OPENAI_API_KEY, OPENAI_MODEL, messages, "OpenAI")

    if BACKEND == "anthropic":
        return call_anthropic(messages)

    if BACKEND == "groq":
        if not GROQ_API_KEY:
            raise HTTPException(status_code=500, detail="GROQ_API_KEY non configurata")
        return call_openai_compatible(GROQ_BASE_URL, GROQ_API_KEY, GROQ_MODEL, messages, "Groq")

    if BACKEND == "openrouter":
        if not OPENROUTER_API_KEY:
            raise HTTPException(status_code=500, detail="OPENROUTER_API_KEY non configurata")
        return call_openai_compatible(OPENROUTER_BASE_URL, OPENROUTER_API_KEY, OPENROUTER_MODEL, messages, "OpenRouter")

    if BACKEND == "mistral":
        if not MISTRAL_API_KEY:
            raise HTTPException(status_code=500, detail="MISTRAL_API_KEY non configurata")
        return call_openai_compatible(MISTRAL_BASE_URL, MISTRAL_API_KEY, MISTRAL_MODEL, messages, "Mistral")

    if BACKEND == "ollama":
        return call_openai_compatible(f"{OLLAMA_HOST}/v1", "", OLLAMA_MODEL, messages, "Ollama")

    if BACKEND == "custom":
        return call_openai_compatible(CUSTOM_BASE_URL, CUSTOM_API_KEY, CUSTOM_MODEL, messages, "Custom-LLM")

    if BACKEND == "pi":
        system_prompt = None
        chat_messages = []
        for m in messages:
            if m.get("role") == "system":
                system_prompt = m.get("content", "")
            else:
                chat_messages.append(m)
        return invoke_pi(chat_messages, system_prompt)

    raise HTTPException(status_code=500, detail=f"Backend sconosciuto: {BACKEND}")


# ============================================================
# Endpoints OpenAI-compatible
# ============================================================
def get_current_model_name() -> str:
    mapping = {
        "deepseek-api": DEEPSEEK_MODEL,
        "openai": OPENAI_MODEL,
        "anthropic": ANTHROPIC_MODEL,
        "groq": GROQ_MODEL,
        "openrouter": OPENROUTER_MODEL,
        "mistral": MISTRAL_MODEL,
        "ollama": OLLAMA_MODEL,
        "custom": CUSTOM_MODEL,
        "pi": PI_MODEL,
    }
    return mapping.get(BACKEND, BACKEND)


@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    try:
        body: dict[str, Any] = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="JSON non valido")

    messages = body.get("messages", [])
    if not messages:
        raise HTTPException(status_code=400, detail="messages mancante")

    model = body.get("model") or get_current_model_name()
    content = generate(messages)

    return JSONResponse({
        "id": f"chatcmpl-{uuid.uuid4().hex[:24]}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [{
            "index": 0,
            "message": {"role": "assistant", "content": content},
            "finish_reason": "stop",
        }],
        "usage": {
            "prompt_tokens": 0,
            "completion_tokens": len(content) // 4,
            "total_tokens": len(content) // 4
        },
    })


@app.get("/v1/models")
async def list_models():
    return {
        "object": "list",
        "data": [{
            "id": get_current_model_name(),
            "object": "model",
            "created": int(time.time()),
            "owned_by": "beeserver"
        }]
    }


@app.get("/health")
async def health():
    current_model = get_current_model_name()
    info = {
        "status": "ok",
        "backend": BACKEND,
        "model": current_model,
        "rate_limit_rpm": RATE_LIMIT_RPM,
    }

    # Verifica raggiungibilità in base al backend attivo
    if BACKEND == "deepseek-api":
        info["api_key_configured"] = bool(DEEPSEEK_API_KEY)
    elif BACKEND == "openai":
        info["api_key_configured"] = bool(OPENAI_API_KEY)
    elif BACKEND == "anthropic":
        info["api_key_configured"] = bool(ANTHROPIC_API_KEY)
    elif BACKEND == "groq":
        info["api_key_configured"] = bool(GROQ_API_KEY)
    elif BACKEND == "openrouter":
        info["api_key_configured"] = bool(OPENROUTER_API_KEY)
    elif BACKEND == "mistral":
        info["api_key_configured"] = bool(MISTRAL_API_KEY)
    elif BACKEND == "ollama":
        try:
            with urllib.request.urlopen(f"{OLLAMA_HOST}/api/tags", timeout=3) as r:
                info["ollama_reachable"] = (r.status == 200)
        except Exception as e:
            info["ollama_reachable"] = False
            info["ollama_error"] = str(e)[:150]

    return info


if __name__ == "__main__":
    print(f"[BeeServer] .env caricato da: {_ENV_FILE or 'NESSUNO (uso variabili di sistema)'}")
    print(f"[BeeServer] LLM Proxy su :{PORT} - backend: {BACKEND}")
    print(f"[BeeServer] Modello selezionato: {get_current_model_name()}")
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="info")
