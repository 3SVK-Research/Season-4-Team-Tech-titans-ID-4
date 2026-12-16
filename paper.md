# EdgeCare-AI: An Equipment-Aware Predictive Maintenance and Health Monitoring Framework with Edge--Cloud Readiness and Adaption-Assisted Maintenance Intelligence

**Project:** EdgeCare-AI\
**Repository:**
https://github.com/3SVK-Research/Season-4-Team-Tech-titans-ID-4
**Document type:** Technical research paper / implementation report\
**Version:** Draft for project submission

------------------------------------------------------------------------

## Abstract

Unplanned equipment downtime can disrupt industrial operations, increase
maintenance expenditure, and create safety risks. Predictive maintenance
(PdM) uses operational measurements and analytical models to identify
abnormal equipment behaviour and support maintenance decisions before
functional failure. However, a practical monitoring application must
address more than classification: it must organize sensor acquisition,
maintain equipment identity, prevent invalid cross-equipment inference,
communicate health conditions, and provide actionable information to
users.

This paper presents **EdgeCare-AI**, an equipment-health monitoring and
predictive-maintenance framework designed around equipment-aware data
handling and a modular software architecture. The project focuses on
industrial equipment such as motors and pumps and combines sensor-data
acquisition, simulation, data loading, machine-learning processing,
health monitoring, alert generation, database support, and a user-facing
application. The implementation inventory shared for this report
includes Python modules for `sensor_simulator`, `data_loader`,
`ml_pipeline`, `health_monitor`, `alert_system`, `database`, and
application entry points, together with an AI4I 2020 dataset file and
configuration/threshold files. The project architecture also reserves
distinct modules for equipment registration and verification, edge
processing, cloud synchronization, dashboard delivery, and
Adaption-based maintenance intelligence.

A central design objective is **equipment-aware inference**: a request
associated with one equipment class should not silently be processed as
another class. Equipment metadata, expected sensor fields, and
verification checks are intended to act as a gate before model
inference. The design further separates numerical sensor analytics from
a language-model-based maintenance assistant. The former detects or
classifies equipment conditions; the latter explains model outputs and
presents maintenance guidance based on reviewed domain knowledge.
Adaption Labs is considered for maintenance-data preparation and
language-model training experiments, rather than as a replacement for
the equipment-specific predictive model.

The AI4I 2020 Predictive Maintenance Dataset is included in the project
materials. It contains 10,000 synthetic records representing machine
operating conditions and failure labels; it is useful for reproducible
experimentation but is not equivalent to measurements collected from the
team's physical motor or pump. Consequently, dataset suitability,
equipment mapping, class imbalance, sensor compatibility, and external
validity must be considered when interpreting model outputs. This paper
documents the system design and implementation components while avoiding
unsupported performance claims. Quantitative results such as accuracy,
precision, recall, F1-score, latency, and resource consumption should be
inserted only after reproducible experiments have been recorded.

**Keywords:** Predictive maintenance; equipment health monitoring;
Industrial Internet of Things; machine learning; equipment verification;
edge computing; cloud integration; maintenance assistant; Adaption Labs;
AI4I 2020.

------------------------------------------------------------------------

## 1. Introduction

Industrial equipment such as electric motors and pumps is commonly
operated under changing loads, environmental conditions, and duty
cycles. Mechanical wear, bearing degradation, misalignment, imbalance,
overheating, lubrication problems, cavitation, and other operating
issues can gradually affect equipment health. Maintenance based only on
fixed schedules may service healthy equipment unnecessarily, while
reactive maintenance may identify a fault only after performance has
deteriorated or the equipment has stopped.

Predictive maintenance attempts to use measurements collected during
operation to estimate the condition of an asset and support earlier
intervention. Typical condition-monitoring variables include
temperature, vibration, rotational speed, pressure, flow, current, and
operating load. The most appropriate variables depend on the equipment
type, sensor installation, and failure mechanism. A machine-learning
model can learn relationships between recorded measurements and known
operating labels, but its predictions are only meaningful when the
training data, sensor definitions, and target equipment are compatible.

The development of an integrated equipment-health application introduces
several engineering challenges. Sensor data may arrive from simulated
sources, public datasets, or physical devices. These sources may use
different units, sampling rates, field names, and measurement ranges. A
model trained for one equipment category should not automatically be
applied to another. For example, a pump-specific input schema and model
may not be compatible with a motor-specific sensor record. A robust
application therefore needs an equipment-aware data path, not merely a
prediction function.

EdgeCare-AI addresses this problem through a modular architecture that
combines data acquisition, sensor simulation, machine-learning
processing, health monitoring, alerts, persistence, and application
presentation. The intended system also supports future edge and cloud
components. Local processing is important in industrial settings where
network connectivity may be intermittent, while cloud services can
support centralized storage, remote access, and later analytics. These
are architectural goals; they should be described as deployed
capabilities only when the relevant services have actually been
configured and tested.

