"""Contrôles rapides, sans réentraînement."""

import math
import unittest
from pathlib import Path

import joblib
from streamlit.testing.v1 import AppTest

from inference import creer_variables, diagnostic, expliquer

DOSSIER = Path(__file__).parent


class TestProjet(unittest.TestCase):
    def test_calculs(self):
        x = creer_variables("M", 298.1, 308.6, 1551, 42.8, 10).iloc[0]
        self.assertEqual(x["Type"], 1)
        self.assertAlmostEqual(x["DeltaT"], 10.5)
        self.assertAlmostEqual(x["Puissance"], 42.8 * math.pi * 1551 / 30)
        self.assertAlmostEqual(x["Fatigue"], 428)

    def test_entrees_invalides(self):
        for t, v in [("X", 1500), ("L", -1), ("M", float("nan"))]:
            with self.assertRaises(ValueError):
                creer_variables(t, 300, 310, v, 40, 100)

    def test_schema(self):
        bundle = joblib.load(DOSSIER / "modele_motopompes.joblib")
        x = creer_variables("M", 300, 310, 1500, 40, 100)
        with self.assertRaises(ValueError):
            diagnostic(bundle, x.drop(columns="Type"))

    def test_shap(self):
        bundle = joblib.load(DOSSIER / "modele_motopompes.joblib")
        for temperature in [308.4, 310.0]:
            x = creer_variables("L", 300, temperature, 1300, 40, 100)
            classe, scores, _ = diagnostic(bundle, x)
            base, effets = expliquer(bundle["model"], x, classe)
            self.assertAlmostEqual(base + effets.sum(), scores[classe], places=6)
            self.assertTrue(effets.abs().is_monotonic_decreasing)
            self.assertEqual(set(effets.index), set(x.columns))

    def test_demonstration(self):
        app = AppTest.from_file(str(DOSSIER / "app.py"), default_timeout=45).run()
        self.assertFalse(app.exception)
        for cas, code in zip(
            app.radio[0].options, ["Normal", "HDF", "PWF", "OSF"], strict=True
        ):
            app.radio[0].set_value(cas).run()
            self.assertFalse(app.exception)
            self.assertIn("#### Pourquoi ce diagnostic ?", app.markdown.values)
            self.assertTrue(
                app.subheader[-1].value.startswith(code), app.subheader.values
            )
        air = next(champ for champ in app.number_input if champ.label == "Air (K)")
        air.set_value(450.0).run()
        self.assertIn("hors", app.error[0].value)
        self.assertNotIn("#### Pourquoi ce diagnostic ?", app.markdown.values)
        self.assertEqual(len(app.subheader), 2)


if __name__ == "__main__":
    unittest.main()
