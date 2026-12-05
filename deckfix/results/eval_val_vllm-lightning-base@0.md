## vllm-lightning-base@0 on val

- Request settings: `{"route": "vllm", "model": "lightning-base", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"enable_thinking": true}, "thinking_token_budget": 16384, "run_seed": 0}`
- Answered: 62/62 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| val | 0/54 | 8/8 | 0/54 | 3 | 9 | 154338/1077166 |

| split | group | valid | class right |
|---|---|---|---|
| val | c11 | 0/54 | 0/54 |
| val | healthy | 0/8 | 0/8 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| val_20011_c11_prod_bhp_x10 | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.994 | Producer well completed in layers 1-2 (COMPDAT) but grid BOX keyword limits active cells to K=1 only, conflicting with 4-layer grid; produce |
| val_20023_c11_prod_bhp_above_initial | c11 | well_controls | None | None | no | yes | 1.004 | Expecting ',' delimiter: line 1 column 942 (char 941) |
| val_20035_c11_prod_bhp_above_initial | c11 | well_controls | relperm_endpoint | faulty | no | no | - | The SWOF relative-permeability table endpoints contradict the engineer's core analysis (Swc=0.23, Sor=0.25, Krw@Sor=0.47), resulting in zero |
| val_20047_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 0.934 | The SOLUTION EQUIL keyword contains the oil-water contact depth (2202.4 m) in place of the required reference pressure/saturation data, prev |
| val_20059_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | no | - | The initial water saturation is not specified; the deck lacks an INIT or SWOB keyword to set connate water saturation 0.19, causing the simu |
| val_20071_c11_prod_bhp_above_initial | c11 | well_controls | deck_structure | faulty | no | yes | 0.975 | The BOX keyword limits the simulation to only the top grid layer (K=1), but the engineer's brief specifies a 4-layer reservoir with the wate |
| val_20083_c11_prod_bhp_x10 | c11 | well_controls | None | None | no | yes | 0.930 | Extra data: line 1 column 65 (char 64) |
| val_20095_c11_prod_bhp_above_initial | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.998 | The producer is completed only in layers 1–2 (COMPDAT k1=1 k2=2) while the injector is in all layers 1–3, but the oil-water contact lies in  |
| val_20107_c11_prod_bhp_x10 | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.986 | BOX card limits active layers to 1, but the reservoir has 3 layers as intended by the brief and indicated by the DZ thickness data (sum ~42  |
| val_20119_c11_prod_bhp_x10 | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.996 | The BOX keyword restricts simulation to a single vertical layer (K=1 only), contradicting the brief's 3-layer reservoir specification and th |
| val_20131_c11_prod_bhp_above_initial | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.961 | BOX keyword restricts the active grid to a single layer (k1=1,k2=1) while DIMENS defines a 3-layer reservoir and the brief specifies 3 layer |
| val_20143_c11_prod_bhp_x10 | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.986 | BOX keyword restricts simulation to only the top active layer (K=1), but the engineer's brief specifies a 3-layer reservoir with the water i |
| val_20155_c11_prod_bhp_above_initial | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.994 | The BOX keyword restricts the simulation to a single vertical layer (Z1=Z2=1), but the reservoir model has 3 layers and wells completed acro |
| val_20167_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | no | yes | 1.000 | Producer completed above the oil-water contact produces zero oil and water (FOPR=FWCT=0 throughout 1800 days) despite active wellbore pressu |
| val_20179_c11_prod_bhp_x10 | c11 | well_controls | grid_and_wells | faulty | no | no | - | The producer at corner (12,9) is completed in all layers (1*) per WELSPECS, but the engineer's brief requires it completed only above the oi |
| val_20191_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 0.964 | The SOLUTION EQUIL keyword sets the pressure reference and OWC depth inconsistently with the discovery-well log OWC at 1,627.0 m and the nor |
| val_20203_c11_prod_bhp_x10 | c11 | well_controls | deck_structure | faulty | no | yes | 0.986 | WCONPROD specifies a 3‑layer production rate, but the producer is completed only in layers 1–2 (per COMPDAT), causing no oil to be produced. |
| val_20215_c11_prod_bhp_above_initial | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.991 | BOX card limits simulation to layer 1 only, contradicting the 5-layer reservoir, well completions (injector in all layers, producer above OW |
| val_20227_c11_prod_bhp_x10 | c11 | well_controls | permeability_scale | faulty | no | no | - | Vertical permeability is set to 0.1×horizontal via MULTIPLY, but the initial PERMZ was copied from PERMX without accounting for the layered  |
| val_20239_c11_prod_bhp_above_initial | c11 | well_controls | relperm_endpoint | faulty | no | no | - | The deck defines water relative permeability (SWOF) but lacks an oil relative permeability curve (SROF/KRO), causing the model to produce ze |
| val_20251_c11_prod_bhp_above_initial | c11 | well_controls | None | None | no | yes | 1.006 | Extra data: line 1 column 447 (char 446) |
| val_20263_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | no | yes | 0.988 | The SOLUTION EQUIL keyword contains an incorrect reference pressure depth (2452.7 m) that conflicts with the normally pressured gradient and |
| val_20275_c11_prod_bhp_x10 | c11 | well_controls | relperm_endpoint | faulty | no | no | - | The SWOF relative permeability endpoint data do not correctly represent the connate water saturation, residual oil saturation, and water rel |
| val_20287_c11_prod_bhp_above_initial | c11 | well_controls | None | None | no | yes | 0.989 | Extra data: line 4 column 1 (char 426) |
| val_20299_c11_prod_bhp_above_initial | c11 | well_controls | grid_and_wells | faulty | no | no | - | The producer is completed in layer 1, but the initial saturation and well control configuration combined with the empty INIT keyword cause t |
| val_20311_c11_prod_bhp_above_initial | c11 | well_controls | relperm_endpoint | faulty | no | no | - | The SWOF keyword data columns are in an incorrect order relative to the engineer's brief, causing the connate water saturation, residual oil |
| val_20323_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | no | - | The producer is completed in layers 1-3 (above the oil-water contact), but the water injection targets all 4 layers including below the OWC; |
| val_20335_c11_prod_bhp_x10 | c11 | well_controls | None | None | no | yes | 0.987 | Extra data: line 4 column 1 (char 82) |
| val_20347_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | no | - | The producer is completed in layers 1-2 (above the oil-water contact), but the water injection rate and production rate are mismatched with  |
| val_20359_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | no | no | - | The SOLUTION EQUIL keyword sets the oil-water contact at 5724.7 ft, but the initial water saturation and layer placement cause the producer  |
| val_20371_c11_prod_bhp_x10 | c11 | well_controls | relperm_endpoint | faulty | no | no | - | The SWOF relative permeability table has incorrect endpoint values: connate water saturation is correctly 0.23, but residual oil saturation  |
| val_20383_c11_prod_bhp_above_initial | c11 | well_controls | None | None | no | yes | 0.990 | no JSON object |
| val_20395_c11_prod_bhp_above_initial | c11 | well_controls | grid_and_wells | faulty | no | no | - | The producer bottomhole pressure drops to zero after day 450 and the injector after day 1170, indicating unintended well shut-in contrary to |
| val_20407_c11_prod_bhp_above_initial | c11 | well_controls | permeability_scale | faulty | no | no | - | The relative permeability endpoint interpretation is inverted: the second SWOF column (0.57 at Sw=0.77) is assigned to krw matching the brie |
| val_20419_c11_prod_bhp_x10 | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.969 | The BOX keyword limits the vertical grid to a single layer (K1=1, K2=1), conflicting with the 4-layer reservoir defined by DIMENS and DZ, pr |
| val_20431_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.994 | The deck correctly implements all specified reservoir parameters: 5 layers with gross thickness ~30 m, porosity 0.20–0.24, horizontal permea |
| val_20443_c11_prod_bhp_above_initial | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.989 | The BOX card restricts the simulation to one vertical layer, but the engineer intended five layers with a gross thickness of about 84 ft. |
| val_20455_c11_prod_bhp_x10 | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.986 | BOX keyword restricts simulation to only the first vertical layer (Z=1-1), but the reservoir has 5 layers and wells are completed across mul |
| val_20467_c11_prod_bhp_x10 | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.948 | The BOX keyword restricts the active grid to only the first vertical layer (K=1), but the reservoir has 5 layers (gross thickness ~92 ft, DZ |
| val_20479_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | no | no | - | The EQUIL pressure base point (2296.2 m) and oil-water contact depth (2301.5 m) are inconsistent with the reservoir top at 2288 m and the br |
| val_20491_c11_prod_bhp_above_initial | c11 | well_controls | None | None | no | yes | 0.987 | Expecting ',' delimiter: line 1 column 403 (char 402) |
| val_20503_c11_prod_bhp_x10 | c11 | well_controls | permeability_scale | faulty | no | yes | 0.973 | Vertical-to-horizontal permeability ratio is not correctly set; PERMZ is scaled by 0.2 after COPY from PERMX, but the COPY also sets PERMZ e |
| val_20515_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | no | yes | 0.973 | The producer at (11,8) is completed only in layer 1 (K=1) via COMPDAT, but the OWC lies at 5774.9 ft within layer 3; the producer must be co |
| val_20527_c11_prod_bhp_above_initial | c11 | well_controls | relperm_endpoint | faulty | no | yes | 0.990 | The SWOF relative permeability endpoints do not match the engineer's core analysis: connate water saturation 0.17, residual oil saturation 0 |
| val_20539_c11_prod_bhp_above_initial | c11 | well_controls | grid_and_wells | faulty | no | yes | 1.006 | The deck produces no oil (FOPR=0 throughout) despite a water injector and an oil-producing well above the contact, indicating the producer i |
| val_20542_c11_prod_bhp_above_initial | c11 | well_controls | None | None | no | yes | 0.997 | Expecting ',' delimiter: line 1 column 68 (char 67) |
| val_20545_c11_prod_bhp_above_initial | c11 | well_controls | relperm_endpoint | faulty | no | yes | 1.003 | The SWOF table's fourth data column is being interpreted as an additional relative permeability or parameter, causing the oil relative perme |
| val_20548_c11_prod_bhp_above_initial | c11 | well_controls | grid_and_wells | faulty | no | yes | 0.995 | The BOX keyword restricts the grid to a single layer (1 10 1 14 1 1) while the engineer's brief specifies a 3-layer reservoir; this prevents |
| val_20551_c11_prod_bhp_above_initial | c11 | well_controls | relperm_endpoint | faulty | no | no | - | The SWOF relative permeability table has its Kro and Krw columns swapped: at connate water saturation (Sw=0.25), the table assigns Krw=0.0 a |
| val_20554_c11_prod_bhp_above_initial | c11 | well_controls | grid_and_wells | faulty | no | yes | 1.001 | The GRID BOX keyword specifies only one vertical layer (k1=1, k2=1), contradicting the 5-layer reservoir model and the 630-cell property arr |
| val_20557_c11_prod_bhp_x10 | c11 | well_controls | relperm_endpoint | faulty | no | yes | 0.993 | The SWOF table's third column (Kro) drops to zero at Sw=0.77, which corresponds to residual oil saturation (Sor=0.23 with Swc=0.25), but the |
| val_20560_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | no | no | - | The deck's grid and tops produce an oil-water contact at approximately 2319.6 m, slightly deeper than the discovery-well log value of 2319.3 |
| val_20563_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | no | no | - | FOPR remains 0 throughout the 5-year simulation, indicating no oil production from the producer at (12,11) despite the injector at (1,1) and |
| val_20566_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 1.014 | The EQUIL keyword specifies an incorrect reference depth that does not match the normally pressured condition and the observed oil-water con |
| val_20060_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | yes | 0.062 | The SWOF relative-permeability table has residual oil saturation endpoints inconsistent with the brief: core analysis specifies Sor=0.16 and |
| val_20396_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | yes | 2.331 | The SWOF relative permeability table defines four data columns, but the fourth column does not represent a constant residual oil saturation  |
| val_20552_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | no | - | The SWOF keyword data does not match the engineer's core analysis endpoints: connate water saturation 0.17, residual oil saturation 0.25, an |
| val_20558_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | no | - | The SWOF relative permeability table has its Krw and Ko columns swapped: at connate water saturation (Sw=0.17), Krw should be 1 and Ko 0, bu |
| val_20564_healthy_healthy | healthy | healthy | contact_depth | faulty | no | no | - | The SOLUTION EQUIL keyword specifies a gas-oil contact depth (7171.9 ft) above the reservoir top (7336 ft), contradicting the engineer's bri |
| val_20591_healthy_healthy | healthy | healthy | None | None | no | yes | 0.000 | Extra data: line 1 column 82 (char 81) |
| val_20600_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | yes | 0.178 | The SWOF endpoint data contradicts the engineer's core analysis: connate Sw=0.20 is correct, but residual oil saturation reaches 0.33 at Sw= |
| val_20638_healthy_healthy | healthy | healthy | contact_depth | faulty | no | no | - | The EQUIL keyword under SOLUTION uses 6320.5 as a pressure value, but the brief specifies the oil-water contact depth as 6,320.5 ft; this de |
