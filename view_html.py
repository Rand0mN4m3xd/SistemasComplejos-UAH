#Código generado parcialmente con deepseek flash v4 en el CLI de OpenCode
import json
from collections import Counter
import pandas as pd
from pyvis.network import Network

CACHE_PATH = "kg_triples.json"

with open(CACHE_PATH, "r", encoding="utf-8", errors="ignore") as f:
    data = json.load(f)

print(f"{len(data)} triples cargados")

ALIASES = {
    "Eren Jaeger": "Eren Yeager",
    "Zeke Jaeger": "Zeke Yeager",
    "Levi Ackermann": "Levi Ackerman",
    "Kenny Ackerman": "Kenny Ackerman",
    "Armin Arlelt": "Armin Arlert",
    "Bertolt Hoover": "Bertholt Hoover",
    "Jean Kirstein": "Jean Kirschtein",
    "Connie Springer": "Conny Springer",
    "Titán Carguero": "Titán Carro",
    "Keith Sadies": "Keith Shadis",
}

def canon(name: str) -> str:
    return ALIASES.get(name.strip(), name.strip())

edf = pd.DataFrame(data)
edf = edf.rename(columns={"origen": "src", "tipo": "rel", "destino": "dst"})
edf["src"] = edf["src"].apply(canon)
edf["dst"] = edf["dst"].apply(canon)
edf = edf[edf.src != edf.dst].drop_duplicates(['src', 'rel', 'dst']).reset_index(drop=True)

nodes = sorted(set(edf.src) | set(edf.dst))
print(f"{len(nodes)} nodos | {len(edf)} aristas")

palette = ['#4c9be8', '#e4572e', '#29bf12', '#f3a712', '#8e44ad',
           '#17a2b8', '#d81159', '#9aa7b3', '#f15bb5', '#00bbf9',
           '#00f5d4', '#fee440', '#9b5de5']
rel_types = sorted(edf['rel'].unique())
rel_color = {t: palette[i % len(palette)] for i, t in enumerate(rel_types)}
dcount = Counter(list(edf.src) + list(edf.dst))

net = Network(
    height="900px",
    width="100%",
    directed=True,
    notebook=False,
    bgcolor="#111111",
    font_color="white",
)

for n in nodes:
    net.add_node(
        n,
        label=n,
        size=10 + 3 * dcount[n],
        title=f"{n} (grado: {dcount[n]})",
    )

for r in edf.itertuples():
    net.add_edge(
        r.src, r.dst,
        color=rel_color[r.rel],
        title=r.rel,
        label=r.rel,
        arrowStrikethrough=False,
    )

net.show_buttons(filter_=['physics'])

net.write_html("grafo_interactivo.html")
