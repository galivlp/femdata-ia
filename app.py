import os
import requests
import streamlit as st
from modelo import ESTADOS, ROOT, resultados

st.set_page_config(page_title="FemData IA · VEGA",layout="wide")
st.caption("EQUIPO VEGA  /  CATEGORÍA 16 · MUJERES")
st.title("Participación laboral femenina")
st.caption("FemData IA · Serie 2023–2025 · Pronóstico histórico para 2026-T1")
st.write("Explora cuántas de cada 100 mujeres de 15 años o más trabajan o buscan trabajo en cada entidad.")
df, futuro, prueba, errores = st.cache_data(resultados)()
estado = st.selectbox("Entidad federativa", ESTADOS, index=7)
ent = ESTADOS.index(estado)+1
hist = df[df.ent==ent].sort_values("periodo").copy()
hist["periodo"] = hist.periodo.astype(str)
pred = futuro[futuro.ent==ent].iloc[0]
ultimo = hist.iloc[-1]
a,b,c = st.columns(3)
a.metric(f"Observado · {ultimo.periodo}", f"{ultimo.tasa:.1f} %")
b.metric(f"Pronóstico Ridge · {pred.periodo}",f"{pred.ridge:.1f} %")
c.metric("Cambio previsto",f"{pred.ridge-ultimo.tasa:+.1f} puntos")
serie,evaluacion,asistente = st.tabs(["Evolución","Evaluación","Asistente"])
with serie:
    st.subheader(f"Histórico de {estado}")
    st.line_chart(hist,x="periodo",y="tasa",y_label="Participación (%)",color="#00776C")
    st.caption("Fuente: INEGI, ENOE. Estimaciones trimestrales ponderadas con el factor de expansión.")
    st.download_button("Descargar base estatal completa", (ROOT/"datos/participacion.csv").read_bytes(),"participacion.csv","text/csv")
with evaluacion:
    st.subheader("¿Cuánto se equivoca el pronóstico?")
    st.write("Simulamos cuatro pronósticos sucesivos de un trimestre. Para cada fecha, Ridge aprendió solo de trimestres anteriores. La referencia repite la última tasa observada en cada estado.")
    st.write(f"Error absoluto medio sobre {len(prueba)} observaciones estatales: Ridge **{errores[0]:.2f}** puntos porcentuales y referencia **{errores[1]:.2f}**.")
    t = prueba[prueba.ent==ent][["periodo","real","ridge","anterior"]].copy()
    t["periodo"] = t.periodo.astype(str)
    st.dataframe(t.rename(columns={"real":"Observado (%)","ridge":"Ridge (%)","anterior":"Referencia (%)"}),hide_index=True)
with asistente:
    st.subheader("Pregunta por el resultado de tu entidad")
    key = os.getenv("GROQ_API_KEY")
    if not key:
        key = st.text_input("Clave de Groq para esta sesión",type="password")
    pregunta = st.text_input("Pregunta",placeholder="¿Cómo interpreto el cambio previsto?",max_chars=600)
    if st.button("Consultar a Groq",disabled=not(key and pregunta)):
        contexto = f"{estado}. Última tasa: {ultimo.tasa:.2f}% ({ultimo.periodo}). Pronóstico: {pred.ridge:.2f}% ({pred.periodo}). MAE conjunto Ridge {errores[0]:.2f} y referencia {errores[1]:.2f} puntos. Fuente ENOE, mujeres de 15 años o más."
        try:
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",headers={"Authorization":f"Bearer {key}"},json={"model":os.getenv("GROQ_MODEL","llama-3.3-70b-versatile"),"messages":[{"role":"system","content":"Explica en español los resultados de la ENOE. Usa solo estos datos. Distingue observación y predicción. Evita atribuir causas. "+contexto},{"role":"user","content":pregunta}],"max_tokens":400},timeout=35)
            r.raise_for_status()
            st.write(r.json()["choices"][0]["message"]["content"])
        except (requests.RequestException,ValueError,KeyError,IndexError):
            st.error("La consulta a Groq falló. Comprueba la clave, la cuota y la disponibilidad del modelo.")

