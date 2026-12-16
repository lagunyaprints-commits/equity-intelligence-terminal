"""Registry of public disclosure locations and their permitted integration mode.

This registry intentionally does not scrape exchange websites. Integrations must
use downloadable files, documented interfaces, or written permissions that allow
the intended collection and storage.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class SourceDefinition:
    key: str
    name: str
    url: str
    data_domains: tuple[str, ...]
    integration_mode: str
    notes: str


SOURCES: tuple[SourceDefinition, ...] = (
    SourceDefinition(
        key="sebi_corporate_filings_directory",
        name="SEBI Corporate Filings Directory",
        url="https://www.sebi.gov.in/curation/corporate_filings.html",
        data_domains=("financial_results", "shareholding", "corporate_governance", "brsr", "voting_results"),
        integration_mode="reference_and_manual_download",
        notes="SEBI curated links to issuer disclosures on NSE and BSE; follow each source's access and usage terms.",
    ),
    SourceDefinition(
        key="nse_all_reports",
        name="NSE All Reports",
        url="https://www.nseindia.in/all-reports/",
        data_domains=("security_master", "daily_bhavcopy", "eod_prices", "volume", "corporate_actions", "market_statistics"),
        integration_mode="official_download_manual_import",
        notes="Official report catalogue includes securities master and daily bhavcopy files; download and review applicable terms before ingestion.",
    ),
    SourceDefinition(
        key="nse_integrated_filing_financials",
        name="NSE Integrated Filing - Financials",
        url="https://www.nseindia.in/companies-listing/corporate-integrated-filing",
        data_domains=("quarterly_results", "xbrl", "financial_statements", "revisions"),
        integration_mode="official_download_manual_import",
        notes="Use the published CSV/XBRL downloads and preserve original/revised filing metadata.",
    ),
    SourceDefinition(
        key="nse_financial_results",
        name="NSE Financial Results",
        url="https://www.nseindia.com/companies-listing/corporate-filings-financial-results",
        data_domains=("quarterly_results", "annual_results", "xbrl", "financial_statements"),
        integration_mode="download_only_until_permission_verified",
        notes="Use files explicitly made available for download; do not automate website collection.",
    ),
    SourceDefinition(
        key="nse_shareholding",
        name="NSE Shareholding Patterns",
        url="https://www.nseindia.com/companies-listing/corporate-filings-shareholding-pattern",
        data_domains=("promoter_holding", "public_holding", "shareholding_xbrl"),
        integration_mode="download_only_until_permission_verified",
        notes="Page exposes downloadable CSV/XBRL options; confirm applicable terms before bulk ingestion.",
    ),
    SourceDefinition(
        key="bse_financial_results",
        name="BSE Financial Results",
        url="https://www.bseindia.com/corporates/Comp_Resultsnew.aspx",
        data_domains=("quarterly_results", "annual_results", "financial_statements"),
        integration_mode="download_only_until_permission_verified",
        notes="Issuer disclosure source; preserve original filing and submission metadata.",
    ),
    SourceDefinition(
        key="bse_shareholding",
        name="BSE Shareholding Patterns",
        url="https://www.bseindia.com/corporates/Sharehold_Searchnew.aspx",
        data_domains=("promoter_holding", "public_holding", "shareholding"),
        integration_mode="download_only_until_permission_verified",
        notes="Issuer disclosure source; preserve reporting period and filing date.",
    ),
    SourceDefinition(
        key="screener_reference",
        name="Screener.in",
        url="https://www.screener.in/",
        data_domains=("financial_summary", "ratios", "peer_comparison", "research_crosscheck"),
        integration_mode="manual_reference_only",
        notes="Useful for analyst cross-checking; do not scrape or bulk-copy site content without permission.",
    ),
)


def list_sources() -> list[dict[str, object]]:
    return [
        {
            "key": source.key,
            "name": source.name,
            "url": source.url,
            "data_domains": list(source.data_domains),
            "integration_mode": source.integration_mode,
            "notes": source.notes,
        }
        for source in SOURCES
    ]


SOURCE_BY_KEY = {source.key: source for source in SOURCES}


def get_source(source_key: str) -> SourceDefinition:
    """Resolve a registered source key for audited file imports."""
    try:
        return SOURCE_BY_KEY[source_key]
    except KeyError as exc:
        raise ValueError(f"Unknown data source: {source_key}") from exc


def list_ingestion_sources() -> list[dict[str, object]]:
    """Expose source choices that can currently be used with manual file ingestion."""
    return [
        {
            "key": source.key,
            "name": source.name,
            "integration_mode": source.integration_mode,
            "manual_file_import": True,
            "automated_fetch": False,
            "data_domains": list(source.data_domains),
            "notes": source.notes,
        }
        for source in SOURCES
    ]
