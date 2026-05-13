# Functional Requirements Specification (FRS)
## Operational Maturity Assessment Dashboard

---

# 1. Introduction

This document defines the functional requirements for the Operational Maturity Assessment Dashboard MVP.

The purpose of this document is to translate business requirements into system-level functional behaviors and define how the application will operate from a user and processing perspective.

The MVP focuses on lightweight operational maturity assessment, visualization, and recommendation generation through a locally deployed Streamlit dashboard.

---

# 2. System Overview

The Operational Maturity Assessment Dashboard is a lightweight web-based application that enables users to:

- complete operational maturity assessments,
- generate operational maturity scores,
- visualize organizational maturity,
- identify weak operational domains,
- and export assessment outputs.

The application is intended as:
- a portfolio-grade transformation artifact,
- and a lightweight operational diagnostics prototype.

---

# 3. User Roles

| Role | Description |
|---|---|
| User | Completes maturity assessment |
| Business Analyst | Reviews operational scoring outputs |
| Operations Manager | Reviews operational maturity results |
| Executive Reviewer | Reviews organizational maturity summary |

---

# 4. Functional Modules

| Module ID | Module Name |
|---|---|
| FM-01 | Assessment Input Module |
| FM-02 | Scoring Engine |
| FM-03 | Visualization Engine |
| FM-04 | Recommendations Engine |
| FM-05 | Export Module |

---

# 5. Functional Requirements

---

# 5.1 Assessment Input Module

## Description

This module captures user responses related to operational maturity assessment domains.

---

## Functional Requirements

| Requirement ID | Functional Requirement |
|---|---|
| FR-01 | The system shall display operational maturity assessment questions |
| FR-02 | The system shall support scoring inputs using a 1–5 scale |
| FR-03 | The system shall group questions by operational domain |
| FR-04 | The system shall capture responses for all maturity domains |
| FR-05 | The system shall validate assessment completion before scoring |

---

## Inputs

- User maturity assessment scores
- Domain-specific operational responses

---

## Outputs

- Structured assessment dataset
- Domain-level score inputs

---

# 5.2 Scoring Engine

## Description

This module calculates normalized operational maturity scores based on assessment inputs.

---

## Functional Requirements

| Requirement ID | Functional Requirement |
|---|---|
| FR-06 | The system shall calculate domain-level maturity scores |
| FR-07 | The system shall normalize scores to a 0–100 scale |
| FR-08 | The system shall calculate overall organizational maturity |
| FR-09 | The system shall classify maturity stages based on predefined thresholds |

---

## Inputs

- User assessment responses
- Maturity model configuration

---

## Outputs

- Domain scores
- Overall maturity score
- Maturity classification

---

# 5.3 Visualization Engine

## Description

This module visualizes operational maturity outputs through interactive charts and summary displays.

---

## Functional Requirements

| Requirement ID | Functional Requirement |
|---|---|
| FR-10 | The system shall display maturity scores through bar charts |
| FR-11 | The system shall display radar chart visualization |
| FR-12 | The system shall display overall maturity summary metrics |
| FR-13 | The system shall display domain-level maturity visibility |

---

## Inputs

- Calculated maturity scores

---

## Outputs

- Bar chart visualization
- Radar chart visualization
- Summary metrics dashboard

---

# 5.4 Recommendations Engine

## Description

This module generates operational recommendations based on maturity scoring outcomes.

---

## Functional Requirements

| Requirement ID | Functional Requirement |
|---|---|
| FR-14 | The system shall identify low-scoring domains |
| FR-15 | The system shall generate recommendations for weak operational areas |
| FR-16 | The system shall prioritize recommendations based on score thresholds |

---

## Inputs

- Domain maturity scores
- Recommendation thresholds

---

## Outputs

- Operational recommendations
- Priority improvement indicators

---

# 5.5 Export Module

## Description

This module allows users to export assessment summaries.

---

## Functional Requirements

| Requirement ID | Functional Requirement |
|---|---|
| FR-17 | The system shall generate exportable assessment summaries |
| FR-18 | The system shall support CSV export functionality |

---

## Inputs

- Assessment results dataset

---

## Outputs

- CSV assessment summary file

---

# 6. Non-Functional Requirements

| Requirement ID | Requirement |
|---|---|
| NFR-01 | The dashboard shall load within acceptable local execution speed |
| NFR-02 | The MVP shall support local deployment |
| NFR-03 | The system shall maintain lightweight architecture |
| NFR-04 | The interface shall remain user-friendly and readable |
| NFR-05 | The application shall support standard desktop browsers |

---

# 7. Data Requirements

| Data Element | Description |
|---|---|
| Domain Score | Normalized operational maturity score |
| Overall Score | Aggregate maturity score |
| Maturity Stage | Organizational maturity classification |
| Recommendation | Improvement suggestion |

---

# 8. Processing Logic

## Scoring Logic

The system shall:
1. Capture assessment responses
2. Calculate average domain scores
3. Normalize scores to a 0–100 scale
4. Calculate overall maturity score
5. Assign maturity stage classification
6. Generate recommendations for weak domains

---

# 9. Maturity Classification Logic

| Score Range | Classification |
|---|---|
| 0–20 | Chaotic |
| 21–40 | Reactive |
| 41–60 | Semi-Structured |
| 61–80 | Emerging Systems |
| 81–100 | Operationally Mature |

---

# 10. Error Handling Requirements

| Requirement ID | Requirement |
|---|---|
| ER-01 | The system shall prevent incomplete assessment submission |
| ER-02 | The system shall validate scoring inputs |
| ER-03 | The system shall prevent invalid score ranges |

---

# 11. Technical Architecture

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Visualization | Plotly |
| Data Processing | Python |
| Data Handling | Pandas |
| Configuration | JSON |

---

# 12. Assumptions

The project assumes:
- users can manually assess operational maturity,
- the MVP will remain lightweight,
- and local deployment is sufficient for demonstration purposes.

---

# 13. Constraints

| Constraint | Description |
|---|---|
| Timeline | One-week MVP target |
| Infrastructure | Local deployment only |
| Resources | Single-developer implementation |
| Scope | MVP-only feature boundary |

---

# 14. Future Functional Enhancements

Potential future enhancements include:
- user authentication,
- cloud deployment,
- PDF reporting,
- benchmarking,
- historical trend tracking,
- weighted scoring models,
- and multi-department assessments.

---

# 15. Conclusion

This FRS establishes the system-level functional behavior for the Operational Maturity Assessment Dashboard MVP and provides the implementation foundation for dashboard development, scoring logic, visualization, and recommendation generation.