"""Aplicación web Flask para el diagnóstico académico HelpDesk AI."""

from __future__ import annotations

from io import BytesIO

from flask import Flask, jsonify, render_template, request, send_file
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

from knowledge import (
    AND_OR_STEPS,
    CAUSES,
    COMPONENTS,
    INCIDENTS,
    KNOWLEDGE_GRAPH,
    SOLUTIONS,
    SYMPTOMS,
    and_or_graph,
    breadth_first_search,
    depth_first_search,
    diagnose,
    generate_hypotheses,
    get_incident,
    inheritance_queries,
    match_incident,
    semantic_triples,
)

app = Flask(__name__)


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/catalog")
def catalog():
    return jsonify({
        "incidents": [
            {
                "id": item["id"],
                "title": item["title"],
                "symptoms": [SYMPTOMS[key] for key in item["symptoms"]],
            }
            for item in INCIDENTS
        ],
        "symptoms": sorted(set(SYMPTOMS.values())),
    })


@app.post("/api/diagnose")
def api_diagnose():
    payload = request.get_json(silent=True) or {}
    if not isinstance(payload, dict):
        return jsonify({"error": "El cuerpo de la solicitud debe ser un objeto JSON."}), 400
    try:
        incident = get_incident(payload["incident_id"]) if payload.get("incident_id") else match_incident(payload.get("symptom", ""))
        diagnosis = diagnose(incident)
        start = incident["symptoms"][0]
        diagnosis.update({
            "hypotheses": {
                "naive": generate_hypotheses(incident, informed=False),
                "informed": generate_hypotheses(incident, informed=True),
            },
            "dfs": depth_first_search(start, incident["cause"]),
            "bfs": breadth_first_search(start, incident["cause"]),
        })
        return jsonify(diagnosis)
    except (KeyError, ValueError) as error:
        return jsonify({"error": str(error)}), 400


@app.get("/api/semantic")
def api_semantic():
    return jsonify({
        "triples": semantic_triples(),
        "nodes": [
            {"id": node, **attrs}
            for node, attrs in KNOWLEDGE_GRAPH.nodes(data=True)
        ],
        "edge_count": KNOWLEDGE_GRAPH.number_of_edges(),
    })


@app.get("/api/inheritance")
def api_inheritance():
    return jsonify(inheritance_queries())


@app.get("/api/and-or")
def api_and_or():
    return jsonify(AND_OR_STEPS)


@app.get("/api/search/<algorithm>/<symptom_id>")
def api_search(algorithm: str, symptom_id: str):
    try:
        if algorithm == "dfs":
            result = depth_first_search(symptom_id)
        elif algorithm == "bfs":
            result = breadth_first_search(symptom_id)
        else:
            return jsonify({"error": "Algoritmo desconocido; usa dfs o bfs."}), 404
        return jsonify(result)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400


def _draw_graph(graph: nx.Graph, semantic: bool) -> BytesIO:
    figure, axis = plt.subplots(figsize=(15, 10))
    if semantic:
        labels = {node: attrs.get("label", node) for node, attrs in graph.nodes(data=True)}
        kinds = nx.get_node_attributes(graph, "kind")
        colors_by_kind = {
            "sintoma": "#f4b942",
            "componente": "#4c9f70",
            "causa": "#e76f51",
            "solucion": "#5b8def",
            "clase": "#9b72cf",
            "recurso": "#9aa0a6",
        }
        colors = [colors_by_kind.get(kinds.get(node), "#9aa0a6") for node in graph.nodes]
        pos = nx.spring_layout(graph, seed=17, k=1.1, iterations=70)
        nx.draw_networkx_nodes(graph, pos, node_color=colors, node_size=1050, ax=axis)
        nx.draw_networkx_edges(graph, pos, arrows=True, alpha=0.28, arrowsize=12, ax=axis)
        nx.draw_networkx_labels(graph, pos, labels=labels, font_size=7, ax=axis)
        axis.set_title("Red semántica HelpDesk AI")
    else:
        graph = and_or_graph()
        pos = {
            "Resolver incidencia": (0, 4),
            "Diagnosticar": (-4, 3),
            "Aplicar solución": (0, 3),
            "Verificar funcionamiento": (4, 3),
            "Identificar síntomas": (-5, 2),
            "Identificar componente afectado": (-3, 2),
            "Reiniciar servicio": (-1, 2),
            "Revertir último despliegue": (0, 2),
            "Escalar a segundo nivel": (1, 2),
        }
        labels = {node: f"{node}\n[{attrs['operator']}]" for node, attrs in graph.nodes(data=True)}
        nx.draw_networkx(graph, pos, labels=labels, node_color="#dce8f8", node_size=3400, font_size=8, arrows=True, ax=axis)
        axis.set_title("Descomposición AND/OR")
    axis.axis("off")
    figure.tight_layout()
    image = BytesIO()
    figure.savefig(image, format="png", dpi=150, bbox_inches="tight")
    plt.close(figure)
    image.seek(0)
    return image


@app.get("/graphs/semantic.png")
def semantic_graph_image():
    return send_file(_draw_graph(KNOWLEDGE_GRAPH, semantic=True), mimetype="image/png")


@app.get("/graphs/and-or.png")
def and_or_graph_image():
    return send_file(_draw_graph(and_or_graph(), semantic=False), mimetype="image/png")


if __name__ == "__main__":
    app.run(debug=True)
