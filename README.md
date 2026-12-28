# CertiPilot AI

### AI-Powered Certification and Learning Management Platform

CertiPilot AI is an intelligent certification and learning management platform designed to simplify certification discovery, learning organization, study planning, and certificate management.

It brings certification-related resources, AI-assisted learning support, progress tracking, and learning tools together in one centralized application.

---

## 1. Project Overview

Preparing for professional certifications often involves researching different platforms, comparing certification opportunities, organizing study schedules, and tracking learning progress.

CertiPilot AI aims to make this process easier through an integrated platform that helps users organize and manage their certification journey.

### Project Objectives

- Simplify certification discovery and management.
- Provide AI-powered certification analysis.
- Support personalized learning organization.
- Track learning progress and activities.
- Provide an AI-assisted learning experience.
- Organize study schedules and certification documents.
- Offer a centralized and interactive learning workspace.

---

## 2. Key Features

### User Authentication
- User registration and login.
- Database-backed user management.
- User-specific application access.

### Certification Catalogue
- Browse available certifications.
- Explore certification information.
- Discover learning opportunities.

### AI Certification Analyzer
- Analyze certification-related information.
- Provide AI-assisted insights.
- Support certification-related decision-making.

### My Learning
- Maintain a personal learning list.
- Track learning progress.
- Update learning status.
- Manage saved learning activities.

### AI Learning Assistant
- AI-powered learning assistance.
- Interactive chatbot interface.
- Support for certification and learning-related questions.
- Floating chatbot for convenient access.

### Knowledge Search and RAG
- Knowledge retrieval from available sources.
- Document-based information search.
- Retrieval-Augmented Generation (RAG) for contextual responses.

### Study Planner
- Organize study activities.
- Manage learning schedules.
- Support structured certification preparation.

### Certificate Vault
- Centralized certificate management.
- Organize certification records.
- Maintain certificate information.

### Advanced Workspace
- Integrated learning workspace.
- Additional certification preparation tools.
- Centralized access to learning activities.

### Interactive Dashboard
- Centralized application navigation.
- Access to major application modules.
- Interactive application interface.

---

## 3. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Database | SQLite |
| ORM | SQLAlchemy |
| AI Integration | LLM-based AI |
| Knowledge Retrieval | RAG |
| Document Processing | Python PDF-processing libraries |
| Testing Framework | Pytest |
| Version Control | Git |
| Repository Hosting | GitHub |
| Development Environment | Visual Studio Code |

---

## 4. Project Architecture

The application follows a modular structure that separates user interface components, database operations, and application logic.

```text
CertiPilotAI/
│
├── app/
│   ├── database/
│   │   └── db.py
│   │
│   ├── models/
│   │
│   ├── pages/
│   │   ├── catalogue.py
│   │   ├── my_learning.py
│   │   └── advanced_workspace.py
│   │
│   └── services/
│
├── assets/
│   ├── style.css
│   └── screenshots/
│
├── tests/
│
├── dashboard.py
├── requirements.txt
├── .gitignore
└── README.md
```

*Note: This is a simplified overview of the project directory.*

---

## 5. Installation and Setup

### Prerequisites

- Python 3.11 or compatible version
- Git
- Visual Studio Code (recommended)

### Step 1: Clone the Repository

```bash
git clone https://github.com/shashankpandey9921/CertiPilot.git
```

### Step 2: Navigate to the Project Directory

```bash
cd CertiPilot
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
streamlit run dashboard.py
```

The application will launch in your default web browser.

---

## 6. Running Tests

CertiPilot AI includes an automated testing suite using Pytest.

Run the tests with:

```bash
python -m pytest -v
```

### Latest Recorded Test Results

| Metric | Result |
|---|---:|
| Tests Passed | 318 |
| Test Framework | Pytest |
| Last Recorded Status | All tests passed |

---

## 7. Project Screenshots

Explore the CertiPilot AI interface and its application modules.

### Application Interface

![CertiPilot AI - Screenshot 1](assets/screenshots/Screenshot%202026-12-28%20170117.png)

![CertiPilot AI - Screenshot 2](assets/screenshots/Screenshot%202026-12-28%20170144.png)

![CertiPilot AI - Screenshot 3](assets/screenshots/Screenshot%202026-12-28%20170202.png)

![CertiPilot AI - Screenshot 4](assets/screenshots/Screenshot%202026-12-28%20170240.png)

![CertiPilot AI - Screenshot 5](assets/screenshots/Screenshot%202026-12-28%20170300.png)

---

## 8. Security and Data Management

- Database-backed application data management.
- User authentication functionality.
- Environment-based configuration for sensitive settings where applicable.
- Dependency management through `requirements.txt`.
- Git exclusions for local development files and sensitive configuration.

**Security
