
from app.services.pdf_service import extract_pdf_content
from app.services.link_analyzer import analyze_certification_url


MAX_URLS_PER_PDF = 50


def process_certification_pdf(pdf_bytes: bytes) -> dict:
    """
    Extract certification URLs from a PDF and analyze them.

    Certifications are not automatically saved.
    """

    extracted = extract_pdf_content(pdf_bytes)

    urls = extracted["urls"][:MAX_URLS_PER_PDF]

    results = []

    for url in urls:
        try:
            analysis = analyze_certification_url(url)

            results.append({
                "url": url,
                "success": True,
                "analysis": analysis,
                "error": None,
            })

        except Exception:
            results.append({
                "url": url,
                "success": False,
                "analysis": None,
                "error": "Unable to analyze this certification link.",
            })

    return {
        "success": True,
        "page_count": extracted["page_count"],
        "url_count": len(extracted["urls"]),
        "analyzed_count": len(results),
        "results": results,
        "limit_reached": len(extracted["urls"]) > MAX_URLS_PER_PDF,
    }
