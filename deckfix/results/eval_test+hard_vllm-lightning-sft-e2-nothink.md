## vllm-lightning-sft-e2-nothink on test + hard

- Request settings: `{"route": "vllm", "model": "lightning-sft-e2", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"enable_thinking": false}}`
- Answered: 160/160 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| test | 70/96 | 0/24 | 73/96 | 0 | 0 | 303334/31430 |
| hard | 6/32 | 0/8 | 6/32 | 0 | 0 | 105495/9567 |

| split | group | valid | class right |
|---|---|---|---|
| test | c1 | 12/12 | 12/12 |
| test | c2 | 0/12 | 3/12 |
| test | c3 | 12/12 | 12/12 |
| test | c4 | 12/12 | 12/12 |
| test | c5 | 12/12 | 12/12 |
| test | c6 | 10/12 | 10/12 |
| test | c7 | 0/12 | 0/12 |
| test | c8 | 12/12 | 12/12 |
| test | healthy | 24/24 | 24/24 |
| hard | healthy | 8/8 | 8/8 |
| hard | krw_endpoint | 0/8 | 0/8 |
| hard | owc_layer | 5/8 | 5/8 |
| hard | two_fault | 1/8 | 1/8 |
| hard | unit_slip | 0/8 | 0/8 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| test_30000_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30001_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30002_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.914 | No fault: the deck matches the brief. |
| test_30004_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30005_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30006_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30007_c7_water_visc_pas | c7 | viscosity_scale | fluid_density | faulty | no | yes | 0.609 | oil and water surface densities swapped, so oil is heavier than water |
| test_30008_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| test_30009_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30010_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| test_30011_c2_dimens_mismatch | c2 | grid_and_wells | grid_and_wells | faulty | no | no | - | PORO array has 650 values for a 780-grid deck |
| test_30012_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| test_30013_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| test_30014_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30015_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.517 | No fault: the deck matches the brief. |
| test_30016_c7_oil_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 3.138 | No fault: the deck matches the brief. |
| test_30017_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| test_30018_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30019_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| test_30020_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.935 | No fault: the deck matches the brief. |
| test_30022_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| test_30023_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| test_30024_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30025_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.978 | No fault: the deck matches the brief. |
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
| test_30038_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | no | no | - | DIMENS declares 384 cells, but the arrays are sized for 288 |
| test_30039_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| test_30040_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30041_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| test_30042_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30043_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.409 | No fault: the deck matches the brief. |
| test_30044_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| test_30045_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30046_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30047_c2_dimens_mismatch | c2 | grid_and_wells | grid_and_wells | faulty | no | no | - | permeability off by a factor of 0.8: darcies typed where millidarcies are meant |
| test_30048_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| test_30049_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| test_30050_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30051_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30052_c7_oil_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.466 | No fault: the deck matches the brief. |
| test_30053_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| test_30054_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30055_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30056_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | no | no | - | PORO array has 192 values for a 256-cell grid |
| test_30057_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| test_30058_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| test_30059_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30060_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30061_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 1.237 | No fault: the deck matches the brief. |
| test_30062_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| test_30063_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30064_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| test_30065_c2_dimens_mismatch | c2 | grid_and_wells | grid_and_wells | faulty | no | no | - | grid and wells declared dimensions that do not agree with the arrays |
| test_30066_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| test_30067_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30068_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30069_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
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
| test_30083_c2_dimens_mismatch | c2 | grid_and_wells | convergence | faulty | no | no | - | grid and cell counts do not match: 330 values for a 440-cell grid |
| test_30085_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30086_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30087_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30088_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.858 | No fault: the deck matches the brief. |
| test_30089_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| test_30090_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30091_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| test_30092_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.462 | No fault: the deck matches the brief. |
| test_30093_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| test_30094_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30095_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30096_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30097_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 1.181 | No fault: the deck matches the brief. |
| test_30098_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| test_30099_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30100_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30101_c2_completion_outside | c2 | grid_and_wells | healthy | healthy | no | yes | 0.818 | No fault: the deck matches the brief. |
| test_30102_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| test_30103_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| test_30104_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| test_30105_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 1.211 | No fault: the deck matches the brief. |
| test_30106_c7_oil_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 4.151 | No fault: the deck matches the brief. |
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
| hard_40001_two_fault_perm_x1000_owc_elevation | two_fault | ['permeability_scale', 'contact_depth'] | permeability_scale | faulty | no | yes | 1.017 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| hard_40002_unit_slip_equil_pressure_unit | unit_slip | unit_system | contact_depth | faulty | no | yes | 7.939 | oil-water contact entered in feet in a METRIC deck |
| hard_40003_owc_layer_owc_layer_up | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| hard_40004_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | healthy | healthy | no | yes | 0.310 | No fault: the deck matches the brief. |
| hard_40005_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40006_two_fault_perm_div1000_oil_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | permeability_scale | faulty | no | yes | 5.100 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| hard_40007_unit_slip_inj_rate_unit | unit_slip | unit_system | healthy | healthy | no | yes | 0.800 | No fault: the deck matches the brief. |
| hard_40008_owc_layer_owc_layer_up | owc_layer | contact_depth | healthy | healthy | no | yes | 0.250 | No fault: the deck matches the brief. |
| hard_40009_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | healthy | healthy | no | yes | 0.387 | No fault: the deck matches the brief. |
| hard_40010_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40011_two_fault_density_swap_owc_elevation | two_fault | ['fluid_density', 'contact_depth'] | contact_depth | faulty | no | yes | 0.446 | oil-water contact entered as an elevation (negative) instead of a depth |
| hard_40012_unit_slip_inj_rate_unit | unit_slip | unit_system | healthy | healthy | no | yes | 0.516 | No fault: the deck matches the brief. |
| hard_40013_owc_layer_owc_layer_down | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| hard_40014_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | healthy | healthy | no | yes | 0.406 | No fault: the deck matches the brief. |
| hard_40015_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40016_two_fault_density_swap_perm_x1000 | two_fault | ['fluid_density', 'permeability_scale'] | permeability_scale | faulty | no | yes | 0.541 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| hard_40017_unit_slip_density_unit | unit_slip | unit_system | fluid_density | faulty | no | yes | 0.819 | oil and water surface densities swapped, so oil is heavier than water |
| hard_40019_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | healthy | healthy | no | yes | 0.477 | No fault: the deck matches the brief. |
| hard_40020_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40021_two_fault_perm_x1000_water_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | permeability_scale | faulty | no | yes | 3.937 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| hard_40022_unit_slip_inj_rate_unit | unit_slip | unit_system | healthy | healthy | no | yes | 0.881 | No fault: the deck matches the brief. |
| hard_40023_owc_layer_owc_layer_up | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| hard_40024_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | fluid_density | faulty | no | yes | 0.376 | oil and water surface densities swapped, so oil is heavier than water |
| hard_40025_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40026_two_fault_perm_x1000_oil_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | permeability_scale | faulty | no | yes | 1.803 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| hard_40027_unit_slip_tops_unit | unit_slip | unit_system | healthy | healthy | no | yes | 0.964 | No fault: the deck matches the brief. |
| hard_40028_owc_layer_owc_layer_up | owc_layer | contact_depth | healthy | healthy | no | yes | 0.312 | No fault: the deck matches the brief. |
| hard_40029_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | healthy | healthy | no | yes | 0.383 | No fault: the deck matches the brief. |
| hard_40030_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40031_two_fault_owc_elevation_density_swap | two_fault | ['contact_depth', 'fluid_density'] | contact_depth | faulty | no | yes | 0.398 | oil-water contact entered as an elevation (negative) instead of a depth |
| hard_40032_unit_slip_inj_rate_unit | unit_slip | unit_system | healthy | healthy | no | yes | 0.819 | No fault: the deck matches the brief. |
| hard_40033_owc_layer_owc_layer_up | owc_layer | contact_depth | healthy | healthy | no | yes | 0.550 | No fault: the deck matches the brief. |
| hard_40034_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | healthy | healthy | no | yes | 0.385 | No fault: the deck matches the brief. |
| hard_40035_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40036_two_fault_perm_x1000_owc_elevation | two_fault | ['permeability_scale', 'contact_depth'] | ['permeability_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | permeability off by a factor of 1000 (unit slip), and the oil-water contact entered as an elevation (negative) instead of a depth |
| hard_40037_unit_slip_equil_pressure_unit | unit_slip | unit_system | convergence | faulty | no | yes | 6.347 | oil-water contact entered as an elevation (3285.11) instead of a depth |
| hard_40038_owc_layer_owc_layer_down | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| hard_40039_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | healthy | healthy | no | yes | 0.270 | No fault: the deck matches the brief. |
| hard_40043_owc_layer_owc_layer_up | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
