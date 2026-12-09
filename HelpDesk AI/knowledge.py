"""Modelo de conocimiento y algoritmos de diagnóstico de HelpDesk AI."""

from __future__ import annotations

from typing import Any
import unicodedata

import networkx as nx


COMPONENTS = {
    "servidor_web": "Servidor web",
    "base_datos": "Base de datos",
    "autenticacion": "Servicio de autenticación",
    "red": "Red",
}

INCIDENTS: list[dict[str, Any]] = [
    {"id": "inc-01", "title": "Página principal sin respuesta", "component": "servidor_web", "symptoms": ["pagina_no_carga", "timeout"], "cause": "worker_agotado", "solution": "reiniciar_web"},
    {"id": "inc-02", "title": "Error HTTP 502 al abrir el portal", "component": "servidor_web", "symptoms": ["http_502", "pagina_no_carga"], "cause": "proxy_sin_origen", "solution": "reiniciar_web"},
    {"id": "inc-03", "title": "Despliegue reciente devuelve error 502", "component": "servidor_web", "symptoms": ["http_502", "despliegue_fallido"], "cause": "despliegue_defectuoso", "solution": "revertir_despliegue"},
    {"id": "inc-04", "title": "Páginas lentas por saturación web", "component": "servidor_web", "symptoms": ["pagina_lenta", "timeout"], "cause": "worker_agotado", "solution": "reiniciar_web"},
    {"id": "inc-05", "title": "Consulta de datos expira", "component": "base_datos", "symptoms": ["consulta_lenta", "timeout"], "cause": "pool_conexiones", "solution": "liberar_conexiones"},
    {"id": "inc-06", "title": "Base de datos no responde", "component": "base_datos", "symptoms": ["bd_no_responde", "timeout"], "cause": "bd_sin_conectividad", "solution": "verificar_bd"},
    {"id": "inc-07", "title": "Conexiones a base de datos agotadas", "component": "base_datos", "symptoms": ["bd_no_responde", "error_conexion"], "cause": "pool_conexiones", "solution": "liberar_conexiones"},
    {"id": "inc-08", "title": "Error al guardar cambios", "component": "base_datos", "symptoms": ["error_escritura", "bd_no_responde"], "cause": "almacenamiento_lleno", "solution": "escalar_bd"},
    {"id": "inc-09", "title": "No puedo iniciar sesión", "component": "autenticacion", "symptoms": ["login_falla", "token_invalido"], "cause": "proveedor_identidad", "solution": "verificar_identidad"},
    {"id": "inc-10", "title": "Inicio de sesión intermitente", "component": "autenticacion", "symptoms": ["login_falla", "timeout"], "cause": "servicio_auth_caido", "solution": "reiniciar_auth"},
    {"id": "inc-11", "title": "Sesión expira inmediatamente", "component": "autenticacion", "symptoms": ["token_invalido", "sesion_expirada"], "cause": "reloj_desincronizado", "solution": "sincronizar_reloj"},
    {"id": "inc-12", "title": "Error al validar credenciales", "component": "autenticacion", "symptoms": ["login_falla", "error_credenciales"], "cause": "proveedor_identidad", "solution": "verificar_identidad"},
    {"id": "inc-13", "title": "Conexión de red interrumpida", "component": "red", "symptoms": ["red_falla", "sin_conexion"], "cause": "enlace_caido", "solution": "verificar_red"},
    {"id": "inc-14", "title": "Alta latencia entre servicios", "component": "red", "symptoms": ["red_lenta", "timeout"], "cause": "congestion_red", "solution": "verificar_red"},
    {"id": "inc-15", "title": "DNS no resuelve el portal", "component": "red", "symptoms": ["dns_falla", "pagina_no_carga"], "cause": "dns_incorrecto", "solution": "corregir_dns"},
    {"id": "inc-16", "title": "Pérdida de paquetes en la red", "component": "red", "symptoms": ["red_falla", "red_lenta"], "cause": "congestion_red", "solution": "escalar_red"},
]

