# MacroLab — Tipo de cambio FIX e inflación en México

Aplicación académica interactiva creada para el proyecto de **Macroeconomía II, UNAM ENES León**, con regresión lineal simple por mínimos cuadrados ordinarios.

## Qué permite hacer

- Estudiar el periodo 2020–2025 (o cualquier subperiodo disponible).
- Calcular variaciones mensuales de FIX (X) e INPC general (Y) directamente desde los niveles.
- Estimar la ecuación `Y = a + b·X` por MCO; mostrar intercepto, pendiente, R², errores estándar, t, p e intervalos de confianza.
- Elegir errores estándar clásicos, robustos HC3 o HAC con dos rezagos.
- Visualizar dispersión, recta ajustada, evolución mensual, predicciones y residuos.
- Analizar de forma exploratoria un posible rezago económico de 0 a 3 meses.
- Comparar la muestra completa con un ejercicio que excluye marzo y abril de 2020.
- Descargar resultados y datos, o cargar una base actualizada en CSV.

## Opción instantánea: dashboard sin instalación

Abre `dashboard.html` con Chrome, Edge o Firefox. Funciona **sin internet ni instalar Python**. Permite mover fechas, rezagos económicos, método de errores estándar (MCO, HC3, HAC), excluir marzo y abril de 2020, ver gráficas y descargar la tabla calculada.

La versión Streamlit (`app.py`) permite además **cargar un CSV nuevo** y es la que puedes publicar en internet.

## Cómo ejecutarla en tu computadora

1. Instala Python 3.11 o 3.12.
2. Descarga este repositorio o descomprime el ZIP.
3. Abre una terminal dentro de esta carpeta y ejecuta:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Si usas Windows, también puedes hacer doble clic en `ABRIR_STREAMLIT_WINDOWS.bat` (necesitas Python instalado). Tu navegador abrirá la aplicación local, normalmente en `http://localhost:8501`.

## Cómo ponerla en internet con GitHub + Streamlit Community Cloud

1. Inicia sesión en GitHub y crea un repositorio nuevo, por ejemplo `macrolab-fix-inpc`.
2. Sube **el contenido de esta carpeta** a la raíz del repositorio; principalmente `app.py`, `analysis.py`, `datos_fix_inpc.csv`, `requirements.txt` y `.streamlit/config.toml`.
3. Entra en https://share.streamlit.io/ y selecciona **Create app / Deploy a public app**.
4. Elige tu repositorio, la rama principal y `app.py` como archivo principal.
5. Despliega y usa el enlace que genere Streamlit. Si el repositorio es público, revisa que no contenga información personal o privada.

**Importante:** el ZIP proporcionado es el proyecto listo para publicar, **no** significa que se haya subido ya a tu GitHub ni que la página esté en línea.

## Base de datos

Archivo: `datos_fix_inpc.csv`. Contiene 73 observaciones de niveles, de diciembre de 2019 a diciembre de 2025, de las que se obtienen 72 variaciones mensuales (enero de 2020–diciembre de 2025). Se usan las columnas:

| Columna | Unidad | Fuente de referencia |
|---|---|---|
| `fecha` | AAAA-MM | Calendario mensual |
| `FIX_promedio_mensual` | Pesos mexicanos por dólar estadounidense | Banco de México, SIE, cuadro CF86: https://www.banxico.org.mx/SieInternet/consultarDirectorioInternetAction.do?accion=consultarCuadro&idCuadro=CF86 |
| `INPC_general` | Índice, base histórica armonizada (2.ª quincena julio 2018 = 100) | INEGI: https://www.inegi.org.mx/temas/inpc/ |

**Trazabilidad:** la base incluida es la compilación que se preparó en este proyecto; la fecha de consulta declarada en el material es 19 de noviembre de 2026. No es una exportación autenticada directamente desde ambos portales. Los primeros años del FIX se cotejaron con compilaciones publicadas, pero **queda pendiente el cotejo integral directo del FIX para 2024–2025**. Se recomienda descargar y comparar los archivos directamente de Banxico e INEGI antes de la entrega. La aplicación permite sustituir el CSV sin modificar código.

## Interpretación principal

Con la muestra integrada, sin rezagos, se obtiene aproximadamente:

- Ecuación: inflación estimada = **0.4179 − 0.0236 × variación del FIX**.
- R² = **0.0563** (explica 5.63% de la variabilidad mensual observada).
- p convencional de pendiente = **0.0448**; p HAC con 2 rezagos = **0.1251**.
- Excluyendo marzo y abril de 2020: pendiente = **+0.0096**, p convencional = **0.5286**, n = **70**.

Estos son resultados **descriptivos de una regresión simple**, no medidas causales del traspaso de tipo de cambio ni de su efecto acumulado.

## Diferencia entre los dos tipos de rezago

- El control **«Rezago económico de X»** desplaza los datos de la variación cambiaria. Por ejemplo, X de enero se relaciona con Y de marzo si seleccionas 2 meses.
- La opción **«HAC (2 rezagos)»** modifica el cálculo de la incertidumbre de los coeficientes permitiendo autocorrelación de errores hasta dos rezagos. **No desplaza X ni cambia la recta**.

La elección de 2 rezagos HAC es una aproximación prudente de corto horizonte (dos meses) que debe tratarse como una decisión metodológica y validarse con análisis de sensibilidad, no como una longitud óptima demostrada.

## Pruebas automatizadas

```bash
python -m pip install pytest
python -m pytest -q
```

Estas pruebas confirman valores de la regresión original y verifican que la transformación, HAC y el análisis de sensibilidad son reproducibles.

---
Proyecto académico independiente. Las ligas de referencia son de los portales oficiales; el material no está afiliado a INEGI, Banxico o la UNAM.