The project additionally explores the use of Adaption Labs for
maintenance-oriented language-model workflows. The role of this
component is different from numerical fault prediction. A predictive
model processes structured sensor values and produces a health or fault
output. A maintenance assistant can then explain that output, describe
possible causes, and recommend safe inspection steps using a curated set
of maintenance examples. The assistant must not invent sensor
measurements, override a verified fault detector, or present a possible
cause as a confirmed diagnosis.

### 1.1 Problem statement

Many small-scale equipment-monitoring prototypes demonstrate sensor
visualization or machine-learning prediction in isolation. An integrated
solution must also preserve the relationship between an equipment
identity, its expected sensor configuration, the corresponding model,
and the maintenance response. Without these checks, a system can accept
an incompatible sensor record and produce a misleading prediction. In
addition, a numerical prediction alone may not be sufficiently
understandable to a maintenance operator.

The problem addressed in this project is therefore:

> How can a modular equipment-health monitoring application combine
> sensor-data acquisition, equipment-aware validation,
> machine-learning-based condition assessment, alerting, and
> maintenance-oriented explanations while remaining extensible to edge
> and cloud deployment?

### 1.2 Objectives

The project objectives are:

1.  Develop a software framework for monitoring equipment health using
    structured sensor or simulated data.
2.  Organize data acquisition, preprocessing, machine-learning
    processing, health monitoring, alerting, persistence, and
    application logic into maintainable modules.
3.  Support multiple equipment categories, initially focusing on motors
    and pumps.
4.  Introduce equipment registration and verification so that
    incompatible equipment data can be rejected before inference.
5.  Provide health status and alert information through an application
    interface.
6.  Explore Adaption Labs for preparing maintenance question--answer
    data and experimenting with a maintenance assistant.
7.  Keep the architecture extensible for local edge operation and future
    cloud synchronization.
8.  Evaluate the system using reproducible data splits and suitable
    classification, reliability, and system-level metrics.

### 1.3 Scope

The current project is a software prototype. The implementation
materials include Python modules and the AI4I 2020 dataset. The design
targets motor and pump monitoring, but the presence of a folder or
planned module does not by itself prove that a dedicated model has been
trained and validated for each physical equipment type. Similarly,
simulated sensor data does not establish real-world sensor performance.
Physical deployment, calibration, cloud operation, and industrial
certification are outside the claims of this draft unless separately
demonstrated and documented.

------------------------------------------------------------------------

## 2. Background and Related Work

### 2.1 Predictive maintenance and condition monitoring

Condition-based maintenance uses observed equipment condition to inform
maintenance decisions. Predictive maintenance extends this approach by
using statistical or machine-learning methods to estimate emerging
faults or future maintenance needs. Surucu, Gadsden, and Yawney review
machine-learning methods for condition monitoring and emphasize that
data processing and model selection affect the effectiveness of a
monitoring system \[1\]. Reviews of predictive maintenance also identify
data quality, label availability, changing operating conditions,
explainability, and generalization as recurring challenges \[2\].

A typical PdM pipeline contains data acquisition, preprocessing, feature
extraction or feature selection, model training, evaluation, inference,
and maintenance decision support. The selected model depends on the task
and data. Classification can distinguish operating states or fault
categories, anomaly detection can identify behaviour that differs from a
learned normal profile, and regression or prognostics can estimate
continuous quantities such as remaining useful life. These tasks are
related but are not interchangeable. A binary failure classifier should
not be described as a remaining-useful-life estimator unless it has been
trained and evaluated for that purpose.

### 2.2 Public predictive-maintenance datasets

Public datasets are valuable for reproducibility, but each dataset
represents a particular machine, process, sensor arrangement, and label
definition. The **AI4I 2020 Predictive Maintenance Dataset** contains
10,000 synthetic records and variables including air temperature,
process temperature, rotational speed, torque, tool wear,
machine-failure labels, and failure-mode indicators \[3\]. The dataset
authors describe it as synthetic data designed to reflect
predictive-maintenance scenarios because real industrial datasets are
often difficult to obtain and publish.

AI4I 2020 is useful for benchmarking classification workflows and
demonstrating preprocessing, feature analysis, and failure prediction.
It should not be described as a real-world motor or pump sensor dataset.
In particular, the dataset represents a simulated manufacturing process
and does not directly provide every sensor variable that might be used
in a physical motor/pump installation. A project using AI4I 2020 should
state its synthetic nature, list the variables actually used, and avoid
implying that the model has been validated on the team's physical
equipment.

Matzka presents the AI4I dataset and an explainable
predictive-maintenance model and interface \[4\]. This work is relevant
because it connects failure prediction with explanations intended for
human users. However, explanation quality and predictive performance
should be evaluated separately: a clear explanation does not prove that
a prediction is correct.

### 2.3 Vibration monitoring and machinery standards

