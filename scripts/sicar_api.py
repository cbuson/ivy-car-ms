"""Public read-only SICAR API for the GitHub Pages frontend."""
import os

from public_app import API, error, query, respond

PAGES_ORIGIN = os.environ.get('IVY_PAGES_ORIGIN', 'https://cbuson.github.io')


def application(environ, start):
    path = environ.get('PATH_INFO')
    if path == '/healthz' and environ.get('REQUEST_METHOD') == 'GET':
        return respond(start, '200 OK', b'{"status":"ok"}', 'application/json')
    if path != API:
        return error(start, '404 Not Found', 'Rota indisponível.')

    origin = environ.get('HTTP_ORIGIN')
    if origin and origin != PAGES_ORIGIN:
        return error(start, '403 Forbidden', 'Origem não autorizada.')

    def with_cors(status, headers, exc_info=None):
        headers = [*headers, ('Vary', 'Origin')]
        if origin:
            headers.extend([('Access-Control-Allow-Origin', origin),
                            ('Access-Control-Expose-Headers', 'X-IVY-Cache')])
        return start(status, headers, exc_info)

    method = environ.get('REQUEST_METHOD')
    if method == 'OPTIONS':
        if not origin or environ.get('HTTP_ACCESS_CONTROL_REQUEST_METHOD') != 'GET':
            return error(with_cors, '405 Method Not Allowed', 'Método não disponível.')
        return respond(with_cors, '204 No Content', b'', 'text/plain',
                       headers=[('Access-Control-Allow-Methods', 'GET'),
                                ('Access-Control-Max-Age', '600')])
    if method != 'GET':
        return error(with_cors, '405 Method Not Allowed', 'Método não disponível.',
                     [('Allow', 'GET, OPTIONS')])

    # Authorization of the frontend origin is handled above for this API.
    validated = {**environ, 'HTTP_SEC_FETCH_SITE': ''}
    return query(validated, with_cors)
