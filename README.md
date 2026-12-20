# DiabetesGuard
A knowledge-based awareness and support system for parents of children with diabetes.
Course project: Knowledge Representation and Reasoning, Sindh Madressatul Islam University.

## Features
1. Symptom awareness quiz (Yes / No / Not sure)
2. Rule-based analysis with forward chaining
3. Assessment report with an explanation of every fired rule
4. Diabetes information and types
5. Low and high blood glucose guidance
6. Food and nutrition education
7. Physical activity education
8. Blood glucose records with date, time and chart
9. Medication reminders for the prescribed schedule (shown in the app)
10. Emergency awareness page
11. Chat assistant and backward chaining for diagnosed children

## Run in VS Code
1. Install Python 3.10 or newer.
2. Extract the zip, then File > Open Folder > `DiabetesGuard`.
3. Terminal > New Terminal:

       pip install -r requirements.txt
       python -m streamlit run app.py

4. Open http://localhost:8501 if the browser does not open by itself.

## Run the tests
    python -m unittest -v

## Structure
| File | Responsibility |
|---|---|
| `app.py` | Streamlit user interface |
| `knowledge_base.py` | Thresholds, ontology, fact construction |
| `quiz_kb.py` | Quiz questions, rules and guidance |
| `rules.py` | Glucose management rules |
| `inference.py` | Forward and backward chaining |
| `explanation.py` | Explanation facility |
| `chatbot.py`, `nlu.py` | Dialogue and pattern-based text understanding |
| `database.py` | SQLite persistence |
| `test_system.py` | Automated tests |

## Disclaimer
Academic prototype. It is not clinically validated, does not diagnose diabetes, does not calculate doses,
and is not a substitute for a doctor. Rules are simplified from published guidance and need clinical review.
