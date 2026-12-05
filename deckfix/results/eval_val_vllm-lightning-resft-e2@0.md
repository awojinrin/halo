## vllm-lightning-resft-e2@0 on val

- Request settings: `{"route": "vllm", "model": "lightning-resft-e2", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"enable_thinking": true}, "thinking_token_budget": 16384, "run_seed": 0}`
- Answered: 62/62 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| val | 0/54 | 5/8 | 0/54 | 0 | 2 | 154338/1005672 |

| split | group | valid | class right |
|---|---|---|---|
| val | c11 | 0/54 | 0/54 |
| val | healthy | 3/8 | 3/8 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| val_20011_c11_prod_bhp_x10 | c11 | well_controls | relperm_endpoint | faulty | no | no | - | oil and water relative permeability factors swapped in SWOF |
| val_20023_c11_prod_bhp_above_initial | c11 | well_controls | None | None | no | yes | 1.004 |  |
| val_20035_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.996 | No fault: the deck is physically consistent with the engineer's brief. |
| val_20047_c11_prod_bhp_above_initial | c11 | well_controls | relperm_endpoint | faulty | no | no | - | water relative permeability endpoint placed in the kro column instead of krw, so the model reads oil kr where it should read water kr |
| val_20059_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.990 | No fault: the deck matches the brief. |
| val_20071_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | no | yes | 0.975 | producer BHP limit too low, so it cannot flow as pressure rises |
| val_20083_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | no | yes | 0.930 | oil-water contact entered as an elevation (1835.3) instead of a depth (m true vertical depth) |
| val_20095_c11_prod_bhp_above_initial | c11 | well_controls | None | None | no | yes | 0.998 | Expecting ',' delimiter: line 1 column 621 (char 620) |
| val_20107_c11_prod_bhp_x10 | c11 | well_controls | deck_structure | faulty | no | no | - | End box limits vertical dimension to 1 layer instead of 3, conflicting with the grid and porosity/permeability data |
| val_20119_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.996 | No fault: the deck matches the brief. |
| val_20131_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.961 | No fault: the deck matches the brief. |
| val_20143_c11_prod_bhp_x10 | c11 | well_controls | deck_structure | faulty | no | yes | 0.986 | oil-water contact pressure datum depth entered as 2444 instead of 2494 in EQUIL |
| val_20155_c11_prod_bhp_above_initial | c11 | well_controls | healthy | None | no | yes | 0.994 | The deck matches the engineer's brief: geometry, pressures, porosities, permeabilities, fluid densities, contact depth, and relative permeab |
| val_20167_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | no | yes | 0.998 | producer BHP limit too low, causing the pressure to exceed it and the well to fall off pressure |
| val_20179_c11_prod_bhp_x10 | c11 | well_controls | relperm_endpoint | faulty | no | no | - | oil and water relative permeability columns swapped in SWOF |
| val_20191_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | no | yes | 0.964 | producer BHP limit too low, so it stops flowing once pressure rises above 209.9 |
| val_20203_c11_prod_bhp_x10 | c11 | well_controls | deck_structure | faulty | no | yes | 0.986 | ENDOBX restricts simulation to 1 layer, but reservoir has 4 layers. |
| val_20215_c11_prod_bhp_above_initial | c11 | well_controls | permeability_scale | faulty | no | yes | 0.992 | permeability off by a factor of 0.1: darcies typed where millidarcies are meant |
| val_20227_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.988 | No fault: the deck matches the brief. |
| val_20239_c11_prod_bhp_above_initial | c11 | well_controls | None | None | no | yes | 0.854 |  |
| val_20251_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | no | no | - | pvdO solution gas ratio (Rs) increases with pressure in a dead-oil model |
| val_20263_c11_prod_bhp_x10 | c11 | well_controls | healthy | None | no | yes | 0.988 | No fault: the deck matches the brief's physical parameters. |
| val_20275_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | no | no | - | oil-water contact depth entered in the EQUIL pressure/temperature slot instead of the contact-depth slot |
| val_20287_c11_prod_bhp_above_initial | c11 | well_controls | None | None | no | yes | 0.989 |  |
| val_20299_c11_prod_bhp_above_initial | c11 | well_controls | None | None | no | yes | 0.990 |  |
| val_20311_c11_prod_bhp_above_initial | c11 | well_controls | None | None | no | yes | 0.994 | Expecting ',' delimiter: line 1 column 244 (char 243) |
| val_20323_c11_prod_bhp_above_initial | c11 | well_controls | permeability_scale, contact_depth, healthy | faulty | no | no | - | layer thicknesses in DZ 0.783 times the brief's gross thickness; ROCK stores pressure where porosity belongs; SWOF puts the water relative p |
| val_20335_c11_prod_bhp_x10 | c11 | well_controls | deck_structure | faulty | no | no | - | ENDBOX defines only 1 layer in Z, but the grid has 5 layers |
| val_20347_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.993 | No fault: the deck matches the brief's physics. |
| val_20359_c11_prod_bhp_x10 | c11 | well_controls | fluid_density | faulty | no | yes | 0.999 | oil density and water density present, but an extraneous gas density entry exists despite the brief specifying no free gas |
| val_20371_c11_prod_bhp_x10 | c11 | well_controls | None | None | no | yes | 0.987 |  |
| val_20383_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.990 | No fault: the deck matches the brief. |
| val_20395_c11_prod_bhp_above_initial | c11 | well_controls | relperm_endpoint | faulty | no | no | - | oil and water relative permeability functions swapped in SWOF table |
| val_20407_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | no | yes | 0.848 | producer BHP limit too low, allows pressure to rise unchecked |
| val_20419_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.969 | No fault: the deck matches the brief. |
| val_20431_c11_prod_bhp_above_initial | c11 | well_controls | relperm_endpoint | faulty | no | no | - | SWOF contains a non-zero gas relative permeability column that should be zero for an oil-water model |
| val_20443_c11_prod_bhp_above_initial | c11 | well_controls | deck_structure | faulty | no | yes | 0.989 | number of layers declared in ENDBOX (1) does not match the 5 layers of the reservoir (DIMENS 13 8 5) |
| val_20455_c11_prod_bhp_x10 | c11 | well_controls | convergence | faulty | no | yes | 0.986 | oil relative permeability decreases then increases with water saturation, so the water cut never rises |
| val_20467_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.948 | No fault: the deck matches the brief. |
| val_20479_c11_prod_bhp_x10 | c11 | well_controls | deck_structure | faulty | no | no | - | End box limits active layers to Z=1, but the model has 3 layers defined in DIMENS and filled in PORO/PERMX |
| val_20491_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | no | - | pressure and temperature values in EQUIL keyword swapped, so initial pressure is not set correctly |
| val_20503_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.973 | No fault: the deck matches the brief. |
| val_20515_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.973 | No fault: the deck matches the brief. |
| val_20527_c11_prod_bhp_above_initial | c11 | well_controls | fluid_density | faulty | no | yes | 0.990 | oil-water deck has a gas density of 0.9 where the brief says there is no free gas |
| val_20539_c11_prod_bhp_above_initial | c11 | well_controls | fluid_density | faulty | no | yes | 1.006 | gas density set to 0.9 despite the brief specifying no free gas |
| val_20542_c11_prod_bhp_above_initial | c11 | well_controls | deck_structure | faulty | no | yes | 0.997 | Box K range too short: 1 to 1 instead of 1 to 4, so the grid has only one layer against the 4 the brief gives and the 396 PORO values and DI |
| val_20545_c11_prod_bhp_above_initial | c11 | well_controls | unit_system | faulty | no | no | - | initial reference pressure in EQUIL 10x too high, a decimal slip |
| val_20548_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.995 | No fault: the deck matches the brief. |
| val_20551_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | no | yes | 0.979 | producer bottom-hole pressure limit too low, causing premature shutdown at day 450 |
| val_20554_c11_prod_bhp_above_initial | c11 | well_controls | deck_structure | faulty | no | no | - | ENDBOX limits the Z dimension to 1 instead of 5, so only the first layer is active and the reservoir is effectively too thin |
| val_20557_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.993 | No fault: the deck matches the brief's physics. |
| val_20560_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.992 | No fault: the deck matches the brief. |
| val_20563_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.880 | No fault: the deck matches the brief. |
| val_20566_c11_prod_bhp_above_initial | c11 | well_controls | relperm_endpoint | faulty | no | no | - | water relative permeability and oil relative permeability columns swapped in SWOF |
| val_20060_healthy_healthy | healthy | healthy | deck_structure | faulty | no | yes | 0.000 | Active grid BOX limits K to 1 layer, but reservoir has 5 layers |
| val_20396_healthy_healthy | healthy | healthy | deck_structure | faulty | no | yes | 0.001 | porosity slightly exceeds the brief's maximum value (0.234 vs 0.23) |
| val_20552_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20558_healthy_healthy | healthy | healthy | None | None | no | yes | 0.000 |  |
| val_20564_healthy_healthy | healthy | healthy | grid_and_wells | faulty | no | yes | 0.000 | well dimensions in WELLDIMs too small for the stated completions |
| val_20591_healthy_healthy | healthy | healthy | convergence | faulty | no | yes | 0.992 | producer backpressure set too low, 1894.2 instead of the brief's 3345 psia |
| val_20600_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the engineer's brief. |
| val_20638_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
