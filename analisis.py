import numpy as np
import pandas as pd
import igraph as ig
import matplotlib.pyplot as plt

edf = pd.read_csv("edges.csv", encoding="utf-8-sig")
nodes = pd.read_csv("nodes.csv", encoding="utf-8-sig")["name"].tolist()
print(f"{len(nodes)} nodos | {len(edf)} aristas cargados de edges.csv/nodes.csv")

g = ig.Graph.DataFrame(edf[["src", "dst"]], directed=False, use_vids=False)
g.simplify(multiple=True, loops=True)

print("\n" + "=" * 60); print("MÉTRICAS GLOBALES"); print("=" * 60)
comp = g.connected_components()
deg = g.degree()
giant = comp.giant()
avg_path = giant.average_path_length()
clustering = g.transitivity_undirected(mode="zero")

print(f"Nodos: {g.vcount()} | Aristas: {g.ecount()}")
print(f"Densidad: {g.density():.4f}")
print(f"Clustering global: {clustering:.3f}")
print(f"Componente gigante: {giant.vcount()}/{g.vcount()} ({giant.vcount()/g.vcount():.0%})")
print(f"Camino promedio (componente gigante): {avg_path:.2f}")
print(f"Grado promedio: {np.mean(deg):.2f}")

# Hubs y centralidades adicionales
betw = g.betweenness()
close = g.closeness()
cent_df = pd.DataFrame({
    "entity": g.vs["name"], "degree": deg, "betweenness": betw, "closeness": close,
})
print("\nTop 10 por grado:")
print(cent_df.sort_values("degree", ascending=False).head(10).to_string(index=False))
print("\nTop 10 por intermediación (betweenness) — puentes entre grupos:")
print(cent_df.sort_values("betweenness", ascending=False).head(10).to_string(index=False))
print("\nTop 10 por cercanía (closeness):")
print(cent_df.sort_values("closeness", ascending=False).head(10).to_string(index=False))
cent_df.to_csv("centralidades.csv", index=False, encoding="utf-8-sig")
print("\nGuardado centralidades.csv")

# Comunidades (Leiden + modularidad)
part = giant.community_leiden(objective_function="modularity")
print(f"\nComunidades (Leiden): {len(part)} | Modularidad Q = {part.modularity:.3f}")
for i, com in enumerate(part):
    members = [giant.vs[idx]["name"] for idx in com]
    print(f"  Comunidad {i} ({len(members)} miembros): {', '.join(members[:8])}"
          f"{' ...' if len(members) > 8 else ''}")

# Distribución de grado
degrees = np.array(deg)
vals, counts = np.unique(degrees, return_counts=True)
plt.figure(figsize=(7, 5))
plt.loglog(vals, counts, "o", markersize=6)
plt.xlabel("Grado (k)"); plt.ylabel("Frecuencia")
plt.title("Distribución de grado (log-log)")
plt.tight_layout(); plt.savefig("degree_distribution.png", dpi=150)
print("\nGuardado degree_distribution.png")

cv = np.std(degrees) / np.mean(degrees)
print(f"Coeficiente de variación del grado: {cv:.2f} "
      f"({'alta heterogeneidad -> compatible con scale-free' if cv > 1 else 'heterogeneidad moderada/baja'})")

# Comparación small-world contra grafo aleatorio equivalente
random_g = ig.Graph.Erdos_Renyi(n=g.vcount(), m=g.ecount())
random_g.simplify(multiple=True, loops=True)
rand_clust = random_g.transitivity_undirected(mode="zero")
rand_giant = random_g.connected_components().giant()
rand_path = rand_giant.average_path_length() if rand_giant.vcount() > 1 else float("nan")

print(f"\nComparación con grafo aleatorio equivalente (Erdos-Renyi):")
print(f"  Clustering real: {clustering:.3f} vs aleatorio: {rand_clust:.3f}")
print(f"  Camino promedio real: {avg_path:.2f} vs aleatorio: {rand_path:.2f}")
if clustering > rand_clust and avg_path <= rand_path * 1.5:
    print("  -> Clustering alto + camino corto = compatible con propiedad SMALL-WORLD")

# Robustezm ataque dirigido vs aleatorio
def giant_fraction_after_removal(graph, order):
    gg = graph.copy()
    n0 = gg.vcount()
    fracs = [gg.connected_components().giant().vcount() / n0]
    for v in order:
        try:
            gg.delete_vertices([v])
        except Exception:
            continue
        fracs.append(0 if gg.vcount() == 0 else gg.connected_components().giant().vcount() / n0)
    return fracs

deg_order = np.argsort(degrees)[::-1]
rng = np.random.default_rng(42)
rand_order = rng.permutation(g.vcount())

frac_targeted = giant_fraction_after_removal(g, deg_order)
frac_random = giant_fraction_after_removal(g, rand_order)

plt.figure(figsize=(7, 5))
plt.plot(np.linspace(0, 1, len(frac_targeted)), frac_targeted, label="Ataque dirigido (por grado)")
plt.plot(np.linspace(0, 1, len(frac_random)), frac_random, label="Eliminación aleatoria")
plt.xlabel("Fracción de nodos eliminados")
plt.ylabel("Fracción del componente restantes")
plt.title("Robustez de la red: ataque dirigido vs. aleatorio")
plt.legend(); plt.tight_layout()
plt.savefig("robustez.png", dpi=150)
print("\nrobustez")
