#!/usr/bin/env python3
"""atalhos — o "stream deck" da CyberCYDeck: a placa mostra os botões, este programa executa no computador.

Roda no Mac, Windows e Linux só com Python 3.8+ (no Windows: py host\atalhos.py; para teclas e mídia, py -m pip install pynput). Os botões ficam num arquivo JSON
(atalhos.json) que você — ou o seu agente de IA — edita; o programa relê o arquivo sozinho.

  python3 atalhos.py                 # usa ./atalhos.json (cria um de exemplo na primeira vez)
  python3 atalhos.py --arquivo ~/meus-atalhos.json --porta 8787
  python3 atalhos.py --testar spotify   # executa um botão daqui mesmo, sem a placa

Na primeira vez ele cria um token e mostra na tela: copie para o portal da placa (Atalhos › token),
junto com o endereço http://<ip-deste-computador>:8787. Só a rede local deve alcançar essa porta.

Tipos de ação (campo "acao" de cada botão) — veja docs/atalhos.md:
  abrir    {"tipo": "abrir", "app": "Spotify"}                      abre um aplicativo
  url      {"tipo": "url", "url": "https://..."}                    abre no navegador
  comando  {"tipo": "comando", "cmd": "say oi"}                     roda um comando do terminal
  teclas   {"tipo": "teclas", "teclas": "cmd+shift+4"}              aperta um atalho de teclado (Mac; outros: pip install pynput)
  midia    {"tipo": "midia", "acao": "tocar"}                       tocar/pausar, proxima, anterior (Spotify no Mac; teclas de mídia nos outros)
  obs      {"tipo": "obs", "acao": "gravar"}                        gravar, transmitir, cena (+ "cena"), mudo (+ "fonte"); OBS 28+ com WebSocket ligado
  webhook  {"tipo": "webhook", "url": "https://.../webhook/x"}      chama um webhook (n8n, Home Assistant...) com POST
"""
import argparse, base64, hashlib, hmac, json, os, platform, secrets, shlex, socket, struct, subprocess, sys, threading
import urllib.parse, urllib.request, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SISTEMA = platform.system()          # Darwin, Windows, Linux
AQUI = Path(__file__).resolve().parent
CONFIG_DIR = Path.home() / ".config" / "cybercydeck"
CORES = {"verde", "laranja", "azul", "roxo", "vermelho", "amarelo", "cinza", "rosa"}

EXEMPLO_WIN = {
    "obs": {"host": "127.0.0.1", "porta": 4455, "senha": ""},
    "botoes": [
        {"id": "spotify", "nome": "Spotify", "cor": "verde", "acao": {"tipo": "abrir", "app": "spotify:"}},
        {"id": "play", "nome": "Tocar/pausar", "cor": "verde", "acao": {"tipo": "midia", "acao": "tocar"}},
        {"id": "proxima", "nome": "Próxima", "cor": "verde", "acao": {"tipo": "midia", "acao": "proxima"}},
        {"id": "obs", "nome": "OBS", "cor": "roxo", "acao": {"tipo": "abrir", "app": "%ProgramFiles%\\obs-studio\\bin\\64bit\\obs64.exe"}},
        {"id": "gravar", "nome": "Gravar", "cor": "vermelho", "acao": {"tipo": "obs", "acao": "gravar"}},
        {"id": "cena-cam", "nome": "Câmera", "cor": "roxo", "acao": {"tipo": "obs", "acao": "cena", "cena": "Câmera"}},
        {"id": "mudo", "nome": "Microfone", "cor": "laranja", "acao": {"tipo": "obs", "acao": "mudo", "fonte": "Mic/Aux"}},
        {"id": "github", "nome": "GitHub", "cor": "cinza", "acao": {"tipo": "url", "url": "https://github.com"}},
        {"id": "print", "nome": "Recorte", "cor": "azul", "acao": {"tipo": "teclas", "teclas": "win+shift+s"}},
    ],
}

