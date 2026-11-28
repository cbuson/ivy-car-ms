"""Interface local para selecionar ZIPs ou GeoPackages oficiais SICAR de Mato Grosso do Sul."""
from pathlib import Path
import argparse, json, sys
from sicar_local import import_file,identify,THEMES,PORTAL

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('arquivos',nargs='*',type=Path);p.add_argument('--data-fonte',default='Não informada');p.add_argument('--confirmar',action='store_true');p.add_argument('--substituir',action='store_true');a=p.parse_args()
    files=a.arquivos
    if not files:
        import tkinter as tk
        from tkinter import filedialog, messagebox, simpledialog
        root=tk.Tk();root.withdraw();root.attributes('-topmost',True)
        files=[Path(v) for v in filedialog.askopenfilenames(title='Selecione os ZIPs ou GPKG oficiais SICAR de MS',filetypes=[('ZIP oficial','*.zip'),('GeoPackage','*.gpkg'),('Shapefile','*.shp'),('GeoJSON','*.geojson')])]
        if not files:return
        a.confirmar=messagebox.askyesno('Confirmar fonte','Confirma que os arquivos são da base federal SICAR de MS e podem ser utilizados localmente?')
        if not a.confirmar:return
        a.data_fonte=simpledialog.askstring('Data de referência','Data de referência indicada no portal (ou deixe em branco):',parent=root) or 'Não informada'
        root.destroy()
    if not a.confirmar:p.error('Confirme a origem com --confirmar.')
    errors=0
    for f in files:
        try:
            theme=identify(f);print('\nImportando '+THEMES[theme][0]+'...',flush=True)
            print(json.dumps(import_file(f,theme,a.data_fonte,a.substituir),ensure_ascii=False,indent=2),flush=True)
        except Exception as exc:errors+=1;print('ERRO em '+f.name+': '+str(exc),flush=True)
    print('\nConcluído. Atualize a página e abra CAR > SICAR federal.');sys.exit(1 if errors else 0)
if __name__=='__main__':main()
