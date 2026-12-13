# Professional Project Presentation

E-commerce Customer Churn Prediction and Intelligent Retention System

> Portfolio presentation storyline. Public disclosure remains pending owner clearance.

Suggested presentation length: 8–12 minutes.

## Slide 1 — E-commerce Customer Churn Prediction

### Key points

- Intelligent Retention System
- End-to-end applied data science project
- Predictive analytics and decision support

Suggested visual: assets/project_highlights.png

### Speaker notes

Introduce the project as a research-oriented customer churn and retention decision-support system.

![Suggested visual](assets/project_highlights.png)

## Slide 2 — Business Problem

### Key points

- Non-contractual customer churn
- Declining or discontinued purchasing activity
- Limited retention intervention capacity

Suggested visual: Conceptual business problem illustration

### Speaker notes

Explain why businesses need early risk identification and why retention resources require prioritization.

## Slide 3 — Dataset and Data Understanding

### Key points

- Online Retail II
- Historical e-commerce transactions
- UCI Machine Learning Repository
- CC BY 4.0 attribution requirements

Suggested visual: Reviewed historical aggregate data figure

### Speaker notes

Introduce the original dataset without displaying individual customer records.

## Slide 4 — Data Engineering and Preparation

### Key points

- Data cleaning and standardization
- Advanced validation and eligibility checks
- PostgreSQL integration
- Traceable analytical preparation

Suggested visual: assets/project_lifecycle.png

### Speaker notes

Describe how historical transactional records were prepared for subsequent analytical work.

![Suggested visual](assets/project_lifecycle.png)

## Slide 5 — Temporal Prediction Design

### Key points

- 180-day observation window
- 90-day prediction horizon
- Chronological analytical partitions
- Leakage-aware feature availability

Suggested visual: Temporal window illustration — pending review

### Speaker notes

Explain the separation of historical information from the future outcome window.

## Slide 6 — Feature Engineering

### Key points

- Customer behavioral feature development
- 40 approved predictors
- Registered feature schema and preprocessing

Suggested visual: Reviewed feature architecture

### Speaker notes

Explain why behavioral information is useful for predicting non-contractual churn.

## Slide 7 — Predictive Modeling

### Key points

- Supervised binary classification
- Frozen Random Forest champion
- OPT-RF-004
- Threshold: 0.31
- Calibration: Uncalibrated

Suggested visual: assets/project_highlights.png

### Speaker notes

Describe the selected model configuration and avoid presenting uncalibrated scores as perfectly calibrated event probabilities.

![Suggested visual](assets/project_highlights.png)

## Slide 8 — Original Model Performance

### Key points

- ROC-AUC — Development validation: 0.7453; Final held-out testing: 0.7437
- Average Precision — Development validation: 0.7409; Final held-out testing: 0.6261
- Precision — Development validation: 0.6497; Final held-out testing: 0.5080
- Recall — Development validation: 0.9391; Final held-out testing: 0.9490
- F1-score — Development validation: 0.7680; Final held-out testing: 0.6617

Suggested visual: assets/model_performance.png

### Speaker notes

Distinguish development-validation results from final held-out testing. Explain the practical meaning of the performance metrics.

![Suggested visual](assets/model_performance.png)

## Slide 9 — Explainable AI

### Key points

- Native feature importance
- Permutation importance
- Aggregate SHAP explanation
- Explanation reliability and stability

Suggested visual: Historical SHAP figure — pending disclosure review

### Speaker notes

Explain predictive drivers without interpreting feature importance as proof of causality.

## Slide 10 — Retention and Financial Scenarios

### Key points

- Customer risk segmentation
- Capacity-constrained retention planning
- Hypothetical intervention effectiveness
- Expected net benefit scenario analysis

Suggested visual: Historical financial figure — pending review

### Speaker notes

Explain the assumptions underlying scenario economics. No realized business impact is claimed.

## Slide 11 — Interactive Streamlit Application

### Key points

- Executive Overview
- Customer Analytics
- Model Performance
- Explainable AI
- Churn Prediction
- Risk and Retention
- Financial Scenarios
- About and Limitations

Suggested visual: Application screenshot — not yet selected

### Speaker notes

Introduce the redesigned eight-page research interface and distinguish the working local project from the non-standalone source-code portfolio. Any demonstration should use separately authorized fictional inputs rather than real customer records.

## Slide 12 — Achievements and Limitations

### Key points

- Integrated data science research workflow
- Documented predictive evaluation
- Explainable decision-support application
- Registered reproducibility evidence
- Full independent reproduction not certified
- Public release and production deployment unapproved

Suggested visual: assets/project_lifecycle.png

### Speaker notes

Conclude with the technical achievements and remaining research and operational limitations.

![Suggested visual](assets/project_lifecycle.png)

## Dataset attribution

Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D.

https://creativecommons.org/licenses/by/4.0/

## Presentation safeguards

Historical visual placeholders require disclosure review.

No real customer records, invented screenshots, unsupported metrics or realized financial claims.
