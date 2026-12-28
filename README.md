# CertiPilot AI

### AI-Powered Certification Discovery, Learning Management & Productivity Platform

CertiPilot AI is a Python-based intelligent learning platform designed to simplify certification discovery, learning management, study planning, and certificate organization.

The platform brings multiple learning-related tools into one centralized workspace. It combines an interactive Streamlit dashboard with AI-assisted learning features, certification analysis, knowledge retrieval, progress tracking, and assessment tools.

---

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Our Solution](#our-solution)
- [Key Features](#key-features)
- [Application Modules](#application-modules)
- [Technology Stack](#technology-stack)
- [Project Architecture](#project-architecture)
- [Installation and Setup](#installation-and-setup)
- [Running the Application](#running-the-application)
- [Testing](#testing)
- [Security and Data Management](#security-and-data-management)
- [Project Status](#project-status)
- [Future Scope](#future-scope)
- [Author](#author)

---

## Overview

Finding relevant certifications, managing learning activities, organizing study schedules, and keeping track of certificates can become difficult when these activities are spread across different platforms.

CertiPilot AI aims to bring these activities together in one application.

Users can explore certification opportunities, analyze certification information, organize their learning journey, interact with an AI learning assistant, search relevant knowledge, and manage their certificates.

The application is built with a modular Python architecture and an interactive Streamlit interface.

## Problem Statement

Learners often face several challenges:

- Difficulty discovering certifications relevant to their interests.
- Spending time manually reviewing certification information.
- Lack of a centralized place to track learning progress.
- Difficulty organizing study schedules and learning goals.
- Managing certificates and learning records across multiple locations.
- Finding relevant learning information efficiently.

## Our Solution

CertiPilot AI provides a centralized learning workspace that combines certification discovery, AI-assisted analysis, learning management, study planning, knowledge search, and certificate organization.

Instead of switching between multiple tools, users can access these capabilities through a single dashboard.

---

## Key Features

### 1. Certification Catalogue
- Explore certification opportunities.
- Browse available certification information.
- Access certification details through the catalogue.
- Navigate certification options from a centralized interface.

### 2. Certification Analyzer
- Analyze certification-related information.
- Work with certification links.
- Make certification research more organized.
- Access analysis functionality from the dashboard.

### 3. My Learning Workspace
- Maintain personal learning records.
- Track learning progress.
- Update learning status.
- View learning statistics.
- Manage and remove learning records.

### 4. AI Learning Assistant
- Interact with an AI-powered learning assistant.
- Ask learning-related questions.
- Get assistance while exploring learning topics.
- Access the assistant through the application interface.

### 5. Knowledge Search and RAG
- Retrieve relevant information from available knowledge sources.
- Use retrieval-based context to support AI-assisted responses.
- Make learning information easier to explore.

### 6. Study Planner
- Create structured study plans.
- Organize learning objectives.
- Define daily learning activities.
- Track planned learning progress.

### 7. Certificate Vault
- Maintain an organized collection of certificates.
- Store and manage certificate records.
- Keep certification achievements accessible within the platform.

### 8. Advanced Workspace
- Access additional learning tools.
- Work with assessment-related functionality.
- Use an extended workspace for learning activities.

### 9. Interactive Dashboard
- Centralized application navigation.
- Dark-themed interface with a professional visual design.
- Dedicated sections for different learning activities.
- Floating AI assistant interface.

---

## Application Modules

| Module | Responsibility |
|---|---|
| Dashboard | Main application interface and navigation |
| Certification Catalogue | Certification discovery and browsing |
| Certification Analyzer | Certification information analysis |
| My Learning | Learning records and progress management |
| Study Planner | Study schedule and learning plans |
| AI Assistant | AI-supported learning interaction |
| Knowledge Search | Retrieval-based knowledge access |
| Certificate Vault | Certificate organization |
| Advanced Workspace | Additional learning and assessment tools |
| Database Layer | Application data persistence |
| Test Suite | Automated application testing |

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web application interface |
| SQLAlchemy | Database ORM and data management |
| SQLite / configured database | Persistent application data |
| AI / LLM Integration | AI-assisted learning functionality |
| RAG | Context-based knowledge retrieval |
| PDF Processing Libraries | Document and certificate-related processing |
| Pytest | Automated testing |
| Git | Version control |
| GitHub | Source code management |

---

## Project Architecture

The application follows a modular structure to separate interface components, database operations, and business logic.

```text
CertiPilotAI/
│
├── app/
│   ├── database/
│   │   ├── models.py
│   │   ├── db.py
│   │   └── migrations and database utilities
│   │
│   ├── pages/
│   │   ├── catalogue.py
│   │   ├── my_learning.py
│   │   └── advanced_workspace.py
│   │
│   └── services/
│       ├── learning_service.py
│       └── study_planner_service.py
│
├── assets/
│   └── style.css
│
├── tests/
│   └── Automated test modules
│
├── dashboard.py
├── requirements.txt
└── README.md
```

*Note: This is a simplified representation of the main project components, not an exhaustive file listing.*

---

## Installation and Setup

Follow these steps to run CertiPilot AI on a Windows machine.

### Prerequisites

- Python 3.11 or compatible version
- Git
- pip
- A Windows terminal or PowerShell

### Step 1: Clone the Repository

```bash
git clone https://github.com/shashankpandey9921/CertiPilot.git
```

### Step 2: Navigate to the Project

```bash
cd CertiPilot
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate the Environment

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

The application should open in your default browser.

---

## Testing

CertiPilot AI includes an automated test suite to validate application functionality.

**Latest recorded test result: 318 tests passed.**

Run the test suite using:

```bash
python -m pytest -v
```

The tests help verify application behavior and reduce regressions during development.

---

## Security and Data Management

The application uses a database layer for persistent application records.

Security considerations for running the project:

- Keep API keys and credentials outside publicly committed source files.
- Do not upload private user information or database files to a public repository.
- Use environment variables or an appropriate local configuration for secrets.
- Review database and application configuration before deployment.

---

## Project Status

**Development status: Core development completed.**

The current project includes its main dashboard, certification tools, learning workspace, AI-assisted functionality, database integration, and automated tests.

The current version is designed for local execution. Docker configuration and public cloud deployment are outside the scope of this version.

---

## Future Scope

Potential improvements include:

- Docker-based application packaging.
- Cloud deployment and production hosting.
- Enhanced user analytics and learning recommendations.
- Additional certification data integrations.
- Expanded AI-powered personalization.
- More comprehensive application monitoring.

---

## Author

**Shashank Pandey**

B.Tech – Computer Science and Engineering

GitHub: [shashankpandey9921](https://github.com/shashankpandey9921)

Repository: [CertiPilot AI](https://github.com/shashankpandey9921/CertiPilot)

---

*CertiPilot AI — One workspace for discovering certifications, organizing learning, and managing progress.*
