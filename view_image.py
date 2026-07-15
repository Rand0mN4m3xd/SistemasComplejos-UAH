#Código generado parcialmente con deepseek flash v4 en el CLI de OpenCode
import json
from collections import Counter
import pandas as pd
import numpy as np
import igraph as ig
import networkx as nx
import matplotlib.pyplot as plt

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
    name = name.strip()
    return ALIASES.get(name, name)

edf = pd.DataFrame(data)
edf = edf.rename(columns={"origen": "src", "tipo": "rel", "destino": "dst"})

edf["src"] = edf["src"].apply(canon)
edf["dst"] = edf["dst"].apply(canon)

edf = edf[edf.src != edf.dst].drop_duplicates(['src', 'rel', 'dst']).reset_index(drop=True)

nodes = sorted(set(edf.src) | set(edf.dst))
print(f"{len(nodes)} nodos | {len(edf)} aristas (tras canonizar)")

g = ig.Graph.DataFrame(edf[['src', 'dst']], directed=False, use_vids=False)
g.simplify(multiple=True, loops=True)
comp = g.connected_components()
deg = g.degree()

print(f"\ncomponente gigante: {comp.giant().vcount()/g.vcount():.0%} de los nodos "
      f"| grado promedio {np.mean(deg):.1f} | clustering {g.transitivity_undirected(mode='zero'):.3f}")

hubs = pd.DataFrame({'entity': g.vs['name'], 'degree': deg}).sort_values('degree', ascending=False)
print("\ntop hubs:")
print(hubs.head(15).to_string(index=False))

edf.to_csv("edges.csv", index=False, encoding="utf-8", errors="ignore")
pd.DataFrame({"name": nodes}).to_csv("nodes.csv", index=False, encoding="utf-8", errors="ignore")

palette = ['#4c9be8', '#e4572e', '#29bf12', '#f3a712', '#8e44ad', '#17a2b8', '#d81159', '#9aa7b3']
rel_types = sorted(edf['rel'].unique())
rel_color = {t: palette[i % len(palette)] for i, t in enumerate(rel_types)}
dcount = Counter(list(edf.src) + list(edf.dst))

G = nx.MultiDiGraph()
for n in nodes:
    G.add_node(n, size=9 + 3 * dcount[n])
for r in edf.itertuples():
    G.add_edge(r.src, r.dst, color=rel_color[r.rel], label=r.rel)

pos = nx.spring_layout(G, k=0.6, seed=42)
plt.figure(figsize=(18, 14))

edge_colors = [G[u][v][0]['color'] for u, v in G.edges()]
node_sizes = [G.nodes[n]['size'] * 20 for n in G.nodes()]

nx.draw_networkx_edges(G, pos, edge_color=edge_colors, alpha=0.5, arrows=True, arrowsize=8)
nx.draw_networkx_nodes(G, pos, node_size=node_sizes, node_color='#dddddd', edgecolors='black')
nx.draw_networkx_labels(G, pos, font_size=6)

legend_handles = [plt.Line2D([0], [0], color=c, lw=2, label=t) for t, c in rel_color.items()]
plt.legend(handles=legend_handles, loc='upper left', fontsize=6)

plt.title(f"Grafo canonizado — {G.number_of_nodes()} nodos, {G.number_of_edges()} aristas")
plt.axis('off')
plt.tight_layout()
plt.savefig("grafo.png", dpi=200)
print("\nGuardado grafo.png")
plt.show()