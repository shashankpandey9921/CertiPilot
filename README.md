# CertiPilot AI

### AI-Powered Certification and Learning Management Platform

CertiPilot AI is an intelligent certification and learning management platform designed to help users discover professional certifications, analyze learning opportunities, organize their study progress, and manage their certification journey through a centralized workspace.

The platform combines certification management, AI-powered assistance, learning organization, document processing, and progress tracking in one application.

---

## Project Overview

Preparing for professional certifications can involve researching multiple platforms, comparing learning paths, organizing study schedules, and managing certificates.

CertiPilot AI aims to simplify this process by providing an integrated platform where users can manage their certification and learning activities efficiently.

### Project Objectives

- Simplify certification discovery and management.
- Provide AI-powered certification analysis and learning assistance.
- Organize learning goals and study progress.
- Manage certificates in a centralized digital vault.
- Provide an interactive workspace for certification preparation.
- Improve the overall learning management experience.

---

## Key Features

### 1. User Authentication
- User registration and login.
- User-specific application access.
- Database-backed user management.

### 2. Certification Catalogue
- Browse available certifications.
- Explore certification information.
- Organize and discover learning opportunities.

### 3. AI Certification Analyzer
- Analyze certification-related information.
- Support informed certification decisions.
- Provide AI-assisted insights.

### 4. My Learning
- Maintain a personal learning list.
- Track learning progress.
- Update learning status.
- Manage saved learning activities.

### 5. AI Learning Assistant
- AI-powered learning support.
- Interactive assistance for certification-related questions.
- Floating chatbot interface for convenient access.

### 6. Knowledge Search and RAG
- Retrieve relevant information from available knowledge sources.
- Support document-based question answering.
- Use Retrieval-Augmented Generation (RAG) for contextual responses.

### 7. Study Planner
- Organize study activities.
- Manage learning schedules.
- Support structured certification preparation.

### 8. Certificate Vault
- Maintain certification documents.
- Organize certificate records.
- Access saved certificate information.

### 9. Advanced Workspace
- Centralized learning workspace.
- Additional tools for certification preparation.
- Integrated learning management experience.

### 10. Interactive Dashboard
- Centralized application navigation.
- Overview of learning activities.
- Access to major application modules.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend / Interface | Streamlit |
| Database | SQLite |
| ORM | SQLAlchemy |
| AI Integration | LLM-based AI |
| Knowledge Retrieval | RAG |
| Document Processing | Python PDF-processing libraries |
| Testing | Pytest |
| Version Control | Git and GitHub |
| Development Environment | VS Code |

---

## Project Architecture

The project follows a modular structure to separate application pages, database operations, and business logic.

```text
CertiPilotAI/
│
├── app/
│   ├── database/
│   │   └── db.py
│   │
│   ├── pages/
│   │   ├── catalogue.py
│   │   ├── my_learning.py
│   │   └── advanced_workspace.py
│   │
│   ├── services/
│   │
│   └── models/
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

*Note: This is a simplified overview of the project structure.*

---

## Installation and Setup

### Prerequisites

- Python 3.11 or compatible version
- Git
- Visual Studio Code (recommended)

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

The application will open in your browser.

---

## Running Tests

CertiPilot AI includes automated tests using Pytest.

Run the complete test suite:

```bash
python -m pytest -v
```

### Test Results

**Latest recorded test result:**

- 318 tests passed.
- Test framework: Pytest.

---

## Project Screenshots

Explore the CertiPilot AI interface and its major application modules.

### Main Dashboard

![CertiPilot AI Dashboard](assets/screenshots/dashboard.png)

### Certification Management

![Certification Catalogue](assets/screenshots/certification-catalogue.png)

![Certification Analyzer](assets/screenshots/certification-analyzer.png)

### Learning Workspace

![My Learning](assets/screenshots/my-learning.png)

![AI Learning Assistant](assets/screenshots/ai-assistant.png)

![Study Planner](assets/screenshots/study-planner.png)

### Certificate Management

![Certificate Vault](assets/screenshots/certificate-vault.png)

### Advanced Workspace

![Advanced Workspace](assets/screenshots/advanced-workspace.png)

---

## Security and Data Management

- Database-backed application data management.
- User authentication functionality.
- Environment-based configuration for sensitive settings where applicable.
- Dependency management through `requirements.txt`.
- Git exclusions for local environment and sensitive configuration files.

**Important:** Keep API keys and other credentials out of source code and public repositories.

---

## Project Status

**Development Status: Core application completed**

The main application modules, learning workspace, AI-assisted features, database integration, interface, and automated tests have been implemented.

The project is maintained as a portfolio and demonstration application.

---

## Future Improvements

Potential future enhancements include:

- Cloud database integration.
- Additional AI-powered learning recommendations.
- More certification providers and learning resources.
- Enhanced analytics and progress reporting.
- Cloud deployment and scalability improvements.
- Additional integrations with external learning platforms.

---

## Author

**Shashank Pandey**

B.Tech – Computer Science and Engineering

GitHub: [@shashankpandey9921](https://github.com/shashankpandey9921)

LinkedIn: [Shashank Pandey](https://linkedin.com/in/shashank-pandey-6a1807312)

---

## License

This project is available for educational and portfolio demonstration purposes. Add a formal open-source license if you intend to permit reuse under specific terms.
