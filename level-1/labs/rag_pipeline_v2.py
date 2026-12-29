# level-1/labs/rag_pipeline_v2.py
"""Experimento: mismo RAG, pero cada titulo va unido a su texto. Correr desde level-1/."""
import chromadb
from rag_pipeline import generar

with open("data/knowledge_base.md", encoding="utf-8") as f:
    contenido = f.read()

secciones = ["## " + s.strip() for s in contenido.split("\n## ")[1:]]
client = chromadb.PersistentClient(path="data/chroma_db_v2")
coleccion = client.get_or_create_collection("conocimiento")
coleccion.upsert(documents=secciones, ids=[f"kb-{i}" for i in range(len(secciones))])
print(f"Indexadas {len(secciones)} secciones")

for pregunta in ["¿Cual es la ventaja del RAG?", "¿Que es una API REST?", "Cual es la capital de Francia?"]:
    r = coleccion.query(query_texts=[pregunta], n_results=3)
    print(f"\n--- {pregunta}")
    for d, x in zip(r["documents"][0], r["distances"][0]):
        marca = "  <== tiene la respuesta" if "La ventaja del RAG es" in d else ""
        print(f"  {x:.3f} {d.splitlines()[0]}{marca}")
    print("Respuesta:", generar(pregunta, r["documents"][0]))