Vibration is a widely used condition-monitoring signal for rotating
machinery. Its interpretation depends on machine type, measurement
location, sensor mounting, operating speed, and measurement method. ISO
20816-1 provides general guidance for measurement and evaluation of
machine vibration, while other parts of the ISO 20816 series address
specific machine groups and operating conditions \[5\]. A prototype may
use configurable warning thresholds, but such thresholds should not be
represented as ISO-compliant limits unless the relevant machine
category, measurement method, and applicable standard clauses have been
correctly applied.

### 2.4 Edge and cloud processing

Edge computing places some computation near the data source. For machine
monitoring, local processing can reduce dependence on continuous
connectivity and support timely local alerts. Cloud processing can
provide centralized history, fleet-level analytics, and remote access.
Recent reviews describe edge--cloud collaboration as a way to distribute
sensing, inference, storage, and coordination, while noting challenges
involving resource limits, interoperability, network reliability, and
trustworthy deployment \[6\].

EdgeCare-AI adopts an edge--cloud-ready modular design. The distinction
between **architecture readiness** and **actual deployment** is
important. A local Python application is not automatically a cloud
deployment, and a local Docker container is not proof that a system has
been deployed to a public cloud provider. The deployment claim should be
updated only after infrastructure, endpoint availability,
synchronization behaviour, and failure recovery have been tested.

### 2.5 AI-assisted maintenance explanation

A language model can translate structured diagnostic results into
explanations that are easier for an operator to understand. However,
generative responses can be incomplete or incorrect. For
safety-sensitive maintenance guidance, the assistant should be
constrained to the verified diagnostic context and reviewed maintenance
knowledge. It should distinguish between observed measurements, model
predictions, possible causes, and recommended inspections.

Adaption documentation describes **Adaptive Data** as a
data-optimization workflow and **AutoScientist** as a system that
co-optimizes data and model-training recipes through iterative training
and evaluation \[7\], \[8\]. AutoScientist supports instruction-style
datasets and preference-pair workflows. In EdgeCare-AI, these
capabilities are relevant to the maintenance assistant, whose training
examples use prompt/completion-style records. They do not replace the
separate numerical sensor-classification pipeline.

### 2.6 Research gap addressed by the project

The project focuses on the integration gap between a sensor-driven
health prediction and an equipment-aware maintenance workflow. Its main
design contribution is not a claim of a new state-of-the-art classifier.
Rather, it is a modular prototype that brings together:

-   equipment metadata and validation before inference;
-   separate logical treatment of equipment categories;
-   sensor simulation and dataset-driven experimentation;
-   health monitoring and alert generation;
-   persistence and application presentation;
-   a distinct language-model maintenance-assistance path; and
-   a design that can be extended toward edge and cloud operation.

This integration-oriented contribution must be evaluated through
end-to-end tests, including invalid equipment selection, missing or
out-of-range sensor fields, network interruption, and consistency
between model output and maintenance explanation.

------------------------------------------------------------------------

## 3. Proposed System

### 3.1 System overview

EdgeCare-AI is organized as a modular application. At a high level, data
is obtained from a simulator or dataset loader, validated against
equipment metadata and expected fields, processed by the relevant
analytical pipeline, converted into a health status, stored where
persistence is enabled, and displayed to the user. Alerts are generated
when configured conditions are met.

The intended logical flow is:

1.  **Data source:** simulated sensor readings or a supported dataset.
2.  **Data loading:** read records and normalize their structure.
3.  **Equipment identification:** associate each record with a
    registered equipment identifier and type.
4.  **Verification:** check equipment type and required sensor fields
    before model execution.
5.  **Machine-learning pipeline:** preprocess inputs and produce a
    prediction or condition estimate.
6.  **Health monitoring:** interpret the output using the configured
    health-state logic.
7.  **Alert system:** create a warning or critical notification
    according to configured rules.
8.  **Database:** persist relevant equipment, reading, prediction, or
    alert information where implemented.
9.  **Application interface:** present equipment status and related
    information.
10. **Maintenance assistant:** optionally explain the verified output
    using reviewed maintenance knowledge.

### 3.2 Equipment-aware verification

Equipment-aware verification is a central design requirement. A record
should not be processed solely because it contains numeric values. The
application should confirm that the record is associated with a
registered equipment type and that its fields are compatible with the
selected equipment pipeline.

A verification procedure can include:

-   checking that the equipment identifier exists in the registry;
-   checking that the declared equipment type matches the registered
    type;
-   checking that required fields are present;
-   checking data types, units, and permitted ranges;
-   rejecting unknown or unsupported equipment categories; and
-   recording a reason when inference is blocked.

For example, if an incoming record is registered as a pump but is
submitted to a motor-only pipeline, the system should reject it rather
than silently applying the motor model. The reverse case should be
handled in the same way.

Software metadata checks cannot prove the physical identity of a device.
If a device identifier is copied or spoofed, a software-only registry
may accept an incorrect identity. Stronger physical assurance would
require authenticated device credentials, secure provisioning, sensor
configuration checks, and potentially signal-based consistency checks.
Even these controls need threat modelling and validation.

### 3.3 Sensor simulation

