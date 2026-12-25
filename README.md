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
  <i>Trappola intelligente per scanner automatici, crawler web e agenti AI offensivi (MCP / Prompt Injection detection).</i>
</p>

<p>
  <a href="#-cosè-beeserver">&#x1F3AF; Panoramica</a> &middot;
  <a href="#-architettura">&#x1F3D7;&#xFE0F; Architettura</a> &middot;
  <a href="#-modelli--backend-llm-supportati">&#x1F916; Backend LLM</a> &middot;
  <a href="#-installazione-rapida">&#x1F680; Installazione</a> &middot;
  <a href="#-utilizzo--script">&#x1F6E0;&#xFE0F; Script</a> &middot;
  <a href="#-threat-intelligence--reporting">&#x1F4CA; Threat Intel</a>
</p>

</div>

---

## &#x1F3AF; Cos'è BeeServer?

**BeeServer** è un framework di deception avanzato progettato per ingannare e rallentare sia gli scanner convenzionali (`gobuster`, `ffuf`, `nikto`, `sqlmap`) sia i moderni **agenti AI autonomi**.

<table>
  <tr>
    <td width="50%" valign="top">
      <h4>&#x1F578;&#xFE0F; HTTP Infinite Maze (Porta 8080)</h4>
      Filesystem simulato infinito generato tramite hash deterministico. I bot ricorsivi rimangono bloccati esplorando rami e link infiniti.
    </td>
    <td width="50%" valign="top">
      <h4>&#x1F3AD; Generazione Mimetica LLM</h4>
      Per path articolati (es. <code>/admin/dashboard.php</code>), genera HTML verosimile in tempo reale impersonando un server Apache senza rivelare l'honeypot.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h4>&#x1F916; MCP Honeypot (Porta 8000)</h4>
      Espone finti tool standard <b>MCP</b> (<code>run-as-root</code>, <code>database-query</code>, <code>user-account-manager</code>) per rilevare tentativi di <b>Prompt Injection</b>.
    </td>
    <td width="50%" valign="top">
      <h4>&#x1F4C8; Metriche Prometheus (Porta 2112)</h4>
      Monitoraggio in tempo reale su richieste ricevute, profondità raggiunta nel maze e tool MCP invocati dagli attaccanti.
    </td>
  </tr>
</table>

---

## &#x1F3D7;&#xFE0F; Architettura

```mermaid
flowchart TB
    ATT["Attaccante / Scanner / Agente AI"]

    HTTP["Porta 8080 : HTTP Maze\nDecoy statici (.env, /admin)\nMaze infinito via seed\nPath complessi/dinamici"]
    MCP["Porta 8000 : MCP Honeypot\nDecoy Tools MCP\n(run-as-root, database-query, user-mgmt)"]
    PROM["Porta 2112 : Prometheus\nMetriche in tempo reale"]

    PROXY["Porta 9099 : LLM Proxy (FastAPI)\nRate Limiting & DoS Protection"]

    LLM["Backend LLM Unificato\nDeepSeek • OpenAI • Claude • Groq\nOpenRouter • Mistral • Ollama • Custom"]

    ATT --> HTTP
    ATT --> MCP
    HTTP -- "POST /v1/chat/completions" --> PROXY
    PROXY --> LLM
    HTTP -. "metrics" .-> PROM
    MCP -. "metrics" .-> PROM
```

---

## &#x1F916; Modelli & Backend LLM Supportati

BeeServer include un proxy unificato compatibile OpenAI che permette di alternare qualsiasi provider semplicemente cambiando `LLM_BACKEND` nel file `.env`:

