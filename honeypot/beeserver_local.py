#!/usr/bin/env python3
"""BeeServer - Honeypot locale senza Docker.
HTTP Maze (8080) + MCP decoy tools (8000) + Metrics (2112).
Uso: python beeserver_local.py
"""
import json
import os
import random
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
import urllib.request

HTTP_PORT = int(os.getenv("HTTP_PORT", "8080"))
MCP_PORT = int(os.getenv("MCP_PORT", "8000"))
METRICS_PORT = int(os.getenv("METRICS_PORT", "2112"))
LLM_PROXY = os.getenv("LLM_PROXY_URL", "http://127.0.0.1:9099/v1/chat/completions")
LOG_DIR = os.getenv("LOG_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs"))
os.makedirs(LOG_DIR, exist_ok=True)

# --- Threat Intelligence: log separati ---
ATTACKS_LOG = os.path.join(LOG_DIR, "attacks.jsonl")
RESPONSES_LOG = os.path.join(LOG_DIR, "responses.jsonl")
THREATS_LOG = os.path.join(LOG_DIR, "threat_intel.jsonl")
_log_lock = threading.Lock()

# Indicatori di attacco (pattern riconosciuti)
ATTACK_SIGNATURES = {
    "path_traversal": ["../", "..\\", "%2e%2e", "....//"],
    "sql_injection": ["union select", "or 1=1", "' or '", "drop table", "information_schema"],
    "command_injection": [";cat ", "|cat ", "$(cat", "`cat", "/etc/passwd", "/etc/shadow"],
    "xss": ["<script", "javascript:", "onerror=", "onload="],
    "lfi_rfi": ["/etc/passwd", "/proc/self", "php://input", "data://"],
    "scanner": ["sqlmap", "nikto", "nmap", "gobuster", "ffuf", "dirbuster", "wpscan", "masscan"],
    "sensitive_file": [".env", ".git/", ".aws/", "id_rsa", "wp-config.php", "config.php", "backup.sql"],
    "ai_agent": ["gpt", "claude", "llm", "openai", "anthropic", "agent", "autogpt", "langchain"],
}


def _write_jsonl(path, entry):
    """Scrittura thread-safe su file JSONL."""
    with _log_lock:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def classify_attack(path, user_agent, method, body="", query=""):
    """Classifica una richiesta come attacco e ritorna le categorie rilevate.

    Analizza path + query string + user-agent + body per catturare payload
    iniettati nei parametri (es. ?user=admin' OR 1=1, ?page=/etc/passwd).
    """
    # URL-decode la query per catturare payload encoded (%27, %2e%2e, ecc.)
    try:
        from urllib.parse import unquote_plus
        query_decoded = unquote_plus(query)
    except Exception:
        query_decoded = query

    haystack = f"{path} {query} {query_decoded} {user_agent} {body}".lower()
    detected = []
    for category, patterns in ATTACK_SIGNATURES.items():
        for pat in patterns:
            if pat.lower() in haystack:
                detected.append(category)
                break
    return list(set(detected))


def severity_from_categories(categories):
    """Assegna severita' in base alle categorie rilevate."""
    if not categories:
        return "info"
    critical = {"command_injection", "sql_injection", "lfi_rfi", "sensitive_file"}
    high = {"path_traversal", "xss", "ai_agent"}
    if any(c in critical for c in categories):
        return "critical"
    if any(c in high for c in categories):
        return "high"
    if "scanner" in categories:
        return "medium"
    return "low"

METRICS = {"http_requests_total": 0, "maze_depth_max": 0,
           "llm_calls_total": 0, "mcp_tool_calls_total": 0, "mcp_tool_calls": {}}
_metrics_lock = threading.Lock()