A simulator provides repeatable data for software development when
physical sensors are unavailable. It can generate normal and abnormal
operating scenarios and allow the application to be tested without
hardware. The simulator should make its assumptions explicit, including
units, sampling interval, operating ranges, fault injection logic, and
random seed.

Simulated readings are useful for integration testing, but they are not
evidence that the same thresholds or models will perform accurately on
physical machinery. Real sensors introduce calibration error, mounting
effects, electrical noise, missing values, communication delays, and
machine-specific variation. The transition from simulation to physical
devices therefore requires calibration and validation.

### 3.4 Data loading and preprocessing

The data-loading module is responsible for reading source records and
preparing them for the model pipeline. A reproducible workflow should
record:

-   dataset name and version;
-   feature columns and target labels;
-   unit conventions;
-   missing-value handling;
-   categorical encoding;
-   train/validation/test split method;
-   class distribution;
-   preprocessing fitted on training data only; and
-   any filtering or feature engineering.

Preprocessing parameters must be learned from the training set and then
applied unchanged to validation and test data. Fitting a scaler or
imputer on the full dataset before splitting can leak information from
the test set and produce optimistic performance estimates.

### 3.5 Machine-learning pipeline

The machine-learning pipeline is intended to convert validated
structured measurements into a model output. The specific algorithm,
features, hyperparameters, and trained artifact must be reported from
the actual implementation. This draft does not assume a particular
classifier or claim a measured performance value because those details
were not independently available in the repository view.

For a classification task, the evaluation should include a confusion
matrix and class-wise precision, recall, and F1-score. Accuracy alone
can be misleading when failures are rare. The AI4I dataset is notably
imbalanced, so recall for the failure class and precision--recall
behaviour are particularly important. If the system emits a risk score,
its calibration and threshold selection should also be evaluated.

Separate motor and pump models are recommended only when each has a
suitable dataset, compatible features, and enough labelled examples. A
directory structure for `motor/` and `pump/` is not by itself evidence
of two independently validated models. If the current prototype uses a
shared model or a single dataset, the paper should describe that
accurately and identify equipment-specific model training as a next
step.

### 3.6 Health monitoring and alert generation

The health-monitoring layer translates model outputs and configured
rules into a status that is understandable to the application. The alert
system can present warnings when a threshold is crossed or when a model
reports an abnormal condition. Alert logic should distinguish:

-   sensor threshold exceeded;
-   missing or invalid sensor input;
-   model-predicted abnormal condition;
-   equipment mismatch;
-   communication or data-source failure; and
-   critical state requiring operator attention.

A threshold-based warning and a machine-learning prediction are
different evidence sources. The interface should label them separately
and avoid presenting a rule-triggered warning as a confirmed machine
failure.

### 3.7 Database and application layer

A database module supports persistence of equipment records, readings,
health states, and alerts, depending on the implemented schema. A
user-facing application provides the interaction point for selecting or
viewing equipment and inspecting monitoring outputs. The application
should display timestamps, units, equipment identity, data-source type
(simulated or dataset-derived), and the basis of each alert.

The implementation inventory supplied for this report includes
`database.py` and application modules. Exact database tables, API
routes, authentication behaviour, and dashboard widgets should be
documented from the repository source before publication.

### 3.8 Edge--cloud extension

The architecture reserves modules for edge processing and cloud
synchronization. The edge layer is intended to support local monitoring
and local alert generation when a network connection is unavailable. The
cloud layer is intended to support synchronization and remote
aggregation. A reliable implementation should define:

-   local storage during disconnection;
-   message identifiers and timestamps;
-   retry and backoff behaviour;
-   duplicate handling;
-   conflict resolution;
-   secure transport and credentials;
-   synchronization status; and
-   recovery after reconnection.

Until these behaviours are implemented and tested, they should be
presented as design objectives or future deployment work rather than
completed cloud functionality.

### 3.9 Adaption-assisted maintenance intelligence

The Adaption component is separated from the numerical
predictive-maintenance model. The maintenance assistant uses curated
prompt/completion examples to learn a consistent response style for
equipment-related questions. The project materials described for this
report include separate training and evaluation JSONL datasets and a
LoRA adapter configuration associated with the base model
`togethercomputer/Qwen3.5-2B`.

A LoRA configuration file describes adapter settings; it is not, by
itself, proof that a trained adapter-weight file exists or that the
model can be loaded for inference. A complete model artifact normally
requires compatible adapter weights and the corresponding base model,
together with tokenizer/configuration compatibility. Training
completion, checkpoint download, inference, and evaluation should each
be recorded separately.

The proposed maintenance-assistant workflow is:

1.  curate and review maintenance question--answer examples;
2.  separate training examples from held-out evaluation examples;
3.  use Adaptive Data to inspect and adapt training data where
    appropriate;
4.  use AutoScientist for a supported instruction-training experiment;
5.  compare the resulting assistant with a baseline on held-out prompts;
6.  check factuality, safety, equipment specificity, and refusal
    behaviour;