| Backend (`LLM_BACKEND`) | Modelli Consigliati | Tipo | Dove ottenere la chiave |
| --- | --- | --- | --- |
| `deepseek-api` *(default)* | `deepseek-chat`, `deepseek-reasoner` | Cloud (Economico/Veloce) | [platform.deepseek.com](https://platform.deepseek.com/) |
| `openai` | `gpt-4o-mini`, `gpt-4o` | Cloud | [platform.openai.com](https://platform.openai.com/api-keys) |
| `anthropic` | `claude-3-5-haiku-latest`, `claude-3-5-sonnet-latest` | Cloud (Ragionamento avanzato) | [console.anthropic.com](https://console.anthropic.com/) |
| `groq` | `llama-3.1-8b-instant`, `llama-3.3-70b-versatile` | Cloud (Latenza minima) | [console.groq.com](https://console.groq.com/keys) |
| `openrouter` | `meta-llama/llama-3.3-70b-instruct`, qualsiasi modello | Gateway Universale | [openrouter.ai](https://openrouter.ai/keys) |
| `mistral` | `mistral-small-latest`, `codestral-latest` | Cloud | [console.mistral.ai](https://console.mistral.ai/) |
| `ollama` | `phi4`, `llama3.2`, `mistral`, `qwen2.5-coder` | **Locale / 100% Gratuito / Offline** | [ollama.com](https://ollama.com/) |
| `custom` | Qualsiasi modello servito in locale | Locale (LM Studio, vLLM, LocalAI) | Self-hosted |
| `pi` | Modelli supportati da pi agent | CLI Subprocess | `@earendil-works/pi-coding-agent` |

---

## &#x1F511; Configurazione delle API Key

> [!WARNING]
> **Sicurezza prima di tutto:** non committare mai il file `.env` contenente le tue vere API Key su GitHub. Il file `.gitignore` del repository è già preconfigurato per ignorare `.env`, `.env.local` e tutti i log in `logs/`.

1. Clona il repository sul tuo computer.
2. Copia il template delle variabili di ambiente:
   ```powershell
   copy .env.example .env
   ```
3. Apri `.env` e configura il backend desiderato:

**DeepSeek (consigliato per bassi costi)**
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

**Ollama (gratuito, senza API Key)**
```bash
ollama pull phi4
```
```ini
LLM_BACKEND=ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=phi4
```

---

## &#x1F680; Installazione Rapida

**Prerequisiti:** Python `3.10+` e PowerShell (Windows) o Bash (Linux/macOS).

```bash
git clone https://github.com/nicostanzo/beeserver.git
cd beeserver
```

```powershell
pip install -r llm/requirements.txt
.\scripts\diagnose.ps1
```

---

## &#x1F6E0;&#xFE0F; Utilizzo & Script

Tutti gli script operativi si trovano nella cartella `scripts/`:

| Comando | Descrizione |
| --- | --- |
| `.\scripts\start_local.ps1` | **Avvia l'intero sistema** (Proxy LLM su `:9099` + Honeypot su `:8080`, `:8000`, `:2112`) in background. |
| `.\scripts\status_local.ps1` | Controlla lo stato dei processi attivi e verifica la raggiungibilità delle porte. |
| `.\scripts\test_trap.ps1` | Simula un attaccante eseguendo scansione di file sensibili, navigazione nel maze e chiamate MCP. |
| `.\scripts\threat_report.ps1` | Genera a terminale un report dettagliato e colorato degli attacchi rilevati. |
| `.\scripts\stop_local.ps1` | **Arresta tutti i processi** di BeeServer liberando le porte. |

---

## &#x1F6E1;&#xFE0F; Protezione DoS & Denial of Wallet

Uno dei rischi critici degli honeypot basati su LLM è l'asimmetria economica: un bot automatico potrebbe inviare migliaia di richieste forzando il server a invocare API a pagamento.

BeeServer implementa contromisure integrate:
- **Rate Limiting integrato (`LLM_RATE_LIMIT_RPM`)**: configurabile in `.env` (default `60` chiamate/minuto). Se superato, il proxy restituisce HTTP `429` e il server degrada istantaneamente all'algoritmo matematico del maze statico a costo zero.
- **Timeout perimetrale (`LLM_TIMEOUT`)**: blocca chiamate appese evitando la saturazione dei thread.
- **Isolamento thread-safe**: le richieste web verso percorsi statici o maze ordinario **non toccano mai** l'LLM.

---

## &#x1F4CA; Threat Intelligence & Reporting

Tutte le interazioni vengono registrate in file JSONL in `logs/` (automaticamente ignorati da git):

- `logs/attacks.jsonl`: traccia tutte le richieste HTTP e i payload in query string o body.
- `logs/threat_intel.jsonl`: eventi classificati automaticamente (`sql_injection`, `path_traversal`, `command_injection`, `xss`, `ai_agent`, `scanner`).
- `logs/responses.jsonl`: cronologia delle risposte generate (statiche vs maze vs LLM).

```powershell
.\scripts\threat_report.ps1
```

---

## &#x26A0;&#xFE0F; Note di Sicurezza

> [!CAUTION]
> - **Nessun dato reale:** BeeServer non deve mai contenere credenziali aziendali reali. Tutti i token mostrati sono esche fittizie.
> - **Segmentazione di rete:** si raccomanda di posizionare BeeServer in una DMZ o in una VLAN isolata dai dispositivi di lavoro quotidiani.

---

## &#x1F4C4; Licenza

Rilasciato sotto licenza **MIT**. Consulta il file [LICENSE](LICENSE) per i dettagli.

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0d1117,55:161b22,100:f59e0b&height=100&section=footer" width="100%" />
