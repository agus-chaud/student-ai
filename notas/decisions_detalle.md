# Registro de Decisiones Técnicas — detalle completo

**Este es el archivo de detalle.** `decisions.md` tiene el índice, el resumen
corto de cada decisión y la lista de pendientes reales — es el que conviene
leer primero. Acá está el razonamiento completo de cada una: alternativa
descartada, cifras exactas, lección aprendida y código afectado. Mismos IDs que
`decisions.md`, en el mismo orden. Las decisiones superadas NO se borran.

---

## DEC-001: Fijar la imagen del Codespace en Python 3.12 bookworm

**Área:** setup | **Fase:** nivel 0 | **Fecha:** 2026-12-29 | **Estado:** Vigente

**Decisión:** usar `devcontainers/python:3.12-bookworm` (Debian 12) en mi fork.

**Alternativa descartada:** dejar `python:3.12` y poner `"moby": false` en la feature docker-in-docker.

**Por qué la descartamos:** `python:3.12` hoy apunta a Debian trixie, donde la feature no puede instalar `moby` y el build falla (el Codespace queda en modo recovery, sin Docker). Fijar la versión cambia 1 línea y mantiene el Docker que espera el curso. `"moby": false` cambia la distribución de Docker instalada; no se probó.

**Conclusión:** Siempre fijar la versión de Debian en las imágenes de devcontainer; si un Codespace arranca sin Docker, revisar primero `creation.log`.

**Código afectado:** `.devcontainer/devcontainer.json` (sin commit).

---

## DEC-002: Partir la base de conocimiento por sección

**Área:** modelado | **Fase:** nivel 1 | **Fecha:** 2026-12-29 | **Estado:** Vigente

**Decisión:** cada pedazo del RAG es un título `##` con todo su texto (6 pedazos).

**Alternativa descartada:** cortar en cada línea en blanco (16 pedazos).

**Por qué la descartamos:** dejaba títulos solos; el párrafo con la respuesta quedó 5.º con top 3 y el modelo inventó. Por sección subió al 2.º y respondió bien.

**Conclusión:** Nunca separar un título de su texto; medir en qué puesto queda la respuesta antes de tocar el prompt o el modelo.

**Lección aprendida:** en la misma prueba, una pregunta fuera del contexto se contestó de memoria ("París"). Un solo intento por pregunta.

**Código afectado:** `level-1/labs/rag_pipeline_v2.py` (experimento, sin commit).

---

## DEC-003: Limitar tokenizers a menos de 1.0 en la API

> ⚠️ **SUPERADA por DEC-007** (2026-12-29) — se fijaron versiones exactas. Ver DEC-007.

**Área:** despliegue | **Fase:** nivel 2 | **Fecha:** 2026-12-29 | **Estado:** Superada por DEC-007

**Decisión:** agregar `tokenizers<1.0` a `level-2/requirements.txt`.

**Alternativa descartada:** dejar la versión libre.

**Por qué la descartamos:** la imagen instaló 1.0.1, sin `enable_truncation`, y `/api/index` devolvió 500. Fuera del contenedor (0.23.3) funcionaba.

**Conclusión:** Siempre fijar versiones de las librerías que entran a una imagen, y probar el contenedor, no solo el código local.

**Código afectado:** `level-2/requirements.txt` (sin commit).

---

## DEC-004: Abstenerse según el párrafo más parecido

**Área:** evaluacion | **Fase:** mejoras | **Fecha:** 2026-12-29 | **Estado:** Vigente

**Decisión:** si la distancia del párrafo más cercano supera 1.05, responder "No tengo informacion sobre eso" sin llamar al modelo.

**Alternativa descartada:** filtrar cada párrafo por distancia, o dejar la abstención solo al prompt.

**Por qué la descartamos:** filtrar uno por uno bajó la evaluación a 6/7 (la respuesta estaba a 1.248). Solo con el prompt, la pregunta sobre Francia se contestaba (2/3).

**Conclusión:** Siempre medir con preguntas con y sin respuesta antes de fijar un umbral, y revisarlo al cambiar la base o el modelo de embeddings.

---

## DEC-005: La API exige clave y falla cerrada

**Área:** despliegue | **Fase:** mejoras | **Fecha:** 2026-12-29 | **Estado:** Vigente

**Decisión:** cabecera `X-API-Key`; sin `API_KEY` configurada responde 503 y Compose no levanta. `/health` queda abierta.

**Alternativa descartada:** dejar la API abierta si no hay clave.

**Por qué la descartamos:** un olvido de configuración la dejaría pública, con `/api/index` incluido.

**Conclusión:** Nunca arrancar abierto por falta de configuración; nunca devolver el texto de una excepción al cliente.

---

## DEC-006: La base de conocimiento fuera del volumen de datos

**Área:** despliegue | **Fase:** mejoras | **Fecha:** 2026-12-29 | **Estado:** Vigente

**Decisión:** `level-2/kb/` montada de solo lectura en `/code/kb`, reindexada al arrancar.

**Alternativa descartada:** copiarla en `data/`, debajo del volumen.

**Por qué la descartamos:** al reconstruir, el volumen viejo tapaba el archivo nuevo (imagen 1 coincidencia, contenedor 0).

**Conclusión:** Nunca poner datos que se actualizan debajo de un volumen que persiste; reindexar y comprobar con una pregunta.

---

## DEC-007: Fijar versiones exactas en la API

**Área:** despliegue | **Fase:** mejoras | **Fecha:** 2026-12-29 | **Estado:** Vigente

**Decisión:** todas las dependencias de `level-2/requirements.txt` con `==`, las probadas.

**Alternativa descartada:** rangos con `>=` y un límite solo para tokenizers.

**Por qué la descartamos:** una versión nueva ya había roto la imagen sin cambiar el código.

**Conclusión:** Siempre fijar versiones exactas en lo que entra a una imagen y correr el test del contenedor al subirlas.

**Reemplaza a:** DEC-003

---
