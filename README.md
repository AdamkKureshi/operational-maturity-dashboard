# Live Demo

[Launch Operational Maturity Dashboard](https://operational-maturity-dashboard.streamlit.app)

# Operational Maturity Assessment Dashboard

A lightweight business transformation and operational diagnostics dashboard designed to assess organizational maturity across governance, process standardization, analytics visibility, automation readiness, documentation practices, and workforce resilience.

This project was developed as a portfolio-grade business analysis and systems transformation initiative demonstrating:
- operational maturity modeling,
- business requirements analysis,
- workflow engineering,
- dashboard development,
- governance documentation,
- and transformation-oriented systems thinking.

---

# Executive Summary

Organizations often scale operational complexity faster than their governance structures, workflows, and systems maturity evolve.

This can result in:
- fragmented workflows,
- manual coordination dependency,
- limited operational visibility,
- inconsistent documentation,
- reactive firefighting cultures,
- and operational instability.

The Operational Maturity Assessment Dashboard provides a lightweight operational diagnostics framework capable of:
- capturing maturity assessment inputs,
- calculating operational maturity scores,
- visualizing organizational maturity,
- identifying operational weaknesses,
- and generating targeted recommendations.

---

# Key Features

## Operational Assessment
- Six operational maturity domains
- Structured assessment scoring (1–5 scale)
- Domain-level operational evaluation

## Scoring Engine
- Normalized maturity calculations
- Overall operational maturity score
- Maturity stage classification

## Dashboard Analytics
- Bar chart visualization
- Radar chart operational maturity view
- Summary metrics dashboard

## Recommendations Engine
- Operational improvement recommendations
- Weak-domain identification
- Threshold-based guidance generation

## Export Capability
- CSV assessment export
- Lightweight reporting functionality

---

# Operational Maturity Domains

| Domain | Focus Area |
|---|---|
| Governance & Decision-Making | Escalation and operational oversight |
| Process Standardization | Workflow consistency |
| Analytics & Visibility | KPI and reporting maturity |
| Automation & Digital Enablement | Digital workflow support |
| Documentation & Knowledge Management | Institutional knowledge retention |
| Workforce Dependency & Resilience | Operational continuity and resilience |

---

# Maturity Classification Model

| Score Range | Maturity Stage |
|---|---|
| 0–20 | Chaotic |
| 21–40 | Reactive |
| 41–60 | Semi-Structured |
| 61–80 | Emerging Systems |
| 81–100 | Operationally Mature |

---

# Repository Structure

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

# Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Visualization | Plotly |
| Processing | Python |
| Data Handling | Pandas |
| Configuration | JSON |

---

# Installation

## Clone Repository

```bash
git clone https://github.com/AdamkKureshi/operational-maturity-dashboard.git
cd operational-maturity-dashboard
```

---

## Create Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Run Application

```bash
streamlit run app.py
```

---

# Dashboard Workflow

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

---

# Strategic Positioning

This project demonstrates capabilities across:
- business analysis,
- operational transformation,
- systems thinking,
- governance documentation,
- process engineering,
- dashboard analytics,
- and lightweight solution architecture.

The repository intentionally combines:
- business analysis artifacts,
- operational workflow analysis,
- systems documentation,
- and technical implementation

to simulate a structured transformation initiative.

---

# Screenshots

## Dashboard Overview

![Dashboard Overview](assets/screenshots/dashboard_home.png)

---

## Operational Maturity Results

## Operational Maturity Results

![Operational Maturity Results](assets/screenshots/assessment_results.png)

---

## Recommendations Engine

## Recommendations Engine

![Recommendations Engine](assets/screenshots/recommendations_section.png)

---

# Future Roadmap

Potential future enhancements include:
- PDF reporting,
- benchmarking,
- historical maturity tracking,
- weighted scoring,
- cloud deployment,
- multi-department assessment capability,
- and organizational operational intelligence features.

---

# Author

Adam Kamran Kureshi

Business Transformation | Healthcare Systems | Digital Strategy | Operational Analytics | Business Analysis | Systems Thinking

GitHub:
https://github.com/AdamkKureshi

---

# License

This project is intended for portfolio, learning, and demonstration purposes.