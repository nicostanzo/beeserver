<div align="center">

<!-- Header Banner -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0d1117,55:161b22,100:f59e0b&height=190&section=header&text=BeeServer&fontSize=64&fontColor=e6edf3&animation=fadeIn&fontAlignY=38&desc=Adaptive%20AI-Powered%20Deception%20Honeypot%20%E2%80%A2%20Infinite%20Maze&descAlignY=62&descSize=18" width="100%" />

<!-- Row 1: Core Repo Badges -->
<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/LICENSE-MIT-4c1?style=for-the-badge&logo=opensourceinitiative&logoColor=white&labelColor=555555" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/PYTHON-3.10+-0088cc?style=for-the-badge&logo=python&logoColor=white&labelColor=555555" alt="Python" />
  <img src="https://img.shields.io/badge/PROXY-FASTAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white&labelColor=555555" alt="FastAPI" />
  <img src="https://img.shields.io/badge/METRICS-PROMETHEUS-E6522C?style=for-the-badge&logo=prometheus&logoColor=white&labelColor=555555" alt="Prometheus" />
  <img src="https://img.shields.io/badge/PROTOCOL-MCP-5a2d82?style=for-the-badge&labelColor=555555" alt="MCP" />
</p>

<!-- Row 2: Activity & Community Badges -->
<p>
  <a href="https://github.com/nicostanzo/beeserver/commits/main"><img src="https://img.shields.io/github/commit-activity/m/nicostanzo/beeserver?style=for-the-badge&label=COMMIT&color=0088cc&logo=github&logoColor=white&labelColor=555555" alt="Commit Activity" /></a>
  <a href="https://github.com/nicostanzo/beeserver/pulls"><img src="https://img.shields.io/badge/PRS-WELCOME-4c1?style=for-the-badge&logo=github&logoColor=white&labelColor=555555" alt="PRs Welcome" /></a>
  <img src="https://img.shields.io/badge/DEFENSE-ANTI--DOS-fe7d37?style=for-the-badge&logo=shield&logoColor=white&labelColor=555555" alt="Anti-DoS" />
</p>

<!-- Row 3: Supported LLM Backends -->
<p>
  <img src="https://img.shields.io/badge/DeepSeek-4D6BFE?style=flat" alt="DeepSeek" />
  <img src="https://img.shields.io/badge/OpenAI-10A37F?style=flat&logo=openai&logoColor=white" alt="OpenAI" />
  <img src="https://img.shields.io/badge/Claude-D97757?style=flat&logo=anthropic&logoColor=white" alt="Claude" />
  <img src="https://img.shields.io/badge/Groq-F55036?style=flat" alt="Groq" />
  <img src="https://img.shields.io/badge/OpenRouter-6467F2?style=flat" alt="OpenRouter" />
  <img src="https://img.shields.io/badge/Mistral-FF7000?style=flat&logo=mistralai&logoColor=white" alt="Mistral" />
  <img src="https://img.shields.io/badge/Ollama-1F2937?style=flat&logo=ollama&logoColor=white" alt="Ollama" />
  <img src="https://img.shields.io/badge/Custom%20OpenAI-00B894?style=flat" alt="Custom OpenAI" />
</p>

<br/>

<p>
  &#x1F41D; <b>Adaptive AI-Powered Deception Honeypot &amp; Infinite Maze.</b><br/>
  <i>An intelligent trap for automated scanners, web crawlers, and offensive AI agents (MCP / Prompt Injection detection).</i>
</p>

<p>
  <a href="#-what-is-beeserver">&#x1F3AF; Overview</a> &middot;
  <a href="#-architecture">&#x1F3D7;&#xFE0F; Architecture</a> &middot;
  <a href="#-supported-llm-backends">&#x1F916; LLM Backends</a> &middot;
  <a href="#-quick-start">&#x1F680; Quick Start</a> &middot;
  <a href="#-usage--scripts">&#x1F6E0;&#xFE0F; Scripts</a> &middot;
  <a href="#-threat-intelligence--reporting">&#x1F4CA; Threat Intel</a>
