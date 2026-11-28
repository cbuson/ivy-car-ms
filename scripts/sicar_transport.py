"""HTTPS SICAR: Python/OpenSSL, com alternativa nativa curl do Windows.
Nunca ignora certificado, hostname, nem usa HTTP ou SSL/TLS antigos.
"""
import os
import ssl
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

AGENT = 'IVY-CAR/0.5.8 (consulta seletiva MS)'
ACCEPT = 'application/json, application/xml, text/xml'
HOSTS = {'geoserver.car.gov.br', 'consulta.car.gov.br'}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

class CurlError(OSError):
    def __init__(self, code, message):
        self.code = code
        super().__init__(f'curl {code}: {message}')

def validate_url(url):
    p = urllib.parse.urlsplit(url)
    if (p.scheme != 'https' or p.netloc not in HOSTS or p.fragment or
        p.path not in ('/geoserver/sicar/ows', '/geoserver/sicar/wfs', '/geoserver/ows')):
        raise ValueError('Destino HTTPS SICAR não permitido.')
    return p.hostname

def windows_curl():
    if os.name != 'nt':
        return None
    system = Path(os.environ.get('SystemRoot', r'C:\Windows')) / 'System32' / 'curl.exe'
    return str(system) if system.is_file() else None

def python_fetch(url, maximum, timeout):
    context = ssl.create_default_context()
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    req = urllib.request.Request(url, headers={'User-Agent': AGENT, 'Accept': ACCEPT})
    with urllib.request.build_opener(NoRedirect(), urllib.request.HTTPSHandler(context=context)).open(req, timeout=timeout) as r:
        return r.read(maximum + 1)

def curl_fetch(executable, url, maximum, timeout, tls12=False):
    validate_url(url)
    with tempfile.TemporaryDirectory(prefix='ivy_sicar_') as td:
        out = Path(td) / 'response.bin'
        args = [executable, '-q', '--silent', '--show-error', '--proto', '=https',
                '--tlsv1.2', '--connect-timeout', str(min(timeout, 10)),
                '--max-time', str(timeout), '--max-filesize', str(maximum),
                '--user-agent', AGENT, '--header', 'Accept: ' + ACCEPT,
                '--output', str(out), '--write-out', '%{http_code}']
        if tls12:
            args += ['--tls-max', '1.2']
        args += ['--', url]
        try:
            result = subprocess.run(args, capture_output=True, timeout=timeout+2,
                                    creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        except subprocess.TimeoutExpired as exc:
            raise CurlError(28, 'tempo limite excedido') from exc
        if result.returncode == 63:
            raise ValueError('Resposta acima do limite de bytes. Reduza a seleção.')
        if result.returncode:
            raise CurlError(result.returncode, result.stderr.decode('utf-8', 'replace').strip()[:240])
        status = int(result.stdout.strip() or b'0')
        if status != 200:
            raise urllib.error.HTTPError(url, status, 'Resposta HTTP SICAR; redirecionamentos não seguidos', {}, None)
        with out.open('rb') as f:
            return f.read(maximum + 1)

def is_tls_error(exc):
    reason = getattr(exc, 'reason', exc)
    return isinstance(reason, ssl.SSLError)

def fetch(url, maximum, timeout=60):
    host = validate_url(url)
    start = time.monotonic()
    try:
        raw = python_fetch(url, maximum, min(12, timeout))
    except (urllib.error.URLError, ssl.SSLError) as exc:
        exe = windows_curl()
        if not is_tls_error(exc) or not exe:
            raise
        print(f'SICAR {host}: TLS Python falhou; tentando curl.exe com validação HTTPS.', flush=True)
        try:
            raw = curl_fetch(exe, url, maximum, max(1, min(22, int(timeout-(time.monotonic()-start)-3))))
        except CurlError as second:
            if second.code != 35:
                raise urllib.error.URLError(f'TLS Python: {getattr(exc,"reason",exc)}; Windows: {second}') from second
            print(f'SICAR {host}: tentando negociação TLS 1.2 verificada.', flush=True)
            try:
                raw = curl_fetch(exe, url, maximum, max(1, min(20, int(timeout-(time.monotonic()-start)-3))), tls12=True)
            except CurlError as third:
                raise urllib.error.URLError(f'TLS Python: {getattr(exc,"reason",exc)}; Windows: {third}') from third
        print(f'SICAR {host}: transporte curl.exe concluído.', flush=True)
    if len(raw)>maximum:
        raise ValueError('Resposta acima do limite de bytes. Reduza a seleção.')
    return raw
