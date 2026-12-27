
import re
from urllib.parse import urlsplit

import pymupdf


MAX_PDF_SIZE_BYTES = 10 * 1024 * 1024
MAX_PDF_PAGES = 100

URL_PATTERN = re.compile(
    r"https?://[^\s<>\"']+",
    re.IGNORECASE,
)


def validate_pdf(pdf_bytes: bytes) -> None:
    """Validate PDF content and enforce upload limits."""

    if not isinstance(pdf_bytes, bytes):
        raise ValueError("PDF content must be provided as bytes.")

    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    if len(pdf_bytes) > MAX_PDF_SIZE_BYTES:
        raise ValueError("PDF exceeds the 10 MB size limit.")

    if b"%PDF-" not in pdf_bytes[:1024]:
        raise ValueError("The uploaded file is not a valid PDF.")


def extract_urls(text: str) -> list[str]:
    """Extract unique HTTP/HTTPS URLs from text."""

    if not text:
        return []

    unique_urls = []
    seen_urls = set()

    for match in URL_PATTERN.findall(text):
        url = match.rstrip(".,;:!?")

        while url.endswith(")") and url.count(")") > url.count("("):
            url = url[:-1]

        try:
            parsed = urlsplit(url)

            if parsed.scheme.lower() not in {"http", "https"}:
                continue

            if not parsed.hostname:
                continue

            if parsed.username or parsed.password:
                continue

            if parsed.port is not None:
                if not 1 <= parsed.port <= 65535:
                    continue

        except ValueError:
            continue

        normalized_url = (
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            parsed.path,
            parsed.query,
            parsed.fragment,
        )

        if normalized_url not in seen_urls:
            seen_urls.add(normalized_url)
            unique_urls.append(url)

    return unique_urls


def extract_pdf_content(pdf_bytes: bytes) -> dict:
    """Extract text and unique URLs from a PDF."""

    validate_pdf(pdf_bytes)

    document = None

    try:
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf",
        )

        if document.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        page_count = document.page_count

        if page_count == 0:
            raise ValueError("The PDF contains no pages.")

        if page_count > MAX_PDF_PAGES:
            raise ValueError(
                f"PDF exceeds the {MAX_PDF_PAGES}-page limit."
            )

        extracted_pages = []

        for page in document:
            extracted_pages.append(page.get_text("text"))

        extracted_text = "\n".join(extracted_pages).strip()

        if not extracted_text:
            raise ValueError(
                "No selectable text was found. "
                "This may be a scanned PDF; OCR is not enabled."
            )

        urls = extract_urls(extracted_text)

        return {
            "text": extracted_text,
            "urls": urls,
            "page_count": page_count,
            "url_count": len(urls),
            "requires_ocr": False,
        }

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            "Unable to read this PDF. It may be damaged or unsupported."
        ) from error

    finally:
        if document is not None:
            document.close()