EXEMPLO = {
    "obs": {"host": "127.0.0.1", "porta": 4455, "senha": ""},
    "botoes": [
        {"id": "spotify", "nome": "Spotify", "cor": "verde", "acao": {"tipo": "abrir", "app": "Spotify"}},
        {"id": "play", "nome": "Tocar/pausar", "cor": "verde", "acao": {"tipo": "midia", "acao": "tocar"}},
        {"id": "proxima", "nome": "Próxima", "cor": "verde", "acao": {"tipo": "midia", "acao": "proxima"}},
        {"id": "obs", "nome": "OBS", "cor": "roxo", "acao": {"tipo": "abrir", "app": "OBS"}},
        {"id": "gravar", "nome": "Gravar", "cor": "vermelho", "acao": {"tipo": "obs", "acao": "gravar"}},
        {"id": "cena-cam", "nome": "Câmera", "cor": "roxo", "acao": {"tipo": "obs", "acao": "cena", "cena": "Câmera"}},
        {"id": "mudo", "nome": "Microfone", "cor": "laranja", "acao": {"tipo": "obs", "acao": "mudo", "fonte": "Mic/Aux"}},
        {"id": "github", "nome": "GitHub", "cor": "cinza", "acao": {"tipo": "url", "url": "https://github.com"}},
        {"id": "print", "nome": "Print", "cor": "azul", "acao": {"tipo": "teclas", "teclas": "cmd+shift+4"}},
    ],
}


# ---------------------------------------------------------------- arquivo de botões

class Atalhos:
    def __init__(self, caminho: Path):
        self.caminho = caminho
        self.mtime = None
        self.dados = {"botoes": []}
        self.erro = ""
        self.lock = threading.Lock()

    def carregar(self):
        """Relê o arquivo se mudou. Um JSON quebrado mantém a última versão boa (e mostra o erro na placa)."""
        with self.lock:
            try:
                m = self.caminho.stat().st_mtime
            except FileNotFoundError:
                self.erro = f"arquivo {self.caminho.name} não existe"
                return self.dados
            if m == self.mtime:
                return self.dados
            self.mtime = m
            try:
                d = json.loads(self.caminho.read_text(encoding="utf-8"))
                vistos, ok = set(), []
                for b in d.get("botoes", []):
                    bid = str(b.get("id", "")).strip()
                    if not bid or bid in vistos or not isinstance(b.get("acao"), dict):
                        continue
                    vistos.add(bid)
                    ok.append(b)
                d["botoes"] = ok
                self.dados, self.erro = d, ""
                print(f"[atalhos] {len(ok)} botões carregados de {self.caminho}")
            except (json.JSONDecodeError, OSError) as e:
                self.erro = f"JSON inválido: {e}"[:80]
                print(f"[atalhos] {self.erro}", file=sys.stderr)
            return self.dados

    def lista(self):
        d = self.carregar()
        out = []
        for b in d["botoes"][:18]:
            cor = str(b.get("cor", "cinza")).lower()
            out.append({"id": str(b["id"])[:24], "nome": str(b.get("nome", b["id"]))[:16], "cor": cor if cor in CORES else "cinza"})
        return out

    def achar(self, bid):
        for b in self.carregar()["botoes"]:
            if str(b["id"]) == bid:
                return b
        return None


# ---------------------------------------------------------------- ações

def rodar(args, shell=False, cwd=None):
    """Dispara e não espera (abrir app, comando longo). Devolve erro só se não conseguiu iniciar."""
    kw = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL, "shell": shell, "cwd": cwd}
    if SISTEMA == "Windows":
        kw["creationflags"] = 0x00000008 | 0x00000200      # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    subprocess.Popen(args, **kw)


def osascript(script):
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=8)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[:80] or "osascript falhou")


def acao_abrir(a):
    app = a.get("app") or a.get("caminho")
    if not app:
        raise ValueError("faltou 'app'")
    if SISTEMA == "Darwin":
        r = subprocess.run(["open", "-a", app], capture_output=True, text=True, timeout=10)
        if r.returncode != 0:
            raise RuntimeError(f"não achei o app {app}")
    elif SISTEMA == "Windows":
        exe = os.path.expandvars(app)
        if exe.lower().endswith(".exe") and os.path.isfile(exe):
            rodar([exe], cwd=os.path.dirname(exe))      # o OBS (e outros) só abrem a partir da própria pasta
        elif exe.lower().endswith(".exe") and os.sep in exe:
            raise RuntimeError(f"não achei {exe}")
        else:
            rodar(f'start "" "{exe}"', shell=True)       # nome registrado no Windows ou link como spotify:
    else:
        rodar(shlex.split(app))


