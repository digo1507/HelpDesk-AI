import unittest

from knowledge import (
    INCIDENTS,
    KNOWLEDGE_GRAPH,
    breadth_first_search,
    depth_first_search,
    and_or_graph,
    generate_hypotheses,
    hereda,
)


class KnowledgeTests(unittest.TestCase):
    def test_catalog_incidents_have_semantic_edges(self):
        self.assertGreaterEqual(len(INCIDENTS), 15)
        self.assertLessEqual(len(INCIDENTS), 20)
        self.assertGreater(KNOWLEDGE_GRAPH.number_of_edges(), 0)
        relations = {data["relation"] for _, _, data in KNOWLEDGE_GRAPH.edges(data=True)}
        self.assertEqual(
            relations,
            {"sintoma_de", "depende_de", "se_resuelve_con", "es_un", "afecta_a"},
        )
        self.assertTrue(KNOWLEDGE_GRAPH.has_edge("clase_autenticacion", "clase_servidor_web"))

    def test_inheritance_inherits_and_overrides_parent_property(self):
        self.assertEqual(hereda("Servidor_web")["tiempo_reinicio"], "5 minutos")
        self.assertEqual(hereda("Contenedor")["tiempo_reinicio"], "10 segundos")
        self.assertEqual(hereda("Base_de_datos")["tiempo_reinicio"], "8 minutos")
        self.assertEqual(hereda("Base_de_datos")["requiere"], "red")

    def test_and_or_graph_has_required_decomposition(self):
        graph = and_or_graph()
        self.assertGreaterEqual(graph.number_of_nodes(), 8)
        self.assertEqual(graph.nodes["Diagnosticar"]["operator"], "AND")
        self.assertTrue(graph.has_edge("Diagnosticar", "Identificar síntomas"))
        self.assertTrue(graph.has_edge("Diagnosticar", "Identificar componente afectado"))

    def test_informed_generator_checks_fewer_candidates(self):
        incident = next(item for item in INCIDENTS if item["id"] == "inc-08")
        naive = generate_hypotheses(incident, informed=False)
        informed = generate_hypotheses(incident, informed=True)
        self.assertEqual(naive["candidates_reviewed"], 4)
        self.assertLess(informed["candidates_reviewed"], naive["candidates_reviewed"])
        self.assertEqual(naive["accepted"]["component_id"], incident["component"])
        self.assertEqual(informed["accepted"]["component_id"], incident["component"])

    def test_search_traces_find_a_cause_and_bfs_is_shortest(self):
        incident = next(item for item in INCIDENTS if item["id"] == "inc-08")
        start = incident["symptoms"][0]
        dfs = depth_first_search(start, incident["cause"])
        bfs = breadth_first_search(start, incident["cause"])
        self.assertTrue(dfs["path"])
        self.assertTrue(bfs["path"])
        self.assertEqual(bfs["path"][0], start)
        self.assertEqual(KNOWLEDGE_GRAPH.nodes[bfs["cause"]]["kind"], "causa")
        self.assertEqual(dfs["cause"], incident["cause"])
        self.assertEqual(bfs["cause"], incident["cause"])
        self.assertLessEqual(len(bfs["path"]), len(dfs["path"]))
        self.assertTrue(bfs["trace"][0]["frontier"])
        self.assertIn("visited_label", dfs["trace"][0])
        self.assertEqual(dfs["visited"][1], "base_datos")


if __name__ == "__main__":
    unittest.main()
