from app.normalization import normalize_value


def test_dates_are_conservative_and_category_aware():
    assert normalize_value("Effective Date", "Effective as of January 15, 2026.") == "2026-01-15"
    assert normalize_value("Agreement Date", "Dated 15 January 2026") == "2026-01-15"
    assert normalize_value("Expiration Date", "Expires 2026-02-28") == "2026-02-28"
    for value in ["01/02/2026", "February 30, 2026", "2026-01-01 or 2027-01-01", "No fixed date"]:
        assert normalize_value("Effective Date", value) == value
    assert normalize_value("Parties", "ＡＣＭＥ  Ltd.") == "ACME Ltd."
    assert normalize_value("Governing Law", "New  York") == "New York"


def test_extraction_preserves_evidence_while_normalizing_date():
    from app.extraction import extract
    from app.parsing import page
    from app.schemas import CanonicalDocument

    text = "This agreement is effective as of January 15, 2026."
    document = CanonicalDocument(
        id="date",
        filename="synthetic.pdf",
        checksum="date",
        pages=[page(1, text)],
        parser="synthetic",
        route_reason="test",
    )
    result = extract(document, category_ids={"effective_date"})[0]
    assert result.values[0].normalized_value == "2026-01-15"
    assert result.values[0].raw_value == text
    assert result.values[0].evidence[0].quote == text
