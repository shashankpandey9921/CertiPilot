
import pytest
import pymupdf

from app.services.pdf_service import (
    validate_pdf,
    extract_urls,
    extract_pdf_content,
    MAX_PDF_SIZE_BYTES,
)


def create_test_pdf(text=""):
    """Create a temporary PDF in memory for testing."""

    document = pymupdf.open()
    page = document.new_page()

    if text:
        page.insert_text((50, 50), text)

    pdf_bytes = document.tobytes()
    document.close()

    return pdf_bytes


def test_valid_pdf():
    pdf = create_test_pdf("CertiPilot PDF test")

    validate_pdf(pdf)


def test_empty_pdf():
    with pytest.raises(ValueError, match="empty"):
        validate_pdf(b"")


def test_invalid_pdf():
    with pytest.raises(ValueError, match="valid PDF"):
        validate_pdf(b"This is not a PDF")


def test_wrong_input_type():
    with pytest.raises(ValueError, match="bytes"):
        validate_pdf("not bytes")


def test_pdf_size_limit():
    oversized_pdf = b"%PDF-" + (
        b"A" * MAX_PDF_SIZE_BYTES
    )

    with pytest.raises(ValueError, match="10 MB"):
        validate_pdf(oversized_pdf)


def test_extract_unique_urls():
    text = """
    Python course: https://example.com/python
    SQL course: https://example.com/sql
    Python again: https://example.com/python
    """

    urls = extract_urls(text)

    assert len(urls) == 2
    assert "https://example.com/python" in urls
    assert "https://example.com/sql" in urls


def test_extract_pdf_content():
    pdf = create_test_pdf(
        "Learn Python at https://example.com/python"
    )

    result = extract_pdf_content(pdf)

    assert result["page_count"] == 1
    assert "Learn Python" in result["text"]
    assert len(result["urls"]) == 1


def test_extract_pdf_without_urls():
    pdf = create_test_pdf("Welcome to CertiPilot")

    result = extract_pdf_content(pdf)

    assert result["page_count"] == 1
    assert result["urls"] == []


def test_corrupted_pdf():
    with pytest.raises(ValueError):
        extract_pdf_content(b"%PDF-1.4 corrupted content")
