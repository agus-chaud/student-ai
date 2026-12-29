# level-1/data/knowledge_base.md
# Base de conocimiento de ejemplo — Sistemas IA

Este archivo es la "memoria" del sistema RAG. El pipeline lo
indexa por parrafos (separados por linea en blanco) y responde
preguntas usando solo su contenido.

## Que es una API REST

Una API REST es un estilo de arquitectura para servicios web que
usa HTTP como protocolo de comunicacion. Los recursos se identifican
con URLs y se manipulan con los verbos HTTP: GET para leer, POST
para crear, PUT para actualizar y DELETE para eliminar.

REST es stateless: cada peticion contiene toda la informacion
necesaria para procesarse, sin estado guardado en el servidor.

## Como funciona el RAG

RAG (Retrieval Augmented Generation) es un patron que combina
recuperacion de informacion con generacion de texto. Primero se
indexan documentos en una base vectorial convirtiendo cada parrafo
en un embedding. Cuando llega una pregunta, se convierte en
embedding y se buscan los parrafos mas similares. Esos parrafos se
inyectan en el prompt del LLM como contexto, y el modelo genera la
respuesta basada solo en esa informacion.

La ventaja del RAG es que el modelo no necesita haber visto el
contenido en su entrenamiento: la informacion viaja en el prompt.

## Embeddings

Un embedding es una representacion numerica de un texto: un vector
de numeros que captura su significado. Textos con significados
similares producen vectores cercanos. Se miden con similitud coseno
o distancia euclidiana.

## Prompt engineering

El prompt engineering es la disciplina de disenar las instrucciones
que se le dan a un LLM. Incluye definir el rol del modelo (system
prompt), dar ejemplos (few-shot) y pedir formatos estructurados.

## Ventana de contexto

La ventana de contexto es la cantidad maxima de tokens que un modelo
puede procesar de una vez. Incluye el prompt completo y la respuesta
generada. Los sistemas RAG existen en parte por esto: no se puede
enviar toda una base de conocimiento, solo los pedazos relevantes.

## Z2H Academy

Z2H Academy es una plataforma de educacion tecnica que forma
ingenieros de IA mediante proyectos practicos. Fue fundada en 2024
por el equipo de Z2H, y su sede central esta en Buenos Aires,
Argentina.