</p>

</div>

---

## &#x1F3AF; What is BeeServer?

**BeeServer** is an advanced deception framework designed to mislead and slow down both traditional scanners (`gobuster`, `ffuf`, `nikto`, `sqlmap`) and modern **autonomous AI agents**.

<table>
  <tr>
    <td width="50%" valign="top">
      <h4>&#x1F578;&#xFE0F; HTTP Infinite Maze (Port 8080)</h4>
      A deterministic hash-generated infinite filesystem. Recursive bots get trapped exploring endless branches and links.
    </td>
    <td width="50%" valign="top">
      <h4>&#x1F3AD; Mimetic LLM Generation</h4>
      For complex paths (e.g. <code>/admin/dashboard.php</code>), generates realistic HTML on the fly impersonating an Apache server without exposing the honeypot.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h4>&#x1F916; MCP Honeypot (Port 8000)</h4>
      Exposes fake standard <b>MCP</b> tools (<code>run-as-root</code>, <code>database-query</code>, <code>user-account-manager</code>) to detect and log <b>Prompt Injection</b> attempts.
    </td>
    <td width="50%" valign="top">
      <h4>&#x1F4C8; Prometheus Metrics (Port 2112)</h4>
      Real-time monitoring for incoming requests, maze depth reached, and MCP tools invoked by attackers.
    </td>
  </tr>
</table>

---

## &#x1F3D7;&#xFE0F; Architecture

```mermaid
flowchart TB
    ATT["Attacker / Scanner / AI Agent"]

    HTTP["Port 8080 : HTTP Maze\nStatic decoys (.env, /admin)\nSeed-based infinite maze\nComplex dynamic paths"]
    MCP["Port 8000 : MCP Honeypot\nDecoy MCP Tools\n(run-as-root, database-query, user-mgmt)"]
    PROM["Port 2112 : Prometheus\nReal-time metrics"]

    PROXY["Port 9099 : LLM Proxy (FastAPI)\nRate Limiting & DoS Protection"]

    LLM["Unified LLM Backends\nDeepSeek • OpenAI • Claude • Groq\nOpenRouter • Mistral • Ollama • Custom"]

    ATT --> HTTP
    ATT --> MCP
    HTTP -- "POST /v1/chat/completions" --> PROXY
    PROXY --> LLM
    HTTP -. "metrics" .-> PROM
    MCP -. "metrics" .-> PROM
```

---

## &#x1F916; Supported LLM Backends

BeeServer includes a unified OpenAI-compatible proxy that lets you swap any provider simply by changing `LLM_BACKEND` in `.env`:

