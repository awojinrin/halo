## vllm-lightning-resft-e2@0 on test + hard

- Request settings: `{"route": "vllm", "model": "lightning-resft-e2", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"enable_thinking": true}, "thinking_token_budget": 16384, "run_seed": 0}`
- Answered: 160/160 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| test | 46/96 | 18/24 | 51/96 | 3 | 11 | 303334/1840308 |
| hard | 9/32 | 7/8 | 5/32 | 2 | 5 | 105495/687104 |

| split | group | valid | class right |
|---|---|---|---|
| test | c1 | 8/12 | 9/12 |
| test | c2 | 4/12 | 3/12 |
| test | c3 | 3/12 | 6/12 |
| test | c4 | 10/12 | 10/12 |
| test | c5 | 9/12 | 9/12 |
| test | c6 | 8/12 | 8/12 |
| test | c7 | 0/12 | 1/12 |
| test | c8 | 4/12 | 5/12 |
| test | healthy | 6/24 | 7/24 |
| hard | healthy | 1/8 | 1/8 |
| hard | krw_endpoint | 2/8 | 0/8 |
| hard | owc_layer | 1/8 | 0/8 |
| hard | two_fault | 4/8 | 5/8 |
| hard | unit_slip | 2/8 | 0/8 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| test_30000_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | no | - | oil and water relative permeability curves swapped in SWOF table |
| test_30001_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30002_c2_completion_outside | c2 | grid_and_wells | grid_and_wells | faulty | no | yes | 0.914 | Producer completion I index exceeds grid dimension NX=8 (value 9 instead of 8) |
| test_30004_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | RUNSPEC declares METRIC while data are in FIELD units (feet, psia, lbm/gal). |
| test_30005_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: values 1000x too high, a decimal slip |
| test_30006_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil density exceeds water density, contradicting the brief's 36 API oil |
| test_30007_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.605 | No fault: the deck matches the engineer's brief. |
| test_30008_c8_owc_elevation | c8 | contact_depth | contact_depth | None | yes | yes | 0.000 | oil-water contact depth entered with incorrect sign in EQUIL, causing initial water cut of 1 |
| test_30009_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 0.002 | oil-water contact entered as 1939.0 m instead of 1,929 m (top) and 1,942.8 m (contact) swapped |
| test_30010_c1_slash | c1 | deck_structure | None | None | no | no | - | Expecting ',' delimiter: line 1 column 78 (char 77) |
| test_30011_c2_dimens_mismatch | c2 | grid_and_wells | None | None | no | no | - | Expecting ',' delimiter: line 1 column 85 (char 84) |
| test_30012_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high, so the waterflood injects 1000x the brief's intended rate, driving pressure up by orders of magnitude and swa |
| test_30013_c4_unit_swap | c4 | unit_system | healthy | healthy | no | yes | 0.844 | No fault: the deck matches the engineer's brief. |
| test_30014_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability 1000x too high: PERMX values 1000x the brief's range |
| test_30015_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | Oil and water surface densities swapped; oil density 1032.8 exceeds water density 851.3, contrary to the brief's description of 35 API oil a |
| test_30016_c7_oil_visc_pas | c7 | viscosity_scale | contact_depth | faulty | no | yes | 5.014 | oil-water contact entered as an elevation (2,250.3) instead of a true vertical depth |
| test_30017_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | Oil-water contact depth in EQUIL keyword specified as negative value -5078.1 instead of positive 5078.1 ft as stated in the brief |
| test_30018_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.639 | oil and water surface densities entered in lb/ft3 instead of kg/m3 for a FIELD deck |
| test_30019_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF keyword placed in GRID section instead of PROPS |
| test_30020_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.935 | No fault: the deck matches the brief's physics. |
| test_30022_c4_unit_swap | c4 | unit_system | unit_system | None | yes | yes | 0.000 | RUNSPEC declares FIELD unit system while all values are in METRIC units (meters, bar, kg/m3). |
| test_30023_c5_perm_div1000 | c5 | permeability_scale | relperm_endpoint | faulty | no | no | - | oil and water relative permeability swapped in SWOF: oil increases with water cut while it should decrease, and water relative permeability  |
| test_30024_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30025_c7_water_visc_pas | c7 | viscosity_scale | permeability_scale | faulty | no | yes | 0.978 | porosity slightly out of range: PORO values 0.231-0.267 exceed the brief's maximum of 0.27 |
| test_30026_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | Oil-water contact depth entered with incorrect sign in EQUIL keyword |
| test_30027_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | yes | 0.008 | water relative permeability endpoint in SWOF is at the wrong saturation index: it reaches 0.53 at Sw 0.8100 instead of at the connate water  |
| test_30028_c1_section | c1 | deck_structure | deck_structure | faulty | no | no | - | SWOF (water relative permeability) keyword placed in GRID section instead of PROPS section |
| test_30029_c2_completion_outside | c2 | grid_and_wells | grid_and_wells | faulty | no | yes | 0.992 | Producer completion index I 9 exceeds maximum I 8 in NX dimension 8; should be 8 to match the brief's (8,10) and the grid DIMENS 8 10 5. |
| test_30030_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | no | yes | 1.013 | injection rate 1000x the producer's liquid rate; BHP limit too low |
| test_30031_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | RUNSPEC declares METRIC but all values are in FIELD units, so the deck is in the wrong unit system |
| test_30032_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | Permeability values in PERMX 1000 times too large, likely entered in darcies instead of millidarcies. |
| test_30033_c6_density_swap | c6 | fluid_density | deck_structure | faulty | no | no | - | ENDBOX Z limits 1 1 instead of 1 5, so only one of the five reservoir layers is active |
| test_30034_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 1.397 | No fault: the deck matches the brief. |
| test_30035_c8_owc_elevation | c8 | contact_depth | relperm_endpoint | faulty | no | no | - | oil and water relative permeability columns swapped in SWOF |
| test_30036_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30037_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword missing terminating slash |
| test_30038_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | yes | yes | 0.000 | DIMENS declares 4 layers but data and brief describe 3 layers |
| test_30039_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor (Bo) increases with pressure, which is physically backwards for dead oil |
| test_30040_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC while data are in FIELD units |
| test_30041_c5_perm_div1000 | c5 | permeability_scale | healthy | healthy | no | yes | 0.781 | No fault: the deck matches the brief |
| test_30042_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.383 | No fault: the deck matches the brief. |
| test_30043_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.409 | No fault: the deck matches the brief. |
| test_30044_c8_owc_wrong_unit | c8 | contact_depth | None | None | no | yes | 1.548 | Extra data: line 1 column 96 (char 95) |
| test_30045_healthy_healthy | healthy | healthy | None | None | no | yes | 0.000 | Expecting ',' delimiter: line 1 column 1592 (char 1591) |
| test_30046_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30047_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | yes | yes | 0.000 | grid dimensionality declared as 4 layers when the 330 PORO values and the brief's 3-layer description mean there are only 3; DIMENS should r |
| test_30048_c3_bo_increasing | c3 | convergence | deck_structure | faulty | no | no | - | oil formation volume factor (Bo) increases with pressure in PVDO, which is unphysical for dead oil; also PVDO has 3 columns per row instead  |
| test_30049_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | Unit system declared as FIELD but values are in METRIC units; brief uses m and bar |
| test_30050_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by factor of 1000 (values 1000x the brief's mD range) |
| test_30051_c6_density_swap | c6 | fluid_density | fluid_density | None | yes | yes | 0.000 | oil and water surface densities swapped; oil density 64.245 exceeds water density 51.104, unphysical for 41 API oil and formation brine |
| test_30052_c7_oil_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.466 | No fault: the deck matches the brief. |
| test_30053_c8_owc_wrong_unit | c8 | contact_depth | porosity_scale | faulty | no | yes | 8.384 | porosity entered as a fraction of 1, 1.03 times too high (0.245 vs 0.238) |
| test_30054_healthy_healthy | healthy | healthy | convergence | faulty | no | yes | 0.990 | producer's bottom-hole pressure limit too low, so it cannot reach the brief's initial pressure of about 3500 psia |
| test_30055_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | Keyword DENSTIY is a typo for DENSITY |
| test_30056_c2_dimens_mismatch | c2 | grid_and_wells | None | None | no | no | - | Expecting ',' delimiter: line 1 column 92 (char 91) |
| test_30057_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | Oil formation volume factor (Bo) increases with pressure in PVDO, which is unphysical for dead oil; also solution gas (Rs) column is non-zer |
| test_30058_c4_unit_swap | c4 | unit_system | healthy | healthy | no | yes | 0.788 | No fault: the deck matches the brief. |
| test_30059_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (PERMX 30000 to 1.2e+06 instead of 30 to 1200) |
| test_30060_c6_density_swap | c6 | fluid_density | relperm_endpoint | faulty | no | no | - | oil and water relative permeability columns swapped in SWOF, so kro increases and krw decreases with water saturation, opposite to the inten |
| test_30061_c7_water_visc_pas | c7 | viscosity_scale | contact_depth | faulty | no | yes | 1.237 | reservoir top depth 1637 in EQUIL instead of 1687 as the brief and TOPS specify |
| test_30062_c8_owc_wrong_unit | c8 | contact_depth | relperm_endpoint | faulty | no | no | - | relative permeability columns swapped: the SWOF table has kro and krw reversed |
| test_30063_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30064_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record missing terminating slash |
| test_30065_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | yes | yes | 0.000 | NZ dimension in DIMENS over-specified as 5 instead of 4, causing PORO value count mismatch |
| test_30066_c3_bo_increasing | c3 | convergence | None | None | no | no | - | Expecting ',' delimiter: line 1 column 85 (char 84) |
| test_30067_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC while all values are in FIELD units (ft/psia) |
| test_30068_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: values 1000 times the brief's mD range |
| test_30069_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped: oil entered as 1022.8 (brine density, API ~6.8) and water as 817.7 (oil density, API ~41.5) |
| test_30070_c7_oil_visc_pas | c7 | viscosity_scale | viscosity_scale | faulty | no | yes | 41.657 | oil viscosity in PVDO 10x too low (0.0019568 cP instead of ~0.019568 or similar) |
| test_30071_c8_owc_elevation | c8 | contact_depth | relperm_endpoint | faulty | no | no | - | oil and water relative permeability columns swapped in SWOF table |
| test_30072_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30073_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF keyword placed in GRID section instead of PROPS |
| test_30074_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.526 | No fault: the deck matches the brief. |
| test_30075_c3_inj_rate_x1000 | c3 | convergence | None | None | no | yes | 291.680 | Extra data: line 1 column 101 (char 100) |
| test_30076_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | Unit system declared METRIC but data are in field units (feet and psia) |
| test_30077_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability values 1000x too high, a decimal slip (millidarcies scaled up 1000x) |
| test_30078_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil density exceeds water density contrary to the 34 API oil/brine brief |
| test_30079_c7_oil_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 1.670 | No fault: the deck matches the engineer's brief. |
| test_30080_c8_owc_wrong_unit | c8 | contact_depth | healthy | None | no | yes | 0.435 | No fault: the deck matches the brief's physical parameters. |
| test_30081_healthy_healthy | healthy | healthy | convergence | faulty | no | yes | 0.998 | producer's bottom-hole pressure limit 106.9 too low, a decimal slip for 206.9 |
| test_30082_c1_section | c1 | deck_structure | deck_structure | faulty | no | no | - | SWOF keyword misplaced in GRID section instead of PROPS |
| test_30083_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | yes | yes | 0.000 | grid dimension too many: DIMENS says 4 layers where the 3-layer data and brief agree |
| test_30085_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | Unit system declared as METRIC but values are in FIELD units (ft, psia, lb/ft³) |
| test_30086_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability values 1000x too high, a decimal slip |
| test_30087_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water contrary to the brief's 30 API oil and formation brine |
| test_30088_c7_water_visc_pas | c7 | viscosity_scale | None | None | no | yes | 0.858 |  |
| test_30089_c8_owc_elevation | c8 | contact_depth | None | None | no | yes | 0.964 |  |
| test_30090_healthy_healthy | healthy | healthy | convergence | faulty | no | yes | 1.011 | producer's bottom-hole pressure limit set too low (74.7) against the brief's initial 175 bar |
| test_30091_c1_slash | c1 | deck_structure | None | None | no | no | - | Expecting ',' delimiter: line 1 column 85 (char 84) |
| test_30092_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.462 | No fault: the deck matches the brief. |
| test_30093_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | no | yes | 0.906 | injection rate 1000x too high, causing convergence failures and unphysical pressure rise |
| test_30094_c4_unit_swap | c4 | unit_system | unit_system | None | yes | yes | 0.000 | Unit system declared METRIC but values are in FIELD units (ft and psia). |
| test_30095_c5_perm_x1000 | c5 | permeability_scale | None | None | no | yes | 0.509 | Extra data: line 1 column 53 (char 52) |
| test_30096_c6_density_swap | c6 | fluid_density | None | None | no | yes | 0.381 | Extra data: line 1 column 73 (char 72) |
| test_30097_c7_water_visc_pas | c7 | viscosity_scale | contact_depth | faulty | no | yes | 1.185 | oil-water contact entered as a depth inside the reservoir rather than its top, so the producer completes below the contact |
| test_30098_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | no | yes | 0.947 | producer completed in the wrong layer (below the oil-water contact) |
| test_30099_healthy_healthy | healthy | healthy | None | None | no | yes | 0.000 |  |
| test_30100_c1_typo | c1 | deck_structure | fluid_density | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30101_c2_completion_outside | c2 | grid_and_wells | grid_and_wells | faulty | no | yes | 1.000 | Producer completed at I 14, exceeding maximum I 13; likely a typo, should be I 13. |
| test_30102_c3_inj_rate_x1000 | c3 | convergence | None | None | yes | yes | 0.000 |  |
| test_30103_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | run specification declared FIELD while the brief and all values use METRIC units |
| test_30104_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | None | yes | yes | 0.000 | permeability off by factor of 1000: PERMX values 1000x too large, should be in millidarcies |
| test_30105_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil density exceeds water density |
| test_30106_c7_oil_visc_pas | c7 | viscosity_scale | relperm_endpoint | faulty | no | no | - | oil and water relative permeability columns swapped in SWOF |
| test_30107_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered with a negative sign instead of positive |
| test_30108_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30111_c3_bo_increasing | c3 | convergence | deck_structure | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure in PVDO; for dead oil it must decrease |
| test_30117_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 0.000 | oil-water contact entered as an elevation (6375.7) instead of a depth in a FIELD deck |
| test_30126_healthy_healthy | healthy | healthy | None | None | no | yes | 0.000 | Extra data: line 1 column 50 (char 49) |
| test_30129_c3_inj_rate_x1000 | c3 | convergence | None | None | no | yes | 281.242 |  |
| test_30135_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | no | - | oil and water relative permeability columns swapped in SWOF table |
| test_30138_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | no | yes | 0.421 | injection rate 1000x too high, 10x the brief's intended balance |
| test_30144_healthy_healthy | healthy | healthy | convergence | faulty | no | yes | 0.989 | producer bottom-hole pressure limit too low, 150.2 instead of the brief's 250 bar |
| test_30146_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief's intent. |
| test_30148_healthy_healthy | healthy | healthy | deck_structure | faulty | no | yes | 0.000 | grid and wells inconsistent: BOX limits K to 1 while DIMENS declares 3 layers |
| test_30150_healthy_healthy | healthy | healthy | None | None | no | yes | 0.000 |  |
| test_30152_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30154_healthy_healthy | healthy | healthy | convergence | faulty | no | yes | 1.229 | producer bottom‑hole pressure limit 71.1 instead of 171.1, a decimal slip |
| test_30155_healthy_healthy | healthy | healthy | permeability_scale | faulty | no | yes | 0.969 | permeability in PERMX is in absolute units (mD) instead of relative (0 to 1) |
| test_30156_healthy_healthy | healthy | healthy | healthy | None | no | yes | 0.000 | No fault: deck matches brief physics |
| hard_40000_healthy_healthy | healthy | healthy | None | None | no | yes | 0.000 | Extra data: line 1 column 763 (char 762) |
| hard_40001_two_fault_perm_x1000_owc_elevation | two_fault | ['permeability_scale', 'contact_depth'] | ['permeability_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001 (millidarcies scaled up 1000x); oil-water contact depth entered with a negative sign in EQUIL |
| hard_40002_unit_slip_equil_pressure_unit | unit_slip | unit_system | ['unit_system', 'deck_structure'] | faulty | no | yes | 11.866 | pressure entered in psi in a METRIC deck, 10x too large and the wrong unit; ROCK porosity 188.0 is an impossible value, a decimal slip or mi |
| hard_40003_owc_layer_owc_layer_up | owc_layer | contact_depth | healthy | healthy | no | yes | 0.429 |  |
| hard_40004_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['deck_structure', 'relperm_endpoint'] | faulty | yes | yes | 0.001 | pressure value 196.5 entered in ROCK instead of EQUIL; water relative permeability endpoint 0.5 instead of 1.0 |
| hard_40005_healthy_healthy | healthy | healthy | ['deck_structure', 'fluid_density'] | faulty | no | no | - | ENDOBX declares NX=1 while DIMENS says 13; oil and water surface densities in DENSITY are 1000x too low, a decimal slip |
| hard_40006_two_fault_perm_div1000_oil_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | healthy | healthy | no | yes | 0.929 | No fault: the deck matches the brief. |
| hard_40007_unit_slip_inj_rate_unit | unit_slip | unit_system | ['convergence', 'deck_structure'] | faulty | yes | yes | 0.002 | injection rate not balancing production as the brief states; porosity slightly exceeds the brief's maximum |
| hard_40008_owc_layer_owc_layer_up | owc_layer | contact_depth | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.234 | oil density 809.8 corresponds to 34 API, not the brief's 43 API; injector completion in COMPDAT layer 1 only, not all layers as the brief st |
| hard_40009_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['fluid_density', 'relperm_endpoint'] | faulty | no | no | - | fluid_density: spurious 0.9 (gas density) in a no‑gas brief; relperm_endpoint: water relative permeability endpoint at Sw 1.0000 instead of  |
| hard_40010_healthy_healthy | healthy | healthy | grid_and_wells | faulty | no | yes | 0.000 | Box K range too narrow: 1 1 instead of 1 4, so the 4 layers declared in DIMENS are not all included in the active grid |
| hard_40011_two_fault_density_swap_owc_elevation | two_fault | ['fluid_density', 'contact_depth'] | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.393 | oil density too high for 29 API; oil-water contact depth in EQUIL has a negative sign error |
| hard_40012_unit_slip_inj_rate_unit | unit_slip | unit_system | ['fluid_density', 'deck_structure'] | faulty | yes | yes | 0.000 | oil density and water density values in range, but DENSITY has a spurious extra value 0.0562; injection rate 1637.9 in WCONINJE is too low t |
| hard_40013_owc_layer_owc_layer_down | owc_layer | contact_depth | ['contact_depth', 'relperm_endpoint', 'permeability_scale'] | faulty | no | no | - | oil-water contact entered as 7504.6 instead of 7,482.3 ft; relative permeability columns swapped (kro/krw); vertical permeability scaled by  |
| hard_40014_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | healthy | healthy | no | yes | 0.406 | No fault: the deck matches the brief. |
| hard_40015_healthy_healthy | healthy | healthy | ['fluid_density'] | faulty | no | yes | 0.000 | oil-water deck has an spurious gas density of 0.9 in DENSITY, a decimal slip inconsistent with the brief's no-free-gas condition |
| hard_40016_two_fault_density_swap_perm_x1000 | two_fault | ['fluid_density', 'permeability_scale'] | ['permeability_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); oil and water surface densities swapped, so oil is heavier t |
| hard_40017_unit_slip_density_unit | unit_slip | unit_system | ['grid_and_wells', 'relperm_endpoint'] | faulty | no | no | - | BOX declares a 1-layer grid while PORO has 240 cells for 3 layers; SWOF relative permeability columns swapped, so oil rel perm increases wit |
| hard_40019_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | None | None | no | yes | 0.477 | Extra data: line 1 column 63 (char 62) |
| hard_40020_healthy_healthy | healthy | healthy | ['deck_structure'] | faulty | no | yes | 0.000 | grid dimension wrong: NX 1-9, NY 1-10, but NZ 1 instead of 4 |
| hard_40021_two_fault_perm_x1000_water_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | ['permeability_scale', 'deck_structure'] | faulty | no | no | - | permeability values 1000x too high; reservoir layer count mis-specified in END BOX |
| hard_40022_unit_slip_inj_rate_unit | unit_slip | unit_system | healthy | healthy | no | yes | 0.881 | No fault: the deck matches the brief. |
| hard_40023_owc_layer_owc_layer_up | owc_layer | contact_depth | ['contact_depth', 'deck_structure'] | faulty | yes | yes | 0.000 | oil-water contact entered at the wrong depth in EQUIL; active-cell layer range in BOX limited to one layer instead of four |
| hard_40024_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | None | None | no | yes | 0.316 | no JSON object |
| hard_40025_healthy_healthy | healthy | healthy | ['deck_structure', 'convergence', 'unit_system'] | faulty | no | no | - | zone range 1..1 in a 5-layer model; injector completion abbreviated, leaving layers uncompleted; injection and production rates misaligned,  |
| hard_40026_two_fault_perm_x1000_oil_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | None | None | no | yes | 1.713 | Extra data: line 2 column 1 (char 345) |
| hard_40027_unit_slip_tops_unit | unit_slip | unit_system | ['unit_system'] | faulty | no | no | - |  reservoir top elevation entered in metres (2324.01) where the brief and the rest of the deck use feet |
| hard_40028_owc_layer_owc_layer_up | owc_layer | contact_depth | fluid_density | faulty | no | yes | 0.382 | oil and water surface densities swapped, and a ghost gas density present |
| hard_40029_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['relperm_endpoint'] | faulty | yes | yes | 0.000 | water relative permeability (krw) in SWOF scaled down by half, so the endpoint is 0.5 instead of 1.0 and the value at Sw 0.75 is 0.21 instea |
| hard_40030_healthy_healthy | healthy | healthy | grid_and_wells | faulty | no | yes | 0.000 | active grid limited to 1 Z layer while DIMENS and the brief specify 5 layers |
| hard_40031_two_fault_owc_elevation_density_swap | two_fault | ['contact_depth', 'fluid_density'] | ['fluid_density', 'contact_depth'] | faulty | yes | yes | 0.000 | Oil and water surface densities reversed; contact depth in EQUIL incorrectly signed |
| hard_40032_unit_slip_inj_rate_unit | unit_slip | unit_system | ['grid_and_wells', 'convergence', 'contact_depth'] | faulty | no | no | - | layer count in ENDOX 3x too few, injection rate 6.3x too high, pressure entered in ROCK keyword |
| hard_40033_owc_layer_owc_layer_up | owc_layer | contact_depth | healthy | healthy | no | yes | 0.550 | No fault: the deck matches the brief. |
| hard_40034_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['relperm_endpoint', 'convergence'] | faulty | no | yes | 0.991 | water relative permeability endpoint 0.5 pct low (0.52 expected from core); producer BHP limit 1976.9 does not match the brief's normal pres |
| hard_40035_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40036_two_fault_perm_x1000_owc_elevation | two_fault | ['permeability_scale', 'contact_depth'] | ['permeability_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | permeability off by a factor of 1000 (unit slip); oil-water contact entered with a negative sign |
| hard_40037_unit_slip_equil_pressure_unit | unit_slip | unit_system | ['convergence', 'unit_system'] | faulty | no | no | - | BHP limit too low in WCONPROD; EQUIL pressure 10x too high, a decimal slip |
| hard_40038_owc_layer_owc_layer_down | owc_layer | contact_depth | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.423 | oil-water contact depth not set in the deck; DENSITY has an unexplained third value (0.0562) that has no place in a no-free-gas oil-water mo |
| hard_40039_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['ratio_perm_endpoint', 'pressure_scale'] | faulty | no | no | - | water relative permeability at the residual-oil endpoint set 0.275 instead of 0.55; BHP limit 1929.0 sits under the initial pressure of abou |
| hard_40043_owc_layer_owc_layer_up | owc_layer | contact_depth | None | None | no | yes | 0.248 | no JSON object |