SYMPTOMS = {
    "pagina_no_carga": "La página no carga",
    "timeout": "Tiempo de espera agotado",
    "http_502": "Error HTTP 502",
    "despliegue_fallido": "Error después de un despliegue",
    "pagina_lenta": "La página responde lentamente",
    "consulta_lenta": "Consulta de datos lenta",
    "bd_no_responde": "La base de datos no responde",
    "error_conexion": "Error de conexión",
    "error_escritura": "Error al guardar datos",
    "login_falla": "No puedo iniciar sesión",
    "token_invalido": "Token inválido",
    "sesion_expirada": "La sesión expira inmediatamente",
    "error_credenciales": "Error al validar credenciales",
    "red_falla": "La conexión de red falla",
    "sin_conexion": "Sin conexión",
    "red_lenta": "Red lenta o con pérdida de paquetes",
    "dns_falla": "El DNS no resuelve el dominio",
}

CAUSES = {
    "worker_agotado": "Procesos de trabajo agotados",
    "proxy_sin_origen": "El proxy no alcanza el servidor de origen",
    "despliegue_defectuoso": "Despliegue defectuoso",
    "pool_conexiones": "Pool de conexiones agotado",
    "bd_sin_conectividad": "Base de datos sin conectividad",
    "almacenamiento_lleno": "Almacenamiento de base de datos lleno",
    "proveedor_identidad": "Proveedor de identidad no disponible",
    "servicio_auth_caido": "Servicio de autenticación detenido",
    "reloj_desincronizado": "Reloj del servidor desincronizado",
    "enlace_caido": "Enlace de red caído",
    "congestion_red": "Congestión de red",
    "dns_incorrecto": "Registro DNS incorrecto",
}

SOLUTIONS = {
    "reiniciar_web": "Reiniciar el servicio web y comprobar su estado.",
    "revertir_despliegue": "Revertir el último despliegue y validar el servicio.",
    "liberar_conexiones": "Revisar sesiones bloqueadas y liberar conexiones inactivas.",
    "verificar_bd": "Comprobar conectividad, estado y registros de la base de datos.",
    "escalar_bd": "Escalar a segundo nivel de base de datos para revisar almacenamiento.",
    "verificar_identidad": "Verificar disponibilidad y configuración del proveedor de identidad.",
    "reiniciar_auth": "Reiniciar el servicio de autenticación y validar su health check.",
    "sincronizar_reloj": "Sincronizar el reloj del servicio con la fuente NTP corporativa.",
    "verificar_red": "Probar conectividad, latencia y estado de los enlaces.",
    "corregir_dns": "Validar el registro DNS y limpiar la caché del resolver.",
    "escalar_red": "Escalar a segundo nivel de redes con las mediciones de pérdida.",
}

INHERITANCE = {
    "Servidor": {"requiere": "red", "tiempo_reinicio": "5 minutos"},
    "Servidor_web": {"es_un": "Servidor", "puerto": "443"},
    "Contenedor": {"es_un": "Servidor", "tiempo_reinicio": "10 segundos"},
    "Base_de_datos": {"es_un": "Servidor", "puerto": "5432", "tiempo_reinicio": "8 minutos"},
    "Servicio_autenticacion": {"es_un": "Servidor_web", "protocolo": "HTTPS"},
}

AND_OR_STEPS = {
    "Resolver incidencia": {"operator": "AND", "children": ["Diagnosticar", "Aplicar solución", "Verificar funcionamiento"]},
    "Diagnosticar": {"operator": "AND", "children": ["Identificar síntomas", "Identificar componente afectado"]},
    "Aplicar solución": {"operator": "OR", "children": ["Reiniciar servicio", "Revertir último despliegue", "Escalar a segundo nivel"]},
}


