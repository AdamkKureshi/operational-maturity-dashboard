# Operational Maturity Assessment Dashboard

[Launch Live Demo](https://operational-maturity-dashboard.streamlit.app/)

A lightweight business transformation and operational diagnostics dashboard designed to assess organizational maturity across governance, process standardization, analytics visibility, automation readiness, documentation practices, and workforce resilience.

This independently initiated portfolio project combines business analysis, organizational diagnostics, product design, and AI-assisted software development to demonstrate how business requirements can be translated into a functional digital solution.

---

## Project Motivation

This project was one of my earliest independent initiatives during my transition towards business analysis and transformation consulting.

Coming from a background in Clinical Psychology and Healthcare Management & Innovation, I became interested in why organizations pursue digital transformation without first addressing underlying operational weaknesses.

Technology alone cannot resolve fragmented workflows, unclear governance structures, inconsistent processes, or excessive dependency on individuals.

I developed this dashboard to explore how organizational diagnostics, business analysis, and digital tools could be combined to translate an abstract management problem into a practical decision-support application.

I also explored the underlying problem in my article:

**[Digital Transformation Without Operational Readiness](https://medium.com/@adamkureshi.hr/digital-transformation-without-operational-readiness-89f54adccf82)**

---

## Executive Summary

Organizations often scale operational complexity faster than their governance structures, workflows, and systems maturity evolve.

This can result in:

- Fragmented workflows
- Manual coordination dependency
- Limited operational visibility
- Inconsistent documentation
- Reactive firefighting cultures
- Excessive dependency on individual employees
- Operational instability

The Operational Maturity Assessment Dashboard provides a lightweight operational diagnostics framework designed to:

- Capture structured maturity assessment inputs
- Calculate operational maturity scores
- Visualize organizational maturity
- Identify potential operational weaknesses
- Generate targeted improvement recommendations
- Support structured discussions around transformation priorities

The dashboard is intended as an exploratory decision-support tool rather than a substitute for comprehensive organizational assessment.

---

## Personal Contribution & Development Approach

This project was independently initiated as a practical learning exercise in business analysis, organizational transformation, and digital product development.

My contributions included:

- Problem identification and conceptualization
- Operational maturity framework design
- Business requirements analysis
- Functional requirements development
- Assessment dimensions and scoring logic
- Workflow design and process modeling
- User interface requirements
- Product scope definition
- Feature prioritization
- Governance and risk documentation
- Product roadmap development

I used Python, Streamlit, existing software libraries, and AI-assisted development tools to translate the concept into a functional application.

AI-assisted tools supported code generation, technical implementation, debugging, and iterative refinement.

My primary contribution centered on defining the business problem, structuring the assessment framework, establishing functional requirements, and making product and design decisions.

The project represents an important step in my development from identifying and analyzing organizational problems towards building functional digital solutions.

---

## Design Decisions & Trade-offs

The development process involved balancing analytical depth, technical feasibility, transparency, and usability.

Key design decisions included:

| Design Decision | Rationale |
|---|---|
| Rule-based scoring | Prioritized transparency and interpretability over algorithmic complexity |
| Six maturity domains | Established a manageable framework covering complementary operational dimensions |
| Structured 1–5 assessment scale | Simplified assessment inputs and supported consistent evaluation |
| Visual dashboards | Made assessment results easier to interpret |
| Threshold-based recommendations | Connected assessment outcomes with potential improvement actions |
| JSON-based configuration | Separated assessment configuration from application logic |
| CSV export | Provided a lightweight mechanism for retaining and reviewing results |
| Streamlit deployment | Enabled rapid prototyping and public accessibility |

The initial development prioritized a functional and understandable prototype rather than a feature-heavy or production-grade enterprise application.

---

## Key Features

### Operational Assessment

- Six operational maturity domains
- Structured assessment scoring using a 1–5 scale
- Domain-level operational evaluation

### Scoring Engine

- Normalized maturity calculations
- Overall operational maturity score
- Maturity stage classification

### Dashboard Analytics

- Bar chart visualization
- Radar chart operational maturity view
- Summary metrics dashboard

### Recommendations Engine

- Operational improvement recommendations
- Weak-domain identification
- Threshold-based guidance generation

### Export Capability

- CSV assessment export
- Lightweight reporting functionality

---

## Operational Maturity Domains

| Domain | Focus Area |
|---|---|
| Governance & Decision-Making | Escalation and operational oversight |
| Process Standardization | Workflow consistency |
| Analytics & Visibility | KPI and reporting maturity |
| Automation & Digital Enablement | Digital workflow support |
| Documentation & Knowledge Management | Institutional knowledge retention |
| Workforce Dependency & Resilience | Operational continuity and resilience |

Together, these domains provide a proposed framework for examining complementary dimensions of organizational readiness.

---

## Maturity Classification Model

| Score Range | Maturity Stage |
|---|---|
| 0–20 | Chaotic |
| 21–40 | Reactive |
| 41–60 | Semi-Structured |
| 61–80 | Emerging Systems |
| 81–100 | Operationally Mature |

The classification model provides an illustrative mechanism for interpreting operational maturity scores and identifying potential areas for improvement.

The scoring thresholds and maturity classifications represent a proposed framework and have not been empirically validated.

---

## Screenshots

### Dashboard Overview

![Dashboard Overview](assets/screenshots/dashboard_home.png)

### Operational Maturity Results

![Operational Maturity Results](assets/screenshots/assessment_results.png)

### Recommendations Engine

![Recommendations Engine](assets/screenshots/recommendations_section.png)

---

## Dashboard Workflow

```text
Assessment Input
        ↓
Validation Layer
        ↓
Scoring Engine
        ↓
Maturity Classification
        ↓
Visualization Layer
        ↓
Recommendations Engine
        ↓
Exportable Summary
```

The workflow translates structured assessment inputs into maturity classifications, visual insights, and potential operational improvement recommendations.

---

## Business Analysis & Project Documentation

The repository intentionally incorporates business analysis and project governance artifacts alongside the technical implementation.

These documents demonstrate the process of translating an organizational problem into a structured digital product concept.

| Document | Purpose |
|---|---|
| [Project Portfolio](docs/00_Project_Portfolio.md) | Overall project context and portfolio positioning |
| [Project Charter](docs/01_Project_Charter.md) | Project objectives, scope, and direction |
| [Business Requirements](docs/02_Business_Requirements.md) | Business needs and expected outcomes |
| [Functional Requirements](docs/03_Functional_Requirements.md) | Application functionality and system requirements |
| [Scope Matrix](docs/04_Scope_Matrix.md) | Project boundaries and scope definition |
| [MoSCoW Prioritization](docs/05_MoSCoW_Prioritization.md) | Feature prioritization and development trade-offs |
| [AS-IS vs TO-BE](docs/06_ASIS_vs_TOBE.md) | Current and proposed operational states |
| [Process Flow](docs/07_Process_Flow.md) | System and assessment workflow |
| [Data Model](docs/08_Data_Model.md) | Data structure and relationships |
| [Risk Register](docs/09_Risk_Register.md) | Potential project risks and considerations |
| [Product Roadmap](docs/10_Product_Roadmap.md) | Future development direction |

---

## Repository Structure

```text
operational-maturity-dashboard/
│
├── docs/
│   ├── 00_Project_Portfolio.md
│   ├── 01_Project_Charter.md
│   ├── 02_Business_Requirements.md
│   ├── 03_Functional_Requirements.md
│   ├── 04_Scope_Matrix.md
│   ├── 05_MoSCoW_Prioritization.md
│   ├── 06_ASIS_vs_TOBE.md
│   ├── 07_Process_Flow.md
│   ├── 08_Data_Model.md
│   ├── 09_Risk_Register.md
│   └── 10_Product_Roadmap.md
│
├── assets/
│   ├── diagrams/
│   ├── screenshots/
│   └── wireframes/
│
├── app.py
├── scoring_engine.py
├── maturity_model.json
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Visualization | Plotly |
| Processing | Python |
| Data Handling | Pandas |
| Configuration | JSON |
| Deployment | Streamlit Community Cloud |

---

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/AdamkKureshi/operational-maturity-dashboard.git
cd operational-maturity-dashboard
```

### 2. Create Virtual Environment

#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

#### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Application

```bash
streamlit run app.py
```

Alternatively, access the publicly deployed application:

[Launch Operational Maturity Dashboard](https://operational-maturity-dashboard.streamlit.app/)

---

## Strategic Positioning

This project demonstrates applied capabilities across:

- Business analysis
- Operational transformation
- Organizational diagnostics
- Systems thinking
- Requirements engineering
- Governance documentation
- Process engineering
- Product design and prioritization
- Dashboard analytics
- Lightweight solution architecture
- AI-assisted digital product development

The repository intentionally combines:

- Business analysis artifacts
- Operational workflow analysis
- Systems documentation
- Product development planning
- Technical implementation

The objective is to demonstrate how interdisciplinary management knowledge and emerging technical capabilities can be combined to address organizational problems.

---

## Limitations & Validation

The dashboard is an exploratory portfolio prototype rather than a commercially or empirically validated organizational assessment instrument.

The maturity dimensions, scoring thresholds, and recommendations represent a proposed diagnostic framework requiring further evaluation.

Key limitations include:

- The assessment framework has not been empirically validated.
- Assessment inputs rely on user judgment.
- Scoring thresholds represent proposed maturity classifications.
- Organizational contexts may require different assessment dimensions and weightings.
- Recommendations are rule-based rather than contextually adaptive.
- Commercial demand and willingness to pay have not been established.
- The application has not been evaluated through formal organizational implementation studies.

Future validation priorities include:

- Assessing the relevance of maturity dimensions across organizational contexts
- Evaluating the reliability and validity of the scoring framework
- Testing usability with intended users
- Assessing whether recommendations support meaningful operational decisions
- Investigating practical demand and commercial viability

The dashboard should therefore be used as a starting point for structured organizational reflection rather than as a definitive assessment of organizational performance.

---

## Reflections & Lessons Learned

Developing this project helped me understand the distinction between identifying a business problem, designing a potential solution, and establishing whether that solution creates meaningful value.

The experience reinforced several principles:

- Technology should address clearly defined organizational needs.
- Business requirements should guide technical development.
- Transparency and usability can be more valuable than unnecessary technical complexity.
- A functional prototype does not automatically establish practical usefulness.
- Technical feasibility does not necessarily establish commercial viability.
- User feedback and problem validation should guide further development.

If undertaking the project again, I would involve potential users and organizational practitioners earlier in the development process.

I would prioritize validating the assessment framework, understanding existing organizational practices, and investigating whether the proposed solution supports better decisions before investing in additional functionality.

---

## Future Roadmap

Future development would be guided by user feedback, framework validation, and demonstrated organizational needs.

### Phase 1 — Problem & Framework Validation

- Interviews with organizational practitioners
- User feedback and usability testing
- Assessment dimension refinement
- Scoring methodology evaluation
- Investigation of practical demand

### Phase 2 — Functional Enhancements

- PDF reporting
- Configurable domain weightings
- Enhanced assessment recommendations
- Historical maturity tracking
- Multi-department assessment capability

### Phase 3 — Organizational & Commercial Development

- Organizational benchmarking
- Multi-user assessment workflows
- Production-grade deployment
- Organizational operational intelligence features
- Evaluation of commercial use cases and willingness to pay

These enhancements represent potential development directions rather than committed product features.

---

## Related Writing

**Digital Transformation Without Operational Readiness**

An exploration of the organizational and operational foundations required for meaningful digital transformation.

[Read the article on Medium](https://medium.com/@adamkureshi.hr/digital-transformation-without-operational-readiness-89f54adccf82)

---

## Author

**Adam Kamran Kureshi**

MS Clinical Psychology  
MS Healthcare Management & Innovation

Business Analysis | Business Transformation | Healthcare Systems | Digital Strategy | Operational Analytics | Systems Thinking

### Professional & Project Links

- [GitHub](https://github.com/AdamkKureshi)
- [LinkedIn](https://www.linkedin.com/in/adam-kureshi/)
- [Medium](https://medium.com/@adamkureshi.hr)
- [Live Application](https://operational-maturity-dashboard.streamlit.app/)

---

## Project Status & Usage

This project is intended for portfolio, learning, research exploration, and demonstration purposes.

It represents an independently initiated business analysis and digital product development project supported by AI-assisted development tools.

The application is an exploratory prototype and is not intended to replace comprehensive organizational diagnostics, professional consulting assessments, or validated measurement instruments.
