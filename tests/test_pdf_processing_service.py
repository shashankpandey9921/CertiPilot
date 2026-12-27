
import pytest
import pymupdf

from app.services.pdf_processing_service import (
    process_certification_pdf,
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
    pdf = create_test_pdf(
        "Course: https://example.com/course"
    )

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


def test_process_invalid_pdf():
    with pytest.raises(ValueError):
        process_certification_pdf(b"invalid PDF")
