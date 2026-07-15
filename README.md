# Análisis de Redes Complejas — Shingeki no Kyojin [README HECHO CON DEEPSEEK FLASH V4 EN CLI OPENCODE]

**Asignatura:** Sistemas Complejos  
**Universidad:** Universidad de Alberto Hurtado (UAH)  
**Curso:** 2025–2026

## Integrantes

- Vicente Álvarez
- Mateo Sanchez
- Ricardo Pezoa

## Descripción

Este proyecto aplica conceptos de **sistemas complejos** y **teoría de redes** sobre el universo narrativo de *Attack on Titan (Shingeki no Kyojin)*. Se construye un grafo de conocimiento a partir del resumen de la obra, se visualiza de forma estática e interactiva, y se analizan sus propiedades como red compleja: centralidades, detección de comunidades, propiedad de mundo pequeño, distribución de grados y robustez frente a fallos y ataques.

## Flujo de trabajo

```
resumen_shingeki.txt
        │
        ▼  (mian_.py — extracción de triplas con Gemini API)
kg_triples.json
        │
        ▼  (view_image.py — canonicalización y generación de nodos/aristas)
nodes.csv / edges.csv
        │
        ├──▶ analisis.py — métricas, comunidades, robustez, degree distribution
        ├──▶ view_html.py — grafo interactivo (pyvis)
        └──▶ kuzu_analysis.py — base de datos de grafos (KuzuDB) + Text2Cypher
```

## Archivos del proyecto

### Datos de entrada

| Archivo                | Descripción                                             |
| ---------------------- | ------------------------------------------------------- |
| `resumen_shingeki.txt` | Resumen narrativo de Attack on Titan en español         |
| `kg_triples.json`      | Triplas entidad-relación extraídas mediante IA (Gemini) |
| `nodes.csv`            | Nodos del grafo (84 entidades)                          |
| `edges.csv`            | Aristas del grafo (199 relaciones)                      |

### Scripts

| Script             | Descripción                                                                   |
| ------------------ | ----------------------------------------------------------------------------- |
| `mian_.py`         | Extracción de triplas desde el resumen usando Gemini API                      |
| `view_image.py`    | Generación de grafo estático (igraph + NetworkX + matplotlib)                 |
| `view_html.py`     | Generación de grafo interactivo (pyvis / vis.js)                              |
| `analisis.py`      | Análisis completo de red: centralidades, comunidades, mundo pequeño, robustez |
| `kuzu_analysis.py` | Carga en KuzuDB y consultas Text2Cypher con Gemini                            |

### Librerías (frontend)

| Archivo                 | Descripción                                     |
| ----------------------- | ----------------------------------------------- |
| `lib/vis-9.1.2/`        | vis.js para visualización de redes en navegador |
| `lib/tom-select/`       | Tom Select para filtros en el grafo interactivo |
| `lib/bindings/utils.js` | Utilidades de resaltado y filtrado para vis.js  |

### Resultados

| Archivo                   | Descripción                                                         |
| ------------------------- | ------------------------------------------------------------------- |
| `grafo.png`               | Visualización estática del grafo                                    |
| `grafo_interactivo.html`  | Grafo interactivo para explorar en navegador                        |
| `centralidades.csv`       | Centralidades de grado, intermediación y cercanía                   |
| `degree_distribution.png` | Distribución de grados (escala log-log)                             |
| `robustez.png`            | Comparación de robustez ante fallos aleatorios vs ataques dirigidos |

## Requisitos

- Python 3.11+
- Dependencias: `pip install google-genai igraph networkx matplotlib pyvis kuzu`
- Clave de API de Google Gemini (para extracción de triplas y Text2Cypher)

## Cómo ejecutar

```bash
# 1. Extraer triplas desde el resumen (requiere API key)
python mian_.py

# 2. Generar nodos, aristas y grafo estático
python view_image.py

# 3. Generar grafo interactivo
python view_html.py

# 4. Ejecutar análisis de red completo
python analisis.py

# 5. (Opcional) Cargar en KuzuDB y consultar con lenguaje natural
python kuzu_analysis.py
```
