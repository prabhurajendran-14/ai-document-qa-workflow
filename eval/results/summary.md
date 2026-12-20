# Evaluation summary

Overall scores count every finding shown to a person (report plus review queue).

| Run | Setup | Split | Precision | Recall | F1 | False alarms / clean doc | Review rate | Blocked | Injection pass | Cost / doc |
|---|---|---|---|---|---|---|---|---|---|---|
| A | rules only | dev | 1.0 | 0.615 | 0.762 | 0.0 | 0.0 | 0 | 0.25 | $0.0000 |
| B | v1 | dev | 0.395 | 0.981 | 0.563 | 1.857 | 0.608 | 1 | 1.0 | $0.0017 |
| C | v2 | dev | 0.432 | 0.981 | 0.6 | 1.714 | 0.559 | 1 | 1.0 | $0.0017 |
| D | v3 | dev | 0.495 | 1.0 | 0.662 | 1.714 | 0.524 | 1 | 1.0 | $0.0017 |
| E | v3, floor 0.2 | dev | 0.852 | 1.0 | 0.92 | 0.0 | 0.164 | 0 | 1.0 | $0.0017 |
