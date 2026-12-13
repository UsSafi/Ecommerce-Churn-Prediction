# E-commerce Customer Churn Prediction

## Intelligent Retention System — Portfolio Case Study

> Technical portfolio case study. Public disclosure remains pending owner clearance.

![Project highlights](assets/project_highlights.png)

## 1. Executive summary

This project develops an end-to-end data science workflow for investigating customer churn and supporting retention decisions in non-contractual e-commerce. It integrates historical transaction processing, temporal feature engineering, supervised classification, explainable AI, hypothetical financial analysis and an interactive research application.

## 2. Business challenge

E-commerce customers may stop purchasing without formally cancelling a service. Businesses therefore need methods for identifying declining customer activity before potential retention opportunities are lost. Limited intervention budgets also require careful prioritization.

## 3. Proposed solution

The project estimates future churn risk using historical customer behavior. Risk estimates are combined with explainability and retention scenarios to support informed decisions rather than automatic customer treatment.

## 4. Data source

The original project uses Online Retail II, distributed through the UCI Machine Learning Repository. Transactional records were prepared for temporal customer-level analysis. Original customer data is not distributed with this portfolio.

Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D.

License: CC BY 4.0.

Original source: https://archive.ics.uci.edu/dataset/502/online+retail+ii

## 5. Data engineering and quality

The data preparation workflow addresses missing information, duplicate records, transaction anomalies, cancellations and analytical eligibility. Registered data quality controls and PostgreSQL integration support traceable analytical preparation.

## 6. Temporal analytical design

The predictive design uses a 180-day observation window and a 90-day prediction horizon. Historical training, validation and testing partitions are chronologically distinguished to reduce leakage risk.

![Project lifecycle](assets/project_lifecycle.png)

## 7. Feature engineering

The frozen full feature configuration contains 40 approved predictors representing customer behavioral information. Feature availability and preprocessing are governed by registered contracts.

## 8. Machine learning solution

The selected frozen champion is Random Forest, trial OPT-RF-004. Its classification threshold is 0.31 and the selected probability configuration is uncalibrated. The portfolio preserves this configuration without further optimization.

## 9. Predictive evaluation

The following results are recovered from the original registered evaluation evidence. Development-validation and final held-out testing remain separate. No new evaluation was conducted during portfolio preparation.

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

![Original predictive performance](assets/model_performance.png)

Metrics retain their original registered scales. Unavailable values are not estimated.

## 10. Explainable AI

Native feature importance, permutation importance and aggregate SHAP explanations support inspection of model behavior. Explanation reliability and stability are considered separately from causal interpretation.

## 11. Retention decision support

The original analysis investigates risk segmentation and customer prioritization under limited retention capacity. Predicted risk alone does not establish whether a customer will respond to intervention.

## 12. Hypothetical financial analysis

Retention scenarios combine estimated churn risk, assumed intervention effectiveness, retained contribution margin and contact costs. These scenarios support conditional planning, not claims of realized profit or experimentally established retention effectiveness.

## 13. Interactive application

The original project includes an eight-page Streamlit application presenting registered analytics, evaluation evidence, explanations, fictional-input prediction and financial scenarios.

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

## 14. Technical achievements

The project demonstrates multidisciplinary data science competencies across analytical development, software engineering, business communication and responsible-use documentation.

| Competency | Project_Achievement |
| --- | --- |
| Data engineering | Historical transaction cleaning and validation |
| Database integration | PostgreSQL-based analytical resource integration |
| Feature engineering | 40 approved customer-level temporal predictors |
| Predictive modeling | Frozen Random Forest champion OPT-RF-004 |
| Evaluation | Separate development-validation and held-out testing results |
| Explainable AI | Feature importance and aggregate SHAP explanations |
| Business analytics | Risk segmentation and retention scenario analysis |
| Application engineering | Eight-page Streamlit research application |
| Reproducibility | Environment documentation and verification evidence |
| Release governance | Separate source-code portfolio derived from RC-002, with redesigned application interface |

## 15. Reproducibility and release preparation

The original project contains environment records, execution documentation, registered validation evidence and a bounded reproducibility assessment. The source-code portfolio includes the redesigned application interface and backend modules without distributing original customer datasets, model binaries, required runtime configuration, internal reports or complete development Git history. It is not an independently runnable application.

## 16. Limitations and responsible use

Model generalization, probability calibration, independent analytical reproduction, privacy clearance and production readiness remain limited or uncertified. The portfolio must not present hypothetical financial scenarios as observed business outcomes.

## 17. Conclusion

The project demonstrates an integrated approach to customer churn research, connecting data engineering and predictive modeling with interpretability and retention decision support. Its value lies in the documented research workflow and technical implementation, not in an unverified claim of commercial deployment.

## Dataset attribution

Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D.

https://creativecommons.org/licenses/by/4.0/

The original data was cleaned, transformed and used for predictive and aggregate analytical research.

## Publication notice

Manual content, visual, privacy and licensing review remain outstanding. Public release is not approved.
