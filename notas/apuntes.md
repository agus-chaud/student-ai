# AI Engineering — apuntes

## Nivel 0 — Fundamentos (2026-12-29)

**Problema que resuelve:** tener Python sólido y saber qué es un token y un embedding antes de llamar modelos.

**3 ideas indispensables**
1. Los type hints y los tests hacen visibles los errores antes de producción.
2. Un embedding convierte texto en números para medir parecido de significado (base de RAG).
3. Un modelo ya entrenado se usa en pocas líneas; lo difícil es el sistema alrededor.

**Qué corrió:** typing_demo, embeddings_intro, lab_final (exit 0) y test_demo (20 passed). En el ejemplo, dos frases sobre IA dieron 0.489 de similitud y una sobre café 0.206.

**Trampas:** la imagen `python:3.12` pasó a Debian trixie y rompe Docker en el Codespace (ver DEC-001).

**Pendiente (no se corrió):** dataclasses_demo, async_demo, context_managers, packaging_demo, tokenization, transformers_intro, mypy.

**Para profundizar:** level-0, section-8 (embeddings), section-9 (transformers), section-3 (async).

## Nivel 1 — LLM Engineering (2026-12-29)

**Problema que resuelve:** usar un modelo como servicio y hacer que responda con tus datos.

**3 ideas indispensables**
1. El modelo se llama por API; el prompt y la temperatura gobiernan la respuesta.
2. Los embeddings y una base vectorial (ChromaDB) buscan por significado.
3. RAG = indexar, recuperar, generar. La calidad depende de cómo partís los documentos.

**Qué corrió:** ollama_hello, embeddings_demo, chroma_demo, rag_pipeline y librarian (exit 0). Pregunta fuera del contexto respondió "No tengo informacion sobre eso".

**Trampas**
- llama3.2 inventó: definió un LLM como "Llave de Lenguaje Artificial" (sin RAG) y RAG como "Reader, Actor, Generator" (con RAG). RAG reduce la invención, no la elimina.
- Los scripts usan rutas relativas: correr desde `level-1/`, no desde `labs/`.
- rag_pipeline y librarian comparten la colección "conocimiento": librarian reusa el índice sin fuentes y falla con `TypeError`. Se apartó `data/chroma_db` a `data/chroma_db.rag`.
- El rag_pipeline del repo indexa 16 párrafos; el material del curso muestra 7.

**Pendiente (no se corrió):** prompt_basics, prompt_advanced, parameters_demo, cloud_openai, cloud_anthropic (claves pagas), tokens_demo, chat_history.

**Para profundizar:** level-1, section-13 (RAG), section-14 (librarian), section-11 (embeddings), section-12 (ChromaDB).

### Nivel 1 — profundización: por qué el RAG inventó

**Verificado sobre el índice de rag_pipeline**, pregunta "¿Cual es la ventaja del RAG?" (distancia: menor = más parecido):

| Puesto | Distancia | Párrafo |
|---|---|---|
| 1 | 0.636 | solo el título "Como funciona el RAG" (no aporta datos) |
| 2 | 0.898 | Ventana de contexto |
| 3 | 0.915 | Introducción del archivo |
| 5 | 1.037 | **"La ventaja del RAG es..." (la respuesta: quedó afuera del top 3)** |

- **Chunking:** cortar en cada línea en blanco separa el título de su contenido. librarian pega el título como fuente y sí recuperó la respuesta.
- **Top-n:** la base siempre devuelve n resultados, sirvan o no.
- **Modelo de embeddings:** rag_pipeline y librarian usan el de ChromaDB por defecto (all-MiniLM-L6-v2), no nomic-embed-text. Está entrenado sobre todo en inglés.
- **Para probar más adelante:** unir título y texto, subir n, cambiar el modelo de embeddings; medir en qué puesto queda la respuesta.

**Experimento (rag_pipeline_v2.py): título unido a su texto**
- 16 párrafos pasan a 6 secciones. La sección con la respuesta subió del puesto 5 al 2 y la respuesta fue correcta.
- Contra: "Cual es la capital de Francia?" contestó "París", cuando antes respondió "No tengo informacion sobre eso". La regla "solo contexto" del prompt no está garantizada.
- Una sola corrida por pregunta. Pendiente: repetir con varias preguntas y otro modelo de embeddings.

## Nivel 2 — De script a servicio (2026-12-29)

**Problema que resuelve:** que otros programas usen tu RAG, igual en cualquier máquina.

**3 ideas indispensables**
1. Una API (FastAPI) expone el RAG por HTTP; Pydantic rechaza pedidos mal formados.
2. Docker empaqueta código y librerías para que corra igual en otro lado.
3. Sin versiones fijadas, "igual en otro lado" no se cumple.

**Qué corrió:** 5 tests en verde; API con /health, /api/index (9) y /api/ask ("Buenos Aires", con fuentes); pedido vacío devolvió 422; contenedor con las mismas respuestas y /metrics con 0 errores (ask 3.0 s).

**Trampas:** el contenedor instaló tokenizers 1.0.1 (afuera había 0.23.3) y falló al indexar con `no attribute 'enable_truncation'`. Ver DEC-003.

**Pendiente (no se corrió):** CI/CD con GitHub Actions (necesita push), cost_report.py, deploy_librarian.

**Para profundizar:** level-2, sections de empaquetado (1), Dockerfile y Compose (5 y 6), tests (7), CI/CD (8).

### Nivel 2 — profundización: qué le falta para producción

