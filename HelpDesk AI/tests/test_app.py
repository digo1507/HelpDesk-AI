import unittest

from app import app


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_diagnosis_returns_cause_hypotheses_and_search_traces(self):
        response = self.client.post("/api/diagnose", json={"incident_id": "inc-08"})
        self.assertEqual(response.status_code, 200)
        result = response.get_json()
        self.assertEqual(result["cause_id"], "almacenamiento_lleno")
        self.assertEqual(result["hypotheses"]["naive"]["candidates_reviewed"], 4)
        self.assertEqual(result["dfs"]["cause"], result["cause_id"])
        self.assertEqual(result["bfs"]["cause"], result["cause_id"])
        self.assertTrue(result["dfs"]["trace"])
        self.assertTrue(result["bfs"]["trace"])

    def test_unknown_symptom_returns_actionable_client_error(self):
        response = self.client.post("/api/diagnose", json={"symptom": "un síntoma inventado"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())

    def test_graph_visualizations_are_generated(self):
        self.assertEqual(self.client.get("/graphs/semantic.png").mimetype, "image/png")
        self.assertEqual(self.client.get("/graphs/and-or.png").mimetype, "image/png")

    def test_homepage_shows_only_the_diagnosis_app(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'id="diagnostico"', response.data)
        self.assertNotIn(b'id="red"', response.data)
        self.assertNotIn(b'id="hipotesis"', response.data)
        self.assertNotIn(b'id="busqueda"', response.data)


if __name__ == "__main__":
    unittest.main()