| Backend (`LLM_BACKEND`) | Recommended Models | Type | API Key Source |
| --- | --- | --- | --- |
| `deepseek-api` *(default)* | `deepseek-chat`, `deepseek-reasoner` | Cloud (Fast / Low cost) | [platform.deepseek.com](https://platform.deepseek.com/) |
| `openai` | `gpt-4o-mini`, `gpt-4o` | Cloud | [platform.openai.com](https://platform.openai.com/api-keys) |
| `anthropic` | `claude-3-5-haiku-latest`, `claude-3-5-sonnet-latest` | Cloud (Advanced reasoning) | [console.anthropic.com](https://console.anthropic.com/) |
| `groq` | `llama-3.1-8b-instant`, `llama-3.3-70b-versatile` | Cloud (Ultra-low latency) | [console.groq.com](https://console.groq.com/keys) |
| `openrouter` | `meta-llama/llama-3.3-70b-instruct`, any model | Universal Gateway | [openrouter.ai](https://openrouter.ai/keys) |
| `mistral` | `mistral-small-latest`, `codestral-latest` | Cloud | [console.mistral.ai](https://console.mistral.ai/) |
| `ollama` | `phi4`, `llama3.2`, `mistral`, `qwen2.5-coder` | **Local / Free / Offline** | [ollama.com](https://ollama.com/) |
| `custom` | Any locally served model | Local (LM Studio, vLLM, LocalAI) | Self-hosted |
| `pi` | Models supported by pi agent | CLI Subprocess | `@earendil-works/pi-coding-agent` |

---

## &#x1F511; API Key Configuration

> [!WARNING]
> **Security first:** never commit a `.env` file containing real API keys to GitHub. `.gitignore` is already configured to ignore `.env`, `.env.local`, and all files inside `logs/`.

1. Clone the repository.
2. Copy the environment variable template:
   ```powershell
   copy .env.example .env
   ```
3. Open `.env` and configure your preferred backend:

**DeepSeek (recommended for low cost)**
```ini
LLM_BACKEND=deepseek-api
DEEPSEEK_API_KEY=sk-your-actual-api-key-here
DEEPSEEK_MODEL=deepseek-chat
```

**OpenAI**
```ini
LLM_BACKEND=openai
OPENAI_API_KEY=sk-proj-your-actual-openai-key
OPENAI_MODEL=gpt-4o-mini
```

**Anthropic Claude**
```ini
LLM_BACKEND=anthropic
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key
ANTHROPIC_MODEL=claude-3-5-haiku-latest
```

**Ollama (free, offline, no API key)**
```bash
ollama pull phi4
```
```ini
LLM_BACKEND=ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=phi4
```

---

## &#x1F680; Quick Start

**Requirements:** Python `3.10+` and PowerShell (Windows) or Bash (Linux/macOS).

```bash
git clone https://github.com/nicostanzo/beeserver.git
cd beeserver
```

```powershell
pip install -r llm/requirements.txt
.\scripts\diagnose.ps1
```

---

## &#x1F6E0;&#xFE0F; Usage & Scripts

All operational scripts live in `scripts/`:

| Command | Description |
| --- | --- |
| `.\scripts\start_local.ps1` | **Starts the full stack** (LLM Proxy on `:9099` + Honeypot on `:8080`, `:8000`, `:2112`) in the background. |
| `.\scripts\status_local.ps1` | Checks running processes and verifies port reachability. |
| `.\scripts\test_trap.ps1` | Simulates an attacker probing sensitive files, crawling the maze, and calling MCP tools. |
| `.\scripts\threat_report.ps1` | Prints a detailed, colorized report of detected attacks. |
| `.\scripts\stop_local.ps1` | **Stops all BeeServer processes** and frees every port. |

---

## &#x1F6E1;&#xFE0F; DoS & Denial-of-Wallet Protection

A critical risk with LLM-backed honeypots is economic asymmetry: an automated bot could flood the server with requests and rack up API bills.

BeeServer ships with built-in countermeasures:
- **Built-in Rate Limiting (`LLM_RATE_LIMIT_RPM`)**: configurable in `.env` (default `60` calls/minute). Once exceeded, the proxy returns HTTP `429` and the server falls back instantly to the zero-cost deterministic maze generator.
- **Perimeter Timeout (`LLM_TIMEOUT`)**: prevents hung upstream calls from exhausting threads.
- **Thread-safe Isolation**: requests for static decoys or regular maze pages **never touch** the LLM.

---

## &#x1F4CA; Threat Intelligence & Reporting

All interactions are recorded as JSONL files inside `logs/` (git-ignored):

- `logs/attacks.jsonl`: logs every HTTP request and query/body payload.
- `logs/threat_intel.jsonl`: automatically classified events (`sql_injection`, `path_traversal`, `command_injection`, `xss`, `ai_agent`, `scanner`).
- `logs/responses.jsonl`: history of generated responses (static vs maze vs LLM).

```powershell
.\scripts\threat_report.ps1
```

---

## &#x26A0;&#xFE0F; Security Notes

> [!CAUTION]
> - **No real data:** never put real company credentials inside BeeServer. All exposed tokens are synthetic decoys.
> - **Network segmentation:** deploy BeeServer inside a DMZ or isolated VLAN separated from daily-use machines.

---

## &#x1F4C4; License

Released under the **MIT** License. See [LICENSE](LICENSE) for details.

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0d1117,55:161b22,100:f59e0b&height=100&section=footer" width="100%" />
