## vllm-lightning-resft-e1-nothink@0 on val

- Request settings: `{"route": "vllm", "model": "lightning-resft-e1", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"enable_thinking": false}, "run_seed": 0}`
- Answered: 514/514 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| val | 324/414 | 11/100 | 323/414 | 0 | 1 | 1292717/368434 |

| split | group | valid | class right |
|---|---|---|---|
| val | c1 | 36/36 | 36/36 |
| val | c10 | 35/36 | 35/36 |
| val | c11 | 0/54 | 0/54 |
| val | c12 | 35/36 | 35/36 |
| val | c13 | 34/36 | 35/36 |
| val | c3 | 31/36 | 34/36 |
| val | c4 | 35/36 | 35/36 |
| val | c5 | 36/36 | 35/36 |
| val | c6 | 23/36 | 21/36 |
| val | c8 | 32/36 | 30/36 |
| val | healthy | 89/100 | 89/100 |
| val | two_fault | 27/36 | 27/36 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| val_20000_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20001_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20002_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.025 | oil formation volume factor increases with pressure (column reversed) |
| val_20003_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20004_c5_perm_x1000 | c5 | permeability_scale | ['thickness_scale', 'permeability_scale'] | faulty | yes | yes | 0.002 | layer thicknesses in DZ not scaled to ft; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20005_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20006_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20007_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20008_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20009_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20010_two_fault_density_swap_perm_div1000 | two_fault | ['fluid_density', 'permeability_scale'] | permeability_scale | faulty | no | yes | 0.549 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20011_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.994 | No fault: the deck matches the brief. |
| val_20012_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20013_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20015_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20016_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20017_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20018_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20019_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20020_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20021_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20022_two_fault_density_swap_owc_elevation | two_fault | ['fluid_density', 'contact_depth'] | fluid_density | faulty | no | yes | 0.731 | oil and water surface densities swapped, so oil is heavier than water |
| val_20023_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.004 | No fault: the deck matches the brief. |
| val_20024_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20025_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20026_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20027_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20028_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20029_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.429 | No fault: the deck matches the brief. |
| val_20030_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20031_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20032_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20033_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20034_two_fault_perm_x1000_poro_div10 | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20035_c11_prod_bhp_above_initial | c11 | well_controls | thickness_scale | faulty | no | yes | 0.996 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20036_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.392 | oil and water surface densities swapped, so oil is heavier than water |
| val_20037_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20038_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20039_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20040_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20041_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.488 | No fault: the deck matches the brief. |
| val_20042_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20043_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20044_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20045_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20046_two_fault_density_swap_poro_div10 | two_fault | ['fluid_density', 'porosity_scale'] | porosity_scale | faulty | no | yes | 0.620 | porosity 10x too low, a decimal slip |
| val_20047_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.934 | No fault: the deck matches the brief. |
| val_20048_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20049_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20050_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20051_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20052_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20053_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20054_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20055_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20056_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20057_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20058_two_fault_poro_percent_owc_wrong_unit | two_fault | ['porosity_scale', 'contact_depth'] | ['porosity_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; oil-water contact entered in metres instead of feet |
| val_20059_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.990 | No fault: the deck matches the brief. |
| val_20060_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20061_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20062_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | no | yes | 0.393 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20063_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20064_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20065_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 1.461 | No fault: the deck matches the brief. |
| val_20066_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20067_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20068_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20069_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20070_two_fault_dz_div10_poro_div10 | two_fault | ['thickness_scale', 'porosity_scale'] | ['thickness_scale', 'porosity_scale'] | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip; porosity 10x too low, a decimal slip |
| val_20071_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.975 | No fault: the deck matches the brief. |
| val_20072_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20073_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20075_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20076_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20077_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20078_c8_owc_wrong_unit | c8 | contact_depth | ['thickness_scale', 'contact_depth'] | faulty | no | yes | 1.140 | layer thicknesses in DZ entered in metres instead of feet; oil-water contact entered in metres in a FIELD deck |
| val_20079_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20080_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20081_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20082_two_fault_perm_div1000_poro_div10 | two_fault | ['permeability_scale', 'porosity_scale'] | ['thickness_scale', 'porosity_scale'] | faulty | no | yes | 0.726 | layer thicknesses in DZ 10x too small, a decimal slip; porosity 10x too low, a decimal slip |
| val_20083_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.930 | No fault: the deck matches the brief. |
| val_20084_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20085_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20086_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20087_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20088_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20089_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.446 | No fault: the deck matches the brief. |
| val_20090_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20091_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20092_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20093_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20094_two_fault_owc_wrong_unit_dz_x10 | two_fault | ['contact_depth', 'thickness_scale'] | ['thickness_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip; oil-water contact entered in metres in a FIELD deck |
| val_20095_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.998 | No fault: the deck matches the brief. |
| val_20096_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20097_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20099_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20100_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20101_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20102_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20103_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20104_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20105_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | no | no | - | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20106_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20107_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.986 | No fault: the deck matches the brief. |
| val_20108_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.463 | oil and water surface densities swapped, so oil is heavier than water |
| val_20109_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20110_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20111_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20112_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20113_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20114_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20115_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20116_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20117_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20118_two_fault_density_swap_dz_x10 | two_fault | ['fluid_density', 'thickness_scale'] | ['fluid_density', 'thickness_scale'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ 10x too large, a decimal slip |
| val_20119_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.996 | No fault: the deck matches the brief. |
| val_20120_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.569 | oil and water surface densities swapped, so oil is heavier than water |
| val_20121_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20123_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20124_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20125_c6_density_swap | c6 | fluid_density | thickness_scale | faulty | no | yes | 1.004 | layer thicknesses in DZ 0.987 times too large, a decimal slip |
| val_20126_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20127_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20128_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20129_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20130_two_fault_dz_div10_perm_x1000 | two_fault | ['thickness_scale', 'permeability_scale'] | ['permeability_scale', 'thickness_scale'] | faulty | yes | yes | 0.000 | permeability off by a factor of up to 2400: millidarcies scaled up 1000x (unit slip); layer thicknesses in DZ 10x too small, a decimal slip |
| val_20131_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.961 | No fault: the deck matches the brief. |
| val_20132_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20133_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20134_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | no | yes | 5.803 | injection rate 1000x too high and producer's bottom-hole pressure limit too low |
| val_20135_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20136_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20137_c6_density_swap | c6 | fluid_density | ['fluid_density', 'convergence'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20138_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20139_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20140_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20141_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20142_two_fault_owc_elevation_poro_div10 | two_fault | ['contact_depth', 'porosity_scale'] | ['contact_depth', 'porosity_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth; porosity 10x too low, a decimal slip |
| val_20143_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.986 | No fault: the deck matches the brief. |
| val_20144_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20145_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20146_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20147_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20148_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20149_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20150_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20151_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20152_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20153_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20154_two_fault_density_swap_owc_elevation | two_fault | ['fluid_density', 'contact_depth'] | ['contact_depth', 'fluid_density'] | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth; oil and water surface densities swapped, so oil is heavier than wat |
| val_20155_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.994 | No fault: the deck matches the brief. |
| val_20156_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20157_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20158_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20159_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20160_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20161_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.473 | No fault: the deck matches the brief. |
| val_20162_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20163_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20164_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20165_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20166_two_fault_density_swap_poro_div10 | two_fault | ['fluid_density', 'porosity_scale'] | ['fluid_density', 'porosity_scale'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; porosity 10x too low, a decimal slip |
| val_20167_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.998 | No fault: the deck matches the brief. |
| val_20168_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20169_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20171_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20172_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20173_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20174_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20175_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20176_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20177_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20178_two_fault_dz_x10_owc_wrong_unit | two_fault | ['thickness_scale', 'contact_depth'] | contact_depth | faulty | no | yes | 2.042 | oil-water contact entered in feet in a METRIC deck |
| val_20179_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.998 | No fault: the deck matches the brief. |
| val_20180_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20181_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20183_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20184_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20185_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.701 | No fault: the deck matches the brief. |
| val_20186_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20187_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20188_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20189_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20190_two_fault_dz_div10_poro_div10 | two_fault | ['thickness_scale', 'porosity_scale'] | ['thickness_scale', 'porosity_scale'] | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip; porosity 10x too low, a decimal slip |
| val_20191_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.964 | No fault: the deck matches the brief. |
| val_20192_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20193_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20195_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20196_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20197_c6_density_swap | c6 | fluid_density | ['fluid_density', 'thickness_scale'] | faulty | no | yes | 0.373 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ add up to 18.0 m, 18.2% below the brief's 22  |
| val_20198_c8_owc_wrong_unit | c8 | contact_depth | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.525 | oil and water surface densities swapped, so oil is heavier than water; oil-water contact entered in feet in a METRIC deck |
| val_20199_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20200_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20201_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | no | no | - | RUNSPEC declares OIL and METRIC, but the brief is an oil-water waterflood and the values are METRIC |
| val_20202_two_fault_owc_wrong_unit_poro_div10 | two_fault | ['contact_depth', 'porosity_scale'] | ['thickness_scale', 'porosity_scale', 'contact_depth', 'porosities_scale'] | faulty | yes | yes | 0.029 | layer thicknesses in DZ too large by a factor of 0.983, a decimal slip |
| val_20203_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.986 | No fault: the deck matches the brief. |
| val_20204_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20205_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20207_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20208_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20209_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20210_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20211_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20212_c12_dz_x10 | c12 | thickness_scale | ['fluid_density', 'thickness_scale'] | faulty | no | yes | 0.766 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ 10x too large, a decimal slip |
| val_20213_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20214_two_fault_density_swap_dz_x10 | two_fault | ['fluid_density', 'thickness_scale'] | ['fluid_density', 'thickness_scale'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ 10x too large, a decimal slip |
| val_20215_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.991 | No fault: the deck matches the brief. |
| val_20216_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.008 | layer thicknesses in DZ 101% of the brief's total |
| val_20217_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20218_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.002 | oil formation volume factor increases with pressure (column reversed) |
| val_20219_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20220_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20221_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20222_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20223_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20224_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20225_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20226_two_fault_density_swap_dz_x10 | two_fault | ['fluid_density', 'thickness_scale'] | ['fluid_density', 'thickness_scale'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ 10x too large, a decimal slip |
| val_20227_c11_prod_bhp_x10 | c11 | well_controls | thickness_scale | faulty | no | yes | 0.988 | layer thicknesses in DZ 1.5 percent too large, a decimal slip |
| val_20228_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.017 | layer thicknesses in DZ 1.011 times too large, a decimal slip |
| val_20229_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20230_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20231_c4_unit_swap | c4 | unit_system | contact_depth | faulty | no | yes | 0.784 | oil-water contact entered as an elevation (1812.1 m) instead of a depth in a FIELD deck |
| val_20232_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20233_c6_density_swap | c6 | fluid_density | ['fluid_density', 'thickness_scale'] | faulty | yes | yes | 0.008 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ slightly too large, 1.6 % excess |
| val_20234_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20235_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20236_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20237_c13_gas_for_water | c13 | phase_declaration | unit_system | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20238_two_fault_dz_div10_owc_elevation | two_fault | ['thickness_scale', 'contact_depth'] | ['contact_depth', 'thickness_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth; layer thicknesses in DZ 10x too small, a decimal slip |
| val_20239_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.854 | No fault: the deck matches the brief. |
| val_20240_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20241_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20242_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20243_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20244_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20245_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 1.808 | No fault: the deck matches the brief. |
| val_20246_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20247_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20248_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20249_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20250_two_fault_poro_percent_owc_wrong_unit | two_fault | ['porosity_scale', 'contact_depth'] | ['porosity_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; oil-water contact entered in feet instead of metres |
| val_20251_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.006 | No fault: the deck matches the brief. |
| val_20252_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20253_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20254_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20255_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20256_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20257_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20258_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20259_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20260_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20261_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20262_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | no | yes | 0.393 | porosity entered in percent, 100x the fraction; permeability off by a factor of 785 |
| val_20263_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.988 | No fault: the deck matches the brief. |
| val_20264_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20265_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20267_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20268_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20269_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20270_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20271_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20272_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20273_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20274_two_fault_owc_wrong_unit_perm_x1000 | two_fault | ['contact_depth', 'permeability_scale'] | ['contact_depth', 'permeability_scale'] | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); oil-water contact entered in feet in a METRIC deck |
| val_20275_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 1.009 | No fault: the deck matches the brief. |
| val_20276_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20277_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20278_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20279_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20280_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20281_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20282_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20283_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20284_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20285_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20286_two_fault_density_swap_owc_wrong_unit | two_fault | ['fluid_density', 'contact_depth'] | contact_depth | faulty | no | yes | 0.778 | oil-water contact entered in metres in a FIELD deck |
| val_20287_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.989 | No fault: the deck matches the brief. |
| val_20288_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20289_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20290_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20291_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20292_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20293_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20294_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'thickness_scale'] | faulty | yes | yes | 0.016 | oil-water contact entered as an elevation (negative) instead of a depth; layer thicknesses in DZ add up to 50.5 ft against the brief's 51 ft |
| val_20295_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20296_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20297_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20298_two_fault_perm_div1000_owc_wrong_unit | two_fault | ['permeability_scale', 'contact_depth'] | ['contact_depth', 'permeability_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck; permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20299_c11_prod_bhp_above_initial | c11 | well_controls | thickness_scale | faulty | no | yes | 0.990 | layer thicknesses in DZ add up 4.8% too thick, 0.9 m too many |
| val_20300_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20301_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20302_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20303_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20304_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20305_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.531 | No fault: the deck matches the brief. |
| val_20306_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20307_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20308_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20309_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20310_two_fault_perm_div1000_poro_div10 | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip; permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20311_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.994 | No fault: the deck matches the brief. |
| val_20312_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.584 | oil and water surface densities swapped, so oil is heavier than water |
| val_20313_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20314_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20315_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20316_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20317_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20318_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20319_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20320_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20321_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20322_two_fault_poro_div10_density_swap | two_fault | ['porosity_scale', 'fluid_density'] | ['fluid_density', 'porosity_scale'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; porosity 10x too low, a decimal slip |
| val_20323_c11_prod_bhp_above_initial | c11 | well_controls | fluid_density | faulty | no | yes | 0.939 | oil and water surface densities swapped, so oil is heavier than water |
| val_20324_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20325_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20327_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20328_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20329_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20330_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20331_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20332_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20333_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20334_two_fault_perm_x1000_owc_wrong_unit | two_fault | ['permeability_scale', 'contact_depth'] | ['contact_depth', 'permeability_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20335_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.987 | No fault: the deck matches the brief. |
| val_20336_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20337_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20338_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20339_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20340_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20341_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20342_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20343_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20344_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20345_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20346_two_fault_density_swap_poro_percent | two_fault | ['fluid_density', 'porosity_scale'] | ['fluid_density', 'porosity_scale'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; porosity entered in percent, 100x the fraction |
| val_20347_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.993 | No fault: the deck matches the brief. |
| val_20348_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20349_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20351_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20352_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20353_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20354_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20355_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20356_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20357_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20358_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20359_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.999 | No fault: the deck matches the brief. |
| val_20360_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20361_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20363_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20364_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20365_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20366_c8_owc_elevation | c8 | contact_depth | ['thickness_scale', 'contact_depth'] | faulty | no | yes | 0.696 | layer thicknesses in DZ 10x too small, a decimal slip; oil-water contact entered as an elevation (negative) instead of a depth |
| val_20367_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20368_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20369_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20370_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20371_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.987 | No fault: the deck matches the brief. |
| val_20372_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20373_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20375_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20376_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20377_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.752 | No fault: the deck matches the brief. |
| val_20378_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20379_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20380_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20381_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20382_two_fault_perm_x1000_density_swap | two_fault | ['permeability_scale', 'fluid_density'] | permeability_scale | faulty | no | yes | 0.638 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20383_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.990 | No fault: the deck matches the brief. |
| val_20384_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20385_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20386_c3_inj_rate_x1000 | c3 | convergence | fluid_density | faulty | no | yes | 233.827 | oil and water surface densities swapped, so oil is heavier than water |
| val_20387_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20388_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20389_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20390_c8_owc_wrong_unit | c8 | contact_depth | ['contact_depth', 'thickness_scale'] | faulty | yes | yes | 0.037 | oil-water contact entered in feet in a METRIC deck; layer thicknesses in DZ 19 percent too large, a decimal slip |
| val_20391_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20392_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20393_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20394_two_fault_poro_percent_perm_x1000 | two_fault | ['porosity_scale', 'permeability_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20395_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.001 | No fault: the deck matches the brief. |
| val_20396_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20397_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20398_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20399_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20400_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20401_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20402_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'thickness_scale'] | faulty | no | yes | 0.060 | oil-water contact entered as an elevation (negative) instead of a depth; layer thicknesses in DZ add up to 71.2 ft, but the fourth layer is  |
| val_20403_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20404_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20405_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20406_two_fault_owc_elevation_density_swap | two_fault | ['contact_depth', 'fluid_density'] | contact_depth | faulty | no | yes | 0.496 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20407_c11_prod_bhp_above_initial | c11 | well_controls | thickness_scale | faulty | no | yes | 0.848 | layer thicknesses in DZ add up 23.6 against the brief's 24 m: 0.983 times too small |
| val_20408_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20409_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20411_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20412_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20413_c6_density_swap | c6 | fluid_density | None | None | no | yes | 0.411 | Expecting ',' delimiter: line 1 column 1666 (char 1665) |
| val_20414_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20415_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20416_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20417_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20418_two_fault_perm_div1000_owc_wrong_unit | two_fault | ['permeability_scale', 'contact_depth'] | ['contact_depth', 'permeability_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck; permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20419_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.969 | No fault: the deck matches the brief. |
| val_20420_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20421_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20422_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20423_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20424_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20425_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.493 | No fault: the deck matches the brief. |
| val_20426_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20427_c10_poro_div10 | c10 | porosity_scale | ['porosity_scale', 'thickness_scale'] | faulty | no | yes | 0.416 | porosity 10x too low, a decimal slip; layer thicknesses in DZ 3x too small, a decimal slip |
| val_20428_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20429_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20430_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20431_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.994 | No fault: the deck matches the brief. |
| val_20432_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20434_c3_inj_rate_x1000 | c3 | convergence | ['convergence', 'thickness_scale'] | faulty | yes | yes | 0.023 | injection rate 1000x too high and layer thicknesses in DZ 2.5% too large |
| val_20443_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.989 | No fault: the deck matches the brief. |
| val_20444_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20455_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.986 | No fault: the deck matches the brief. |
| val_20456_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20467_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.948 | No fault: the deck matches the brief. |
| val_20468_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20479_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.971 | No fault: the deck matches the brief. |
| val_20480_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20491_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.987 | No fault: the deck matches the brief. |
| val_20492_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20494_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20503_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.973 | No fault: the deck matches the brief. |
| val_20504_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20506_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20515_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.973 | No fault: the deck matches the brief. |
| val_20516_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20518_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20527_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.990 | No fault: the deck matches the brief. |
| val_20528_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20530_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20539_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.006 | No fault: the deck matches the brief. |
| val_20540_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20541_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20542_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.997 | No fault: the deck matches the brief. |
| val_20543_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20544_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20545_c11_prod_bhp_above_initial | c11 | well_controls | thickness_scale | faulty | no | yes | 1.003 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20546_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20548_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.995 | No fault: the deck matches the brief. |
| val_20549_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20550_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20551_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.979 | No fault: the deck matches the brief. |
| val_20552_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20553_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20554_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.001 | No fault: the deck matches the brief. |
| val_20555_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20557_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.993 | No fault: the deck matches the brief. |
| val_20558_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20560_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.992 | No fault: the deck matches the brief. |
| val_20561_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20562_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20563_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.880 | No fault: the deck matches the brief. |
| val_20564_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20565_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20566_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.014 | No fault: the deck matches the brief. |
| val_20567_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20570_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 1.047 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20573_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20574_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20576_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20579_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.006 | layer thicknesses in DZ 10 percent too large, a decimal slip |
| val_20582_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20583_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20585_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20588_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20589_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20591_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20594_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20597_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20600_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20603_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20605_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20607_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20609_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20611_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20612_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20613_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20614_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20615_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20616_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 1.234 | oil and water surface densities swapped, so oil is heavier than water |
| val_20617_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.072 | layer thicknesses in DZ add up to 22.5 m, 2.5 times the brief's 22 m |
| val_20618_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20619_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20620_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20621_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20622_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20623_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20624_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20625_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20626_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20627_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20628_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20629_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20630_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20631_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20632_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20633_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20634_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20635_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.411 | oil and water surface densities swapped, so oil is heavier than water |
| val_20636_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20637_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20638_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20639_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20640_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