def build_knowledge_graph() -> nx.MultiDiGraph:
    """Construye el grafo semántico a partir de las incidencias del catálogo."""
    graph = nx.MultiDiGraph(name="Red semántica HelpDesk AI")

    def add_node(node_id: str, label: str, kind: str, **attrs: Any) -> None:
        graph.add_node(node_id, label=label, kind=kind, **attrs)

    def add_edge(source: str, target: str, relation: str) -> None:
        graph.add_edge(source, target, relation=relation)

    for key, label in COMPONENTS.items():
        add_node(key, label, "componente")
    for key, label in SYMPTOMS.items():
        add_node(key, label, "sintoma")
    for key, label in CAUSES.items():
        add_node(key, label, "causa")
    for key, label in SOLUTIONS.items():
        add_node(key, label, "solucion")

    add_node("servidor", "Servidor", "clase")
    add_node("clase_servidor_web", "Servidor_web", "clase")
    add_node("clase_contenedor", "Contenedor", "clase")
    add_node("clase_base_datos", "Base_de_datos", "clase")
    add_node("clase_autenticacion", "Servicio_autenticacion", "clase")
    add_node("red_requerida", "Red requerida", "recurso")
    add_edge("servidor", "red_requerida", "depende_de")
    class_parents = {
        "clase_servidor_web": "servidor",
        "clase_contenedor": "servidor",
        "clase_base_datos": "servidor",
        "clase_autenticacion": "clase_servidor_web",
    }
    for child, parent in class_parents.items():
        add_edge(child, parent, "es_un")

    for incident in INCIDENTS:
        for symptom in incident["symptoms"]:
            add_edge(symptom, incident["component"], "afecta_a")
            add_edge(symptom, incident["cause"], "sintoma_de")
        add_edge(incident["cause"], incident["solution"], "se_resuelve_con")
        add_edge(incident["component"], incident["cause"], "afecta_a")

    graph.graph["triples"] = [
        (source, data["relation"], target)
        for source, target, data in graph.edges(data=True)
    ]
    return graph


KNOWLEDGE_GRAPH = build_knowledge_graph()


def _normalize(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text.casefold())
    return "".join(char for char in plain if not unicodedata.combining(char))


def get_incident(incident_id: str) -> dict[str, Any]:
    for incident in INCIDENTS:
        if incident["id"] == incident_id:
            return incident
    raise ValueError(f"No existe la incidencia «{incident_id}».")


def match_incident(text: str) -> dict[str, Any]:
    """Selecciona la incidencia con mayor coincidencia de síntomas conocidos."""
    query = _normalize(text.strip())
    if not query:
        raise ValueError("Escribe un síntoma para diagnosticar.")
    candidates: list[tuple[int, dict[str, Any]]] = []
    for incident in INCIDENTS:
        labels = [SYMPTOMS[key] for key in incident["symptoms"]]
        score = max(
            (len(token) for label in labels if (token := _normalize(label)) in query or query in token),
            default=0,
        )
        if score:
            candidates.append((score, incident))
    if not candidates:
        raise ValueError("No se reconoció el síntoma. Prueba con un síntoma del catálogo.")
    candidates.sort(key=lambda item: (-item[0], item[1]["id"]))
    return candidates[0][1]


def diagnose(incident: dict[str, Any]) -> dict[str, Any]:
    cause_id = incident["cause"]
    solution_id = incident["solution"]
    return {
        "incident": incident,
        "component": COMPONENTS[incident["component"]],
        "cause": CAUSES[cause_id],
        "cause_id": cause_id,
        "solution": SOLUTIONS[solution_id],
        "solution_id": solution_id,
        "symptoms": [SYMPTOMS[key] for key in incident["symptoms"]],
    }


def hereda(class_name: str) -> dict[str, str]:
    """Devuelve propiedades propias y heredadas siguiendo la cadena es_un."""
    if class_name not in INHERITANCE:
        raise ValueError(f"Clase desconocida: {class_name}")
    hierarchy: list[str] = []
    seen: set[str] = set()
    current: str | None = class_name
    while current:
        if current in seen:
            raise ValueError(f"Se detectó un ciclo de herencia en {current}.")
        seen.add(current)
        hierarchy.append(current)
        current = INHERITANCE[current].get("es_un")
    properties: dict[str, str] = {}
    for ancestor in reversed(hierarchy):
        properties.update({k: v for k, v in INHERITANCE[ancestor].items() if k != "es_un"})
    return properties


def inheritance_queries() -> list[dict[str, Any]]:
    return [
        {"class_name": name, "properties": hereda(name)}
        for name in ("Servidor", "Servidor_web", "Contenedor", "Base_de_datos", "Servicio_autenticacion")
    ]


def _projection(graph: nx.MultiDiGraph) -> nx.Graph:
    return nx.Graph(graph)


