"""Testa apenas o esquema de dois serviços públicos, sem dados de imóveis."""
import sys, ssl, subprocess, urllib.parse
import sicar_transport as t

print('IVY CAR 0.5.8 | Diagnóstico SICAR')
print('Python:', sys.version.split()[0], '|', ssl.OPENSSL_VERSION)
exe=t.windows_curl()
if exe:
    print(subprocess.run([exe,'-q','--version'],capture_output=True,text=True).stdout.splitlines()[0])
else:
    print('curl.exe nativo do Windows indisponível.')
for base,layer in [('https://geoserver.car.gov.br/geoserver/sicar/ows','sicar:sicar_imoveis_ms'),('https://consulta.car.gov.br/geoserver/ows','consulta_publica:arl_proposta')]:
    print('\n',base,flush=True)
    url=base+'?'+urllib.parse.urlencode(dict(service='WFS',version='1.0.0',request='DescribeFeatureType',typeName=layer))
    try:
        data=t.fetch(url,8*1024*1024)
        import xml.etree.ElementTree as ET
        root=ET.fromstring(data)
        if root.tag!='{http://www.w3.org/2001/XMLSchema}schema':
            print('Resposta recebida, mas não é um esquema WFS válido:',root.tag)
        else:
            print('OK: esquema WFS recebido e validado; bytes:',len(data))
    except Exception as exc:
        print('FALHA:',type(exc).__name__,str(exc))
