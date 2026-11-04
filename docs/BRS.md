# Business Requirements Specification (BRS)

**Product:** barekat Advanced Cell Therapy Products (CAR-T design and simulation platform), v0.3.0
**Status:** reconstructed from the code, tests and validation evidence in this repository. Reviewed by the owner: no.

## 1. Purpose

Give a research team one auditable system in which a patient's HLA profile and tumour antigen expression lead to a target and CAR construct choice, a simulated response with cytokine release syndrome (CRS) and neurotoxicity outputs, an explanation a physician can read, and a treatment protocol draft.

## 2. Users

| User | Need | Role in the system |
|------|------|--------------------|
| Researcher / clinician-scientist | Explore designs and simulated responses for a profile | `clinician` |
| Reviewer / quality | Read results and the audit trail without changing data | `viewer`, audit reader |
| Administrator | Manage users and roles | `admin` |

## 3. Business requirements

| ID | Requirement | Evidence in repo |
|----|-------------|------------------|
| BR-1 | One workflow from patient data to design, simulation, protocol and narrative | `pipeline/`, `POST /therapy/plan`, `tests/test_integration.py` |
| BR-2 | Every prediction is explained per patient | `ml/explainability.py` (local occlusion), `tests/test_pipeline.py` |
| BR-3 | Access to patient data is controlled and every key action is logged with the actor | `core/rbac.py`, `services/audit.py`, `tests/test_security.py` |
| BR-4 | Model quality is judged against criteria fixed before the run, on cohorts the model never saw | `validation/criteria.py`, `scripts/validate_trl5.py` |
| BR-5 | The model version in use is traceable | `ml/registry.py`, `GET /ml/registry` |
| BR-6 | The system states clearly what it does not show (no clinical validity, not a medical device) | `docs/TRL.md` section 5 |

## 4. Out of scope

Real patient data, clinical use, regulatory clearance, learned CRS or neurotoxicity models (they are sampled from fixed probability tables), PHI encryption by default.

## 5. Success measures

The pre-specified criteria M1-M6 (model), R1-R4 (robustness) and S1-S6 (system) in `validation/criteria.py`. See `docs/TRL.md` section 7 for how stable the model criteria are across seeds.
