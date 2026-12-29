# librarian: RAG con citas, servido como API

Asistente que responde sobre una base de conocimiento propia y **se abstiene** cuando no tiene el dato.
Ejercicio del nivel 2 de un curso de AI Engineering, con mejoras propias.

## Resultados

Medido con las 10 preguntas de `eval/preguntas.jsonl`, con `llama3.2` en Ollama:

| | Versión del curso | Con las mejoras |
|---|---|---|
| Preguntas con respuesta | 7/7 | 7/7 |
| Preguntas sin respuesta (debe abstenerse) | 2/3 | 3/3 |

El umbral de abstención se ajustó con ese mismo conjunto, así que falta validarlo con preguntas nuevas.

## Decisiones

- **Abstención en código:** si el párrafo más cercano supera `MAX_DISTANCIA` (1.05), no se llama al modelo. Pedírselo solo en el prompt no alcanzó.
- **Un párrafo por sección,** con su título.
- **Base en `kb/`,** fuera del volumen de datos y reindexada al arrancar.
- **Clave obligatoria** y errores internos ocultos.
- **Versiones exactas** y test del contenedor con el modelo real.

El detalle está en [`../notas/decisions.md`](../notas/decisions.md).

## Uso

Necesita Ollama con `llama3.2` en `localhost:11434` (`docker compose up -d ollama` desde la raíz).

```bash
cd level-2/labs
export API_KEY=$(python -c "import secrets; print(secrets.token_hex(16))")
docker compose up -d --build

curl -X POST localhost:80/api/ask -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" -d '{"pregunta": "¿Que es un embedding?"}'
```

Para actualizar la base: editar `kb/knowledge_base.md` y `docker restart librarian-app`.

## Pruebas

Desde `level-2/`, con las dependencias de `requirements.txt`:

```bash
python -m pytest labs/test_api.py
LIBRARIAN_URL=http://localhost:80 python -m pytest labs/test_contenedor.py
python eval/evaluar.py
```
