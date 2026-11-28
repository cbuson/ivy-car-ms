"""Operações locais explícitas de aquisição. Uma tarefa por vez, sem shell."""
from pathlib import Path
from threading import Lock, Thread
import subprocess, sys, tempfile, uuid
ROOT=Path(__file__).resolve().parents[1]
LOCK=Lock()
STATE={'id':'','state':'idle','log':''}
def status():
    with LOCK: return dict(STATE)
def start(action, payload):
    if action not in ('pocos-basico','pocos-completo','silos','silos-wri'): raise ValueError('Operação inválida.')
    with LOCK:
        if STATE['state']=='running': raise RuntimeError('Já existe uma aquisição em andamento.')
        STATE.update(id=uuid.uuid4().hex,state='running',log='')
        result=dict(STATE)
    def run():
        try:
            with tempfile.TemporaryDirectory(prefix='ivy-acq-') as td:
                cmd=[sys.executable,'-u',str(ROOT/'scripts/adquirir_agua_logistica.py')]
                if action=='silos':
                    f=Path(td)/'sicarm.csv';f.write_bytes(payload);cmd+=['silos',str(f)]
                elif action=='silos-wri':
                    cmd=[sys.executable,'-u',str(ROOT/'scripts/baixar_silos_wri.py'),'--instalar-dependencias']
                else:
                    cmd+=['pocos'];
                    if action=='pocos-basico':cmd+=['--somente-basico']
                with subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',env={**__import__('os').environ,'PYTHONIOENCODING':'utf-8'}) as proc:
                    for line in proc.stdout:
                        with LOCK: STATE['log']=(STATE['log']+line)[-12000:]
                    code=proc.wait()
                with LOCK: STATE['state']='done' if code==0 else 'error'
        except Exception as exc:
            with LOCK: STATE.update(state='error',log=str(exc))
    Thread(target=run,daemon=True).start()
    return result