def acao_url(a):
    u = a.get("url", "")
    if not u.startswith(("http://", "https://")):
        raise ValueError("url precisa começar com http")
    webbrowser.open(u)


def acao_comando(a):
    cmd = a.get("cmd")
    if not cmd:
        raise ValueError("faltou 'cmd'")
    rodar(cmd, shell=True)


MAC_TECLAS = {"enter": 36, "return": 36, "tab": 48, "espaco": 49, "space": 49, "esc": 53, "delete": 51,
              "f1": 122, "f2": 120, "f3": 99, "f4": 118, "f5": 96, "f6": 97, "f7": 98, "f8": 100, "f9": 101, "f10": 109,
              "f11": 103, "f12": 111, "esquerda": 123, "direita": 124, "baixo": 125, "cima": 126}


def acao_teclas(a):
    partes = [p.strip().lower() for p in a.get("teclas", "").split("+") if p.strip()]
    if not partes:
        raise ValueError("faltou 'teclas'")
    mods, tecla = partes[:-1], partes[-1]
    if SISTEMA == "Darwin":
        nomes = {"cmd": "command", "command": "command", "ctrl": "control", "control": "control",
                 "alt": "option", "option": "option", "opt": "option", "shift": "shift"}
        using = ", ".join(f"{nomes[m]} down" for m in mods if m in nomes)
        alvo = f"key code {MAC_TECLAS[tecla]}" if tecla in MAC_TECLAS else f'keystroke "{tecla}"'
        osascript(f'tell application "System Events" to {alvo}' + (f" using {{{using}}}" if using else ""))
        return
    try:
        from pynput.keyboard import Controller, Key
    except ImportError:
        raise RuntimeError("instale: pip install pynput")
    kb = Controller()
    mapa = {"ctrl": Key.ctrl, "control": Key.ctrl, "alt": Key.alt, "shift": Key.shift, "cmd": Key.cmd, "win": Key.cmd,
            "enter": Key.enter, "tab": Key.tab, "esc": Key.esc, "espaco": Key.space, "space": Key.space}
    mapa.update({f"f{i}": getattr(Key, f"f{i}") for i in range(1, 13)})
    seq = [mapa.get(p, p) for p in partes]
    for k in seq:
        kb.press(k)
    for k in reversed(seq):
        kb.release(k)


def acao_midia(a):
    o = a.get("acao", "tocar")
    if SISTEMA == "Darwin":
        cmd = {"tocar": "playpause", "proxima": "next track", "anterior": "previous track"}.get(o)
        if not cmd:
            raise ValueError("acao: tocar, proxima ou anterior")
        osascript(f'tell application "{a.get("app", "Spotify")}" to {cmd}')
        return
    try:
        from pynput.keyboard import Controller, Key
    except ImportError:
        raise RuntimeError("instale: pip install pynput")
    k = {"tocar": Key.media_play_pause, "proxima": Key.media_next, "anterior": Key.media_previous}[o]
    kb = Controller(); kb.press(k); kb.release(k)


def acao_webhook(a):
    u = a.get("url", "")
    if not u.startswith(("http://", "https://")):
        raise ValueError("url precisa começar com http")
    corpo = json.dumps(a.get("dados", {"origem": "cybercydeck"})).encode()
    req = urllib.request.Request(u, data=corpo, method="POST", headers={"Content-Type": "application/json", **a.get("cabecalhos", {})})
    with urllib.request.urlopen(req, timeout=10) as r:
        if r.status >= 300:
            raise RuntimeError(f"webhook respondeu {r.status}")


# ---------------------------------------------------------------- OBS (obs-websocket 5, embutido no OBS 28+)

