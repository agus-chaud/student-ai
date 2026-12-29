# Registro de Decisiones Técnicas

Por qué se tomó cada decisión, el código ya explica qué se hizo.
Formato corto: decisión → por qué (con la cifra clave) → regla a futuro.

**El razonamiento completo, con todas las cifras, alternativas descartadas y
código afectado, está en [`decisions_detalle.md`](decisions_detalle.md)** —
mismos IDs, mismo orden. Las decisiones superadas no se borran de ninguno de
los dos archivos.

---

## Índice

| ID | Área | Decisión |
|----|------|----------|
| DEC-001 | setup | Imagen del Codespace fijada en Python 3.12 bookworm (Debian 12) |
| DEC-002 | modelado | RAG: partir por sección, la respuesta sube del puesto 5 al 2 |
| DEC-003 | despliegue | ⛔ *(Superada por DEC-007)* tokenizers<1.0: la 1.0.1 rompe la indexación en el contenedor |
| DEC-004 | evaluacion | Abstenerse si el párrafo más cercano supera 1.05 (3/3) |
| DEC-005 | despliegue | Clave obligatoria; sin configurar responde 503 |
| DEC-006 | despliegue | Base de conocimiento fuera del volumen, reindexada al arrancar |
| DEC-007 | despliegue | Versiones exactas en la API |

---

## Pendientes reales

| Decisión | Área |
|---|---|
| Revalidar el umbral 1.05 con preguntas que no se usaron para ajustarlo | evaluacion |

---

## Decisiones

**DEC-001 — Imagen del Codespace en bookworm.** Se usa `python:3.12-bookworm` en el fork. **Por qué:** la imagen sin fijar pasó a Debian trixie y Docker no se instala. **Regla:** fijar la versión de Debian; sin Docker, mirar `creation.log`.

**DEC-002 — Partir por sección.** Cada pedazo es un título con su texto. **Por qué:** cortando por línea en blanco la respuesta quedaba 5.ª con top 3. **Regla:** no separar títulos de su texto y revisar primero qué se recuperó.

**⛔ *(Superada por DEC-007)* DEC-003 — tokenizers<1.0.** Se limita la versión en la API. **Por qué:** la 1.0.1 dio error 500 al indexar solo dentro del contenedor. **Regla:** fijar versiones y probar la imagen.

**DEC-004 — Abstención por el más cercano.** Más de 1.05 y no se llama al modelo. **Por qué:** filtrar párrafo por párrafo daba 6/7 y solo el prompt 2/3. **Regla:** medir con preguntas con y sin respuesta.

**DEC-005 — Clave obligatoria.** Sin `API_KEY` la API responde 503. **Por qué:** un olvido no puede dejarla abierta. **Regla:** fallar cerrado y no exponer errores internos.

**DEC-006 — Base fuera del volumen.** `kb/` montada y reindexada al arrancar. **Por qué:** el volumen tapaba el archivo nuevo. **Regla:** datos que cambian, nunca bajo un volumen persistente.

**DEC-007 — Versiones exactas.** Todo con `==`. **Por qué:** una versión nueva rompió la imagen. **Regla:** fijar y probar el contenedor. Reemplaza a DEC-003.

---
