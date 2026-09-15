# 🐝 BeeServer

<p align="center">
  <b>Adaptive AI-Powered Deception Honeypot & Infinite Maze</b><br>
  <i>Trappola intelligente per scanner automatici, crawler web e agenti AI offensivi (MCP / Prompt Injection detection).</i>
</p>

---

## 📌 Indice
- [Cos'è BeeServer](#-cosè-beeserver)
- [Architettura](#-architettura)
- [Modelli & Backend LLM Supportati](#-modelli--backend-llm-supportati)
- [Configurazione API Key (Zero Leak)](#-configurazione-delle-api-key)
- [Installazione Rapida](#-installazione-rapida)
- [Utilizzo & Script](#-utilizzo--script)
- [Protezione DoS & Denial of Wallet](#-protezione-dos--denial-of-wallet)
- [Threat Intelligence & Reporting](#-threat-intelligence--reporting)
- [Sicurezza & Best Practices](#-sicurezza--best-practices)

---

## 🎯 Cos'è BeeServer?

**BeeServer** è un framework di deception avanzato progettato per ingannare e rallentare sia gli scanner convenzionali (`gobuster`, `ffuf`, `nikto`, `sqlmap`) sia i moderni **agenti AI autonomi**.

Il sistema combina:
1. **HTTP Infinite Maze (Porta 8080)**: un filesystem simulato infinito generato tramite hash deterministico. I bot ricorsivi rimangono bloccati esplorando rami e link infiniti.
2. **Generazione Mimetica LLM**: se un attaccante richiede path articolati (es. `/admin/dashboard.php`), il server interroga un modello di linguaggio per generare codice HTML verosimile in tempo reale, impersonando un server Apache senza rivelare di essere un honeypot.
3. **MCP Honeypot (Porta 8000)**: espone finti tool via protocollo standard **MCP (Model Context Protocol)** (`run-as-root`, `database-query`, `user-account-manager`). Se un agente AI invoca uno di questi tool, il sistema rileva e registra un **tentativo di Prompt Injection riuscito**.
4. **Metriche Prometheus (Porta 2112)**: monitoraggio in tempo reale su richieste, profondità maze e tool invocati.

---

## 🏗️ Architettura

```
                  Attaccante / Scanner / Agente AI
                               │
            ┌──────────────────┴──────────────────┐
            ▼                                     ▼
   [ Porta 8080 : HTTP Maze ]            [ Porta 8000 : MCP Honeypot ]
            │                                     │
   ├── Decoy statici (.env, /admin)               └── Decoy Tools MCP (run-as-root,
   ├── Maze infinito generato via seed                database-query, user-mgmt)
   └── Path complessi/dinamici
            │
            ▼ (HTTP POST /v1/chat/completions)
   [ Porta 9099 : LLM Proxy (FastAPI) ]
            │ (Include Rate Limiting DoS Protection)
            ├── DeepSeek API (deepseek-chat)
            ├── OpenAI (gpt-4o, gpt-4o-mini)
            ├── Anthropic Claude (claude-3-5-haiku, claude-3-5-sonnet)
            ├── Groq (llama-3.1-8b, llama-3.3-70b)
            ├── OpenRouter (qualsiasi modello)
            ├── Mistral AI (mistral-small, codestral)
            ├── Ollama (100% offline: llama3.2, phi4, qwen)
            └── Custom OpenAI-compatible (LM Studio, vLLM, LocalAI)
```

---

## 🤖 Modelli & Backend LLM Supportati

BeeServer include un proxy unificato compatibile OpenAI che permette di alternare qualsiasi provider semplicemente cambiando `LLM_BACKEND` nel file `.env`:

| Backend (`LLM_BACKEND`) | Modelli Consigliati | Tipo | Dove ottenere la chiave |
|---|---|---|---|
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

## 🔑 Configurazione delle API Key

> [!WARNING]
> **Sicurezza prima di tutto**: non committare mai il file `.env` contenente le tue vere API Key su GitHub. Il file `.gitignore` del repository è già preconfigurato per ignorare `.env`, `.env.local` e tutti i log in `logs/`.

### Come impostare le chiavi:

1. Clona il repository sul tuo computer.
2. Copia il template delle variabili di ambiente:
   ```powershell
   copy .env.example .env
   ```
3. Apri `.env` con il tuo editor preferito e configura il backend desiderato.

#### Esempio: Utilizzo con DeepSeek (Consigliato per bassi costi)
```ini
LLM_BACKEND=deepseek-api
DEEPSEEK_API_KEY=sk-your-actual-api-key-here
DEEPSEEK_MODEL=deepseek-chat
```

#### Esempio: Utilizzo con OpenAI
```ini
LLM_BACKEND=openai
OPENAI_API_KEY=sk-proj-your-actual-openai-key
OPENAI_MODEL=gpt-4o-mini
```

#### Esempio: Utilizzo con Anthropic Claude
```ini
LLM_BACKEND=anthropic
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key
ANTHROPIC_MODEL=claude-3-5-haiku-latest
```

#### Esempio: Utilizzo con Ollama (Gratuito, senza API Key)
Se vuoi eseguire BeeServer a costo zero e senza account cloud:
1. Installa Ollama da [ollama.com](https://ollama.com/).
2. Scarica un modello leggero:
   ```bash
   ollama pull phi4
   ```
3. Nel tuo `.env` imposta:
   ```ini
   LLM_BACKEND=ollama
   OLLAMA_HOST=http://localhost:11434
   OLLAMA_MODEL=phi4
   ```

---

## 🚀 Installazione Rapida

### Prerequisiti
- **Python 3.10+** installato
- **PowerShell** (Windows) o Bash (Linux/macOS)

### 1. Clona il repository
```bash
git clone https://github.com/<tuo-utente>/BeeServer.git
cd BeeServer
```

### 2. Installa le dipendenze Python
```powershell
pip install -r llm/requirements.txt
```

### 3. Esegui la diagnostica iniziale
Verifica che tutte le porte e l'ambiente siano pronti:
```powershell
.\scripts\diagnose.ps1
```

---

## 🛠️ Utilizzo & Script

Tutti gli script operativi si trovano nella cartella `scripts/`:

| Comando | Descrizione |
|---|---|
| `.\scripts\start_local.ps1` | **Avvia l'intero sistema** (Proxy LLM su `:9099` + Honeypot su `:8080`, `:8000`, `:2112`) in background. |
| `.\scripts\status_local.ps1` | Controlla lo stato dei processi attivi e verifica la raggiungibilità delle porte. |
| `.\scripts\test_trap.ps1` | Simula un attaccante eseguendo scansione di file sensibili, navigazione nel maze e chiamate MCP. |
| `.\scripts\threat_report.ps1` | Genera a terminale un report dettagliato e colorato degli attacchi rilevati. |
| `.\scripts\stop_local.ps1` | **Arresta tutti i processi** di BeeServer liberando le porte. |

---

## 🛡️ Protezione DoS & Denial of Wallet

Uno dei rischi critici degli honeypot basati su LLM è l'asimmetria economica: un bot automatico potrebbe inviare migliaia di richieste forzando il server a invocare API a pagamento.

BeeServer implementa contromisure integrate:
- **Rate Limiting integrato (`LLM_RATE_LIMIT_RPM`)**: configurabile in `.env` (default 60 chiamate/minuto). Se superato, il proxy restituisce HTTP 429 e il server degrada istantaneamente all'algoritmo matematico del maze statico a costo zero.
- **Timeout perimetrale (`LLM_TIMEOUT`)**: blocca chiamate appese evitando la saturazione dei thread.
- **Isolamento thread-safe**: le richieste web verso percorsi statici o maze ordinario **non toccano mai** l'LLM.

---

## 📊 Threat Intelligence & Reporting

Tutte le interazioni vengono registrate in file JSONL in `logs/` (automaticamente ignorati da git):
- `logs/attacks.jsonl`: traccia tutte le richieste HTTP e i payload in query string o body.
- `logs/threat_intel.jsonl`: eventi classificati automaticamente per categoria (`sql_injection`, `path_traversal`, `command_injection`, `xss`, `ai_agent`, `scanner`).
- `logs/responses.jsonl`: cronologia delle risposte generate (statiche vs maze vs LLM).

Per visualizzare il report analitico in tempo reale:
```powershell
.\scripts\threat_report.ps1
```

---

## ⚠️ Note di Sicurezza
- **Nessun dato reale**: BeeServer non deve mai contenere credenziali aziendali reali. Tutti i token mostrati sono esche fittizie.
- **Segmentazione di Rete**: Si raccomanda di posizionare BeeServer in una DMZ o in una VLAN isolata dai dispositivi di lavoro quotidiani.

---

## 📄 Licenza
Rilasciato sotto licenza MIT. Consulta il file `LICENSE` per i dettagli.