class WS:
    """WebSocket mínimo (cliente, texto, sem extensões) — o suficiente para o obs-websocket."""

    def __init__(self, host, porta, timeout=5):
        self.s = socket.create_connection((host, porta), timeout=timeout)
        chave = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f"GET / HTTP/1.1\r\nHost: {host}:{porta}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                        f"Sec-WebSocket-Key: {chave}\r\nSec-WebSocket-Version: 13\r\n"
                        f"Sec-WebSocket-Protocol: obswebsocket.json\r\n\r\n").encode())
        resp = b""
        while b"\r\n\r\n" not in resp:
            p = self.s.recv(1024)
            if not p:
                raise ConnectionError("OBS fechou a conexão")
            resp += p
        cab, self.sobra = resp.split(b"\r\n\r\n", 1)
        if b" 101 " not in cab.split(b"\r\n")[0]:
            raise ConnectionError("OBS recusou o WebSocket")
        aceito = base64.b64encode(hashlib.sha1((chave + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest())
        if aceito not in cab:
            raise ConnectionError("resposta de WebSocket inválida")

    def _ler(self, n):
        while len(self.sobra) < n:
            p = self.s.recv(4096)
            if not p:
                raise ConnectionError("OBS fechou a conexão")
            self.sobra += p
        d, self.sobra = self.sobra[:n], self.sobra[n:]
        return d

    def enviar(self, obj):
        dados = json.dumps(obj).encode()
        cab = bytearray([0x81])
        n = len(dados)
        if n < 126:
            cab.append(0x80 | n)
        elif n < 65536:
            cab += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            cab += bytes([0x80 | 127]) + struct.pack(">Q", n)
        mascara = os.urandom(4)
        self.s.sendall(bytes(cab) + mascara + bytes(b ^ mascara[i % 4] for i, b in enumerate(dados)))

    def receber(self):
        while True:
            b0, b1 = self._ler(2)
            n = b1 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._ler(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._ler(8))[0]
            mask = self._ler(4) if b1 & 0x80 else None
            dados = self._ler(n)
            if mask:
                dados = bytes(b ^ mask[i % 4] for i, b in enumerate(dados))
            op = b0 & 0x0F
            if op == 0x8:
                cod = struct.unpack(">H", dados[:2])[0] if len(dados) >= 2 else 0
                raise ConnectionError({4009: "senha do OBS errada", 4008: "o OBS pediu senha"}.get(cod, f"OBS fechou ({cod})"))
            if op == 0x9:                                  # ping -> pong
                continue
            if op == 0x1:
                return json.loads(dados)

    def fechar(self):
        try:
            self.s.close()
        except OSError:
            pass


def obs_pedido(cfg, tipo, dados=None):
    ws = WS(cfg.get("host", "127.0.0.1"), int(cfg.get("porta", 4455)))
    try:
        hello = ws.receber()
        ident = {"rpcVersion": 1, "eventSubscriptions": 0}
        auth = hello.get("d", {}).get("authentication")
        if auth:
            senha = cfg.get("senha") or os.environ.get("OBS_SENHA", "")
            if not senha:
                raise RuntimeError("o OBS pede senha: ponha em obs.senha")
            seg = base64.b64encode(hashlib.sha256((senha + auth["salt"]).encode()).digest()).decode()
            ident["authentication"] = base64.b64encode(hashlib.sha256((seg + auth["challenge"]).encode()).digest()).decode()
        ws.enviar({"op": 1, "d": ident})
        while ws.receber().get("op") != 2:
            pass
        rid = secrets.token_hex(4)
        ws.enviar({"op": 6, "d": {"requestType": tipo, "requestId": rid, "requestData": dados or {}}})
        while True:
            m = ws.receber()
            if m.get("op") == 7 and m["d"].get("requestId") == rid:
                st = m["d"].get("requestStatus", {})
                if not st.get("result"):
                    raise RuntimeError(st.get("comment") or f"OBS recusou {tipo}")
                return m["d"].get("responseData") or {}
    finally:
        ws.fechar()


def acao_obs(a, geral):
    cfg = geral.get("obs", {})
    o = a.get("acao", "gravar")
    if o == "gravar":
        obs_pedido(cfg, "ToggleRecord")
    elif o == "transmitir":
        obs_pedido(cfg, "ToggleStream")
    elif o == "cena":
        obs_pedido(cfg, "SetCurrentProgramScene", {"sceneName": a["cena"]})
    elif o == "mudo":
        obs_pedido(cfg, "ToggleInputMute", {"inputName": a["fonte"]})
    elif o == "pedido":                              # qualquer pedido do protocolo, para quem quiser ir além
        obs_pedido(cfg, a["pedido"], a.get("dados"))
    else:
        raise ValueError("acao do obs: gravar, transmitir, cena, mudo ou pedido")


ACOES = {"abrir": acao_abrir, "url": acao_url, "comando": acao_comando, "teclas": acao_teclas,
         "midia": acao_midia, "webhook": acao_webhook}


def executar(botao, geral):
    a = botao["acao"]
    tipo = a.get("tipo")
    if tipo == "obs":
        acao_obs(a, geral)
    elif tipo in ACOES:
        ACOES[tipo](a)
    else:
        raise ValueError(f"tipo desconhecido: {tipo}")


# ---------------------------------------------------------------- servidor para a placa

def make_handler(atalhos: Atalhos, token: str):
    class H(BaseHTTPRequestHandler):
        server_version = "cybercydeck-atalhos"

        def log_message(self, fmt, *args):
            pass

        def _json(self, code, obj):
            b = json.dumps(obj, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def _autorizado(self):
            t = self.headers.get("X-Token", "")
            if hmac.compare_digest(t.encode(), token.encode()):
                return True
            self._json(401, {"ok": False, "erro": "token errado"})
            return False

        def do_GET(self):
            u = urllib.parse.urlparse(self.path)
            if u.path == "/botoes":
                if not self._autorizado():
                    return
                lst = atalhos.lista()
                self._json(200, {"ok": True, "nome": socket.gethostname()[:20], "botoes": lst, "erro": atalhos.erro})
            elif u.path == "/":
                self._json(200, {"ok": True, "servico": "cybercydeck-atalhos"})
            else:
                self._json(404, {"ok": False})

        def do_POST(self):
            u = urllib.parse.urlparse(self.path)
            if u.path != "/apertar":
                return self._json(404, {"ok": False})
            if not self._autorizado():
                return
            bid = urllib.parse.parse_qs(u.query).get("id", [""])[0]
            b = atalhos.achar(bid)
            if not b:
                return self._json(404, {"ok": False, "erro": "botão não existe"})
            try:
                executar(b, atalhos.dados)
                print(f"[atalhos] {bid}: ok")
                self._json(200, {"ok": True})
            except Exception as e:                    # o erro vai curto para a tela da placa
                msg = str(e)[:60] or e.__class__.__name__
                print(f"[atalhos] {bid}: {msg}", file=sys.stderr)
                self._json(200, {"ok": False, "erro": msg})
    return H


def carregar_token():
    t = os.environ.get("CYD_ATALHOS_TOKEN")
    if t:
        return t, False
    arq = CONFIG_DIR / "atalhos-token"
    if arq.exists():
        return arq.read_text().strip(), False
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    t = secrets.token_urlsafe(18)
    arq.write_text(t)
    try:
        os.chmod(arq, 0o600)
    except OSError:
        pass
    return t, True


def ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))            # não envia nada: só descobre a interface da rede local
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--arquivo", default=str(AQUI / "atalhos.json"))
    ap.add_argument("--porta", type=int, default=8787)
    ap.add_argument("--testar", metavar="ID", help="executa um botão e sai")
    ap.add_argument("--mostrar-token", action="store_true")
    a = ap.parse_args()

    caminho = Path(a.arquivo).expanduser()
    if not caminho.exists():
        caminho.write_text(json.dumps(EXEMPLO_WIN if SISTEMA == "Windows" else EXEMPLO, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[atalhos] criei {caminho} com botões de exemplo: edite à vontade")
    at = Atalhos(caminho)
    at.carregar()

    if a.testar:
        b = at.achar(a.testar)
        if not b:
            sys.exit(f"botão {a.testar} não existe")
        executar(b, at.dados)
        print("ok")
        return

    token, novo = carregar_token()
    print(f"[atalhos] endereço para a placa: http://{ip_local()}:{a.porta}")
    if novo or a.mostrar_token:
        print(f"[atalhos] token (copie para o portal da placa): {token}")
    else:
        print(f"[atalhos] token salvo em {CONFIG_DIR / 'atalhos-token'} (use --mostrar-token para ver)")
    srv = ThreadingHTTPServer(("0.0.0.0", a.porta), make_handler(at, token))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