def generate_hypotheses(incident: dict[str, Any], informed: bool) -> dict[str, Any]:
    """Prueba componentes: todos en modo ingenuo, solo vecinos en modo informado."""
    projection = _projection(KNOWLEDGE_GRAPH)
    symptom_nodes = incident["symptoms"]
    relevant = {
        neighbor
        for symptom in symptom_nodes
        for neighbor in projection.neighbors(symptom)
        if projection.nodes[neighbor].get("kind") == "componente"
    }
    candidates = sorted(relevant if informed else COMPONENTS, key=lambda node: list(COMPONENTS).index(node))
    tests = [
        {
            "component_id": candidate,
            "component": COMPONENTS[candidate],
            "accepted": candidate == incident["component"],
        }
        for candidate in candidates
    ]
    accepted = next((test for test in tests if test["accepted"]), None)
    return {
        "method": "informado" if informed else "ingenuo",
        "candidates_reviewed": len(tests),
        "tests": tests,
        "accepted": accepted,
    }


def and_or_graph() -> nx.DiGraph:
    graph = nx.DiGraph()
    for parent, details in AND_OR_STEPS.items():
        graph.add_node(parent, operator=details["operator"])
        for child in details["children"]:
            graph.add_node(child, operator="TASK")
            graph.add_edge(parent, child, relation=details["operator"])
    return graph


def _search_trace(
    start: str,
    depth_first: bool,
    target_cause: str | None = None,
) -> dict[str, Any]:
    graph = _projection(KNOWLEDGE_GRAPH)
    if start not in graph or graph.nodes[start].get("kind") != "sintoma":
        raise ValueError(f"«{start}» no es un síntoma conocido.")
    if target_cause is not None and (
        target_cause not in graph
        or graph.nodes[target_cause].get("kind") != "causa"
        or not graph.has_edge(start, target_cause)
    ):
        raise ValueError(f"«{target_cause}» no es una causa asociada directamente al síntoma.")
    target_causes = (
        {target_cause}
        if target_cause
        else {
            neighbor
            for neighbor in graph.neighbors(start)
            if graph.nodes[neighbor].get("kind") == "causa"
        }
    )
    frontier = [start]
    visited: list[str] = []
    parent: dict[str, str | None] = {start: None}
    trace: list[dict[str, Any]] = []
    found: str | None = None

    while frontier:
        current = frontier.pop() if depth_first else frontier.pop(0)
        if current in visited:
            continue
        visited.append(current)
        if current in target_causes:
            found = current
        else:
            neighbors = sorted(graph.neighbors(current))
            for neighbor in neighbors:
                if neighbor not in parent:
                    parent[neighbor] = current
                    frontier.append(neighbor)
        trace.append({
            "step": len(trace) + 1,
            "visited": current,
            "visited_label": graph.nodes[current].get("label", current),
            "frontier": list(frontier),
            "frontier_labels": [
                graph.nodes[node].get("label", node) for node in frontier
            ],
        })
        if found:
            break

    path: list[str] = []
    if found:
        cursor: str | None = found
        while cursor is not None:
            path.append(cursor)
            cursor = parent[cursor]
        path.reverse()

    components_by_distance: dict[int, list[str]] = {1: [], 2: []}
    if not depth_first:
        distances = nx.single_source_shortest_path_length(graph, start, cutoff=2)
        for node, distance in distances.items():
            if distance in components_by_distance and graph.nodes[node].get("kind") == "componente":
                components_by_distance[distance].append(node)

    return {
        "algorithm": "DFS" if depth_first else "BFS",
        "visited": visited,
        "trace": trace,
        "path": path,
        "path_labels": [
            graph.nodes[node].get("label", node) for node in path
        ],
        "visited_labels": [
            graph.nodes[node].get("label", node) for node in visited
        ],
        "cause": found,
        "affected_components": {
            str(distance): [
                {"id": node, "label": COMPONENTS[node]}
                for node in sorted(nodes, key=lambda value: list(COMPONENTS).index(value))
            ]
            for distance, nodes in components_by_distance.items()
        },
    }


def depth_first_search(start: str, target_cause: str | None = None) -> dict[str, Any]:
    return _search_trace(start, depth_first=True, target_cause=target_cause)


def breadth_first_search(start: str, target_cause: str | None = None) -> dict[str, Any]:
    return _search_trace(start, depth_first=False, target_cause=target_cause)


def semantic_triples() -> list[dict[str, str]]:
    return [
        {
            "subject": KNOWLEDGE_GRAPH.nodes[source]["label"],
            "relation": data["relation"],
            "object": KNOWLEDGE_GRAPH.nodes[target]["label"],
        }
        for source, target, data in KNOWLEDGE_GRAPH.edges(data=True)
    ]
