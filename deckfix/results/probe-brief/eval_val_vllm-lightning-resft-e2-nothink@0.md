## vllm-lightning-resft-e2-nothink@0 on val

- Request settings: `{"route": "vllm", "model": "lightning-resft-e2", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"enable_thinking": false}, "run_seed": 0}`
- Answered: 54/54 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| val | 11/54 | 0/0 | 0/54 | 0 | 0 | 134403/36972 |

| split | group | valid | class right |
|---|---|---|---|
| val | c11 | 11/54 | 0/54 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| val_20011_c11_prod_bhp_x10 | c11 | well_controls | ['contact_depth', 'pressure_scale'] | faulty | no | yes | 0.994 | oil-water contact entered in metres in a METRIC deck; depth units OK but 10x too large. The producer's minimum bottom-hole pressure is 10x t |
| val_20023_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.004 | No fault: the deck matches the brief. |
| val_20035_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.996 | No fault: the deck matches the brief. |
| val_20047_c11_prod_bhp_above_initial | c11 | well_controls | thickness_scale | faulty | no | yes | 0.934 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20059_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.990 | No fault: the deck matches the brief. |
| val_20071_c11_prod_bhp_above_initial | c11 | well_controls | thickness_scale | faulty | no | yes | 0.975 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20083_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | yes | yes | 0.000 | producer's bottom-hole pressure limit 10x too high, 866 instead of 86.6 |
| val_20095_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.998 | No fault: the deck matches the brief. |
| val_20107_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.986 | No fault: the deck matches the brief. |
| val_20119_c11_prod_bhp_x10 | c11 | well_controls | ['contact_depth', 'pressure_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck; producer's minimum bottom-hole pressure 10x too high, a decimal slip |
| val_20131_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.961 | No fault: the deck matches the brief. |
| val_20143_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | yes | yes | 0.000 | producer's minimum bottom-hole pressure entered in celsius instead of bar |
| val_20155_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 0.994 | oil-water contact entered as an elevation (7034.1) instead of a depth |
| val_20167_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.998 | No fault: the deck matches the brief. |
| val_20179_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.998 | No fault: the deck matches the brief. |
| val_20191_c11_prod_bhp_above_initial | c11 | well_controls | ['permeability_scale', 'contact_depth', 'pressure_units'] | faulty | no | yes | 0.946 | permeability off by a factor of 10 (millidarcies scaled up 10x), oil-water contact entered as feet in a METRIC deck, and the producer's mini |
| val_20203_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.986 | No fault: the deck matches the brief. |
| val_20215_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.991 | No fault: the deck matches the brief. |
| val_20227_c11_prod_bhp_x10 | c11 | well_controls | ['contact_depth', 'pressure_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (2436.1) instead of a depth; producer's minimum bottom-hole pressure 10x too high, a typo |
| val_20239_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.854 | No fault: the deck matches the brief. |
| val_20251_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.006 | No fault: the deck matches the brief. |
| val_20263_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.988 | No fault: the deck matches the brief. |
| val_20275_c11_prod_bhp_x10 | c11 | well_controls | convergence | faulty | yes | yes | 0.000 | producer's minimum bottom-hole pressure entered 10x too high, a decimal slip |
| val_20287_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.989 | No fault: the deck matches the brief. |
| val_20299_c11_prod_bhp_above_initial | c11 | well_controls | thickness_scale | faulty | no | yes | 0.977 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20311_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.994 | No fault: the deck matches the brief. |
| val_20323_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 0.939 | oil-water contact entered as an elevation (2499.0) instead of a depth |
| val_20335_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.987 | No fault: the deck matches the brief. |
| val_20347_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | yes | yes | 0.000 | producer's minimum bottom‑‑‑‑ pressure too high, 3956 against 1,846.3 psia |
| val_20359_c11_prod_bhp_x10 | c11 | well_controls | pressure_scale | faulty | yes | yes | 0.000 | producer's minimum bottom‑pressure limit 10× too high, entered in tens |
| val_20371_c11_prod_bhp_x10 | c11 | well_controls | convergence | faulty | yes | yes | 0.000 | producer's minimum bottom‑‑‑pressure limit 10× too high, so it never closes |
| val_20383_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.990 | No fault: the deck matches the brief. |
| val_20395_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.001 | No fault: the deck matches the brief. |
| val_20407_c11_prod_bhp_above_initial | c11 | well_controls | unit_system | faulty | no | no | - | unit system declared METRIC but values are in SI units |
| val_20419_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.969 | No fault: the deck matches the brief. |
| val_20431_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.994 | No fault: the deck matches the brief. |
| val_20443_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.989 | No fault: the deck matches the brief. |
| val_20455_c11_prod_bhp_x10 | c11 | well_controls | porosity_scale | faulty | no | yes | 0.986 | porosity entered in percent, 10x the fraction |
| val_20467_c11_prod_bhp_x10 | c11 | well_controls | unit_system | faulty | no | yes | 0.949 | unit system declared FIELD but values are in METRIC units |
| val_20479_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.971 | No fault: the deck matches the brief. |
| val_20491_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.987 | No fault: the deck matches the brief. |
| val_20503_c11_prod_bhp_x10 | c11 | well_controls | ['contact_depth', 'pressure_units'] | faulty | yes | yes | 0.000 | producer's minimum bottom-hole pressure 10x too high, entered in tens of psia |
| val_20515_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | yes | yes | 0.000 | producer's minimum bottom-hole pressure entered 10x too high, 12981 instead of 1298.1 psia |
| val_20527_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.990 | No fault: the deck matches the brief. |
| val_20539_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.006 | No fault: the deck matches the brief. |
| val_20542_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | no | yes | 0.997 | producer's minimum bottom‑‑‑body pressure set too low (250.9 against 209 bar) |
| val_20545_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 1.003 | oil-water contact entered as an elevation (1797.6) instead of a depth (1797.8) in a METRIC deck |
| val_20548_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.995 | No fault: the deck matches the brief. |
| val_20551_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.979 | No fault: the deck matches the brief. |
| val_20554_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.001 | No fault: the deck matches the brief. |
| val_20557_c11_prod_bhp_x10 | c11 | well_controls | ['contact_depth', 'unit_system'] | faulty | yes | yes | 0.000 | oil-water contact entered in decitorr (dt) instead of m in EQUIL; producer's bottom-hole pressure limit 1254 dt, 10x the brief's 125.4 bar,  |
| val_20560_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.992 | No fault: the deck matches the brief. |
| val_20563_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.880 | No fault: the deck matches the brief. |
| val_20566_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.014 | No fault: the deck matches the brief. |
