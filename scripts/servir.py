"""Servidor local exclusivo de IVY CAR; não expõe o protótipo à rede."""
import argparse
import errno
import json
import socket
import urllib.error
import ssl
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from threading import Lock
from sicar_federal import query as query_sicar
import webbrowser
import jobs_local
import sicar_local
import sicar_gateway

HOST = "127.0.0.1"
PREFERRED_PORT = 18769
ROOT = Path(__file__).resolve().parent.parent


class LocalServer(ThreadingHTTPServer):
    allow_reuse_address = False
    allow_reuse_port = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


SICAR_LOCK = Lock()


class IvyHandler(SimpleHTTPRequestHandler):
    def send_head(self):
        from urllib.parse import unquote
        path=unquote(urlsplit(self.path).path).replace('\\','/')
        if any(part.startswith('.') or part.lower() in ('dados_brutos','dados_privados','downloads','scripts','tests','sicar') for part in path.split('/')):
            self.send_error(404);return None
        return super().send_head()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def local_allowed(self):
        expected=f'http://127.0.0.1:{self.server.server_address[1]}'
        origin=self.headers.get('Origin')
        return self.headers.get('Host')==expected[7:] and (not origin or origin==expected) and self.headers.get('Sec-Fetch-Site')!='cross-site'

    def do_POST(self):
        parsed=urlsplit(self.path)
        if parsed.path!='/api/aquisicao' or not self.local_allowed() or self.headers.get('X-IVY-Local')!='1':
            self.reply_json(403,{'error':'Operação local não autorizada.'});return
        params=parse_qs(parsed.query)
        if set(params)!={'acao'} or len(params['acao'])!=1:
            self.reply_json(400,{'error':'Informe uma operação.'});return
        action=params['acao'][0]
        try:
            n=int(self.headers.get('Content-Length','-1'))
            if n<0 or n>(30*1024*1024 if action=='silos' else 1024):raise ValueError('Tamanho de arquivo inválido.')
            self.connection.settimeout(60)
            payload=self.rfile.read(n)
            if len(payload)!=n:raise ValueError('Arquivo incompleto.')
            self.reply_json(202,jobs_local.start(action,payload))
        except RuntimeError as exc:self.reply_json(409,{'error':str(exc)})
        except (ValueError,OSError) as exc:self.reply_json(400,{'error':str(exc)})

    def do_GET(self):
        parsed = urlsplit(self.path)
        if parsed.path=='/api/sicar-wfs':
            if not self.local_allowed():self.reply_json(403,{'error':'Operação local não autorizada.'});return
            if not SICAR_LOCK.acquire(blocking=False):self.reply_json(429,{'error':'Outra consulta SICAR está em andamento.'});return
            try:
                payload, content_type = sicar_gateway.fetch(parse_qs(parsed.query))
                self.send_response(200);self.send_header('Content-Type',content_type);self.send_header('Content-Length',str(len(payload)));self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(payload)
            except ValueError as exc:self.reply_json(400,{'error':str(exc)})
            except urllib.error.HTTPError as exc:
                print('SICAR WFS HTTP:',repr(exc),flush=True);self.reply_json(502,{'error':f'Serviço federal respondeu HTTP {exc.code}. Verifique disponibilidade do SICAR.'})
            except (urllib.error.URLError, TimeoutError, ssl.SSLError) as exc:
                print('SICAR WFS rede:',repr(exc),flush=True);reason=getattr(exc,'reason',exc);self.reply_json(502,{'error':'Falha de rede/TLS no SICAR federal: '+str(reason)[:200]})
            except Exception as exc:
                print('SICAR WFS:',repr(exc),flush=True);self.reply_json(502,{'error':'Serviço SICAR inacessível ou resposta inválida; confira o console local.'})
            finally:SICAR_LOCK.release()
            return
        if parsed.path in ('/api/estado','/api/sicar-local/catalogo','/api/sicar-local/consulta'):
            if not self.local_allowed():self.reply_json(403,{'error':'Operação local não autorizada.'});return
            try:
                if parsed.path=='/api/estado':
                    version=json.loads((ROOT/'VERSION.json').read_text(encoding='utf-8'))['version']
                    self.reply_json(200,{'name':'IVY CAR','version':version,'server':'ivy-python'});return
                if parsed.path=='/api/sicar-local/catalogo':self.reply_json(200,sicar_local.catalog());return
                params=parse_qs(parsed.query)
                if set(params)!={'tema','bbox'} or any(len(v)!=1 for v in params.values()):raise ValueError('Informe um tema e uma extensão.')
                self.reply_json(200,sicar_local.query(params['tema'][0],params['bbox'][0]));return
            except ValueError as exc:self.reply_json(400,{'error':str(exc)});return
            except Exception as exc:
                print('SICAR local:',repr(exc),flush=True);self.reply_json(500,{'error':'Falha no banco local; revise a importação.'});return
        if parsed.path=='/api/aquisicao':
            if not self.local_allowed():self.reply_json(403,{'error':'Operação local não autorizada.'});return
            self.reply_json(200,jobs_local.status());return
        if parsed.path != '/api/sicar-ms':
            return super().do_GET()
        origin = self.headers.get('Origin')
        expected = f'http://127.0.0.1:{self.server.server_address[1]}'
        if self.headers.get('Host') != expected[7:] or (origin and origin != expected) or self.headers.get('Sec-Fetch-Site') == 'cross-site':
            self.send_error(403)
            return
        params = parse_qs(parsed.query)
        if set(params) != {'bbox'} or len(params['bbox']) != 1 or len(params['bbox'][0]) > 100:
            self.reply_json(400, {'error':'Informe apenas uma extensão bbox válida.'})
            return
        if not SICAR_LOCK.acquire(blocking=False):
            self.reply_json(429, {'error':'Outra consulta SICAR está em andamento.'})
            return
        try:
            self.reply_json(200, query_sicar(params['bbox'][0]))
        except ValueError as exc:
            self.reply_json(400, {'error':str(exc)})
        except Exception as exc:
            print(f'SICAR: {type(exc).__name__}: {exc}', flush=True)
            self.reply_json(502, {'error':'Não foi possível consultar o SICAR. Verifique a conexão, o certificado TLS e a disponibilidade do serviço.'})
        finally:
            SICAR_LOCK.release()

    def reply_json(self, status, obj):
        payload = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Length',str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def create_server():
    handler = partial(IvyHandler, directory=str(ROOT))
    try:
        return LocalServer((HOST, PREFERRED_PORT), handler)
    except OSError as exc:
        if exc.errno not in (errno.EADDRINUSE, errno.EACCES, 10048, 10013) and getattr(exc, "winerror", None) not in (10048, 10013):
            raise
        # Never open the address of another running application.
        return LocalServer((HOST, 0), handler)


def main():
    parser = argparse.ArgumentParser(description="Iniciar IVY CAR em localhost")
    parser.add_argument("--no-browser", action="store_true", help="Não abrir o navegador automaticamente")
    args = parser.parse_args()
    try:
        version = json.loads((ROOT / "VERSION.json").read_text(encoding="utf-8"))
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        if version.get("name") != "IVY CAR" or "<title>IVY CAR" not in html:
            raise ValueError("A pasta não contém o IVY CAR esperado.")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"ERRO: {exc}\n")
    try:
        with create_server() as server:
            url = f"http://{HOST}:{server.server_address[1]}/index.html"
            print(f"IVY CAR v{version['version']}: {url}", flush=True)
            print(f"Pasta: {ROOT}", flush=True)
            print("Ctrl+C para encerrar.", flush=True)
            if not args.no_browser:
                try:
                    if not webbrowser.open(url, new=2):
                        print("Abra o endereço acima no navegador.", flush=True)
                except (OSError, webbrowser.Error):
                    print("Abra o endereço acima no navegador.", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
    except OSError as exc:
        parser.exit(1, f"ERRO ao iniciar o servidor IVY CAR: {exc}\n")


if __name__ == "__main__":
    main()
