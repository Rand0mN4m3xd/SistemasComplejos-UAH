import re
import pandas as pd
import kuzu
from google import genai
from google.genai import types

GEMINI_API_KEY = "AQ.Ab8RN6KZkYtc0]]]]"
MODEL = "gemini-3.1-flash-lite"

edf = pd.read_csv("edges.csv", encoding="utf-8-sig")
nodes = pd.read_csv("nodes.csv", encoding="utf-8-sig")["name"].tolist()
print(f"{len(nodes)} nodos | {len(edf)} aristas cargados")

kdb = kuzu.Database(":memory:")
conn = kuzu.Connection(kdb)
conn.execute("CREATE NODE TABLE Entidad(name STRING, PRIMARY KEY(name))")
node_df = pd.DataFrame({"name": nodes})
conn.execute("COPY Entidad FROM node_df")

def reltype(t):
    return re.sub(r"[^A-Za-z0-9_]", "_", str(t).upper()) or "REL"

tmap = {t: reltype(t) for t in sorted(edf["rel"].unique())}
created = set()
for t, tt in tmap.items():
    if tt not in created:
        conn.execute(f"CREATE REL TABLE {tt}(FROM Entidad TO Entidad)")
        created.add(tt)
    sub = edf[edf["rel"] == t].rename(columns={"src": "from", "dst": "to"})[["from", "to"]]
    conn.execute(f"COPY {tt} FROM sub")

print(f"Kùzu: {len(nodes)} entidades, {len(edf)} relaciones en {len(created)} tablas por tipo.")

def cypher(cy, params=None):
    return (conn.execute(cy, params) if params else conn.execute(cy)).get_as_df()

print("\nGrado por entidad (Cypher, top 10):")
print(cypher("""MATCH (e:Entidad)-[r]-() RETURN e.name AS entidad, count(*) AS grado
    ORDER BY grado DESC LIMIT 10""").to_string(index=False))

print("\nRelaciones por tipo:")
print(cypher("MATCH ()-[r]->() RETURN label(r) AS tipo, count(*) AS n ORDER BY n DESC").to_string(index=False))

top2 = cypher("""MATCH (e:Entidad)-[r]-() RETURN e.name AS n, count(*) AS d
  ORDER BY d DESC LIMIT 2""")["n"].tolist()
if len(top2) == 2:
    p = cypher("""MATCH p = (x:Entidad {name:$a})-[* SHORTEST 1..10]-(y:Entidad {name:$b})
      RETURN length(p) AS saltos, list_transform(nodes(p), z -> z.name) AS cadena""",
      {"a": top2[0], "b": top2[1]})
    print(f"\nCamino más corto entre los 2 hubs principales ({top2[0]} — {top2[1]}):")
    print(p.to_string(index=False))

#Text2Cypher
_client = genai.Client(api_key=GEMINI_API_KEY)
rtypes = ", ".join(sorted({reltype(t) for t in edf["rel"].unique()}))
SCHEMA = ("Base de datos Kùzu (Cypher). Nodo: (:Entidad {name}). Hay una TABLA de "
          "relación por tipo; las etiquetas de relación son: " + rtypes + ". Ejemplo: "
          "(:Entidad)-[:ALIADO_DE]->(:Entidad). Usa label(r) para el tipo y "
          "-[* SHORTEST 1..10]- para caminos. Devuelve UNA sola consulta Cypher, sin markdown.")

def _clean(t):
    return re.sub(r"\n?```$", "", re.sub(r"^```[a-zA-Z]*\n?", "", t.strip())).strip()

def preguntar(q):
    resp = _client.models.generate_content(
        model=MODEL, contents=q,
        config=types.GenerateContentConfig(
            system_instruction="Traduce preguntas a Cypher de Kùzu.\n" + SCHEMA,
            temperature=0),
    )
    cy = _clean(resp.text)
    try:
        rows = conn.execute(cy).get_as_df().to_dict("records")
    except Exception as e:
        print(f"Error ejecutando Cypher generado: {e}\nCypher: {cy}")
        return []
    print(f"\nPregunta: {q}\nCypher generado:\n{cy}\nFilas: {rows[:10]}")
    return rows

print("\n" + "=" * 60); print("TEXT2CYPHER"); print("=" * 60)
preguntar("¿Qué entidad tiene más conexiones?")
preguntar("¿Cuántas relaciones de tipo aliado_de hay?")