import pytest

from eit_api.source_registry import get_source, list_ingestion_sources


def test_primary_sources_are_available_for_audited_manual_import():
    sources = {source["key"]: source for source in list_ingestion_sources()}
    assert "nse_financial_results" in sources
    assert "bse_financial_results" in sources
    assert "screener_reference" in sources
    assert sources["nse_financial_results"]["manual_file_import"] is True
    assert sources["nse_financial_results"]["automated_fetch"] is False


def test_source_lookup_rejects_unknown_provider():
    with pytest.raises(ValueError, match="Unknown data source"):
        get_source("unregistered_provider")
