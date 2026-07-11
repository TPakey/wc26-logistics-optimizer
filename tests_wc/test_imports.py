"""Bewusst NICHT 'test_wc_*' benannt — beweist, dass die Quarantäne über das
Verzeichnis (testpaths=tests_wc) läuft und JEDE test_*.py hier gesammelt wird,
nicht nur ein wc-Namensschema (Audit-Nachbesserung 2)."""

def test_wc_package_imports():
    import src.wc.geo, src.wc.scoring, src.wc.optimizer, src.wc.canonical  # noqa: F401
    assert src.wc.geo.CO2_KG_PER_KM == 10.0
