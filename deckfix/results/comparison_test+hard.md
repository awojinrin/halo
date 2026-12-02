### test

| | vllm-lightning-base | vllm-lightning-base-nothink | gemini-3.8-flash |
|---|---|---|---|
| Answered | 120/120 | 120/120 | 120/120 |
| Faulty decks fixed | 21/96 | 2/96 | 96/96 |
| Faulty: edited, ran, still wrong | 23/96 | 52/96 | 0/96 |
| Healthy decks: false alarms | 17/24 | 23/24 | 0/24 |
| Class right (faulty) | 26/96 | 27/96 | 84/96 |
| Unparseable / cut by the cap | 13 / 2 | 8 / 3 | 0 / 0 |
| Output tokens | 1.95M | 0.12M | 0.52M |
| API cost | not metered | not metered | $2.178 |

### hard

| | vllm-lightning-base | vllm-lightning-base-nothink | gemini-3.8-flash |
|---|---|---|---|
| Answered | 40/40 | 40/40 | 40/40 |
| Faulty decks fixed | 1/32 | 0/32 | 30/32 |
| Faulty: edited, ran, still wrong | 16/32 | 10/32 | 1/32 |
| Healthy decks: false alarms | 6/8 | 7/8 | 0/8 |
| Class right (faulty) | 4/32 | 0/32 | 29/32 |
| Unparseable / cut by the cap | 6 / 1 | 2 / 1 | 1 / 0 |
| Output tokens | 0.70M | 0.05M | 0.19M |
| API cost | not metered | not metered | $0.771 |

