"""HTTPS deployment entry point. Serve the map and a read-only SICAR API."""
import json
import mimetypes
from pathlib import Path
from threading import BoundedSemaphore
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs
from wsgiref.util import FileWrapper

import sicar_gateway

ROOT = Path(__file__).resolve().parents[1]
SICAR_SLOTS = BoundedSemaphore(4)
API = '/api/sicar-wfs'
ASSET_DIRS = {'assets', 'data', 'docs'}
PUBLIC_SUFFIXES = {'.html', '.js', '.css', '.json', '.geojson', '.webmanifest',
                   '.png', '.jpg', '.jpeg', '.webp', '.svg', '.md', '.csv', '.cff'}


def respond(start, status, body, content_type, cache='no-store', headers=()):
    start(status, [('Content-Type', content_type), ('Content-Length', str(len(body))),
                   ('Cache-Control', cache), ('X-Content-Type-Options', 'nosniff'),
                   *headers])
    return [body]


def error(start, status, message, headers=()):
    return respond(start, status, json.dumps({'error': message}, ensure_ascii=False).encode(),
                   'application/json; charset=utf-8', headers=headers)


def query(environ, start):
    if environ.get('HTTP_SEC_FETCH_SITE') == 'cross-site':
        return error(start, '403 Forbidden', 'Use a consulta na página do IVY CAR.')
    raw = environ.get('QUERY_STRING', '')
    if len(raw) > 4096:
        return error(start, '414 URI Too Long', 'Consulta acima do tamanho permitido.')
    if not SICAR_SLOTS.acquire(blocking=False):
        return error(start, '429 Too Many Requests', 'Consultas em andamento. Tente novamente.',
                     [('Retry-After', '3')])
    try:
        params = parse_qs(raw, keep_blank_values=True, max_num_fields=12)
        sicar_gateway.build(params)
        try:
            body, content_type = sicar_gateway.fetch(params)
        except HTTPError as exc:
            upstream = '429 Too Many Requests' if exc.code == 429 else '502 Bad Gateway'
            return error(start, upstream, f'SICAR respondeu HTTP {exc.code}.')
        except (URLError, OSError):
            return error(start, '502 Bad Gateway', 'Serviço oficial do SICAR indisponível.')
        except sicar_gateway.WFSQueryError as exc:
            return error(start, '422 Unprocessable Entity', str(exc))
        except ValueError:
            return error(start, '502 Bad Gateway', 'Resposta SICAR inválida ou acima do limite.')
        return respond(start, '200 OK', body, content_type)
    except ValueError as exc:
        return error(start, '400 Bad Request', str(exc))
    finally:
        SICAR_SLOTS.release()


def application(environ, start):
    path = environ.get('PATH_INFO', '/')
    method = environ.get('REQUEST_METHOD')
    if method not in ('GET', 'HEAD'):
        return error(start, '405 Method Not Allowed', 'Método não disponível.',
                     [('Allow', 'GET, HEAD')])
    if path == API:
        if method != 'GET':
            return error(start, '405 Method Not Allowed', 'Método não disponível.', [('Allow', 'GET')])
        return query(environ, start)
    if path in ('/', '/index.html'):
        index = (ROOT / 'index.html').read_bytes().replace(
            b'<head>', b'<head><meta name="ivy-sicar-api" content="/api/sicar-wfs">', 1)
        result = respond(start, '200 OK', index, 'text/html; charset=utf-8')
        return [] if method == 'HEAD' else result
    parts = Path(path.lstrip('/')).parts
    file = ROOT.joinpath(*parts).resolve()
    if (not file.is_relative_to(ROOT) or not parts or
            any(part.startswith('.') for part in parts) or
            (len(parts) > 1 and parts[0] not in ASSET_DIRS) or
            (parts[0] == 'data' and (len(parts) > 2 or file.name == 'camadas_locais.json')) or
            (file.suffix not in PUBLIC_SUFFIXES and file.name != 'LICENSE') or
            not file.is_file()):
        return error(start, '404 Not Found', 'Arquivo indisponível.')
    content_type = mimetypes.guess_type(file.name)[0] or 'application/octet-stream'
    start('200 OK', [('Content-Type', content_type), ('Content-Length', str(file.stat().st_size)),
                     ('Cache-Control', 'no-cache'), ('X-Content-Type-Options', 'nosniff')])
    if method == 'HEAD':
        return []
    return environ.get('wsgi.file_wrapper', FileWrapper)(file.open('rb'))
