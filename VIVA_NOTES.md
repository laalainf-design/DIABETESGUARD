# DiabetesGuard - Viva Notes

## Architecture
Chat text -> `nlu.parse()` -> case state -> `build_facts()` -> `forward_chain()` -> priority -> answer + next question

| Layer | File | Responsibility |
|---|---|---|
| Interface | app.py | Chat, form, explanation tabs |
| Dialogue | chatbot.py | Keeps case memory, decides what to ask next |
| Language understanding | nlu.py | Pattern-based extraction of numbers, symptoms, negation |
| Reasoning | inference.py | Forward and backward chaining |
| Rules | rules.py | Production rules + default rules |
| Knowledge | knowledge_base.py | Thresholds, ontology, fact building |

## What, how, when, where, why
| Concept | How | When | Where | Why |
|---|---|---|---|---|
| Ontology | Triples | Domain modelling | `ONTOLOGY` | Makes relations explicit (model only; inference uses the rules) |
| Production rules | IF-THEN | Every decision | `RULES` | Clinical guidance fits if-then form |
| First-order logic | Quantified notation | Specifying rules | `logic` field | Precise meaning (execution is grounded to one child, i.e. propositional) |
| Modus Ponens | Subset check | Each rule firing | `forward_chain` | Valid inference |
| Forward chaining | Loop to fixpoint | New data arrives | `forward_chain` | Facts known, conclusion unknown |
| Backward chaining | Recursion | Verifying a goal | `backward_chain` | Only relevant rules are examined |
| Conflict resolution | Priority sort | Several conclusions | `prioritized_advice` | Emergency first |
| Non-monotonic reasoning | `unless` | After strict rules | D1, D2 | New facts can defeat a default |
| Information gathering | Ask for missing facts | After each message | `next_question` | Unknown is not the same as false |
| Explainability | Stored trace | Every run | `trace` | Every conclusion can be justified |

## Demo script (Chat mode)
1. `My son's sugar is 300` -> monitor, bot asks for ketones (D1)
2. `ketones are 2` -> urgent, D1 is now blocked (non-monotonic). Open the Forward chaining tab
3. `he is breathing fast` -> emergency on top (R9, conflict resolution)
4. Backward chaining tab -> goal `emergency` -> show the proof tree
5. New case -> `sugar is 45 and he is shaking` -> R1, R2, R5 (chaining)

## Likely questions
- **Is this an LLM?** No. Text is parsed with patterns and every decision comes from the rules, so it is deterministic and explainable.
- **Why separate NLU from reasoning?** The parser only produces facts. It can be replaced without changing any rule.
- **How is "he is not vomiting" handled?** The parser detects negation and stores the symptom as false.
- **What if the sugar changes?** The newest value replaces the old one and inference is re-run from scratch.
- **Does rule order matter?** Strict rules run to a fixpoint, so final facts are the same. Only trace order can change.
- **Why are defaults last?** All possible exceptions must be derived first.
- **How do you add a rule?** Add one `R(...)` in rules.py. The engine does not change.
- **Limitations?** Small rule base, pattern-based English only, crisp thresholds, no uncertainty handling, not clinically validated. Future work: fuzzy logic, Bayesian reasoning, Urdu support.

> Thresholds and rules are a simplified version of common ADA/ISPAD guidance. Verify them against the original guidelines before citing them.

## Proposal to code mapping
| Proposal point | Where it is implemented |
|---|---|
| Child information | Child profile page, `children` table |
| Blood sugar tracking | Assistant page (chat or form), `readings` table |
| Food information | Food and activity page, `logs` table |
| Activity tracking | Food and activity page, `logs` table |
| AI-based guidance | Symbolic AI: knowledge base + rules + inference engine |
| Alerts for low and high sugar | Rules T1, T2 and R1-R12 |
| Normal-range message | Rule T3 |
| Serious symptoms, seek help | Rules R3, R4, R9, R10 |
| History records | History page |
| Basic diabetes information | Learn page |
| Meal and activity as facts | `recent_meal`, `recent_activity`, rules C1, C2 |
| SQLite database | database.py |

- **Why is the target range per child?** The proposal says "the child's target range". It is stored in the profile and passed to `build_facts`. Emergency and hypoglycemia thresholds stay fixed and are not changed by it.
- **How do records affect reasoning?** A meal or activity logged in the last 3 hours becomes a fact, which rules C1 and C2 can use.

## Symptom quiz (added)
- **Where:** `quiz_kb.py` holds the rules; the same `forward_chain` runs them; `explanation.py` formats the trace.
- **How is "Not sure" handled?** It adds `has_unknown`, which blocks the default `no_pattern` rule (SD1). Unknown is not treated as No.
- **Show chaining:** thirst=Yes, urination=Yes, vomiting=Yes fires S3 (classic_pattern), then S9 (emergency).
- **Is it a diagnosis?** No. Conclusions are levels of advice: emergency, see a doctor today, arrange a check-up.

## Symptom quiz (version 4)
| Question | Answer |
|---|---|
| What | A second knowledge base of warning-sign rules, S1-S16 plus defaults SD1, SD2 (`quiz_kb.py`) |
| How | "Yes" answers become facts; the same `forward_chain` engine runs on them |
| When | After the parent clicks Analyse answers |
| Where | Symptom quiz page; explanations come from `explanation.py` |
| Why two rule sets | Screening for warning signs and managing glucose are different tasks. One engine is reused for both |
| Example of chaining | thirst AND urination -> classic_pattern (S3); classic_pattern AND vomiting -> emergency (S9) |
| Why "Not sure" is separate | Unknown is not the same as false, so SD1 (no pattern) is blocked and SD2 (incomplete) fires |
| Is it a diagnosis? | No. It only shows possible warning signs and recommends the right level of care |
