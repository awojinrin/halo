## vllm-lightning-resft-e2-nothink@1 on test + hard

- Request settings: `{"route": "vllm", "model": "lightning-resft-e2", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"enable_thinking": false}, "run_seed": 1}`
- Answered: 160/160 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| test | 67/96 | 2/24 | 67/96 | 0 | 0 | 303334/86751 |
| hard | 10/32 | 0/8 | 7/32 | 0 | 0 | 105495/32944 |

| split | group | valid | class right |
|---|---|---|---|
| test | c1 | 12/12 | 12/12 |
| test | c2 | 0/12 | 1/12 |
| test | c3 | 11/12 | 11/12 |
| test | c4 | 11/12 | 11/12 |
| test | c5 | 12/12 | 12/12 |
| test | c6 | 9/12 | 8/12 |
| test | c7 | 0/12 | 0/12 |
| test | c8 | 12/12 | 12/12 |
| test | healthy | 22/24 | 22/24 |
| hard | healthy | 8/8 | 8/8 |
| hard | krw_endpoint | 1/8 | 0/8 |
| hard | owc_layer | 4/8 | 0/8 |
| hard | two_fault | 5/8 | 7/8 |
| hard | unit_slip | 0/8 | 0/8 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| test_30000_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.600 | oil and water surface densities swapped, so oil is lighter than water |
| test_30001_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30002_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.914 | No fault: the deck matches the brief. |
| test_30004_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30005_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30006_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30007_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.605 | No fault: the deck matches the brief. |
| test_30008_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| test_30009_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30010_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| test_30011_c2_dimens_mismatch | c2 | grid_and_wells | thickness_scale | faulty | no | no | - | layer thicknesses in DZ 10x too small, a decimal slip |
| test_30012_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| test_30013_c4_unit_swap | c4 | unit_system | healthy | healthy | no | yes | 0.844 | No fault: the deck matches the brief. |
| test_30014_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30015_c6_density_swap | c6 | fluid_density | ['fluid_density', 'thickness_scale'] | faulty | yes | yes | 0.021 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ add up to 21.5 against the brief's 22 m |
| test_30016_c7_oil_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 3.138 | No fault: the deck matches the brief. |
| test_30017_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| test_30018_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30019_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.015 | SWOF table placed in the GRID section instead of PROPS |
| test_30020_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.935 | No fault: the deck matches the brief. |
| test_30022_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | RUNSPEC declares FIELD instead of METRIC |
| test_30023_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: millidarcies scaled down 1000x (unit slip) |
| test_30024_c6_density_swap | c6 | fluid_density | ['fluid_density', 'unit_system'] | faulty | no | yes | 0.864 | oil and water surface densities swapped, so oil is heavier than water; units declared METRIC but values are in FIELD units |
| test_30025_c7_water_visc_pas | c7 | viscosity_scale | unit_system | faulty | no | yes | 0.587 | unit system declared METRIC but values are in FIELD units |
| test_30026_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| test_30027_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30028_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| test_30029_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.416 | No fault: the deck matches the brief. |
| test_30030_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| test_30031_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30032_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30033_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30034_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 1.397 | No fault: the deck matches the brief. |
| test_30035_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| test_30036_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30037_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| test_30038_c2_dimens_mismatch | c2 | grid_and_wells | porosity_scale | faulty | no | no | - | porosity entered in percent, 100x the fraction |
| test_30039_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| test_30040_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30041_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| test_30042_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30043_c7_water_visc_pas | c7 | viscosity_scale | fluid_density | faulty | no | no | - | water viscosity 1000x too low, a decimal slip |
| test_30044_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| test_30045_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.768 | layer thicknesses in DZ 10x too small, a decimal slip |
| test_30046_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30047_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | no | no | - | porosity entered in percent, 100x the fraction: 0.248 should be 0.00248 |
| test_30048_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (reversed) |
| test_30049_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| test_30050_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30051_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30052_c7_oil_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.466 | No fault: the deck matches the brief. |
| test_30053_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| test_30054_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30055_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30056_c2_dimens_mismatch | c2 | grid_and_wells | ['thickness_scale', 'grid_and_wells'] | faulty | no | no | - | layer count and thickness entered incorrectly: 4 layers declared but only 3 thicknesses sum to 14 m, and the declared 4th (6.2) is a duplica |
| test_30057_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| test_30058_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| test_30059_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30060_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30061_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 1.237 | No fault: the deck matches the brief. |
| test_30062_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| test_30063_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30064_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| test_30065_c2_dimens_mismatch | c2 | grid_and_wells | grid_and_wells | faulty | no | no | - | porosity entered as a fraction of 1.00 while the deck is FIELD; layer thicknesses in DZ too short, a decimal slip |
| test_30066_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.006 | oil formation volume factor increases with pressure (column reversed) |
| test_30067_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30068_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30069_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.431 | No fault: the deck matches the brief. |
| test_30070_c7_oil_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 112.904 | No fault: the deck matches the brief. |
| test_30071_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| test_30072_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30073_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| test_30074_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.526 | No fault: the deck matches the brief. |
| test_30075_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| test_30076_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30077_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30078_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30079_c7_oil_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 1.670 | No fault: the deck matches the brief. |
| test_30080_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| test_30081_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30082_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| test_30083_c2_dimens_mismatch | c2 | grid_and_wells | porosity_scale | faulty | no | no | - | porosity entered in percent, 100x the fraction |
| test_30085_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30086_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30087_c6_density_swap | c6 | fluid_density | ['unit_system', 'fluid_density'] | faulty | no | no | - | unit system declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water |
| test_30088_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.858 | No fault: the deck matches the brief. |
| test_30089_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| test_30090_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30091_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| test_30092_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.462 | No fault: the deck matches the brief. |
| test_30093_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| test_30094_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30095_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: darpa/millidarcy confusion |
| test_30096_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30097_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 1.181 | No fault: the deck matches the brief. |
| test_30098_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| test_30099_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30100_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30101_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.818 | No fault: the deck matches the brief. |
| test_30102_c3_inj_rate_x1000 | c3 | convergence | healthy | healthy | no | yes | 344.818 | No fault: the deck matches the brief. |
| test_30103_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| test_30104_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30105_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30106_c7_oil_visc_pas | c7 | viscosity_scale | convergence | faulty | no | yes | 3.345 | producer bottom‑hole pressure capped too low, so it over‑produces |
| test_30107_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| test_30108_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30111_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| test_30117_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30126_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30129_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| test_30135_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30138_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| test_30144_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30146_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30148_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30150_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30152_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30154_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30155_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30156_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40000_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40001_two_fault_perm_x1000_owc_elevation | two_fault | ['permeability_scale', 'contact_depth'] | ['permeability_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); oil-water contact entered as an elevation (negative) instead |
| hard_40002_unit_slip_equil_pressure_unit | unit_slip | unit_system | healthy | healthy | no | yes | 14.230 | No fault: the deck matches the brief. |
| hard_40003_owc_layer_owc_layer_up | owc_layer | contact_depth | ['contact_depth', 'convergence'] | faulty | no | yes | 0.991 | oil-water contact entered as an elevation (1890.6) instead of a depth (1898.4); producer's bottom-hole pressure limit (106.0) is below the b |
| hard_40004_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['porosity_scale', 'relperm_endpoint'] | faulty | no | yes | 0.278 | porosity 10 pct too low across the board; water relative permeability endpoint re-scaled to 0.410 |
| hard_40005_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40006_two_fault_perm_div1000_oil_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | ['permeability_scale', 'viscosity_scale'] | faulty | no | no | - | permeability off by a factor of 0.001: daresay 10x too low for mD; oil viscosity 10x too low, a decimal slip |
| hard_40007_unit_slip_inj_rate_unit | unit_slip | unit_system | ['convergence', 'injection_rate'] | faulty | no | yes | 0.078 | injection rate 6.3x the brief's value, so the water overruns the producer |
| hard_40008_owc_layer_owc_layer_up | owc_layer | contact_depth | ['contact_depth', 'convergence'] | faulty | no | yes | 0.989 | oil-water contact entered as elevation instead of depth; producer's lower-back-pressure limit allows it to flow when it should be shut in |
| hard_40009_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['relperm_endpoint'] | faulty | yes | yes | 0.000 | oil-water relative permeability endpoint too low by a factor of 0.5 |
| hard_40010_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40011_two_fault_density_swap_owc_elevation | two_fault | ['fluid_density', 'contact_depth'] | ['fluid_density', 'contact_depth'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; oil-water contact entered as an elevation (negative) instead of a dep |
| hard_40012_unit_slip_inj_rate_unit | unit_slip | unit_system | healthy | healthy | no | yes | 0.516 | No fault: the deck matches the brief. |
| hard_40013_owc_layer_owc_layer_down | owc_layer | contact_depth | ['contact_depth'] | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| hard_40014_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['fluid_density', 'relperm_endpoint'] | faulty | no | yes | 1.193 | oil and water surface densities swapped, so oil is heavier than water; SW water relative permeability endpoint too low |
| hard_40015_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40016_two_fault_density_swap_perm_x1000 | two_fault | ['fluid_density', 'permeability_scale'] | ['fluid_density', 'permeability_scale'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; permeability off by a factor of 1000: millidarcies scaled up 1000x (u |
| hard_40017_unit_slip_density_unit | unit_slip | unit_system | healthy | healthy | no | yes | 0.750 | No fault: the deck matches the brief. |
| hard_40019_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['permeability_scale', 'relperm_endpoint'] | faulty | no | yes | 0.890 | permeability off by a factor of 10, a decimal slip; water relative permeability endpoint ten times too low, a decimal slip |
| hard_40020_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40021_two_fault_perm_x1000_water_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | ['permeability_scale', 'viscosity_scale'] | faulty | no | no | - | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); oil and water surface viscosities swapped |
| hard_40022_unit_slip_inj_rate_unit | unit_slip | unit_system | healthy | healthy | no | yes | 0.881 | No fault: the deck matches the brief. |
| hard_40023_owc_layer_owc_layer_up | owc_layer | contact_depth | ['contact_depth', 'thickness_scale'] | faulty | yes | yes | 0.001 | oil-water contact entered as an elevation (8172.9) instead of the logged value (8190.3); layer thicknesses in DZ 7% too large, a decimal sli |
| hard_40024_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['fluid_density', 'relperm_endpoint'] | faulty | no | yes | 0.376 | oil and water surface densities swapped, so oil is heavier than water; water relative permeability does not reach the core analysis's value  |
| hard_40025_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40026_two_fault_perm_x1000_oil_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | ['permeability_scale', 'rock_compressibility', 'fluid_density'] | faulty | no | yes | 4.057 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); rock compressibility too tight by a factor of 0.001: bulk mo |
| hard_40027_unit_slip_tops_unit | unit_slip | unit_system | ['thickness_scale', 'toplevel'] | faulty | no | no | - | layer thicknesses in DZ 100x too small, a decimal slip; reservoir top in TOPS 100x too low, a decimal slip |
| hard_40028_owc_layer_owc_layer_up | owc_layer | contact_depth | ['contact_depth'] | faulty | yes | yes | 0.000 | oil-water contact entered in EQUIL with the log's easting instead of the brief's depth |
| hard_40029_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['convergence', 'relperm_endpoint'] | faulty | no | yes | 0.247 | oil production declines as the water cut goes to 0.90611; the water relative permeability endpoint is too high, 0.5 against 0.42 in core ana |
| hard_40030_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40031_two_fault_owc_elevation_density_swap | two_fault | ['contact_depth', 'fluid_density'] | ['contact_depth', 'fluid_density'] | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth; oil and water surface densities swapped, so oil is heavier than wat |
| hard_40032_unit_slip_inj_rate_unit | unit_slip | unit_system | ['convergence', 'permeability_scale'] | faulty | no | yes | 0.283 | injection rate 3606.58 three times the producer's liquid rate; the injection pressure 321.9 is the water cut, not the brief's initial pressu |
| hard_40033_owc_layer_owc_layer_up | owc_layer | contact_depth | healthy | healthy | no | yes | 0.550 | No fault: the deck matches the brief. |
| hard_40034_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | healthy | healthy | no | yes | 0.385 | No fault: the deck matches the brief. |
| hard_40035_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40036_two_fault_perm_x1000_owc_elevation | two_fault | ['permeability_scale', 'contact_depth'] | ['permeability_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); oil-water contact entered as an elevation (negative) instead |
| hard_40037_unit_slip_equil_pressure_unit | unit_slip | unit_system | ['convergence'] | faulty | no | yes | 10.324 | producer's rate limit and BHP limit effectively shut the well |
| hard_40038_owc_layer_owc_layer_down | owc_layer | contact_depth | ['permeability_scale', 'contact_depth'] | faulty | no | yes | 0.174 | permeability off by a factor of 0.8: values 10x too high for a mD deck; oil-water contact entered as an elevation (7030.5) instead of a dept |
| hard_40039_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['convergence', 'fluid_density'] | faulty | no | yes | 2.558 | oil relative permeability endpoint 10x too high, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| hard_40043_owc_layer_owc_layer_up | owc_layer | contact_depth | ['contact_depth', 'thickness_scale'] | faulty | yes | yes | 0.006 | oil-water contact entered in feet in a METRIC deck; layer thicknesses in DZ 10x too thick, a decimal slip |
