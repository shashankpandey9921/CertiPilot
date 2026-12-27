
from app.database.db import SessionLocal
from app.services.certification_service import add_certification


SAMPLE_CERTIFICATIONS = [
    {
        "title": "Google Data Analytics Professional Certificate",
        "provider": "Google / Coursera",
        "official_url": "https://www.coursera.org/professional-certificates/google-data-analytics",
        "description": "A learning program covering data analytics concepts, tools and practical skills.",
        "eligibility": "Check the provider's current enrolment requirements.",
        "estimated_duration": "See current provider information",
        "cost_information": "See current provider pricing"
    },
    {
        "title": "AWS Certified Cloud Practitioner",
        "provider": "Amazon Web Services",
        "official_url": "https://aws.amazon.com/certification/certified-cloud-practitioner/",
        "description": "An introductory AWS certification covering cloud concepts and AWS services.",
        "eligibility": "Check the official certification requirements.",
        "estimated_duration": "See current exam information",
        "cost_information": "See current exam pricing"
    },
    {
        "title": "Microsoft Azure Fundamentals (AZ-900)",
        "provider": "Microsoft",
        "official_url": "https://learn.microsoft.com/en-us/credentials/certifications/azure-fundamentals/",
        "description": "An introductory certification covering cloud concepts and Microsoft Azure services.",
        "eligibility": "Check the official certification requirements.",
        "estimated_duration": "See current exam information",
        "cost_information": "See current exam pricing"
    },
    {
        "title": "IBM Data Science Professional Certificate",
        "provider": "IBM / Coursera",
        "official_url": "https://www.coursera.org/professional-certificates/ibm-data-science",
        "description": "A learning program covering Python, data science, data analysis and machine learning.",
        "eligibility": "Check the provider's current enrolment requirements.",
        "estimated_duration": "See current provider information",
        "cost_information": "See current provider pricing"
    },
    {
        "title": "Cisco Certified Support Technician (CCST) Networking",
        "provider": "Cisco",
        "official_url": "https://www.cisco.com/site/us/en/learn/training-certifications/certifications/enterprise/ccst-networking/index.html",
        "description": "An entry-level networking certification covering foundational networking knowledge.",
        "eligibility": "Check the official certification requirements.",
        "estimated_duration": "See current exam information",
        "cost_information": "See current exam pricing"
    }
]


def seed_certifications():
    database = SessionLocal()

    try:
        added = 0
        skipped = 0

        for item in SAMPLE_CERTIFICATIONS:
            success, message = add_certification(
                database=database,
                **item
            )

            if success:
                added += 1
                print(f"ADDED: {item['title']}")
            else:
                skipped += 1
                print(f"SKIPPED: {item['title']} - {message}")

        print("\nSample data loading finished.")
        print(f"Added: {added}")
        print(f"Skipped: {skipped}")

    finally:
        database.close()


if __name__ == "__main__":
    seed_certifications()
