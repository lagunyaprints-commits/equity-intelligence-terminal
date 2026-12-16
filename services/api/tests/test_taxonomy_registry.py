from eit_api.taxonomy_registry import REGISTRY_VERSION, map_concept


def test_unknown_concepts_are_never_guessed():
    result = map_concept("https://issuer.example/taxonomy", "Turnover")
    assert result["status"] == "unmapped"
    assert result["registry_version"] == REGISTRY_VERSION


def test_missing_namespace_stays_unmapped():
    assert map_concept(None, "Revenue")["status"] == "unmapped"