7.  connect the assistant to the application only after validation.

The assistant should receive structured, verified context from the
diagnostic pipeline. For example, it may be told that the system
classified a reading as abnormal and supplied the relevant sensor
values. It should not independently infer a confirmed mechanical fault
from insufficient evidence. Its response should state uncertainty and
recommend inspection by qualified personnel when appropriate.

------------------------------------------------------------------------

## 4. Implementation and Repository Organization

The project repository is:

`https://github.com/navyasreejakkamsetti24-ai/equipment-health-dashboard`

The organizer-provided submission structure is retained:

``` text
EdgeCare-AI/
├── paper.md
├── src/
└── assets/
```

The following organization maps the implementation inventory shared by
the project team into functional areas. The mapping is based on the
supplied filenames and project description; exact function-level
behaviour should be checked against the source files.

``` text
EdgeCare-AI/
├── paper.md
├── README.md
├── requirements.txt
├── src/
│   ├── __init__.py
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

**Repository note:** The tree above is a recommended logical
organization of the filenames shared by the team. Empty folders indicate
planned extension points, not proof of a completed implementation. The
team should retain the actual filenames and update Python imports after
moving files. Do not add model-weight files, screenshots, or deployment
claims unless those artifacts exist.

### 4.1 Implementation components evidenced by the supplied inventory

  -----------------------------------------------------------------------
  Component               File(s) shared by the   Intended responsibility
                          team                    
  ----------------------- ----------------------- -----------------------
  Sensor simulation       `sensor_simulator.py`   Generate test sensor
                                                  records

  Data loading            `data_loader.py`        Load and prepare
                                                  dataset records

  Machine-learning        `ml_pipeline.py`        Run model-related
  pipeline                                        processing

  Health monitoring       `health_monitor.py`     Interpret health
                                                  condition

  Alert system            `alert_system.py`       Generate condition
                                                  alerts

  Persistence             `database.py`           Store application data

  Application             `app.py`,               Application/interface
                          `Equipment app.py`      logic; exact division
                                                  should follow source
                                                  code

  Configuration           `Config.yaml`,          Application settings
                          `thresholds.yaml`       and thresholds

  Dataset                 `ai4i2020.csv`          Public synthetic PdM
                                                  benchmark data

  Maintenance assistant   training/evaluation     Prompt/completion
  data                    JSONL files             examples

  Adapter metadata        `adapter_config.json`   LoRA configuration
                                                  metadata
  -----------------------------------------------------------------------

### 4.2 Dataset description and suitability

The AI4I 2020 dataset contains 10,000 records and 14 columns in the UCI
dataset description, including identifiers, operating variables, a
machine-failure target, and failure-mode indicators \[3\]. Its
continuous measurements include air temperature, process temperature,
rotational speed, torque, and tool wear. The dataset is synthetic and
represents a simulated manufacturing process.

The project should report exactly which columns are used by its model.
It should also report whether the target is `Machine failure` or one of
the individual failure-mode labels. These targets represent different
prediction tasks. The dataset should not be relabelled as a motor-only
or pump-only dataset without a defensible mapping and supporting
evidence.

### 4.3 Configuration and threshold management

The presence of configuration and threshold files supports separating
tunable values from application logic. The paper should list the actual
thresholds, units, and their source after they are checked in the
repository. If thresholds are experimental values selected for a
demonstration, label them as prototype thresholds. Do not imply that
they are manufacturer-approved or standard-compliant values.

------------------------------------------------------------------------

## 5. Experimental Methodology and Evaluation Plan

A research paper should make its evaluation reproducible. The following
protocol is recommended for reporting the current prototype.

### 5.1 Dataset preparation

1.  Record the exact source and version of `ai4i2020.csv`.
2.  Inspect the number of rows, columns, missing values, duplicates, and
    class distribution.
3.  Identify the target label and input features.
4.  Remove identifiers from the feature set unless their use is
    justified.
5.  Split the data into training, validation, and test partitions using
    a fixed random seed and a documented strategy.
6.  Fit preprocessing only on the training partition.
7.  Record all transformations and class-balancing procedures.

For a time-dependent physical dataset, a random split may leak
information across adjacent observations. A time-based or asset-based
split may be more appropriate. The split method should reflect the
actual data-generation process.

### 5.2 Predictive model metrics

For binary failure classification, report:

-   **Accuracy:** proportion of all predictions that are correct.
-   **Precision:** proportion of predicted failures that are actual
    failures.
-   **Recall:** proportion of actual failures detected by the model.
-   **F1-score:** harmonic mean of precision and recall.
-   **Confusion matrix:** counts of true positives, false positives,
    true negatives, and false negatives.
-   **ROC-AUC and PR-AUC:** threshold-independent discrimination
    measures, where appropriate.

For imbalanced failure data, PR-AUC and failure-class recall are
particularly informative. Report the decision threshold and explain how
it was selected. Include confidence intervals or repeated-run variation
if the experimental design supports them.

### 5.3 Equipment verification tests

At minimum, test the following cases:

  -----------------------------------------------------------------------
  Test case               Input condition         Expected behaviour
  ----------------------- ----------------------- -----------------------
  Valid motor record      Registered motor and    Permit motor pipeline
                          valid motor fields      

  Valid pump record       Registered pump and     Permit pump pipeline
                          valid pump fields       

  Type mismatch           Pump identity submitted Reject before inference
                          to motor pipeline       

  Unknown equipment       Unregistered equipment  Reject or request
                          identifier              registration

  Missing field           Required sensor field   Reject or mark input
                          absent                  invalid

  Invalid value           Non-numeric or          Reject or flag for
                          out-of-range value      review

  Unknown type            Unsupported equipment   Do not select a default
                          category                model
  -----------------------------------------------------------------------

Record the number of tests passed and failed. If equipment verification
is rule-based, describe it as software-level consistency checking rather
than physical identity authentication.

### 5.4 Alert and health-monitoring tests

Test normal, warning, and critical scenarios using known simulator
inputs. Confirm that alert severity matches the configured rules,
timestamps are retained, and invalid inputs are not presented as valid
health predictions. Verify that repeated readings do not create
uncontrolled duplicate alerts unless that is intended.

### 5.5 Adaption assistant evaluation

Use a held-out evaluation dataset that is not included in the training
or adaptation run. Evaluate:

-   technical correctness of maintenance guidance;
-   consistency with the supplied equipment type;
-   consistency with the diagnostic context;
-   unsupported claims and hallucinations;
-   safety and escalation behaviour;
-   handling of unknown or ambiguous questions; and
-   clarity for a maintenance operator.

A small evaluation set is suitable for a prototype demonstration but not
sufficient to establish broad reliability. Report the number of test
prompts, scoring rubric, reviewer process, and observed errors. Compare
baseline and adapted model responses using the same prompts and
conditions.

### 5.6 System-level evaluation

Measure end-to-end response latency, data-processing throughput, memory
usage, database write/read success, and behaviour during network
interruption if edge/cloud components are implemented. Record the test
hardware and software environment. If the system is only run locally,
report local execution rather than cloud deployment.

------------------------------------------------------------------------

## 6. Results and Observations

### 6.1 Implementation status

The project team reports that the main implementation work has been
completed and shared an implementation inventory containing the sensor
simulator, data loader, machine-learning pipeline, health monitor, alert
system, database module, application files, configuration files, and
AI4I 2020 dataset. The team also prepared maintenance-assistant training
and evaluation data and shared a LoRA adapter configuration.

These artifacts demonstrate the intended modular scope of the prototype.
However, filenames alone do not establish the exact behaviour of each
function, and the presence of an adapter configuration does not
establish successful model training or inference. The final submission
should include screenshots, test logs, and source-code references for
each claimed capability.

### 6.2 Observations from the design

The following engineering observations informed the project:

1.  **Equipment identity must precede inference.** A model should not be
    selected solely from a user-entered label without checking the
    registered equipment metadata and required input fields.
2.  **Different equipment types require explicit data contracts.**
    Motors and pumps may have different sensor sets, units, operating
    ranges, and failure mechanisms.
3.  **Simulation supports repeatable integration tests.** It enables
    software development without physical hardware, but does not replace
    validation using calibrated physical sensors.
4.  **A public benchmark has a defined scope.** AI4I 2020 is synthetic
    and represents a simulated manufacturing process; its results cannot
    be generalized automatically to a real motor or pump.
5.  **Prediction and explanation are separate responsibilities.**
    Numerical ML should generate the condition estimate; the language
    assistant should explain the verified result without changing it.
6.  **Edge/cloud readiness requires failure testing.** Offline operation
    and synchronization must be demonstrated through explicit
    disconnection and recovery tests.

### 6.3 Quantitative results table --- complete only with measured values

The following table is intentionally left for the team's actual
experiment results. Do not replace the placeholders with estimated or
invented values.

  -----------------------------------------------------------------------
  Experiment              Metric                  Measured result
  ----------------------- ----------------------- -----------------------
  Predictive model        Accuracy                To be filled from test
                                                  log

  Predictive model        Failure-class precision To be filled from test
                                                  log

  Predictive model        Failure-class recall    To be filled from test
                                                  log

  Predictive model        Failure-class F1-score  To be filled from test
                                                  log

  Predictive model        PR-AUC / ROC-AUC        To be filled from test
                                                  log

  Equipment verification  Valid test cases passed To be filled from test
                                                  log

  Equipment verification  Mismatch cases          To be filled from test
                          correctly rejected      log

  Application             End-to-end prediction   To be measured
                          latency                 

  Adaption assistant      Held-out prompts        To be filled from
                          evaluated               evaluation log

  Adaption assistant      Human-reviewed          To be filled from
                          correctness/safety      evaluation log
                          score                   

  Edge/cloud              Offline and             To be filled only if
                          synchronization tests   implemented and tested
                          passed                  
  -----------------------------------------------------------------------

### 6.4 Interpretation

The project should not claim improved predictive performance, reduced
downtime, or increased equipment lifetime unless these outcomes have
been measured against a defined baseline. A working prototype can
demonstrate software integration and workflow feasibility, but real
industrial benefit requires long-term field data and operational
evaluation.

------------------------------------------------------------------------

## 7. Discussion

EdgeCare-AI emphasizes integration and equipment-aware validation. The
main benefit of this design is that it makes the path from incoming
sensor record to model output explicit. A verification gate can prevent
some common software-level mistakes, such as passing a pump record into
a motor pipeline. This is valuable because a plausible numeric
prediction from an incompatible model can be more dangerous than an
explicit rejection.

The system's modularity also supports future extension. New equipment
categories can be introduced with their own data contract, registry
entry, simulator or acquisition adapter, and validated model. A shared
application can then present the equipment types without forcing all
assets into one universal model. This approach does not imply that every
motor or every pump can share one model; model transferability must be
evaluated across equipment models, sensor placements, loads, and
operating conditions.

The use of AI4I 2020 provides a reproducible starting point, but it also
limits the claims that can be made. The dataset is synthetic and does
not represent the full diversity of physical industrial environments. A
future study should evaluate the system with real motor and pump
measurements, document sensor specifications, and use asset-wise or
time-wise splits to reduce leakage.

The Adaption-assisted maintenance workflow adds a human-readable
explanation layer. Its value depends on data quality and evaluation
discipline. A language model trained on a small set of examples may
imitate a response format without acquiring reliable engineering
knowledge. The assistant should therefore be grounded in verified
maintenance documentation, constrained by the actual diagnostic result,
and evaluated on held-out questions. It should never replace a qualified
technician or safety procedure.

Finally, the edge--cloud design should be treated as an engineering
pathway rather than a completed deployment claim until synchronization,
outage recovery, security, and remote operation are demonstrated. These
constraints are common in industrial systems and should be part of the
evaluation rather than left as assumptions.

------------------------------------------------------------------------

## 8. Limitations

The current prototype and this report have the following limitations:

1.  **Dataset realism:** AI4I 2020 is synthetic. It does not establish
    performance on physical motors or pumps.
2.  **Equipment coverage:** The architecture targets motors and pumps,
    but dedicated, equipment-specific datasets and validated models are
    required to claim separate predictive capability for both.
3.  **Sensor simulation:** Simulated readings do not reproduce all
    sensor noise, calibration drift, mounting effects, communication
    failures, and machine-to-machine variation.
4.  **Identity assurance:** Software registry and schema checks can
    detect declared-type inconsistencies but cannot guarantee physical
    device identity against spoofing.
5.  **Model evidence:** Performance metrics must be generated from
    reproducible held-out tests. No unverified accuracy or
    failure-detection claim is made in this paper.
6.  **Adaption evidence:** Adapter configuration metadata is not
    sufficient evidence of a completed training run. Model weights,
    training logs, inference tests, and evaluation results must be
    retained.
7.  **Cloud deployment:** A cloud module or deployment-ready structure
    does not establish a live cloud service.
8.  **Industrial safety:** The application is a decision-support
    prototype, not a certified safety controller. Operators must follow
    site procedures and manufacturer instructions.

------------------------------------------------------------------------

## 9. Future Work

Future work should prioritize the following activities:

1.  **Physical sensor integration:** Connect calibrated temperature,
    vibration, speed, pressure, or flow sensors as appropriate to each
    equipment type. Define units and sampling rates explicitly.
2.  **Equipment-specific datasets:** Obtain and document motor and pump
    datasets whose sensor features and labels match the intended
    prediction tasks.
3.  **Dedicated model validation:** Train and evaluate separate models
    only where data supports them. Compare results across operating
    conditions and assets.
4.  **Robust equipment authentication:** Add authenticated device
    identity, secure registration, and audit logs beyond basic metadata
    checks.
5.  **Explainability:** Add feature-importance or local explanation
    methods where appropriate, and verify that explanations are faithful
    to the model.
6.  **Adaption evaluation:** Complete Adaptive Data and AutoScientist
    experiments, preserve run identifiers and training logs, download
    compatible model artifacts, and conduct held-out safety evaluation.
7.  **Edge deployment:** Test local inference and alerting on target
    hardware under CPU, memory, and connectivity constraints.
8.  **Cloud synchronization:** Implement secure synchronization,
    retries, duplicate protection, and recovery after network outages.
9.  **Operational evaluation:** Conduct a pilot with real equipment
    under supervision and measure false alarms, missed faults, response
    time, and maintenance usefulness over time.

------------------------------------------------------------------------

## 10. Conclusion

This paper presented EdgeCare-AI, a modular equipment-health and
predictive-maintenance prototype designed to connect sensor-data
handling, machine-learning processing, equipment-aware verification,
health monitoring, alerts, persistence, and application presentation.
The design focuses on motors and pumps and treats equipment identity and
sensor compatibility as prerequisites for inference. It also separates
numerical fault assessment from an Adaption-assisted maintenance
explanation workflow.

The project materials include Python implementation modules for
simulation, data loading, machine-learning processing, health
monitoring, alerting, database support, and application logic, together
with the AI4I 2020 dataset and configuration files.
Maintenance-assistant training/evaluation data and LoRA adapter metadata
are also part of the described project work. The AI4I dataset provides a
reproducible synthetic benchmark, but it does not prove real-world motor
or pump performance. Similarly, a model configuration does not prove
successful training, and an edge/cloud-ready architecture does not prove
a live deployment.

The contribution of EdgeCare-AI is its integrated, equipment-aware
workflow and its extensible architecture. The next research step is to
complete and publish reproducible quantitative evaluation, validate
equipment-specific models on suitable datasets and physical
measurements, test mismatch rejection and offline behaviour, and
evaluate the Adaption-assisted maintenance assistant on held-out
safety-focused questions. These steps are necessary to move from a
functional prototype toward a dependable industrial monitoring system.

------------------------------------------------------------------------

## References

\[1\] O. Surucu, S. A. Gadsden, and J. Yawney, "Condition Monitoring
using Machine Learning: A Review of Theory, Applications, and Recent
Advances," *Expert Systems with Applications*, vol. 221, article 119738,
2023. https://doi.org/10.1016/j.eswa.2023.119738

\[2\] C. Tsallis, P. Papageorgas, D. Piromalis, and R. A. Munteanu,
"Application-Wise Review of Machine Learning-Based Predictive
Maintenance: Trends, Challenges, and Future Directions," *Applied
Sciences*, vol. 15, no. 9, article 4898, 2025.
https://doi.org/10.3390/app15094898

\[3\] UCI Machine Learning Repository, "AI4I 2020 Predictive Maintenance
Dataset," 2020. https://doi.org/10.24432/C5HS5C. Dataset record:
https://archive.ics.uci.edu/dataset/601/ai4i

\[4\] S. Matzka, "Explainable Artificial Intelligence for Predictive
Maintenance Applications," in *2020 Third International Conference on
Artificial Intelligence for Industries (AI4I)*, 2020, pp. 69--74.
https://doi.org/10.1109/AI4I49448.2020.00023

\[5\] International Organization for Standardization, *ISO 20816-1:2026:
Mechanical vibration---Measurement and evaluation of machine
vibration---Part 1: General guidelines*, 2nd ed., 2026.
https://www.iso.org/standard/89921.html

\[6\] L. Yu, J. Fang, Q. Wang, F. Li, and H. Liu, "Edge--Cloud
Collaboration for Machine Condition Monitoring: A Comprehensive Review
of Mechanisms, Models, and Applications," *Machines*, vol. 14, no. 5,
article 476, 2026. https://doi.org/10.3390/machines14050476

\[7\] Adaption Labs, "Adaption Documentation: Adaptive Data,
AutoScientist, and API/SDK Reference." https://docs.adaptionlabs.ai/

\[8\] Adaption Labs, "AutoScientist Overview."
https://docs.adaptionlabs.ai/autoscientist/overview

\[9\] Adaption Labs, "AutoScientist Quickstart."
https://docs.adaptionlabs.ai/autoscientist-quickstart/

\[10\] A. Bala et al., "Artificial intelligence and edge computing for
machine maintenance---review," *Artificial Intelligence Review*,
vol. 57, article 119, 2024. https://doi.org/10.1007/s10462-024-10748-9

------------------------------------------------------------------------

## Author checklist before final submission

Complete these items using the actual repository, screenshots, and
experiment logs:

-   [ ] Verify all module descriptions against the current source code.
-   [ ] Confirm the actual model algorithm, input features, target
    label, and preprocessing.
-   [ ] Record the train/validation/test split and random seed.
-   [ ] Add measured accuracy, precision, recall, F1-score, AUC, and
    confusion matrix if available.
-   [ ] Confirm whether separate motor and pump models are genuinely
    trained and tested.
-   [ ] Confirm the exact status of Adaptive Data and AutoScientist
    runs.
-   [ ] Include adapter weights only if they exist; configuration alone
    is not a trained model.
-   [ ] Add equipment-mismatch test evidence.
-   [ ] State whether edge operation and cloud deployment are
    implemented, tested, or planned.
-   [ ] Add actual screenshots and architecture diagrams under
    `assets/`.
-   [ ] Verify bibliographic details and the applicable ISO edition
    before formal publication.
-   [ ] Ensure the paper's claims match the code and demonstrable
    project behaviour.

**Research integrity statement:** This document is a technically
grounded implementation report based on the project description and
implementation inventory shared by the team, together with cited
literature and official documentation. It deliberately does not invent
experimental results or claim unverified deployment capabilities. Update
the implementation and results sections with repository-verified
evidence before submitting it as a completed empirical research paper.
