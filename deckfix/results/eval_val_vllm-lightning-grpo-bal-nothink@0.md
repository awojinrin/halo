## vllm-lightning-grpo-bal-nothink@0 on val

- Request settings: `{"route": "vllm", "model": "lightning-grpo-bal", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"enable_thinking": false}, "run_seed": 0}`
- Answered: 514/514 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| val | 315/414 | 16/100 | 308/414 | 0 | 2 | 1293858/379221 |

| split | group | valid | class right |
|---|---|---|---|
| val | c1 | 35/36 | 34/36 |
| val | c10 | 30/36 | 30/36 |
| val | c11 | 10/54 | 0/54 |
| val | c12 | 34/36 | 33/36 |
| val | c13 | 33/36 | 34/36 |
| val | c3 | 25/36 | 32/36 |
| val | c4 | 27/36 | 27/36 |
| val | c5 | 33/36 | 34/36 |
| val | c6 | 31/36 | 29/36 |
| val | c8 | 29/36 | 28/36 |
| val | healthy | 84/100 | 84/100 |
| val | two_fault | 28/36 | 27/36 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| val_20000_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.543 | oil and water surface densities swapped, so oil is heavier than water |
| val_20001_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20002_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20003_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20004_c5_perm_x1000 | c5 | permeability_scale | ['thickness_scale', 'permeability_scale'] | faulty | no | yes | 0.782 | layer thicknesses in DZ 10x too small, a decimal slip; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20005_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20006_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20007_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20008_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20009_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20010_two_fault_density_swap_perm_div1000 | two_fault | ['fluid_density', 'permeability_scale'] | ['fluid_density', 'permeability_scale'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; permeability off by a factor of 0.001: darcies typed where millidarci |
| val_20011_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | yes | yes | 0.000 | producer's minimum bottom-hole pressure 10x too high, a decimal slip |
| val_20012_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20013_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20015_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20016_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20017_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20018_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20019_c10_poro_percent | c10 | porosity_scale | ['porosity_scale', 'fluid_density'] | faulty | no | yes | 0.390 | porosity 100x too large (unit slip); oil and water surface densities swapped, so oil is heavier than water |
| val_20020_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20021_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20022_two_fault_density_swap_owc_elevation | two_fault | ['fluid_density', 'contact_depth'] | contact_depth | faulty | no | yes | 0.584 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20023_c11_prod_bhp_above_initial | c11 | well_controls | ['thickness_scale', 'rock_permeability'] | faulty | no | yes | 1.004 | layer thicknesses in DZ about 1 pct too large, a decimal slip; ROCK density effectively 0.0, a darndest thing |
| val_20024_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20025_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20026_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the wrong rate unit |
| val_20027_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20028_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20029_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20030_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20031_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20032_c12_dz_x10 | c12 | thickness_scale | permeability_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20033_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares OIL but not WATER, though this is an oil-water model and the brief gives SWOF and PVTW tables |
| val_20034_two_fault_perm_x1000_poro_div10 | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20035_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | no | yes | 0.996 | producer's bottom-hole pressure limit too low, so it cannot flow |
| val_20036_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.010 | layer thicknesses in DZ 2.4 times too large, a decimal slip |
| val_20037_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20038_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20039_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20040_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darwinians to millidarcies |
| val_20041_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.488 | No fault: the deck matches the brief. |
| val_20042_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20043_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20044_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20045_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares OIL but not WATER, though the model is an oil-water waterflood and the deck contains SWOF and PVTW tables |
| val_20046_two_fault_density_swap_poro_div10 | two_fault | ['fluid_density', 'porosity_scale'] | ['fluid_density', 'porosity_scale'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; porosity 10x too low, a decimal slip |
| val_20047_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.934 | No fault: the deck matches the brief. |
| val_20048_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20049_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20050_c3_inj_rate_x1000 | c3 | convergence | healthy | healthy | no | yes | 200.894 | No fault: the deck matches the brief. |
| val_20051_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20052_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20053_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20054_c8_owc_wrong_unit | c8 | contact_depth | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.335 | oil-water contact entered in metres in a FIELD deck; oil density given in g/cm3 instead of API |
| val_20055_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20056_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20057_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20058_two_fault_poro_percent_owc_wrong_unit | two_fault | ['porosity_scale', 'contact_depth'] | ['porosity_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; oil-water contact entered in metres in a feet brief |
| val_20059_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.990 | No fault: the deck matches the brief. |
| val_20060_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20061_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20062_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20063_c4_unit_swap | c4 | unit_system | fluid_density | faulty | no | yes | 0.761 | oil and water surface densities swapped, so oil is heavier than water |
| val_20064_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20065_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20066_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.407 | oil-water contact entered as an elevation (negative) instead of a depth; oil and water surface densities swapped, so oil is heavier than wat |
| val_20067_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20068_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20069_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20070_two_fault_dz_div10_poro_div10 | two_fault | ['thickness_scale', 'porosity_scale'] | ['porosity_scale', 'thickness_scale'] | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip; layer thicknesses in DZ 10x too small, a decimal slip |
| val_20071_c11_prod_bhp_above_initial | c11 | well_controls | thickness_scale | faulty | no | yes | 0.975 | layer thicknesses in DZ 3.3% too thick, a decimal slip |
| val_20072_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20073_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20075_c4_unit_swap | c4 | unit_system | healthy | healthy | no | yes | 0.654 | No fault: the deck matches the brief. |
| val_20076_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: millidarcies scaled up 1000x too low |
| val_20077_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20078_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20079_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20080_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20081_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20082_two_fault_perm_div1000_poro_div10 | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip; permeability off by a factor of 0.001: darke instead of mD |
| val_20083_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | yes | yes | 0.000 | producer's minimum bottom-hole pressure entered in kPa instead of bar |
| val_20084_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20085_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20086_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20087_c4_unit_swap | c4 | unit_system | healthy | healthy | no | yes | 0.794 | No fault: the deck matches the brief. |
| val_20088_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20089_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20090_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20091_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20092_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20093_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20094_two_fault_owc_wrong_unit_dz_x10 | two_fault | ['contact_depth', 'thickness_scale'] | ['thickness_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip; oil-water contact entered in metres in a FIELD deck |
| val_20095_c11_prod_bhp_above_initial | c11 | well_controls | unit_system | faulty | no | yes | 0.998 | unit system declared FIELD but values are in METRIC units |
| val_20096_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20097_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20099_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20100_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20101_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20102_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'fluid_density'] | faulty | no | yes | 1.601 | oil-water contact entered as an elevation (negative) instead of a depth; oil and water surface densities swapped, so oil is heavier than wat |
| val_20103_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20104_c12_dz_div10 | c12 | thickness_scale | unit_system | faulty | no | no | - | unit system declared METRIC but values are in FT and psi |
| val_20105_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | no | no | - | RUNSPEC declares GAS where this oil-water model has no gas phase |
| val_20106_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20107_c11_prod_bhp_x10 | c11 | well_controls | fluid_density | faulty | no | yes | 0.986 | oil and water surface densities swapped, so oil is heavier than water |
| val_20108_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20109_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20110_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20111_c4_unit_swap | c4 | unit_system | healthy | healthy | no | yes | 0.746 | No fault: the deck matches the brief. |
| val_20112_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: millidarcies scaled up 1000x (unit slip) |
| val_20113_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.699 | No fault: the deck matches the brief. |
| val_20114_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20115_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20116_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20117_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20118_two_fault_density_swap_dz_x10 | two_fault | ['fluid_density', 'thickness_scale'] | ['thickness_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20119_c11_prod_bhp_x10 | c11 | well_controls | ['contact_depth', 'pressure_units'] | faulty | no | yes | 0.996 | oil-water contact entered in feet where model expects metres; producer's bottom-hole pressure limit 10x too high because entered in hundredt |
| val_20120_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20121_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20123_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20124_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20125_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20126_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20127_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20128_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20129_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20130_two_fault_dz_div10_perm_x1000 | two_fault | ['thickness_scale', 'permeability_scale'] | ['thickness_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip; permeability off by a factor of 1000: darcies typed where millidarcies are meant |
| val_20131_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.961 | No fault: the deck matches the brief. |
| val_20132_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20133_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20134_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20135_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20136_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20137_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20138_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20139_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20140_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer elevations in DZ 10x too large, a decimal slip |
| val_20141_c13_gas_for_water | c13 | phase_declaration | ['fluid_density', 'phase_declaration'] | faulty | no | yes | 0.416 | oil and water surface densities swapped, so oil is heavier than water; GAS declared where WATER belongs |
| val_20142_two_fault_owc_elevation_poro_div10 | two_fault | ['contact_depth', 'porosity_scale'] | ['porosity_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip; oil-water contact entered as an elevation (negative) instead of a depth |
| val_20143_c11_prod_bhp_x10 | c11 | well_controls | fluid_density | faulty | no | yes | 0.986 | oil and water surface densities swapped, so oil is heavier than water |
| val_20144_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 0.000 | oil-water contact entered as an elevation (5,179.1) instead of a depth |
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
| val_20155_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 0.994 | oil-water contact pushed out by 0.28 layer thicknesses |
| val_20156_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20157_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20158_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20159_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | no | yes | 1.161 | run as METRIC; density values swapped, so oil is heavier than water |
| val_20160_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20161_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20162_c8_owc_wrong_unit | c8 | contact_depth | ['thickness_scale', 'contact_depth'] | faulty | no | yes | 6.977 | layer thicknesses in DZ 10x too small, a decimal slip; oil-water contact entered in feet in a METRIC deck |
| val_20163_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20164_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20165_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20166_two_fault_density_swap_poro_div10 | two_fault | ['fluid_density', 'porosity_scale'] | ['fluid_density', 'porosity_scale'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; porosity 10x too low, a decimal slip |
| val_20167_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.998 | No fault: the deck matches the brief. |
| val_20168_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.875 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20169_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20171_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20172_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20173_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20174_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20175_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 100x too high, a decimal slip |
| val_20176_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20177_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20178_two_fault_dz_x10_owc_wrong_unit | two_fault | ['thickness_scale', 'contact_depth'] | ['contact_depth', 'thickness_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck; layer thicknesses in DZ 10x too large, a decimal slip |
| val_20179_c11_prod_bhp_x10 | c11 | well_controls | convergence | faulty | yes | yes | 0.000 | producer's minimum bottom‑hole pressure limit set 10x too high, 11342 instead of 1134.2 |
| val_20180_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20181_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20183_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20184_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20185_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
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
| val_20197_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20198_c8_owc_wrong_unit | c8 | contact_depth | ['permeability_scale', 'fluid_density'] | faulty | no | yes | 0.925 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); oil and water surface densities swapped, so oil is heavier t |
| val_20199_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20200_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20201_c13_water_missing | c13 | phase_declaration | deck_structure | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20202_two_fault_owc_wrong_unit_poro_div10 | two_fault | ['contact_depth', 'porosity_scale'] | ['contact_depth', 'porosity_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck; porosity 10x too low, a decimal slip |
| val_20203_c11_prod_bhp_x10 | c11 | well_controls | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.986 | oil and water surface densities swapped, so oil is heavier than water; producer's BHP limit 10x too high, a decimal slip |
| val_20204_healthy_healthy | healthy | healthy | ['fluid_density', 'ROCK'] | faulty | no | yes | 0.550 | oil and water surface densities swapped, so oil is heavier than water; rock compressibility 100x too high |
| val_20205_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20207_c4_unit_swap | c4 | unit_system | ['unit_system', 'viscosity_scale'] | faulty | no | yes | 0.834 | unit system declared METRIC but values are in FIELD units; water viscosity 1000 times too low, a decimal slip |
| val_20208_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: millidarcies scaled down 1000x (unit slip) |
| val_20209_c6_density_swap | c6 | fluid_density | ['fluid_density', 'ROCK'] | faulty | yes | yes | 0.025 | oil and water surface densities swapped, so oil is heavier than water; rock compressibility 10x too large |
| val_20210_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20211_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | no | yes | 0.401 | porosity 10x too high, a decimal slip |
| val_20212_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20213_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20214_two_fault_density_swap_dz_x10 | two_fault | ['fluid_density', 'thickness_scale'] | ['permeability_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20215_c11_prod_bhp_above_initial | c11 | well_controls | fluid_density | faulty | no | yes | 0.991 | oil and water surface densities swapped, so oil is heavier than water |
| val_20216_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20217_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20218_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20219_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20220_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20221_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20222_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20223_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20224_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20225_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20226_two_fault_density_swap_dz_x10 | two_fault | ['fluid_density', 'thickness_scale'] | ['thickness_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20227_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.988 | No fault: the deck matches the brief. |
| val_20228_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20229_c1_slash | c1 | deck_structure | fluid_density | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20230_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20231_c4_unit_swap | c4 | unit_system | ['fluid_density', 'unit_system'] | faulty | no | yes | 1.000 | oil and water surface densities swapped, so oil is heavier than water; units (METRIC) declared FIELD |
| val_20232_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20233_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20234_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20235_c10_poro_div10 | c10 | porosity_scale | ['porosity_scale', 'fluid_density'] | faulty | no | yes | 0.737 | porosity 10x too low, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20236_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20237_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20238_two_fault_dz_div10_owc_elevation | two_fault | ['thickness_scale', 'contact_depth'] | ['thickness_scale', 'fluid_density'] | faulty | no | yes | 3.019 | layer thicknesses in DZ 10x too small, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20239_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.854 | No fault: the deck matches the brief. |
| val_20240_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20241_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20242_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20243_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20244_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20245_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20246_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.592 | oil-water contact entered as an elevation (negative) instead of a depth; oil and water surface densities swapped, so oil is heavier than wat |
| val_20247_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20248_c12_dz_x10 | c12 | thickness_scale | ['fluid_density', 'thickness_scale'] | faulty | no | yes | 0.441 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ 10x too large, a decimal slip |
| val_20249_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20250_two_fault_poro_percent_owc_wrong_unit | two_fault | ['porosity_scale', 'contact_depth'] | ['porosity_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; oil-water contact entered in feet in a METRIC deck |
| val_20251_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.006 | No fault: the deck matches the brief. |
| val_20252_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.003 | layer thicknesses in DZ 10x too thick, a decimal slip |
| val_20253_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20254_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20255_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20256_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: millidarcies scaled up 1000x (unit slip) |
| val_20257_c6_density_swap | c6 | fluid_density | ['fluid_density', 'convergence'] | faulty | yes | yes | 0.001 | oil and water surface densities swapped, so oil is heavier than water; rock compressibility 10 orders of magnitude too large |
| val_20258_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'rock_density'] | faulty | yes | yes | 0.018 | oil-water contact entered as an elevation (negative) instead of a depth; ROCK density entered with a negative sign |
| val_20259_c10_poro_percent | c10 | porosity_scale | ['fluid_density', 'porosity_scale'] | faulty | no | yes | 1.302 | oil and water surface densities swapped, so oil is heavier than water; porosity entered in percent, 100x the fraction |
| val_20260_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20261_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20262_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity 100x too large (unit slip); permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20263_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | yes | yes | 0.000 | producer's BHP limit 10x too high, a decimal slip |
| val_20264_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20265_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20267_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20268_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: millidarcies scaled up 1000x (unit slip) |
| val_20269_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20270_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20271_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20272_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20273_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20274_two_fault_owc_wrong_unit_perm_x1000 | two_fault | ['contact_depth', 'permeability_scale'] | ['unit_system', 'contact_depth', 'permeability_scale'] | faulty | no | no | - | unit system: METRIC declared but values are in feet; permeability_scale: PERMX 1,000x too high; contact_depth: EQUIL and the injection rate  |
| val_20275_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 1.009 | No fault: the deck matches the brief. |
| val_20276_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20277_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20278_c3_inj_rate_x1000 | c3 | convergence | ['thickness_scale', 'convergence'] | faulty | no | yes | 0.624 | layer thicknesses in DZ 10x too small, a decimal slip; injection rate 1000x too high, a decimal slip |
| val_20279_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20280_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: millidarcies scaled down 1000x (unit slip) |
| val_20281_c6_density_swap | c6 | fluid_density | ['fluid_density', 'contact_depth'] | faulty | no | yes | 1.009 | oil and water surface densities swapped, so oil is heavier than water; producer's bottom-hole pressure limit too low, so it can flow against |
| val_20282_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20283_c10_poro_div10 | c10 | porosity_scale | thickness_scale | faulty | no | yes | 0.198 | layer thicknesses in DZ add up to 29.5 m, 0.983 times the brief's 30 m |
| val_20284_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20285_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20286_two_fault_density_swap_owc_wrong_unit | two_fault | ['fluid_density', 'contact_depth'] | ['contact_depth', 'fluid_density'] | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck; oil and water surface densities swapped, so oil is heavier than water |
| val_20287_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.989 | No fault: the deck matches the brief. |
| val_20288_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20289_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20290_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20291_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20292_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20293_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20294_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20295_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20296_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20297_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20298_two_fault_perm_div1000_owc_wrong_unit | two_fault | ['permeability_scale', 'contact_depth'] | ['contact_depth', 'permeability_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck; permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20299_c11_prod_bhp_above_initial | c11 | well_controls | thickness_scale | faulty | no | yes | 0.990 | layer thicknesses in DZ 10x too large: 19.1 m against the brief's 19 m |
| val_20300_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.885 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20301_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20302_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20303_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20304_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | no | yes | 0.279 | permeability off by a factor of 100: millidarcies scaled up 100x (unit slip) |
| val_20305_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20306_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20307_c10_poro_percent | c10 | porosity_scale | ['porosity_scale', 'rock_density_scale'] | faulty | yes | yes | 0.020 | porosity entered in percent, 100x the fraction; rock density entered as a fraction of 1.0, 100x the correct value |
| val_20308_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20309_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | no | no | - | RUNSPEC declares a gas phase where the brief says there is no free gas |
| val_20310_two_fault_perm_div1000_poro_div10 | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip; permeability off by a factor of 0.001, a decimal slip |
| val_20311_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.994 | No fault: the deck matches the brief. |
| val_20312_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20313_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20314_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20315_c4_unit_swap | c4 | unit_system | ['unit_system', 'rock_fault'] | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units; rock compressibility entered as an elevation (3.447E-06) instead of a positive nu |
| val_20316_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20317_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.487 | No fault: the deck matches the brief. |
| val_20318_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20319_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20320_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20321_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20322_two_fault_poro_div10_density_swap | two_fault | ['porosity_scale', 'fluid_density'] | fluid_density | faulty | no | yes | 0.536 | oil and water surface densities swapped, so oil is heavier than water |
| val_20323_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | yes | yes | 0.000 | producer's minimum bottom‑hole pressure set too low (313.8 instead of 161.5) |
| val_20324_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.013 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20325_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20327_c4_unit_swap | c4 | unit_system | healthy | healthy | no | yes | 0.681 | No fault: the deck matches the brief. |
| val_20328_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20329_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20330_c8_owc_wrong_unit | c8 | contact_depth | ['contact_depth', 'viscosity_scale'] | faulty | yes | yes | 0.006 | oil-water contact entered in metres in a FIELD deck; injection rate exceeds the brief's balancing production |
| val_20331_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20332_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20333_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20334_two_fault_perm_x1000_owc_wrong_unit | two_fault | ['permeability_scale', 'contact_depth'] | ['contact_depth', 'permeability_scale', 'fluid_density'] | faulty | no | yes | 0.626 | oil-water contact entered in feet in a METRIC deck; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); oil and  |
| val_20335_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.987 | No fault: the deck matches the brief. |
| val_20336_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20337_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20338_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20339_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20340_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20341_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20342_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | no | yes | 0.639 | oil-water contact entered in metres in a FIELD deck |
| val_20343_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20344_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20345_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20346_two_fault_density_swap_poro_percent | two_fault | ['fluid_density', 'porosity_scale'] | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.684 | oil-water contact entered as a depth instead of an elevation; oil and water surface densities swapped, so oil is heavier than water |
| val_20347_c11_prod_bhp_above_initial | c11 | well_controls | fluid_density | faulty | no | yes | 0.993 | unit system declared FIELD but values are in METRIC units |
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
| val_20359_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | yes | yes | 0.000 | producer's minimum bottom-hole pressure entered in cbar instead of psia |
| val_20360_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.621 | oil and water surface densities swapped, so oil is heavier than water |
| val_20361_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20363_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20364_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20365_c6_density_swap | c6 | fluid_density | ['fluid_density', 'viscosity_scale'] | faulty | no | no | - | oil and water surface densities swapped, so oil is heavier than water; oil viscosity higher than it should be |
| val_20366_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20367_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20368_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20369_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20370_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['permeability_scale', 'porosity_scale'] | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); porosity entered in percent, 100x the fraction |
| val_20371_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.987 | No fault: the deck matches the brief. |
| val_20372_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20373_c1_typo | c1 | deck_structure | ['phase_declaration', 'deck_structure'] | faulty | no | no | - | DENSITY keyword misspelled as DENSTIY; PVDO column order swapped (FVF and Bo reversed), so oil formation volume factor decreases with pressu |
| val_20375_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20376_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20377_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20378_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20379_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20380_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20381_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20382_two_fault_perm_x1000_density_swap | two_fault | ['permeability_scale', 'fluid_density'] | ['permeability_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); oil and water surface densities swapped, so oil is heavier t |
| val_20383_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.990 | No fault: the deck matches the brief. |
| val_20384_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20385_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20386_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000 times too high and the BHP limit effectively removed |
| val_20387_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20388_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20389_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20390_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20391_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20392_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20393_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20394_two_fault_poro_percent_perm_x1000 | two_fault | ['porosity_scale', 'permeability_scale'] | permeability_scale | faulty | no | yes | 1.076 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20395_c11_prod_bhp_above_initial | c11 | well_controls | ['fluid_density', 'contact_depth'] | faulty | no | yes | 1.026 | oil and water surface densities swapped, so oil is heavier than water; producer's minimum bottom-hole pressure set too low, 3437.4 instead o |
| val_20396_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20397_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20398_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20399_c4_unit_swap | c4 | unit_system | unit_system | faulty | no | no | - | RUNSPEC declares FIELD instead of MESH |
| val_20400_c5_perm_x1000 | c5 | permeability_scale | ['thickness_scale', 'permeability_scale'] | faulty | no | yes | 1.205 | layer thicknesses in DZ 10x too small, a decimal slip; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20401_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20402_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20403_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20404_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20405_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20406_two_fault_owc_elevation_density_swap | two_fault | ['contact_depth', 'fluid_density'] | ['contact_depth', 'fluid_density'] | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth; oil and water surface densities swapped, so oil is heavier than wat |
| val_20407_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.848 | No fault: the deck matches the brief. |
| val_20408_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20409_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20411_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20412_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability 1000x too low, a decimal slip |
| val_20413_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.001 | oil and water surface densities swapped, so oil is heavier than water |
| val_20414_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20415_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20416_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20417_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20418_two_fault_perm_div1000_owc_wrong_unit | two_fault | ['permeability_scale', 'contact_depth'] | ['convergence', 'permeability_scale', 'contact_depth'] | faulty | no | yes | 0.482 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant; oil-water contact entered in feet in a METRIC deck; injec |
| val_20419_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.969 | No fault: the deck matches the brief. |
| val_20420_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20421_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20422_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20423_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20424_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20425_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20426_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20427_c10_poro_div10 | c10 | porosity_scale | None | None | no | yes | 0.150 | Expecting ',' delimiter: line 1 column 1977 (char 1976) |
| val_20428_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20429_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20430_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20431_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.994 | No fault: the deck matches the brief. |
| val_20432_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.021 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20434_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20443_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 0.989 | oil-water contact entered as an elevation (7,566.9) instead of a depth |
| val_20444_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20455_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | no | yes | 0.986 | oil-water contact entered as an elevation (2021.7) instead of a depth |
| val_20456_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20467_c11_prod_bhp_x10 | c11 | well_controls | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.949 | oil and water surface densities swapped, so oil is heavier than water; oil-water contact entered as an elevation (6314.3) instead of a depth |
| val_20468_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20479_c11_prod_bhp_x10 | c11 | well_controls | ['contact_depth', 'pressure_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a METRIC deck; producer's minimum bottom-hole pressure 10x too high, a decimal slip |
| val_20480_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20491_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.987 | No fault: the deck matches the brief. |
| val_20492_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20494_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20503_c11_prod_bhp_x10 | c11 | well_controls | unit_system | faulty | yes | yes | 0.000 | producer's minimum bottom-hole pressure entered in bar instead of psia |
| val_20504_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20506_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20515_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | yes | yes | 0.000 | producer's minimum bottom-hole pressure entered 10x too high, a decimal slip |
| val_20516_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20518_c3_inj_rate_x1000 | c3 | convergence | ['fluid_density', 'convergence'] | faulty | no | yes | 0.493 | oil and water surface densities swapped, so oil is heavier than water; injection rate 1000x too high, so the injector swamps the producer |
| val_20527_c11_prod_bhp_above_initial | c11 | well_controls | thickness_scale | faulty | no | no | - | layer thicknesses in DZ don't add up to the brief's gross thickness |
| val_20528_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20530_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20539_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 1.006 | oil-water contact entered as an elevation (m) instead of a depth |
| val_20540_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20541_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20542_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 0.997 | oil-water contact entered as an elevation (1,995.4) instead of a depth |
| val_20543_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20544_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20545_c11_prod_bhp_above_initial | c11 | well_controls | porosity_scale | faulty | no | yes | 1.003 | porosity 10 times too high, a decimal slip |
| val_20546_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20548_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | yes | yes | 0.000 | producer's bottom-hole pressure limit set too low, 263.8 instead of 119.8 bar |
| val_20549_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20550_c3_bo_increasing | c3 | convergence | convergence | faulty | no | yes | 0.059 | oil formation volume factor increases with pressure (column reversed) |
| val_20551_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 0.979 | oil-water contact entered as an elevation (5,914.0) instead of a depth |
| val_20552_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20553_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20554_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.001 | No fault: the deck matches the brief. |
| val_20555_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20557_c11_prod_bhp_x10 | c11 | well_controls | None | None | no | yes | 0.993 | Expecting ',' delimiter: line 1 column 1548 (char 1547) |
| val_20558_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20560_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.992 | No fault: the deck matches the brief. |
| val_20561_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20562_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.024 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20563_c11_prod_bhp_above_initial | c11 | well_controls | thickness_scale | faulty | no | yes | 0.880 | layers in DZ an order of magnitude too thin, an order-of-magnitude slip |
| val_20564_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20565_c3_inj_rate_x1000 | c3 | convergence | ['convergence', 'contact_depth'] | faulty | no | yes | 0.634 | injection rate 1000x too high; layer thicknesses in DZ 0.1 pct too small, a decimal slip |
| val_20566_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.014 | No fault: the deck matches the brief. |
| val_20567_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20570_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.014 | layer thicknesses in DZ add up 15.8 against the brief's 16 m |
| val_20573_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20574_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20576_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20579_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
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
| val_20612_healthy_healthy | healthy | healthy | permeability_scale | faulty | no | yes | 0.724 | permeability off by a factor of 10: millidarcies scaled up 10x (unit slip) |
| val_20613_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20614_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20615_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.215 | layer thicknesses in DZ too large by a factor of 1.034 |
| val_20616_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20617_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20618_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20619_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20620_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20621_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20622_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.665 | oil and water surface densities swapped, so oil is heavier than water |
| val_20623_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20624_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20625_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20626_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20627_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.002 | layer thicknesses in DZ add up to 95.8 ft against the brief's 96 ft, a ratio of 0.998 |
| val_20628_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20629_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20630_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20631_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20632_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.578 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20633_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20634_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20635_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20636_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20637_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20638_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20639_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20640_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
