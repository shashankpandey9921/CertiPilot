
import pytest
import pymupdf

from app.services.pdf_processing_service import (
    process_certification_pdf,
    MAX_URLS_PER_PDF,
)


def create_test_pdf(text):
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((50, 50), text)

    pdf_bytes = document.tobytes()
    document.close()

    return pdf_bytes


def test_process_pdf_without_urls():
    pdf = create_test_pdf("Welcome to CertiPilot")

    result = process_certification_pdf(pdf)

    assert result["success"] is True
    assert result["url_count"] == 0
    assert result["analyzed_count"] == 0
    assert result["results"] == []
    assert result["limit_reached"] is False


def test_process_pdf_with_urls(monkeypatch):
    pdf = create_test_pdf(
        "Python certification: https://example.com/python"
    )

    def mock_analyzer(url):
        return {
            "title": "Python Certification",
            "provider": "Example",
            "official_url": url,
        }

    monkeypatch.setattr(
        "app.services.pdf_processing_service.analyze_certification_url",
        mock_analyzer,
    )

    result = process_certification_pdf(pdf)

    assert result["url_count"] == 1
    assert result["analyzed_count"] == 1
    assert result["results"][0]["success"] is True
    assert result["results"][0]["analysis"]["title"] == "Python Certification"


def test_process_pdf_handles_failed_link(monkeypatch):
    pdf = create_test_pdf("Course: https://example.com/course")

    def mock_analyzer(url):
        raise ValueError("Website unavailable")

    monkeypatch.setattr(
        "app.services.pdf_processing_service.analyze_certification_url",
        mock_analyzer,
    )

    result = process_certification_pdf(pdf)

    assert result["success"] is True
    assert result["analyzed_count"] == 1
    assert result["results"][0]["success"] is False
    assert result["results"][0]["analysis"] is None
    assert result["results"][0]["error"] == (
        "Unable to analyze this certification link."
    )


def test_process_pdf_continues_after_failed_link(monkeypatch):
    pdf = create_test_pdf(
        "First: https://example.com/first "
        "Second: https://example.com/second"
    )

    def mock_analyzer(url):
        if url.endswith("/first"):
            raise ValueError("Unavailable")

        return {"title": "Second certification"}

    monkeypatch.setattr(
        "app.services.pdf_processing_service.analyze_certification_url",
        mock_analyzer,
    )

    result = process_certification_pdf(pdf)

    assert result["url_count"] == 2
    assert result["analyzed_count"] == 2
    assert result["results"][0]["success"] is False
    assert result["results"][1]["success"] is True


def test_process_pdf_rejects_invalid_pdf():
    with pytest.raises(ValueError):
        process_certification_pdf(b"invalid PDF")


def test_process_pdf_respects_url_limit(monkeypatch):
    urls = [
        f"https://example.com/course{i}"
        for i in range(MAX_URLS_PER_PDF + 5)
    ]

    monkeypatch.setattr(
        "app.services.pdf_processing_service.extract_pdf_content",
        lambda pdf: {
            "urls": urls,
            "page_count": 1,
            "text": "Test content",
        },
    )

    analyzed_urls = []

    def mock_analyzer(url):
        analyzed_urls.append(url)
        return {"title": "Test certification"}

    monkeypatch.setattr(
        "app.services.pdf_processing_service.analyze_certification_url",
        mock_analyzer,
    )

    result = process_certification_pdf(b"test")

    assert result["url_count"] == MAX_URLS_PER_PDF + 5
    assert result["analyzed_count"] == MAX_URLS_PER_PDF
    assert len(analyzed_urls) == MAX_URLS_PER_PDF
    assert result["limit_reached"] is True


def test_process_pdf_exact_url_limit(monkeypatch):
    urls = [
        f"https://example.com/course{i}"
        for i in range(MAX_URLS_PER_PDF)
    ]

    monkeypatch.setattr(
        "app.services.pdf_processing_service.extract_pdf_content",
        lambda pdf: {
            "urls": urls,
            "page_count": 1,
            "text": "Test content",
        },
    )

    monkeypatch.setattr(
        "app.services.pdf_processing_service.analyze_certification_url",
        lambda url: {"title": "Test"},
    )

    result = process_certification_pdf(b"test")

    assert result["analyzed_count"] == MAX_URLS_PER_PDF
    assert result["limit_reached"] is False


def test_process_pdf_hides_unexpected_exception(monkeypatch):
    pdf = create_test_pdf("Course: https://example.com/course")

    def mock_analyzer(url):
        raise RuntimeError("Internal implementation details")

    monkeypatch.setattr(
        "app.services.pdf_processing_service.analyze_certification_url",
        mock_analyzer,
    )

    result = process_certification_pdf(pdf)

    assert result["results"][0]["success"] is False
    assert result["results"][0]["error"] == (
        "Unable to analyze this certification link."
    )
    assert "Internal implementation details" not in str(result)
