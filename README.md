# CertiPilot AI

### AI-Powered Certification Discovery, Learning Management & Productivity Platform

\<p align="center">   \<strong>Discover Certifications • Organize Learning • Track Progress\</strong> \</p>

CertiPilot AI is an intelligent learning and certification management platform built with Python and Streamlit. It brings certification discovery, certification analysis, AI-assisted learning, study planning, knowledge retrieval, and certificate management together in one centralized workspace.

The platform aims to simplify the learning journey by providing users with tools to explore certification opportunities, organize their learning activities, monitor progress, and manage their achievements.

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
- [Project Screenshots](#project-screenshots)
- [Project Status](#project-status)
- [Future Scope](#future-scope)
- [Author](#author)

---

## Overview

Learning and professional development often involve multiple activities, including discovering certifications, researching learning opportunities, preparing study schedules, tracking progress, and maintaining certificates.

Managing these activities separately can make the learning process difficult to organize.

CertiPilot AI provides a centralized platform that brings these activities together through an interactive dashboard.

The application combines traditional application functionality with AI-assisted learning capabilities to create an organized learning workspace.

### Project Objectives

- Simplify certification discovery and research.
- Provide tools for certification information analysis.
- Organize personal learning activities.
- Support structured study planning.
- Provide AI-assisted learning interaction.
- Enable knowledge retrieval from available resources.
- Maintain organized certificate records.
- Provide a centralized learning dashboard.

---

## Problem Statement

Learners frequently face challenges when managing their professional development:

1. Finding relevant certifications across different platforms.
2. Comparing and understanding certification opportunities.
3. Organizing learning activities and study schedules.
4. Maintaining consistent learning progress.
5. Finding relevant information while studying.
6. Managing certificates and achievements in one place.

These challenges can make learning management time-consuming and fragmented.

## Our Solution

CertiPilot AI addresses these challenges by bringing important learning-related capabilities into one application.

Through a centralized dashboard, users can explore certification opportunities, analyze information, organize learning records, interact with an AI learning assistant, create study plans, and manage certificate records.

The application follows a modular architecture to keep its major components organized and maintainable.

---

## Key Features

### 1. Certification Catalogue

A centralized area for discovering and exploring certification opportunities.

- Browse certification information.
- Explore available certification options.
- Access certification details.
- Organize certification discovery within one workspace.

### 2. Certification Analyzer

Tools for analyzing certification-related information.

- Work with certification links.
- Analyze certification information.
- Support more organized certification research.

### 3. My Learning Workspace

A dedicated workspace for managing learning activities.

- Maintain personal learning records.
- Track learning progress.
- Update learning status.
- View learning statistics.
- Remove learning records when required.

### 4. AI Learning Assistant

An AI-assisted interface for learning-related interactions.

- Ask learning-related questions.
- Get assistance with learning topics.
- Interact through the application's assistant interface.
- Access the assistant using the floating chatbot interface.

### 5. Knowledge Search and Retrieval

A knowledge retrieval capability designed to make relevant learning information easier to access.

- Retrieve information from available knowledge sources.
- Support context-based AI interactions.
- Use retrieval-based techniques to provide relevant information.

### 6. Study Planner

Tools for organizing learning goals and study activities.

- Create structured study plans.
- Define learning objectives.
- Organize daily learning activities.
- Maintain planned learning tasks.

### 7. Certificate Vault

A dedicated area for certificate organization.

- Maintain certificate records.
- Organize certification achievements.
- Access stored certificate information through the application.

### 8. Advanced Workspace

An extended workspace containing additional learning functionality.

- Access advanced learning tools.
- Work with assessment-related functionality.
- Explore additional learning activities.

### 9. Interactive Dashboard

A centralized interface for accessing application functionality.

- Dedicated application sections.
- Dark-themed professional interface.
- Centralized navigation.
- Interactive dashboard components.
- Floating AI assistant interface.

---

## Application Modules

| Module                  | Description                               |
| ----------------------- | ----------------------------------------- |
| Dashboard               | Main application interface and navigation |
| Certification Catalogue | Certification discovery and browsing      |
| Certification Analyzer  | Certification information analysis        |
| My Learning             | Learning records and progress management  |
| AI Learning Assistant   | AI-supported learning interaction         |
| Knowledge Search        | Context-based information retrieval       |
| Study Planner           | Study planning and learning organization  |
| Certificate Vault       | Certificate record management             |
| Advanced Workspace      | Additional learning and assessment tools  |
| Database Layer          | Persistent application data management    |
| Test Suite              | Automated application testing             |

---

## Technology Stack

| Technology                   | Purpose                               |
| ---------------------------- | ------------------------------------- |
| Python                       | Core application development          |
| Streamlit                    | Interactive web application interface |
| SQLAlchemy                   | Database ORM and data management      |
| SQLite / configured database | Persistent data storage               |
| AI / LLM Integration         | AI-assisted learning functionality    |
| RAG                          | Context-based knowledge retrieval     |
| PDF Processing Libraries     | Document processing functionality     |
| Pytest                       | Automated testing                     |
| Git                          | Version control                       |
| GitHub                       | Source code hosting and collaboration |

---

## Project Architecture

CertiPilot AI uses a modular structure to separate application pages, database functionality, reusable services, and user interface assets.

```text
CertiPilotAI/
│
├── app/
│   ├── database/
│   │   ├── models.py
│   │   ├── db.py
│   │   └── database utilities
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
│   └── automated test modules
│
├── dashboard.py
├── requirements.txt
└── README.md
```

*Note: This is a simplified representation of the main project components. The repository may contain additional modules and supporting files.*

---

## Installation and Setup

Follow these instructions to run CertiPilot AI locally on Windows.

### Prerequisites

Make sure the following tools are installed:

- Python 3.11 or a compatible version.
- Git.
- pip.
- Windows PowerShell or another terminal.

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

### Step 6: Start the Application

Continue to the next section to launch the dashboard.

---

## Running the Application

After installing the dependencies and activating the virtual environment, execute:

```bash
streamlit run dashboard.py
```

Streamlit will display a local application URL in the terminal.

Open that URL in your browser to access the CertiPilot AI dashboard.

---

## Testing

CertiPilot AI includes an automated test suite using Pytest.

### Run All Tests

```bash
python -m pytest -v
```

### Recorded Test Results

\<details>
\<summary>\<strong>Latest recorded test result\</strong>\</summary>

**318 tests passed.**

The test suite completed successfully during the project's development and validation process.

\</details>

Automated testing helps validate application behavior and identify regressions during development.

---

## Security and Data Management

Security and data management are important considerations when working with an application that maintains user records and application configuration.

Recommended practices:

- Keep API keys and credentials outside publicly committed source files.
- Store sensitive configuration in environment variables or an appropriate local configuration.
- Do not upload private user information to a public repository.
- Keep local database files and private certificate uploads out of public commits.
- Review application configuration before deploying the application.
- Use appropriate access controls when handling personal information.

---

## Project Screenshots

Screenshots of the application can be added here to demonstrate its interface and major functionality.

Suggested screenshots:

1. Main dashboard.
2. Certification catalogue.
3. Certification analyzer.
4. My Learning workspace.
5. AI Learning Assistant.
6. Study Planner.
7. Certificate Vault.
8. Advanced Workspace.

*Screenshots will be added in a future documentation update.*

---

## Project Status

**Status: Core Development Completed**

The current version includes the primary dashboard, certification-related tools, learning management functionality, AI-assisted learning features, database integration, and automated testing.

The application is currently intended for local execution.

Docker packaging and public cloud deployment are not included in this version.

---

## Future Scope

Potential future improvements include:

- Docker-based application packaging.
- Cloud deployment and production hosting.
- Enhanced learning analytics.
- Additional certification data integrations.
- Improved AI-powered learning recommendations.
- Expanded assessment functionality.
- Application monitoring and performance improvements.

---

## Author

**Shashank Pandey**

B.Tech – Computer Science and Engineering

GitHub: [@shashankpandey9921](https://github.com/shashankpandey9921)

Project Repository: [CertiPilot AI](https://github.com/shashankpandey9921/CertiPilot)

---

\<p align="center">
&#x20; \<strong>CertiPilot AI\</strong>\<br>
&#x20; One workspace for discovering certifications, organizing learning, and managing progress.
\</p>
