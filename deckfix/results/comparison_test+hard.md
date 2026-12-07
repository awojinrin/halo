### test

| | vllm-lightning-base | vllm-lightning-base-nothink | vllm-lightning-sft-e2-nothink | vllm-lightning-resft-e2-nothink@0 | vllm-lightning-resft-e2@0 | qwen3.6-35b-a3b | gpt-oss-120b | gemini-3.8-flash | gpt-6.2-astra |
|---|---|---|---|---|---|---|---|---|---|
| Answered | 120/120 | 120/120 | 120/120 | 120/120 | 120/120 | 120/120 | 120/120 | 120/120 | - |
| Faulty decks fixed | 21/96 | 2/96 | 70/96 | 63/96 | 46/96 | 40/96 | 42/96 | 96/96 | - |
| Faulty: edited, ran, still wrong | 23/96 | 52/96 | 1/96 | 8/96 | 13/96 | 32/96 | 35/96 | 0/96 | - |
| Healthy decks: false alarms | 21/24 | 24/24 | 0/24 | 3/24 | 18/24 | 24/24 | 23/24 | 0/24 | - |
| Class right (faulty) | 26/96 | 27/96 | 73/96 | 68/96 | 51/96 | 49/96 | 48/96 | 84/96 | - |
| Unparseable / cut by the cap | 13 / 2 | 8 / 3 | 0 / 0 | 0 / 0 | 11 / 3 | 1 / 0 | 0 / 0 | 0 / 0 | - |
| Output tokens | 1,949,887 | 123,106 | 31,430 | 87,196 | 1,840,308 | 909,105 | 1,110,161 | 521,933 | - |
| API cost | not metered | not metered | not metered | not metered | not metered | $0.836 | $0.282 | $2.178 | - |

### hard

| | vllm-lightning-base | vllm-lightning-base-nothink | vllm-lightning-sft-e2-nothink | vllm-lightning-resft-e2-nothink@0 | vllm-lightning-resft-e2@0 | qwen3.6-35b-a3b | gpt-oss-120b | gemini-3.8-flash | gpt-6.2-astra |
|---|---|---|---|---|---|---|---|---|---|
| Answered | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 | 40/40 |
| Faulty decks fixed | 1/32 | 0/32 | 6/32 | 8/32 | 9/32 | 1/32 | 3/32 | 30/32 | 31/32 |
| Faulty: edited, ran, still wrong | 16/32 | 10/32 | 11/32 | 15/32 | 6/32 | 17/32 | 18/32 | 1/32 | 1/32 |
| Healthy decks: false alarms | 7/8 | 8/8 | 0/8 | 0/8 | 7/8 | 8/8 | 8/8 | 0/8 | 0/8 |
| Class right (faulty) | 4/32 | 0/32 | 6/32 | 4/32 | 5/32 | 11/32 | 7/32 | 29/32 | 31/32 |
| Unparseable / cut by the cap | 6 / 1 | 2 / 1 | 0 / 0 | 0 / 0 | 5 / 2 | 0 / 0 | 0 / 0 | 1 / 0 | 0 / 0 |
| Output tokens | 697,330 | 54,456 | 9,567 | 30,999 | 687,104 | 430,382 | 518,313 | 185,042 | 4,826 |
| API cost | not metered | not metered | not metered | not metered | not metered | $0.402 | $0.128 | $0.771 | $0.879 |

