from pathlib import Path
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error

ROOT = Path(__file__).resolve().parent
ESTADOS = ["Aguascalientes","Baja California","Baja California Sur","Campeche","Coahuila","Colima","Chiapas","Chihuahua","Ciudad de México","Durango","Guanajuato","Guerrero","Hidalgo","Jalisco","Estado de México","Michoacán","Morelos","Nayarit","Nuevo León","Oaxaca","Puebla","Querétaro","Quintana Roo","San Luis Potosí","Sinaloa","Sonora","Tabasco","Tamaulipas","Tlaxcala","Veracruz","Yucatán","Zacatecas"]

def resultados():
    df = pd.read_csv(ROOT / "datos/participacion.csv")
    df["periodo"] = pd.PeriodIndex(df.periodo, freq="Q")
    panel = df.pivot(index="periodo",columns="ent",values="tasa").sort_index()
    fechas = pd.period_range(panel.index.min(),panel.index.max()+1,freq="Q")
    panel = panel.reindex(fechas)
    filas = []
    for periodo in fechas[4:]:
        for ent in panel.columns:
            filas.append((periodo,ent,periodo.quarter,panel.at[periodo-1,ent],panel.at[periodo-4,ent],panel.at[periodo,ent]))
    tabla = pd.DataFrame(filas,columns=["periodo","ent","trimestre","anterior","anual","real"]).dropna(subset=["anterior","anual"])
    x = pd.get_dummies(tabla[["ent","trimestre","anterior","anual"]],columns=["ent","trimestre"],dtype=float)
    for periodo in fechas[-5:]:
        train = (tabla.periodo < periodo) & tabla.real.notna()
        test = tabla.periodo == periodo
        modelo = Ridge(alpha=1).fit(x.loc[train],tabla.loc[train,"real"])
        tabla.loc[test,"ridge"] = modelo.predict(x.loc[test]).clip(0,100)
    prueba = tabla.dropna(subset=["real","ridge"])
    errores = [mean_absolute_error(prueba.real,prueba[c]) for c in ["ridge","anterior"]]
    return df,tabla.loc[tabla.periodo==fechas[-1]],prueba,errores

if __name__ == "__main__":
    print(resultados()[-1])
