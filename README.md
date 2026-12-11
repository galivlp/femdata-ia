# FemData IA · Equipo VEGA

## Ejecutar la aplicación

Con Python 3.13, abre una terminal en esta carpeta y ejecuta:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

El panel incluye los datos preparados. Para reconstruir el CSV se requiere conexión a internet. Ejecuta `python preparar.py`. Para repetir la evaluación ejecuta `python modelo.py`.

## Datos y alcance

El catálogo gubernamental de la STPS documenta [Indicadores clave](https://datos.gob.mx/dataset/indicadores_clave). El recurso CSV del catálogo devolvió HTTP 403 durante la preparación. Los valores que usa este proyecto proceden directamente de las tablas sociodemográficas trimestrales SDEM de la [ENOE del INEGI](https://www.inegi.org.mx/programas/enoe/15ymas/). Cada fila del CSV incluye la URL del archivo oficial de origen.

Se seleccionaron entrevistas completas, residentes habituales o nuevos residentes, mujeres con edad conocida de 15 a 98 años y condición de actividad válida. El código 99 de edad se excluye. Por entidad y trimestre, la tasa es 100 por la suma de los factores trimestrales de las mujeres activas dividida entre la suma de los factores de todas las mujeres seleccionadas. Son estimaciones de encuesta. Los campos mujeres y activas son totales poblacionales ponderados.

El periodo de estudio elegido es 2023–2025. El pronóstico para 2026-T1 es un ejercicio histórico a partir de ese corte. Las entradas son entidad, trimestre del año y tasas de uno y cuatro trimestres atrás. La salida es la tasa del trimestre objetivo. Ridge usa penalización 1. La prueba avanza trimestre a trimestre durante 2025. El MAE promedia el error absoluto con el mismo peso para cada entidad y trimestre. El modelo describe patrones temporales y no identifica causas ni produce decisiones sobre personas.

## Asistente local

El asistente recibe la pregunta, la entidad y los indicadores agregados mostrados. La clave puede introducirse en el campo protegido de la sesión o configurarse en el servidor con GROQ_API_KEY. GROQ_MODEL permite cambiar el modelo.


