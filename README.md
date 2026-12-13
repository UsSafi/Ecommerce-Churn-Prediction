# E-commerce Customer Churn Prediction

## Intelligent Retention System

**End-to-end data science | Predictive analytics | Explainable AI | Business decision support**

> Source-code portfolio and technical case study. Public disclosure review is ongoing; this is not a standalone application or production deployment.

## Project at a glance

| Component | Configuration |
| --- | --- |
| Industry | E-commerce and retail |
| Problem | Customer churn prediction |
| Learning approach | Supervised binary classification |
| Dataset | Online Retail II |
| Frozen champion | Random Forest |
| Selected trial | OPT-RF-004 |
| Approved predictors | 40 |
| Observation window | 180 days |
| Prediction horizon | 90 days |
| Classification threshold | 0.31 |
| Calibration | Uncalibrated |
| Research application | Streamlit, eight pages |

## Table of contents

- [Business problem](#business-problem)
- [Project objectives](#project-objectives)
- [Dataset](#dataset)
- [Technology stack](#technology-stack)
- [System architecture](#system-architecture)
- [Project methodology](#project-methodology)
- [Predictive modeling](#predictive-modeling)
- [Model performance](#model-performance)
- [Explainable AI](#explainable-ai)
- [Retention and financial analysis](#retention-and-financial-analysis)
- [Streamlit application](#streamlit-application)
- [Repository structure](#repository-structure)
- [Reproducibility](#reproducibility)
- [Limitations and responsible use](#limitations-and-responsible-use)
- [Dataset attribution and licensing](#dataset-attribution-and-licensing)

## Business problem

Customer churn represents the loss of customer activity and potential future revenue.

In non-contractual e-commerce, customers do not necessarily announce their departure. Their purchasing activity may decline or stop without a formal cancellation.

The project investigates how historical transactional behavior can be transformed into churn-risk estimates and used to support retention planning.

## Project objectives

- Develop a leakage-aware temporal prediction workflow.
- Construct meaningful customer behavioral features.
- Evaluate supervised classification models.
- Preserve a frozen predictive configuration.
- Interpret important predictive drivers.
- Identify customer risk segments.
- Investigate capacity-constrained retention policies.
- Evaluate hypothetical financial retention scenarios.
- Build an interactive research application.
- Document methodological and operational limitations.

## Dataset

The project uses Online Retail II, a historical transactional dataset distributed through the UCI Machine Learning Repository.

- Dataset creator: Daqing Chen.
- License: CC BY 4.0.
- Original source: https://archive.ics.uci.edu/dataset/502/online+retail+ii

The original project processes transactional information to construct customer-level temporal analytical features.

Customer-level datasets are excluded from this portfolio.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Programming | Python, SQL |
| Data manipulation | Pandas, NumPy |
| Statistical analysis | SciPy, Statsmodels and descriptive statistics |
| Database | PostgreSQL, SQLAlchemy |
| Machine learning | Scikit-learn, XGBoost |
| Explainable AI | SHAP, permutation importance |
| Visualization | Matplotlib, Seaborn, Plotly |
| Application | Streamlit, HTML, CSS |
| Development | Jupyter Notebook, VS Code |
| Version control | Git |
| Documentation | Markdown, JSON, Mermaid |

## System architecture

```mermaid
flowchart TD
    A[Online Retail II] --> B[Data understanding]
    B --> C[Cleaning and validation]
    C --> D[PostgreSQL integration]
    D --> E[Exploratory data analysis]
    E --> F[Temporal feature engineering]
    F --> G[Chronological data partitions]
    G --> H[Machine learning development]
    H --> I[Optimization and model selection]
    I --> J[Frozen Random Forest model]
    J --> K[Explainable AI]
    K --> L[Risk segmentation]
    L --> M[Retention policy analysis]
    M --> N[Hypothetical financial scenarios]
    K --> O[Scientific visualizations]
    N --> O
    O --> P[Streamlit research application]
    P --> Q[Documentation and reproducibility]
```

This diagram represents the conceptual project workflow, not an independently certified runtime dependency graph.

## Project methodology

| Phase | Main contribution |
| --- | --- |
| 1 | Problem definition and data understanding |
| 2 | Cleaning, advanced validation and database integration |
| 3 | Exploratory analysis and statistical investigation |
| 4 | Temporal feature engineering and analytical preparation |
| 5 | Supervised machine learning development |
| 6 | Optimization, calibration assessment and model selection |
| 7 | Explainable AI, risk analysis and retention economics |
| 8 | Scientific and interactive visualization |
| 9 | Streamlit application development |
| 10 | Documentation, reproducibility and portfolio preparation |

## Predictive modeling

The analytical design uses historical customer observation windows to estimate churn risk over a future prediction horizon.

The original workflow distinguishes chronological training, validation and testing partitions.

The frozen Random Forest model uses 40 approved predictors, a 180-day observation window and a 90-day prediction horizon.

The selected classification threshold is 0.31. The frozen probability configuration is uncalibrated.

Probability outputs should not automatically be interpreted as perfectly calibrated real-world event frequencies.

## Model performance

The following values are recovered from the original registered evaluation evidence. No new testing was performed during portfolio preparation.

| Metric | Development validation | Final held-out testing |
| --- | --- | --- |
| ROC-AUC | 0.745278 | 0.743683 |
| Average Precision | 0.740948 | 0.626125 |
| Accuracy | 0.685667 | 0.594326 |
| Balanced Accuracy | 0.654917 | 0.644224 |
| Precision | 0.649691 | 0.507981 |
| Recall | 0.939061 | 0.949006 |
| F1-score | 0.768023 | 0.661745 |
| Brier Score | 0.200705 | 0.206577 |
| Log Loss | 0.585109 | 0.596302 |

Values are reported on their original metric scales and displayed to six decimal places.

Development-validation and final held-out testing results must not be interpreted as interchangeable.

Average precision and PR-AUC retain distinct metric names.

Lower Brier Score and Log Loss indicate better probability prediction performance under their definitions.

Any unrecognized or unavailable metric is omitted rather than estimated.

## Explainable AI

The original project investigates predictive drivers through feature importance and SHAP-based explanations.

The explanation workflow includes:

- Native feature importance.
- Permutation importance.
- Global SHAP attribution summaries.
- Explanation reliability and stability assessment.
- Aggregate driver interpretation.

Predictive explanations describe model behavior and do not establish causal intervention effects.

## Retention and financial analysis

The project investigates how churn-risk estimates can support risk segmentation and prioritization of customers under limited intervention capacity.

The original retention analysis includes hypothetical intervention effectiveness, contribution margins and contact costs.

The conceptual expected net benefit per contact is:

$$
\text{Expected Net Benefit} = p \times e \times V - C
$$

Where:

- p: estimated churn probability.
- e: assumed retention effectiveness.
- V: assumed retained contribution margin.
- C: intervention cost.

All financial scenarios are hypothetical. They do not represent measured campaign effectiveness, realized profit or proven causal business impact.

## Streamlit application

The original local research application contains eight registered pages:

| Page | Purpose |
| --- | --- |
| Executive Overview | High-level project and analytical overview |
| Customer Analytics | Registered customer behavior and aggregate analytics |
| Model Performance | Original predictive evaluation evidence |
| Explainable AI | Predictive driver and explanation summaries |
| Churn Prediction | Controlled fictional-input prediction demonstration |
| Risk and Retention | Risk segmentation and retention policy analysis |
| Financial Scenarios | Hypothetical financial calculator and scenario exploration |
| About and Limitations | Methodology, responsible use and limitations |

The original application entry point is `app/main_v11.py`.

The private portfolio candidate is not a complete standalone distribution. Protected models and required analytical artifacts are intentionally excluded.

## Repository structure

This repository contains selected source code and documentation from the original project, including the December UI redesign.

```text
.streamlit/   Theme configuration
app/          Application entry point and compatibility modules
app/ui/       Eight redesigned pages, sidebar and shared theme
src/          Nine application backend modules
assets/       Three conceptual and evaluation visuals
docs/         Attribution, contents and release limitations
README.md
CASE_STUDY.md
PACKAGE_OVERVIEW.md
PRESENTATION_STORYLINE.md
VISUAL_USAGE_GUIDE.md
requirements.txt
.gitignore
```

See [contents](docs/CONTENTS.md) and [case study](CASE_STUDY.md). The original notebooks, SQL scripts, datasets, models, analytical reports and runtime configuration are not distributed here.

## Reproducibility

The original project has registered environment documentation, an execution runbook, package inventories and dependency review evidence.

The historical application environment used Python 3.13.5.

Reproduction requires an authorized project copy, reviewed dependencies and the correct protected artifacts.

The portfolio does not include the complete environment or all runtime dependencies. In particular, the application requires `reports/12_streamlit_application_development_config.json` and additional registered artifacts, which are intentionally absent. Installing requirements alone will not launch the full application. The dependency list is a historical environment snapshot, not a validated portable installation recipe.

Fresh-environment installation and full independent analytical reproduction remain uncertified.

## Limitations and responsible use

- Non-contractual churn is an operationally defined outcome.
- Historical transactional behavior may not generalize to other businesses or future populations.
- The selected model probability configuration is uncalibrated.
- Predictive associations do not establish causality.
- Retention effectiveness and financial values are hypothetical.
- Real customer prediction remains disabled.
- The private candidate is not certified as independently executable.
- Comprehensive privacy and licensing clearance remains outstanding.
- Production readiness has not been established.

## Dataset attribution and licensing

Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D.

Original dataset: https://archive.ics.uci.edu/dataset/502/online+retail+ii

Dataset license: CC BY 4.0.

License terms: https://creativecommons.org/licenses/by/4.0/

The project applies cleaning, transformation, feature engineering, predictive modeling and aggregate reporting.

The dataset license does not automatically establish redistribution eligibility for every derived artifact.

Project source licensing and applicable third-party obligations remain subject to review.

## Project status

Portfolio documentation updated for release review.

This document presents the original project's registered technical achievements and documented limitations.

Public disclosure remains pending owner clearance. Production deployment and real customer inference are outside the release scope.
