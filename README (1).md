# EdgeCare-AI

### Equipment-Aware Predictive Maintenance and Health Monitoring

EdgeCare-AI is a modular equipment-health monitoring prototype designed to support predictive maintenance for industrial equipment such as motors and pumps. It brings together sensor-data simulation, dataset loading, equipment-aware validation, machine-learning processing, health monitoring, alert generation, data persistence, and a user-facing application.

The project also explores an Adaption-assisted maintenance explanation workflow and an architecture that can be extended towards edge–cloud synchronization.

> **Project status:** Software prototype / research implementation. Features described as planned or future work are not claimed as deployed services. Refer to the research paper and implementation evidence before interpreting any capability as production-ready.

---

## Table of Contents

- [Problem](#problem)
- [Objectives](#objectives)
- [Key Concepts](#key-concepts)
- [System Architecture](#system-architecture)
- [How the Workflow Works](#how-the-workflow-works)
- [Technology Areas](#technology-areas)
- [Repository Structure](#repository-structure)
- [Dataset](#dataset)
- [Adaption-Assisted Maintenance Intelligence](#adaption-assisted-maintenance-intelligence)
- [Getting Started](#getting-started)
- [Evaluation and Testing](#evaluation-and-testing)
- [Current Limitations](#current-limitations)
- [Future Work](#future-work)
- [Research Paper](#research-paper)
- [References](#references)

---

## Problem

Industrial equipment can experience abnormal operating conditions and gradual degradation. Reactive maintenance may identify a problem only after equipment performance has deteriorated or operation has stopped.

A monitoring application must do more than produce a prediction. It should preserve the relationship between an equipment identity, its expected sensor fields, the model used for assessment, and the maintenance response. Without these checks, an incompatible record could be sent to the wrong model and produce a misleading result.

EdgeCare-AI focuses on an **equipment-aware monitoring workflow** in which equipment identity and sensor compatibility are checked before inference.

## Objectives

- Organize sensor-data acquisition, preprocessing, prediction, health monitoring, alerts, persistence, and application logic into modular components.
- Support motor and pump equipment categories through explicit equipment metadata and data contracts.
- Use simulated readings and supported datasets for development and repeatable testing.
- Reject unknown equipment and incompatible equipment/model combinations before inference.
- Present health status and alerts through an application interface.
- Explore Adaption Labs for a separate maintenance explanation assistant.
- Keep the architecture extensible towards local edge operation and cloud synchronization.

## Key Concepts

### Equipment-aware inference

A reading should not be processed only because it contains numeric values. The system should verify the registered equipment identifier, declared equipment type, required fields, data types, units, and permitted ranges before selecting an appropriate model pipeline.

For example, a pump record submitted to a motor-only pipeline should be rejected rather than silently processed as motor data.

Software metadata checks can detect declared-type inconsistencies, but they do not prove the physical identity of a device. Stronger device authentication would be needed for a real industrial deployment.

### Sensor simulation

Software-generated sensor readings allow the application to be tested without purchasing physical sensors. Simulation is useful for repeatable integration tests, but it does not reproduce every real-world sensor issue, such as calibration drift, mounting effects, electrical noise, and machine-to-machine variation.

### Prediction versus explanation

The numerical machine-learning pipeline is responsible for condition prediction. The optional language-model assistant explains a verified diagnostic result using reviewed maintenance knowledge. The assistant should not override the predictive model or describe a possible cause as a confirmed diagnosis.

---

## System Architecture

```text
        Sensor Simulator / Dataset / Physical Sensors
                           |
                           v
                  Data Loading Layer
                           |
                           v
             Equipment Registry & Verification
                           |
                 Valid equipment data?
                    /            \
                  No              Yes
                  |                |
             Reject / Log          v
                            ML Prediction Pipeline
                                     |
                                     v
                              Health Monitor
                                     |
                                     v
                               Alert System
                                     |
                         +-----------+-----------+
                         |                       |
                         v                       v
                  Local Database          Application UI
                         |
                         v
                  Cloud Sync (extension)
                         |
                         v
               Remote API / Cloud Database

       Verified diagnostic context
                    |
                    v
       Adaption-assisted explanation
```

The diagram represents the intended logical architecture. Cloud synchronization, physical sensor integration, and remote deployment should be considered implemented only after the relevant services have been configured and tested.

## How the Workflow Works

1. **Acquire data:** Readings are generated by a simulator or loaded from a supported dataset.
2. **Load and normalize:** The data loader prepares records and expected feature fields.
3. **Identify equipment:** Associate each record with a registered equipment identifier and type.
4. **Verify input:** Check equipment type, required fields, data types, units, and permitted ranges.
5. **Predict condition:** Pass valid records to the corresponding machine-learning pipeline.
6. **Monitor health:** Interpret the model output and configured health-state rules.
7. **Generate alerts:** Create warning or critical notifications when configured conditions are met.
8. **Persist records:** Store equipment, readings, predictions, and alerts where database persistence is enabled.
9. **Present results:** Display equipment status, readings, history, and alerts in the application.
10. **Explain results:** Where enabled and evaluated, the maintenance assistant can explain verified diagnostic context.

---

## Technology Areas

The project uses or is designed around the following technology areas. Exact libraries and versions should be confirmed in the repository dependency files.

| Area | Role in EdgeCare-AI |
|---|---|
| Python | Main implementation language |
| Machine Learning | Equipment condition assessment |
| Sensor simulation | Generate repeatable test readings |
| AI4I 2020 dataset | Synthetic predictive-maintenance benchmark |
| Database | Persist equipment and monitoring records |
| Application / Dashboard | Display equipment status and alerts |
| Adaption Labs | Maintenance data preparation and assistant training experiments |
| Edge computing | Local processing and offline monitoring design |
| Cloud services | Remote storage, access, and synchronization extension |

---

## Repository Structure

The following is the intended logical organization. Keep the actual filenames and imports in the repository consistent with the implementation.

```text
EdgeCare-AI/
├── README.md
├── paper.md
├── requirements.txt
├── src/
│   ├── main.py
│   ├── data/
│   │   ├── ai4i2020.csv
│   │   ├── data_loader.py
│   │   ├── motor/
│   │   └── pump/
│   ├── simulation/
│   │   └── sensor_simulator.py
│   ├── equipment/
│   │   ├── registry.py
│   │   ├── verification.py
│   │   └── equipment_app.py
│   ├── ml/
│   │   └── ml_pipeline.py
│   ├── edge/
│   │   ├── health_monitor.py
│   │   └── alert_system.py
│   ├── cloud/
│   ├── backend/
│   │   ├── database.py
│   │   └── config/
│   │       ├── config.yaml
│   │       └── thresholds.yaml
│   ├── adaption_ai/
│   │   ├── datasets/
│   │   │   ├── edgecare_motor_pump_train.jsonl
│   │   │   └── edgecare_motor_pump_eval.jsonl
│   │   └── models/
│   │       └── edgecare-maintenance-lora/
│   │           └── adapter_config.json
│   └── dashboard/
│       └── app.py
└── assets/
    ├── diagrams/
    ├── screenshots/
    └── demo/
```

**Repository note:** This tree describes the intended organization from the project implementation inventory. Empty folders are extension points, not proof of completed functionality. Some filenames may differ in the current repository; consult the actual source files before running commands or changing imports.

---

## Dataset

### AI4I 2020 Predictive Maintenance Dataset

The project materials include the AI4I 2020 Predictive Maintenance Dataset.

- It contains 10,000 synthetic records.
- It includes operating variables such as air temperature, process temperature, rotational speed, torque, and tool wear.
- It includes machine-failure and failure-mode labels.
- It is intended for reproducible predictive-maintenance experimentation.

**Important:** AI4I 2020 is synthetic data representing a simulated manufacturing process. It is not a collection of readings from the team's physical motor or pump. Model performance on this dataset must not be presented as proof of real-world motor or pump performance.

Document the exact feature columns, target label, preprocessing, split strategy, and random seed used by the project.

Dataset: [UCI Machine Learning Repository – AI4I 2020 Predictive Maintenance Dataset](https://archive.ics.uci.edu/dataset/601/ai4i)  
DOI: [10.24432/C5HS5C](https://doi.org/10.24432/C5HS5C)

---

## Adaption-Assisted Maintenance Intelligence

Adaption Labs is explored as a separate workflow for maintenance-oriented language-model assistance.

The intended workflow is:

1. Prepare and review equipment-maintenance question/answer examples.
2. Keep training and evaluation records separate.
3. Use supported Adaption data and training workflows for experiments.
4. Evaluate the assistant on held-out maintenance questions.
5. Check technical correctness, equipment specificity, unsupported claims, and safety.
6. Connect the assistant to the application only after evaluation.

The assistant is intended to explain verified diagnostic outputs and provide cautious maintenance guidance. It is not the numerical sensor-failure classifier.

A LoRA `adapter_config.json` file contains adapter configuration metadata; it is not itself a trained model. A usable adapter requires compatible trained weights and the corresponding base model and tokenizer configuration. Do not claim successful training or inference unless the artifacts and logs are available.

Documentation: [Adaption Labs](https://docs.adaptionlabs.ai/)

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/3SVK-Research/Season-4-Team-Tech-titans-ID-4.git
cd Season-4-Team-Tech-titans-ID-4
```

### 2. Create a Python environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

If the repository contains `requirements.txt`:

```bash
pip install -r requirements.txt
```

If dependencies are managed another way, follow the repository's actual setup instructions. Do not install guessed package versions.

### 4. Run the application

Use the actual entry point and command documented by the current source code. The project inventory identifies Python application and dashboard files, but the exact launch command should be verified against their imports and framework.

For example, if the dashboard is a Streamlit application and `src/dashboard/app.py` is its confirmed entry point:

```bash
streamlit run src/dashboard/app.py
```

If the project uses a different entry point, replace this command with the verified one.

---

## Evaluation and Testing

A reproducible evaluation should include:

### Predictive model
- Accuracy
- Failure-class precision
- Failure-class recall
- Failure-class F1-score
- Confusion matrix
- PR-AUC / ROC-AUC where appropriate

For imbalanced failure data, failure-class recall and PR-AUC are particularly important. Report the decision threshold and test split.

### Equipment verification
- Registered motor record accepted by the motor pipeline.
- Registered pump record accepted by the pump pipeline.
- Pump record submitted to motor pipeline rejected.
- Motor record submitted to pump pipeline rejected.
- Unknown equipment identifier rejected.
- Missing, invalid, or out-of-range sensor fields handled safely.

### Application and system
- Normal, warning, and critical scenarios.
- Alert timestamps and severity.
- Database read/write success.
- End-to-end response latency.
- Offline behaviour and recovery, if edge/cloud synchronization is implemented.

### Maintenance assistant
- Held-out prompts evaluated.
- Technical correctness reviewed.
- Equipment consistency checked.
- Unsupported claims and unsafe recommendations recorded.

Do not add estimated or invented metrics. Publish only values produced by actual test runs, with the test conditions documented.

---

## Current Limitations

- AI4I 2020 is synthetic and does not establish performance on physical motors or pumps.
- Separate equipment-specific models require suitable datasets and independent validation.
- Simulated readings do not reproduce every real sensor condition.
- Software equipment checks do not guarantee physical device identity.
- Model accuracy and system performance must be supported by reproducible test logs.
- Adapter configuration metadata alone does not prove completed Adaption training.
- A cloud-ready folder or architecture does not establish a live cloud deployment.
- EdgeCare-AI is a decision-support prototype, not a certified industrial safety controller.

---

## Future Work

- Integrate calibrated physical sensors and document their specifications.
- Obtain suitable motor- and pump-specific datasets.
- Train and validate equipment-specific models where data supports them.
- Strengthen device authentication and audit logging.
- Add explainability and validate explanation faithfulness.
- Complete and evaluate Adaption training experiments.
- Test local inference on target edge hardware.
- Implement secure cloud synchronization, retries, duplicate protection, and outage recovery.
- Conduct supervised operational evaluation using real equipment.

---

## Research Paper

The detailed technical research paper is maintained in [`paper.md`](paper.md). It covers the background and related work, problem statement, proposed architecture, implementation organization, experimental methodology, observations, limitations, future work, and references.

---

## References

1. O. Surucu, S. A. Gadsden, and J. Yawney, “Condition Monitoring using Machine Learning: A Review of Theory, Applications, and Recent Advances,” *Expert Systems with Applications*, vol. 221, article 119738, 2023. https://doi.org/10.1016/j.eswa.2023.119738
2. UCI Machine Learning Repository, “AI4I 2020 Predictive Maintenance Dataset,” 2020. https://doi.org/10.24432/C5HS5C
3. S. Matzka, “Explainable Artificial Intelligence for Predictive Maintenance Applications,” *2020 Third International Conference on Artificial Intelligence for Industries (AI4I)*, 2020. https://doi.org/10.1109/AI4I49448.2020.00023
4. International Organization for Standardization, *ISO 20816-1: Mechanical vibration—Measurement and evaluation of machine vibration—Part 1: General guidelines*. https://www.iso.org/standard/89921.html
5. Adaption Labs Documentation. https://docs.adaptionlabs.ai/

---

## Project Repository

[3SVK Research – Season 4 Team Tech Titans (ID 4)](https://github.com/3SVK-Research/Season-4-Team-Tech-titans-ID-4)

---

## Disclaimer

EdgeCare-AI is an academic research and software prototype. It is intended for experimentation and decision support. It must not be used as the sole basis for safety-critical or maintenance decisions. Always follow equipment manufacturer instructions, site procedures, and qualified engineering judgement.