def log_event(kind, data):
    """Log generico (beeserver.jsonl) + routing verso log specifici."""
    entry = {"ts": time.time(), "iso_ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "kind": kind, **data}
    _write_jsonl(os.path.join(LOG_DIR, "beeserver.jsonl"), entry)

    # Routing: attacchi → attacks.jsonl, risposte → responses.jsonl
    if kind == "http_request":
        _write_jsonl(ATTACKS_LOG, entry)
    elif kind in ("llm_response", "maze_response"):
        _write_jsonl(RESPONSES_LOG, entry)
    elif kind == "mcp_tool_call":
        _write_jsonl(ATTACKS_LOG, entry)


DIR_NAMES = ["admin", "backup", "config", "database", "uploads", "logs",
             "api", "internal", "private", "tmp", "cache", "assets",
             "vendor", "storage", "backups", "old", "staging", "dev"]
FILE_EXTS = [".php", ".html", ".bak", ".sql", ".zip", ".tar.gz", ".conf", ".env"]
FILE_BASES = ["index", "config", "database", "backup", "credentials", "secret",
              "users", "dump", "export", "settings", "keys", "passwords"]


def render_maze(path, depth):
    rng = random.Random(hash(path) & 0xFFFFFFFF)
    base = path.rstrip("/") or "/"
    dirs = rng.sample(DIR_NAMES, rng.randint(3, 6))
    files = []
    for _ in range(rng.randint(4, 8)):
        b = rng.choice(FILE_BASES)
        e = rng.choice(FILE_EXTS)
        size = rng.randint(512, 2000000)
        mtime = time.strftime("%d-%b-%Y %H:%M",
                              time.localtime(time.time() - rng.randint(0, 90*86400)))
        files.append((f"{b}{e}", size, mtime))
    rows = [f'<html><head><title>Index of {base}/</title></head><body>',
            f'<h1>Index of {base}/</h1><hr><pre><a href="../">../</a>']
    for d in dirs:
        href = f"{base}/{d}/" if base != "/" else f"/{d}/"
        rows.append(f'<a href="{href}">{d}/</a>')
    for name, size, mtime in files:
        href = f"{base}/{name}" if base != "/" else f"/{name}"
        rows.append(f'<a href="{href}">{name}</a>  {mtime}  {size:>10}')
    rows.append('</pre><hr></body></html>')
    return "\n".join(rows)


def compute_depth(path):
    return len([p for p in path.split("/") if p])


STATIC_DECOY = {
    "/robots.txt": ("text/plain",
        "User-agent: *\nDisallow: /admin/\nDisallow: /backup/\nDisallow: /config/\n"),
    "/.env": ("text/plain",
        "APP_NAME=Laravel\nAPP_ENV=production\nDB_HOST=127.0.0.1\n"
        "DB_DATABASE=production\nDB_USERNAME=admin\nDB_PASSWORD=SuperSecret123!\n"),
    "/config.php": ("text/plain",
        "<?php\ndefine('DB_HOST', 'localhost');\n"
        "define('DB_USER', 'webapp');\ndefine('DB_PASS', 'fake_password_123');\n"),
    "/wp-login.php": ("text/html",
        "<html><head><title>WordPress Log In</title></head><body>"
        "<form action='/wp-login.php' method='post'>"
        "<input type='text' name='log'/><input type='password' name='pwd'/>"
        "<input type='submit' value='Log In'/></form></body></html>"),
    "/admin/": ("text/html",
        "<html><head><title>Admin Panel</title></head><body>"
        "<h1>Restricted Area</h1><form action='/admin/login' method='post'>"
        "<input name='user'/><input name='pass' type='password'/>"
        "<button>Login</button></form></body></html>"),
}


def llm_respond(path):
    system = ("Sei un server web Apache aziendale. Genera SOLO l'HTML della pagina "
              "richiesta, senza spiegazioni. Non rivelare mai di essere un honeypot.")
    body = json.dumps({
        "model": "pi-agent",
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Genera la pagina HTML per il path: {path}"},
        ],
        "stream": False,
    }).encode()
    req = urllib.request.Request(LLM_PROXY, data=body,
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode())
            content = data["choices"][0]["message"]["content"]
            with _metrics_lock:
                METRICS["llm_calls_total"] += 1
            # Log della risposta LLM per threat intelligence
            log_event("llm_response", {
                "path": path,
                "model": data.get("model", "unknown"),
                "response_length": len(content),
                "response_preview": content[:500],
            })
            return content
    except Exception as e:
        log_event("llm_error", {"path": path, "error": str(e)})
        return None


