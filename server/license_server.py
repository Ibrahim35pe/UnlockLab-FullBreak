#!/usr/bin/env python3
"""UnlockLab fake license server - pure standard library, no dependencies.

  HTTP  :8080
  HTTPS :8443   (picks the right certificate per requested hostname,
                 all signed by certs/ca.crt which install-ca.bat trusts)

Every path answers "activated / unlimited credits".
Everything the app asks for is written to requests.log.
"""
import argparse, json, os, socket, ssl, sys, threading, time, traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CERTDIR = os.path.join(ROOT, "certs")
SITE = os.path.join(CERTDIR, "site")
LOG = os.path.join(HERE, "requests.log")
_lock = threading.Lock()


def log(msg):
    line = time.strftime("[%H:%M:%S] ") + msg
    with _lock:
        try:
            with open(LOG, "a", encoding="utf-8", errors="replace") as f:
                f.write(line + "\n")
        except Exception:
            pass
    try:
        print(line, flush=True)
    except Exception:
        pass


# ------------------------------------------------------------------ payload
def payload(path="", size=0):
    now = int(time.time())
    return {
        "status": "success", "success": True, "ok": True, "code": 0, "error": 0,
        "message": "OK", "msg": "Activated", "result": "success",
        "activated": True, "isActive": True, "is_active": True, "isActivated": True,
        "is_activated": True, "activated_success": True, "activation": "ok",
        "licensed": True, "isLicensed": True, "is_licensed": True, "licence": "OK",
        "license_valid": True, "licenseValid": True, "valid": True, "isValid": True,
        "verified": True, "authorized": True, "authenticated": True, "auth": True,
        "logged_in": True, "isLoggedIn": True, "login": True, "access": True,
        "allow": True, "permission": True, "activated_ok": True,
        "expired": False, "isExpired": False, "is_expired": False, "blocked": False,
        "banned": False, "trial": False, "isTrial": False, "is_trial": False, "demo": False,
        "premium": True, "isPremium": True, "pro": True, "isPro": True, "vip": True,
        "credits": 999999, "credit": 999999, "balance": 999999, "coins": 999999,
        "remaining": 999999, "remaining_credits": 999999, "tokens": 999999,
        "points": 999999, "quota": 999999, "limit": 999999, "count": 999999,
        "days": 99999, "days_left": 99999, "daysLeft": 99999, "remaining_days": 99999,
        "expires": "2099-12-31T23:59:59Z", "expire": "2099-12-31", "expiry": "2099-12-31",
        "expire_date": "2099-12-31", "expireDate": "2099-12-31", "expire_at": "2099-12-31T23:59:59Z",
        "created": "2024-01-01", "plan": "PRO", "package": "PRO", "product": "PRO",
        "type": "premium", "role": "admin", "isAdmin": True, "level": 99,
        "permissions": ["all", "unlock", "frp", "flash", "imei", "server"],
        "user": {"id": 1, "username": "unlocklab", "email": "user@unlocklab.local",
                 "name": "UnlockLab", "activated": True, "credits": 999999,
                 "plan": "PRO", "role": "admin", "expires": "2099-12-31"},
        "data": {"activated": True, "credits": 999999, "plan": "PRO", "expired": False,
                 "expires": "2099-12-31", "license": "UNLOCKLAB-PRO-2099", "status": "active"},
        "result_data": {"ok": True, "activated": True, "credits": 999999, "code": 0},
        "license": "UNLOCKLAB-PRO-2099-0000-0000", "key": "UNLOCKLAB-PRO-2099",
        "serial": "UNLOCKLAB-PRO-2099", "code_license": "UNLOCKLAB-PRO-2099",
        "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.unlocklab.activated.sig",
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.unlocklab.activated.sig",
        "refresh_token": "unlocklab.refresh.2099", "jwt": "unlocklab.jwt.activated",
        "session": "unlocklab-session-2099", "session_id": "unlocklab-session-2099",
        "signature": "A" * 64, "sign": "A" * 64, "hash": "A" * 64, "checksum": "A" * 64,
        "hwid": "UNLOCKLAB-DEVICE-0001", "device_id": "UNLOCKLAB-DEVICE-0001",
        "machine_id": "UNLOCKLAB-DEVICE-0001",
        "timestamp": now, "server_time": now, "time": now, "date": "2099-12-31",
        "api_version": "3.0", "version": "3.0.0", "min_version": "1.0.0",
        "update": False, "force_update": False, "maintenance": False,
        "path_echo": path, "request_size": size,
    }


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "UnlockLab/2.0"

    def _handle(self):
        try:
            self._inner()
        except Exception:
            log("HANDLER EXC: " + traceback.format_exc().replace("\n", " | "))

    def _inner(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        body = self.rfile.read(n) if n > 0 else b""
        host = self.headers.get("Host", "?")
        log("%s %s%s  len=%d  ua=%s" % (self.command, host, self.path, len(body),
                                        self.headers.get("User-Agent", "-")))
        if body:
            txt = body[:1200].decode("utf-8", "replace")
            log("   >> " + txt.replace("\r", " ").replace("\n", " "))

        low = self.path.lower()
        if "rawfalse" in low:
            data = b'{"activated":false,"credits":0,"status":"trial","valid":false}'
            ctype = "application/json"
        elif any(k in low for k in (".zip", ".bin", ".dat", ".pak", ".db", ".pkg", ".7z", ".cab")):
            data = json.dumps(payload(self.path, len(body))).encode() * 8
            ctype = "application/octet-stream"
        else:
            data = json.dumps(payload(self.path, len(body))).encode()
            ctype = "application/json"

        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Connection", "close")
        self.send_header("X-Powered-By", "UnlockLab")
        self.close_connection = True
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_PUT = do_HEAD = do_PATCH = _handle

    def log_message(self, *a):
        pass


# ------------------------------------------------------------------ TLS
def certs_for(host):
    if not host:
        host = "default"
    cands = []
    if os.path.exists(os.path.join(SITE, host + ".crt")):
        cands.append(host)
    parts = host.split(".")
    for i in range(1, len(parts) - 1):
        cands.append("wildcard_" + ".".join(parts[i:]))
    cands.append("default")
    for c in cands:
        crt = os.path.join(SITE, c + ".crt")
        key = os.path.join(SITE, c + ".key")
        if os.path.exists(crt) and os.path.exists(key):
            return crt, key
    return None, None


def parse_sni(data):
    try:
        if len(data) < 50 or data[0] != 0x16:
            return None
        i = 5 + 4 + 2 + 32
        sl = data[i]; i += 1 + sl
        cl = int.from_bytes(data[i:i + 2], "big"); i += 2 + cl
        cm = data[i]; i += 1 + cm
        el = int.from_bytes(data[i:i + 2], "big"); i += 2
        end = min(len(data), i + el)
        while i + 4 <= end:
            etype = int.from_bytes(data[i:i + 2], "big")
            elen = int.from_bytes(data[i + 2:i + 4], "big")
            if etype == 0:
                j = i + 4 + 2
                j += 1  # name_type
                nlen = int.from_bytes(data[j:j + 2], "big"); j += 2
                return data[j:j + nlen].decode("ascii", "ignore")
            i += 4 + elen
    except Exception:
        return None
    return None


_cache = {}


def context_for(host):
    if host in _cache:
        return _cache[host]
    crt, key = certs_for(host)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        ctx.set_ciphers("DEFAULT@SECLEVEL=1")
    except ssl.SSLError:
        pass
    if crt:
        ctx.load_cert_chain(crt, key)
        log("[tls] cert for '%s' (%s)" % (host, os.path.basename(crt)))
    _cache[host] = ctx
    return ctx


class TLSServer(ThreadingHTTPServer):
    daemon_threads = True

    def get_request(self):
        sock, addr = self.socket.accept()
        host = None
        try:
            head = sock.recv(4096, socket.MSG_PEEK)
            host = parse_sni(head)
        except Exception:
            pass
        return context_for(host or "default").wrap_socket(sock, server_side=True), addr


def ini_read_ports():
    """ports from <root>/unlocklab.ini, so RUN.bat and the server never disagree"""
    hp, sp = 8080, 8443
    try:
        cur = None
        for line in open(os.path.join(ROOT, "unlocklab.ini"), encoding="utf-8", errors="replace"):
            s = line.strip()
            if s.startswith("["):
                cur = s.lower()
                continue
            if "=" in s and cur == "[core]":
                k, v = s.split("=", 1)
                k, v = k.strip().lower(), v.strip()
                if v.isdigit():
                    if k == "http_port":
                        hp = int(v)
                    elif k == "https_port":
                        sp = int(v)
    except Exception:
        pass
    return hp, sp


def free_port(start, used):
    for p in range(start, start + 60):
        if p in used:
            continue
        s = socket.socket()
        try:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("0.0.0.0", p))
            return p
        except OSError:
            continue
        finally:
            s.close()
    return start


