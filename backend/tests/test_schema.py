from backend.app.schemas import CompanyEventIn

def test_company_event_in_minimal():
    ev = CompanyEventIn(
        url="https://example.com/post",
        title="Example Launch",
        source="example.com",
        source_type="rss"
    )
    assert ev.title == "Example Launch"