- **Los tests no vieron el fallo:** corrieron fuera del contenedor, y el test de /api/ask reemplaza al modelo por uno falso (monkeypatch). Prueban la API, no el sistema real.
- **Volumen y base de conocimiento:** la imagen copia `data/` y Compose monta un volumen encima de `/code/data`. Docker copia el contenido de la imagen solo cuando el volumen está vacío, así que cambiar la base y reconstruir no la actualiza. **Probado:** agregué un dato, reconstruí, y quedó en la imagen (1 coincidencia) pero no en el contenedor (0); la API respondió "No tengo información". La base se restauró.
- **Sin autenticación:** cualquiera que llegue al puerto puede preguntar y reindexar.
- **Errores expuestos:** el 500 devuelve el texto interno de la excepción al cliente.
- **Para probar más adelante:** un test que levante la imagen y haga /api/index y /api/ask; cambiar la base y ver si el contenedor la toma.

## Nivel 3 — Agentes (2026-12-29)

**Problema que resuelve:** que el modelo decida qué hacer y use tus funciones, no solo que responda.

**3 ideas indispensables**
1. El modelo pide una herramienta; tu código la ejecuta.
2. Un agente repite pensar, actuar y mirar el resultado; MCP estandariza cómo se conectan las herramientas.
3. Un triage decide el camino (responder o derivar a un humano) y la memoria guarda la conversación en PostgreSQL.

**Qué corrió:** tool_calling (get_hora, suma 17+25=42), react_agent, mcp_client (get_hora, kb_search) y agent_final (la consulta urgente se derivó a un humano).

**Trampas**
- Cada nivel necesita su copia de `data/knowledge_base.md`; sin ella la herramienta kb_search de MCP falla, y el script igual termina con exit 0.
- agent_final necesita PostgreSQL levantado (`docker compose up -d postgres`).
- agent_final definió RAG como "Randomized Autoencoder": inventado. La clasificación fue correcta y la respuesta no.

**Pendiente (no se corrió):** planner, detective, multi_agent, memory_state, memory_pg, notebooks.

**Para profundizar:** level-3, tool calling, ReAct, MCP y el agente final.

### Nivel 3 — profundización: cómo está armado el agente final

- **No es un agente autónomo:** el código tiene un camino fijo (guardar, clasificar, responder o derivar). El modelo solo elige la categoría. ReAct sí deja que elija herramientas, con un tope de 5 pasos.
- **La memoria se guarda pero no se usa:** la respuesta se genera sin el historial. Una repregunta como "¿y sus ventajas?" no sabría de qué se habla. (Deducido del código, no probado.)
- **Derivar a un humano** es insertar una fila en la tabla `escalaciones`: nadie recibe un aviso.
- **Buen diseño:** si el clasificador devuelve algo raro, cae en "otro" y se deriva.
- **Para probar más adelante:** hacer una repregunta; pasar el historial al generar; avisar de verdad al escalar.

## Las 5 mejoras sobre la API (2026-12-29)

| | Antes | Después |
|---|---|---|
| Preguntas con respuesta | 7/7 | 7/7 |
| Preguntas sin respuesta (debe abstenerse) | 2/3 | 3/3 |
| Tests de la API / del contenedor | 5 / 0 | 13 / 3 |
| Cambiar la base de conocimiento | el contenedor no se enteraba | reiniciar alcanza |

1. **Evaluación:** `level-2/eval/` con 10 preguntas. Mide por palabra clave, así que no juzga la calidad de la redacción.
2. **Abstención en código:** si ni el párrafo más parecido baja de 1.05, no se llama al modelo.
3. **Versiones fijas y test del contenedor** con el modelo real.
4. **Base fuera del volumen** (`level-2/kb/`), montada de solo lectura y reindexada al arrancar.
5. **Clave obligatoria** (`X-API-Key`) y errores internos ocultos.

**Lo que se aprendió midiendo:** filtrar párrafo por párrafo con el umbral descartaba la respuesta correcta (estaba a 1.248). La evaluación lo detectó (6/7).

**Límites**
- El umbral se ajustó con las mismas 10 preguntas con las que se midió: falta probar con preguntas nuevas.
- El margen es chico: lo respondible llega a 0.99 y lo ajeno empieza en 1.13.
- Una pregunta del tema pero sin dato ("¿cuánto cuesta un curso?") pasa el filtro y depende del prompt.
- El evaluador da por buena una abstención aunque venga con texto de más.

## Cierre de la sesión (2026-12-29)

| Nivel | Estado |
|---|---|
| 0 Fundamentos | Camino central corrido |
| 1 LLM Engineering | Camino central corrido y profundizado |
| 2 Deployment | Camino central, profundizado y 5 mejoras; falta CI/CD y costos |
| 3 Agentes | Camino central corrido y profundizado |
| 4 Model Ops | Sin empezar (hay plan: bench_inference y bench_paths) |
| 5 Infra y producción | Sin empezar |

Ningún nivel quedó completo: en todos hay labs pendientes, listados arriba.

**5 temas para profundizar primero**
1. Evaluación de RAG: validar el umbral con preguntas nuevas.
2. Chunking y embeddings en español: probar un modelo multilingüe (level-1, section-11 y 13).
3. CI/CD que construya y pruebe la imagen (level-2, section-8).
4. Agentes: usar la memoria al responder y avisar de verdad al derivar (level-3).
5. Cuándo conviene fine-tuning frente a RAG (level-4).

**Para retomar:** rama `lab/ai-engineering` del fork `student-ai`; el Codespace queda detenido, no borrado.
