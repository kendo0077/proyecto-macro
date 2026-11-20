# Guía breve para presentar MacroLab en clase

## ¿Qué hace la aplicación?

Toma el tipo de cambio FIX promedio mensual (en pesos por dólar) y el INPC general (índice de precios). Calcula **variaciones porcentuales mensuales** de ambas series y estima una **regresión lineal simple** por mínimos cuadrados ordinarios (MCO):

\[
Y_t = a + b X_t + u_t
\]

- **X:** variación porcentual mensual del FIX.
- **Y:** variación porcentual mensual del INPC general, es decir, inflación mensual.
- **a:** inflación estimada cuando X = 0.
- **b:** variación estimada de inflación, en puntos porcentuales, por cada 1% adicional de variación del FIX.
- **u:** parte no explicada por la recta.

## ¿Qué números muestra por defecto?

- **72** observaciones de enero de 2020 a diciembre de 2025; diciembre de 2019 es la base para calcular la variación de enero de 2020.
- **Recta:** `Y estimada = 0.4179 - 0.0236 X`.
- **R² = 0.0563:** la recta explica el **5.63% de la variabilidad observada** de la inflación mensual de la muestra. **No** significa que el FIX cause el 5.63% de la inflación.
- **Pendiente b = −0.0236:** para una variación del FIX un punto porcentual mayor, la inflación mensual estimada es **0.0236 puntos porcentuales menor** dentro de esa muestra. **No** prueba que depreciar el peso reduzca causalmente la inflación.
- **Valor p clásico = 0.0448:** menor que 0.05, por lo que la prueba clásica rechaza una pendiente poblacional igual a cero, bajo sus supuestos.
- **Valor p HAC (2) = 0.1251:** no rechaza al 5%. **La inferencia no es robusta** a este ajuste de los errores estándar.
- **Prueba sin marzo y abril de 2020:** b ≈ **+0.0096**, p clásico ≈ **0.529**, n = **70**. La pendiente cambia de signo y ya no es significativa.

## ¿Por qué resaltamos marzo y abril de 2020?

Las variaciones registradas en la base son:

- **Marzo de 2020:** FIX **+18.75%**, inflación mensual **−0.05%**.
- **Abril de 2020:** FIX **+8.43%**, inflación mensual **−1.01%**.

Son observaciones de fuertes depreciaciones que coincidieron con cambios negativos del INPC en esos meses. **Coincidieron**, pero la regresión no demuestra una relación causal.

## Dos conceptos que no deben confundirse

- **Retrasar X uno o dos meses** significa comparar la inflación de un mes con las variaciones del FIX de uno o dos meses antes. Se está estimando una **nueva regresión simple**.
- **HAC con dos rezagos** solo cambia el cálculo de la incertidumbre del modelo porque permite autocorrelación residual de corto plazo. **No retrasa X, no mueve los puntos y no cambia b o R².**

## Si el profesor pregunta por las fuentes

La aplicación usa el archivo preparado para el proyecto: 73 valores mensuales en niveles. Referencias: INEGI (https://www.inegi.org.mx/temas/inpc/) y Banxico, SIE CF86 (https://www.banxico.org.mx/SieInternet/consultarDirectorioInternetAction.do?accion=consultarCuadro&idCuadro=CF86). **La tabla no es una descarga directa autenticada de los portales, y falta cotejar completamente el FIX de 2024–2025**. Para cerrar el trabajo, deben descargarse y cotejarse todos los meses, registrando identificador de serie, fecha y enlace exacto de consulta.

## ¿Qué aporta a la investigación?

La aplicación permite mostrar que el traspaso cambiario no debe confundirse con la asociación del mismo mes. Los resultados pueden depender de choques extraordinarios, rezagos y otras variables omitidas. Por eso conviene interpretar la regresión junto con la teoría del traspaso parcial, la rigidez de precios y los estudios de Banxico.
