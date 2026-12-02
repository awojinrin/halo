## vllm-lightning-smoke-nothink on test

- Request settings: `{"route": "vllm", "model": "lightning-smoke", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"enable_thinking": false}}`
- Answered: 3/3 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| test | 0/2 | 0/1 | 0/2 | 0 | 1 | 7497/461 |

| split | group | valid | class right |
|---|---|---|---|
| test | c1 | 0/1 | 0/1 |
| test | c5 | 0/1 | 0/1 |
| test | healthy | 1/1 | 0/1 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| test_30000_healthy_healthy | healthy | healthy | None | None | yes | yes | 0.000 | Expecting ',' delimiter: line 1 column 513 (char 512) |
| test_30010_c1_slash | c1 | deck_structure | healthy | healthy | no | no | - | no fault |
| test_30041_c5_perm_div1000 | c5 | permeability_scale | None | None | no | yes | 0.781 |  |