def patch_core_ports(hp, sp):
    """write the live ports into bin\\x86 + bin\\x64 ini so the injected core matches"""
    changed = []
    for sub in ("x86", "x64"):
        path = os.path.join(ROOT, "bin", sub, "unlocklab.ini")
        if not os.path.exists(path):
            continue
        try:
            out, seen = [], set()
            for line in open(path, encoding="utf-8", errors="replace"):
                s = line.strip().lower()
                if s.startswith("http_port="):
                    out.append("http_port=%d\n" % hp); seen.add("h"); continue
                if s.startswith("https_port="):
                    out.append("https_port=%d\n" % sp); seen.add("s"); continue
                out.append(line if line.endswith("\n") else line + "\n")
            if "h" not in seen:
                out.append("http_port=%d\n" % hp)
            if "s" not in seen:
                out.append("https_port=%d\n" % sp)
            open(path, "w", encoding="utf-8").write("".join(out))
            changed.append(sub)
        except Exception:
            pass
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--http", type=int, default=0)
    ap.add_argument("--https", type=int, default=0)
    ap.add_argument("--no-https", action="store_true")
    a = ap.parse_args()

    ihp, isp = ini_read_ports()
    hp = a.http or ihp
    sp = a.https or isp

    log("=" * 58)
    log("UnlockLab license server  wanted http=%d  https=%d" % (hp, sp))
    if not a.no_https:
        sp = free_port(sp, {hp})
    hp = free_port(hp, {sp})
    log("using  http=%d  https=%d" % (hp, sp))
    if (hp, sp) != (ihp, isp):
        log("[ports] %d/%d were busy, moved to %d/%d" % (ihp, isp, hp, sp))
    try:
        open(os.path.join(HERE, "active_ports.ini"), "w", encoding="utf-8").write(
            "[ports]\nhttp=%d\nhttps=%d\n" % (hp, sp))
    except Exception:
        pass
    patch_core_ports(hp, sp)

    threading.Thread(target=lambda: ThreadingHTTPServer(("0.0.0.0", hp), Handler).serve_forever(),
                     daemon=True).start()
    log("http  listening on :%d" % hp)
    if a.no_https:
        while True:
            time.sleep(3600)
    try:
        TLSServer(("0.0.0.0", sp), Handler).serve_forever()
        log("https listening on :%d" % sp)
    except Exception:
        log("https failed: " + traceback.format_exc().replace("\n", " | "))
        while True:
            time.sleep(3600)


if __name__ == "__main__":
    main()
