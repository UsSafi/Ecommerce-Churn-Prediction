# Repository Contents

## Application

- `app/main_v11.py` — entry point
- `app/runtime.py` — configuration loading
- `app/views_compat11.py` and `app/views_v{2,3,4,7,8,9,10}_compat11.py` — compatibility modules
- `app/ui/` — executive overview, customer analytics, model performance, explainable AI, churn prediction, risk and retention, financial scenarios, about and limitations; sidebar, theme and package initializer
- `.streamlit/config.toml` — theme configuration

## Backend

`src/application_data.py`, `application_financial.py`, `application_guidance.py`, `application_inference.py`, `application_input.py`, `application_model.py`, `application_prediction.py`, `application_results.py`, `application_scenarios.py`.

## Documentation and visual assets

The root README, case study, package overview, presentation storyline and visual usage guide describe the original project. The assets directory contains three summary graphics. The docs directory contains dataset attribution, this inventory and release limitations. The requirements file records historical dependency pins.

## Exclusions

The original datasets, notebooks, SQL scripts, model binaries, analytical reports, runtime configuration and private communications are not distributed. See [release limitations](RELEASE_LIMITATIONS.md). Public disclosure remains pending owner clearance.
