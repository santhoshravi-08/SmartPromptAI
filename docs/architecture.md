# Architecture

## Pipeline

```text
User input
  -> validation and cleaning       (src/preprocessing)
  -> prompt analysis               role, task, context, constraints, format
  -> category classification       (src/recommendation)
  -> optimization                  (src/optimization)
  -> evaluation, before and after  (src/evaluation)
  -> recommended templates
  -> history, feedback, saved      (src/database)
```

Each module is independent and tested. `improve_prompt` combines them.

## Design rules

- Rule-based and transparent: every score can be traced to a rule.
- The optimizer never rewrites the user's words. It only adds a default
  role and a default output format when they are missing.
- It never invents an audience, a constraint or a task, because guessing
  could change the user's intent. These are shown as suggestions.
- All database queries use `?` placeholders, never string formatting.

## Scoring

| Criterion | Weight |
|---|---|
| Task specificity | 30 |
| Context completeness (role and audience) | 20 |
| Constraints | 15 |
| Output format | 15 |
| Clarity | 20 |

A prompt with no recognizable task is capped at an overall score of 40.

## Known limitations

- Detection uses regular expressions, so it only knows common phrasings.
- A prompt with a keyword tie across categories is classified as General.
- The optimizer always adds a bullet-point format, which suits
  explanations better than code requests.
- Relevance scoring is not built yet.
- Semantic matching with embeddings is planned, not implemented.
- The app has no user accounts. History is local to one machine.