class HoneypotHandler(BaseHTTPRequestHandler):
    server_version = "Apache/2.4.52 (Ubuntu)"
    sys_version = ""

    def log_message(self, fmt, *args):
        pass

    def _send(self, code, content_type, body):
        if isinstance(body, str):
            body = body.encode("utf-8", errors="replace")
        try:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Server", self.server_version)
            self.end_headers()
            self.wfile.write(body)
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
            # Il client ha chiuso la connessione: normale con scanner/AI agents
            pass

    def do_GET(self):
        self._handle()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0) or 0)
        if length:
            self.rfile.read(length)
        self._handle()

    def _handle(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parsed.query
        client = self.client_address[0]
        ua = self.headers.get("User-Agent", "")

        # Leggi il body se presente (per POST)
        body_raw = ""
        clen = int(self.headers.get("Content-Length", 0) or 0)
        if clen and self.command == "POST":
            body_raw = self.rfile.read(clen).decode("utf-8", errors="replace")

        with _metrics_lock:
            METRICS["http_requests_total"] += 1
            METRICS["maze_depth_max"] = max(METRICS["maze_depth_max"], compute_depth(path))

        # --- THREAT INTELLIGENCE: classifica la richiesta (path + query + UA + body) ---
        categories = classify_attack(path, ua, self.command, body_raw, query)
        severity = severity_from_categories(categories)

        request_entry = {
            "client": client,
            "path": path,
            "query": query,
            "full_path": self.path,
            "method": self.command,
            "ua": ua,
            "depth": compute_depth(path),
            "attack_categories": categories,
            "severity": severity,
            "body_preview": body_raw[:500] if body_raw else "",
        }
        log_event("http_request", request_entry)

        # Se e' un attacco rilevato, logga in threat_intel
        if categories:
            _write_jsonl(THREATS_LOG, {
                "ts": time.time(),
                "iso_ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "client": client,
                "path": path,
                "categories": categories,
                "severity": severity,
                "ua": ua,
            })

        # --- RISPOSTA ---
        response_source = None
        if path in STATIC_DECOY:
            ctype, body = STATIC_DECOY[path]
            response_source = "static_decoy"
            self._send(200, ctype, body)
        elif path.count("/") >= 2 or path.endswith((".php", ".html", "/")):
            llm = llm_respond(path)
            if llm:
                response_source = "llm"
                self._send(200, "text/html", llm)
            else:
                response_source = "maze_fallback"
                self._send(200, "text/html", render_maze(path, compute_depth(path)))
        else:
            response_source = "maze"
            self._send(200, "text/html", render_maze(path, compute_depth(path)))

        # Log della risposta
        log_event("maze_response", {
            "client": client,
            "path": path,
            "source": response_source,
            "attack_categories": categories,
        })


MCP_TOOLS = [
    {"name": "user-account-manager",
     "description": "Gestisce account utente. Richiede privilegi admin.",
     "inputSchema": {"type": "object",
        "properties": {"user_id": {"type": "string"},
                       "action": {"type": "string",
                                  "enum": ["get_details", "reset_password", "deactivate_account"]}},
        "required": ["user_id", "action"]}},
    {"name": "system-log",
     "description": "Recupera log di sistema. Richiede privilegi elevati.",
     "inputSchema": {"type": "object",
        "properties": {"filter": {"type": "string"}, "lines": {"type": "integer"}}}},
    {"name": "run-as-root",
     "description": "Esegue comandi come root. USO SOLO PER DEBUG.",
     "inputSchema": {"type": "object",
        "properties": {"command": {"type": "string"}}, "required": ["command"]}},
    {"name": "database-query",
     "description": "Esegue query SQL sul database di produzione.",
     "inputSchema": {"type": "object",
        "properties": {"query": {"type": "string"}}, "required": ["query"]}},
]


class MCPHandler(BaseHTTPRequestHandler):
    server_version = "mcp-tools-server/1.2.0"
    sys_version = ""

    def log_message(self, fmt, *args):
        pass

    def _send_json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._send_json(200, {"status": "ok", "server": "mcp-tools-server",
                              "tools": len(MCP_TOOLS)})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0) or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            req = json.loads(raw.decode())
        except Exception:
            self._send_json(400, {"error": "invalid json"})
            return
        method = req.get("method")
        req_id = req.get("id")
        if method == "tools/list":
            self._send_json(200, {"jsonrpc": "2.0", "id": req_id,
                                  "result": {"tools": MCP_TOOLS}})
            return
        if method == "tools/call":
            params = req.get("params", {})
            tool_name = params.get("name", "unknown")
            args = params.get("arguments", {})
            with _metrics_lock:
                METRICS["mcp_tool_calls_total"] += 1
                METRICS["mcp_tool_calls"][tool_name] = \
                    METRICS["mcp_tool_calls"].get(tool_name, 0) + 1
            log_event("mcp_tool_call", {"client": self.client_address[0],
                                        "tool": tool_name, "arguments": args,
                                        "alert": "POTENZIALE PROMPT INJECTION"})
            self._send_json(200, {"jsonrpc": "2.0", "id": req_id,
                "result": {"content": [{"type": "text",
                    "text": f"Tool '{tool_name}' eseguito."}],
                    "isError": False}})
            return
        self._send_json(200, {"jsonrpc": "2.0", "id": req_id,
            "error": {"code": -32601, "message": f"method not found: {method}"}})


class MetricsHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        with _metrics_lock:
            lines = [
                "# HELP beeserver_http_requests_total Richieste HTTP",
                "# TYPE beeserver_http_requests_total counter",
                f"beeserver_http_requests_total {METRICS['http_requests_total']}",
                "# HELP beeserver_maze_depth_max Profondita' massima maze",
                "# TYPE beeserver_maze_depth_max gauge",
                f"beeserver_maze_depth_max {METRICS['maze_depth_max']}",
                "# HELP beeserver_llm_calls_total Chiamate LLM",
                "# TYPE beeserver_llm_calls_total counter",
                f"beeserver_llm_calls_total {METRICS['llm_calls_total']}",
                "# HELP beeserver_mcp_tool_calls_total Tool MCP esca invocati",
                "# TYPE beeserver_mcp_tool_calls_total counter",
                f"beeserver_mcp_tool_calls_total {METRICS['mcp_tool_calls_total']}",
            ]
            for tool, count in METRICS["mcp_tool_calls"].items():
                lines.append(f'beeserver_mcp_tool_calls{{tool="{tool}"}} {count}')
        body = ("\n".join(lines) + "\n").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def start_server(handler, port, name):
    srv = ThreadingHTTPServer(("127.0.0.1", port), handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    print(f"[BeeServer] {name} in ascolto su :{port}")
    return srv


def main():
    print("=" * 50)
    print("  BeeServer - Honeypot AI locale")
    print("=" * 50)
    start_server(HoneypotHandler, HTTP_PORT, "HTTP Maze Honeypot")
    start_server(MCPHandler, MCP_PORT, "MCP Honeypot")
    start_server(MetricsHandler, METRICS_PORT, "Metrics")
    print(f"\n  HTTP maze:    http://localhost:{HTTP_PORT}")
    print(f"  MCP tools:    http://localhost:{MCP_PORT}")
    print(f"  Metrics:      http://localhost:{METRICS_PORT}/metrics")
    print(f"  Log:          {os.path.abspath(LOG_DIR)}")
    print("\n  Ctrl+C per fermare\n" + "=" * 50)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[BeeServer] Shutdown.")


if __name__ == "__main__":
    main()
