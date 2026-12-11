"""Genera el panel estatal desde archivos CSV oficiales de la ENOE."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
URL = "https://www.inegi.org.mx/contenidos/programas/enoe/15ymas/microdatos/enoe_{year}_trim{quarter}_csv.zip"
COLS = {"cve_ent","ent","r_def","c_res","sex","eda","clase1","fac_tri"}

def trimestre(periodo):
    year, quarter = periodo
    url = URL.format(year=year, quarter=quarter)
    response = requests.get(url, timeout=180)
    response.raise_for_status()
    with ZipFile(BytesIO(response.content)) as archivo:
        nombre = next(n for n in archivo.namelist() if "sdem" in n.lower() and n.lower().endswith(".csv"))
        with archivo.open(nombre) as src:
            df = pd.read_csv(src, encoding="latin1", low_memory=False, usecols=lambda c: c.lower() in COLS)
    df.columns = df.columns.str.lower().str.replace("cve_ent","ent",regex=False)
    df = df.apply(pd.to_numeric, errors="coerce")
    df = df.loc[(df.r_def == 0) & df.c_res.isin([1,3]) & (df.sex == 2) &
                df.eda.between(15,98) & df.clase1.isin([1,2]) & (df.fac_tri > 0)].copy()
    df["activas"] = df.fac_tri.where(df.clase1 == 1, 0)
    out = df.groupby("ent").agg(mujeres=("fac_tri","sum"), activas=("activas","sum")).reset_index()
    if set(out.ent) != set(range(1,33)):
        raise ValueError(f"Cobertura incompleta en {periodo}")
    out["tasa"] = 100 * out.activas / out.mujeres
    out["periodo"] = f"{year}Q{quarter}"
    out["fuente"] = url
    print(out.periodo.iloc[0], flush=True)
    return out

if __name__ == "__main__":
    periodos = [(y,q) for y in range(2023,2026) for q in range(1,5)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        data = pd.concat(pool.map(trimestre,periodos),ignore_index=True)
    carpeta = ROOT / "datos"
    carpeta.mkdir(exist_ok=True)
    data.to_csv(carpeta / "participacion.csv.tmp",index=False)
    (carpeta / "participacion.csv.tmp").replace(carpeta / "participacion.csv")

