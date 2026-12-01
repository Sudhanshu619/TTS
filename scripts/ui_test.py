"""Browser test for the Gradio UI via Chrome DevTools Protocol (stdlib only).

Usage:  .venv\\Scripts\\python scripts\\ui_test.py [url] [screenshot_dir]
Requires the app to be running and Google Chrome installed.
"""
import base64, json, os, socket, struct, subprocess, sys, tempfile, time, urllib.request

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:7860/"
SHOTS = sys.argv[2] if len(sys.argv) > 2 else tempfile.gettempdir()
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9333
DL_DIR = tempfile.mkdtemp(prefix="tts_dl_")


class CDP:
    def __init__(self, ws_url):
        host, path = ws_url[5:].split("/", 1)
        h, p = host.split(":")
        self.s = socket.create_connection((h, int(p)), timeout=60)
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.send((f"GET /{path} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                     f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.s.recv(1)
        self.id = 0

    def _recv_exact(self, n):
        b = b""
        while len(b) < n:
            b += self.s.recv(n - len(b))
        return b

    def _recv(self):
        data = b""
        while True:
            b1, b2 = self._recv_exact(2)
            n = b2 & 0x7F
            if n == 126: n = struct.unpack(">H", self._recv_exact(2))[0]
            elif n == 127: n = struct.unpack(">Q", self._recv_exact(8))[0]
            data += self._recv_exact(n)
            if b1 & 0x80:
                return json.loads(data)

    def call(self, method, **params):
        self.id += 1
        payload = json.dumps({"id": self.id, "method": method, "params": params}).encode()
        mask = os.urandom(4)
        n = len(payload)
        hdr = bytes([0x81]) + (bytes([0x80 | n]) if n < 126 else
                               bytes([0x80 | 126]) + struct.pack(">H", n) if n < 65536 else
                               bytes([0x80 | 127]) + struct.pack(">Q", n))
        self.s.send(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))
        while True:
            msg = self._recv()
            if msg.get("id") == self.id:
                if "error" in msg: raise RuntimeError(msg["error"])
                return msg["result"]

    def js(self, expr):
        r = self.call("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r: raise RuntimeError(r["exceptionDetails"])
        return r["result"].get("value")

    def wait(self, expr, timeout=180, every=0.1):
        t0 = time.time()
        while time.time() - t0 < timeout:
            v = self.js(expr)
            if v: return v
            time.sleep(every)
        raise TimeoutError(expr)

    def shot(self, name):
        data = self.call("Page.captureScreenshot", format="png", captureBeyondViewport=True)["data"]
        path = os.path.join(SHOTS, name)
        open(path, "wb").write(base64.b64decode(data))
        return path


TEXTS = {
    "English": "Hello! This is a small multilingual text to speech demo.",
    "Hindi": "नमस्ते, यह एक छोटा बहुभाषी टेक्स्ट टू स्पीच डेमो है।",
    "Marathi": "नमस्कार, हा एक छोटा बहुभाषिक मजकूर ते भाषण डेमो आहे.",
}
STATUS = "document.querySelector('#status .status')?.innerText || ''"
TEXTAREA = "document.querySelector('#tts-text textarea')"


def set_text(c, value):
    """Type into the textbox like a user would."""
    c.js(f"{TEXTAREA}.focus()")
    c.call("Input.insertText", text=value)
    time.sleep(0.5)


def main():
    profile = tempfile.mkdtemp(prefix="cdp_")
    chrome = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={PORT}", f"--user-data-dir={profile}",
                               "--window-size=1400,1150", "--autoplay-policy=no-user-gesture-required",
                               "--mute-audio", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    results, ok = [], True
    try:
        for _ in range(50):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json"))
                break
            except OSError:
                time.sleep(0.2)
        c = CDP(next(t for t in tabs if t["type"] == "page")["webSocketDebuggerUrl"])
        c.call("Page.enable"); c.call("Runtime.enable")
        c.call("Browser.setDownloadBehavior", behavior="allow", downloadPath=DL_DIR)
        c.call("Page.navigate", url=URL)
        c.wait("!!document.querySelector('#gen-btn')", 60)
        time.sleep(1)
        c.shot("ui_initial.png")

        def check(name, cond, detail=""):
            nonlocal ok
            ok &= bool(cond)
            results.append(f"[{'PASS' if cond else 'FAIL'}] {name}{' — ' + detail if detail else ''}")
            print(results[-1], flush=True)

        for i, (lang, sentence) in enumerate(TEXTS.items(), 1):
            c.js(f"document.querySelectorAll('#lang-tabs label')[{i - 1}].click()")
            c.wait(f"{TEXTAREA}.value === {json.dumps(sentence)}", 10)
            ph = c.js(f"{TEXTAREA}.placeholder")
            counter = c.js("document.querySelector('#char-count').innerText")
            check(f"{lang}: tab switches text/placeholder/counter", str(len(sentence)) in counter, f"placeholder={ph!r}, {counter}")
            c.js("document.querySelector('#gen-btn').click()")
            loading = c.wait("(() => { const b = document.querySelector('#gen-btn'); "
                             "return b.disabled && b.classList.contains('loading') ? b.innerText : ''; })()", 10, 0.02)
            check(f"{lang}: button disabled + spinner while generating", loading, repr(loading.strip()))
            st = c.wait(f"(() => {{ const s = {STATUS}; return /{lang}.*success|failed|Please|no characters/i.test(s) ? s : ''; }})()")
            c.wait("!document.querySelector('#gen-btn').disabled", 30)
            check(f"{lang}: generation status", "successfully" in st, " ".join(st.split()))
            # wait until the player has loaded the audio (total-duration clock is non-zero)
            c.wait("(() => { const t = [...document.querySelectorAll('#tts-audio time')]; "
                   "return t.length === 2 && t[1].innerText !== '0:00'; })()", 20)
            time.sleep(0.5)
            # playback: press the player's Play button and watch the clock advance
            c.js("""(() => { const r = document.querySelector('#tts-audio');
                const p = [...r.querySelectorAll('button')].find(b => b.getAttribute('aria-label') === 'Pause');
                if (p) p.click(); })()""")
            time.sleep(0.3)
            c.js("""[...document.querySelectorAll('#tts-audio button')]
                    .find(b => b.getAttribute('aria-label') === 'Play')?.click()""")
            clock = []
            for _ in range(12):
                clock.append(c.js("[...document.querySelectorAll('#tts-audio time')].map(t => t.innerText).join('/')"))
                time.sleep(0.25)
            check(f"{lang}: audio plays in browser", len(set(clock)) > 1, f"clock {clock[0]} -> {clock[-1]}")
            # download: player's own download link + the Download WAV button (real browser download)
            link = c.js("""(async () => { const a = document.querySelector('#tts-audio a.download-link');
                const b = new Uint8Array(await (await fetch(a.href)).arrayBuffer());
                return String.fromCharCode(...b.slice(0, 4)) + String.fromCharCode(...b.slice(8, 12)); })()""")
            before = set(os.listdir(DL_DIR))
            c.js("document.querySelector('#download-btn').click()")
            new = []
            for _ in range(50):
                new = [f for f in set(os.listdir(DL_DIR)) - before if f.endswith(".wav")]
                if new: break
                time.sleep(0.2)
            hdr = open(os.path.join(DL_DIR, new[0]), "rb").read(12) if new else b""
            check(f"{lang}: Download WAV button saves valid file",
                  hdr[:4] == b"RIFF" and hdr[8:] == b"WAVE" and link == "RIFFWAVE",
                  f"saved={new[0] if new else None}, player link={link}")
            if i == 1:
                c.shot("ui_generated.png")

        # Clear text control
        c.js("document.querySelector('#clear-text').click()")
        c.wait(f"{TEXTAREA}.value === ''", 10)
        check("Clear text empties textbox", True, c.js("document.querySelector('#char-count').innerText"))
        # empty input validation
        c.js("document.querySelector('#gen-btn').click()")
        st = c.wait(f"(() => {{ const s = {STATUS}; return /Please/.test(s) ? s : ''; }})()", 20)
        check("Empty input shows error", True, " ".join(st.split()))
        c.wait("!document.querySelector('#gen-btn').disabled", 10)
        # Generate again, then main Clear resets everything
        c.js("document.querySelectorAll('#lang-tabs label')[0].click()")  # English text -> English model
        time.sleep(1)
        c.js("document.querySelector('#clear-text').click()")
        c.wait(f"{TEXTAREA}.value === ''", 10)
        set_text(c, "Testing clear button.")
        c.js("document.querySelector('#gen-btn').click()")
        c.wait(f"/successfully/.test({STATUS})")
        c.js("document.querySelector('#clear-btn').click()")
        c.wait(f"{TEXTAREA}.value === '' && /Ready/.test({STATUS})", 10)
        time.sleep(0.5)
        state = c.js("({audio: !!document.querySelector('#tts-audio')?.offsetParent, "
                     "download: !!document.querySelector('#download-btn')?.offsetParent, "
                     "counter: document.querySelector('#char-count').innerText})")
        check("Clear resets text, audio, download, status", not state["audio"] and not state["download"]
              and "0 /" in state["counter"], str(state))
        c.call("Emulation.setDeviceMetricsOverride", width=400, height=900, deviceScaleFactor=1, mobile=True)
        time.sleep(1)
        c.shot("ui_mobile.png")
    finally:
        chrome.kill()
    print("\n".join(results))
    print("ALL PASS" if ok else "SOME FAILURES")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
