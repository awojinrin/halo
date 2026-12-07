## vllm-lightning-grpo-nothink@0 on val

- Request settings: `{"route": "vllm", "model": "lightning-grpo", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"enable_thinking": false}, "run_seed": 0}`
- Answered: 514/514 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| val | 231/414 | 67/100 | 221/414 | 0 | 2 | 1293858/407928 |

| split | group | valid | class right |
|---|---|---|---|
| val | c1 | 31/36 | 31/36 |
| val | c10 | 16/36 | 14/36 |
| val | c11 | 6/54 | 0/54 |
| val | c12 | 22/36 | 21/36 |
| val | c13 | 29/36 | 30/36 |
| val | c3 | 14/36 | 22/36 |
| val | c4 | 19/36 | 18/36 |
| val | c5 | 24/36 | 23/36 |
| val | c6 | 27/36 | 22/36 |
| val | c8 | 19/36 | 17/36 |
| val | healthy | 33/100 | 33/100 |
| val | two_fault | 24/36 | 23/36 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| val_20000_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 0.000 | oil-water contact entered as an elevation (7,990.8 ft) instead of a depth |
| val_20001_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20002_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20003_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20004_c5_perm_x1000 | c5 | permeability_scale | ['permeability_scale', 'unit_system'] | faulty | no | yes | 0.763 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); FIELD declared but values are in METRIC units |
| val_20005_c6_density_swap | c6 | fluid_density | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.756 | unit system declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water |
| val_20006_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20007_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20008_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20009_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20010_two_fault_density_swap_perm_div1000 | two_fault | ['fluid_density', 'permeability_scale'] | ['permeability_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001 (unit slip); oil and water surface densities swapped, so oil is heavier than water |
| val_20011_c11_prod_bhp_x10 | c11 | well_controls | convergence | faulty | yes | yes | 0.000 | producer's BHP limit set 10x too high, a decimal slip |
| val_20012_healthy_healthy | healthy | healthy | ['contact_depth', 'convergence'] | faulty | no | yes | 0.640 | oil-water contact entered as an elevation (2,237.5) instead of a depth; injection rate 1594.4 times too high, 100.0 times the brief's balanc |
| val_20013_c1_section | c1 | deck_structure | fluid_density | faulty | no | no | - | oil and water surface densities swapped, so oil is heavier than water |
| val_20015_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20016_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: dares not exceed 1 mD |
| val_20017_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20018_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20019_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20020_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20021_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20022_two_fault_density_swap_owc_elevation | two_fault | ['fluid_density', 'contact_depth'] | ['fluid_density', 'contact_depth'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; oil-water contact entered as an elevation (negative) instead of a dep |
| val_20023_c11_prod_bhp_above_initial | c11 | well_controls | unit_system | faulty | no | yes | 1.005 | unit system declared FIELD but values are in METRIC units |
| val_20024_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.501 | unit system declared FIELD but values are in METRIC units |
| val_20025_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20026_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20027_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | no | yes | 1.593 | unit system declared METRIC but values are in FIELD units; oil and water surface densities swapped, so oil is heavier than water |
| val_20028_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20029_c6_density_swap | c6 | fluid_density | ['unit_system', 'fluid_density'] | faulty | yes | yes | 0.000 | unit system declared METRIC but values are those of the brief only in range; oil and water surface densities swapped, so oil is heavier than |
| val_20030_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20031_c10_poro_percent | c10 | porosity_scale | ['porosity_scale', 'fluid_density'] | faulty | no | yes | 0.992 | porosity entered in percent, 100x the fraction; oil and water surface densities swapped, so oil is heavier than water |
| val_20032_c12_dz_x10 | c12 | thickness_scale | ['unit_system', 'thickness_scale'] | faulty | no | yes | 1.802 | field values in a METRIC deck, and the layer thicknesses in DZ 10x too large |
| val_20033_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | no | no | - | RUNSPEC declares WATER where this oil-water model uses OIL |
| val_20034_two_fault_perm_x1000_poro_div10 | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip; permeability off by a factor of 1000: daries misread as millidarcies |
| val_20035_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.996 | No fault: the deck matches the brief. |
| val_20036_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20037_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20038_c3_bo_increasing | c3 | convergence | viscosity_scale | faulty | no | no | - | oil viscosity increases with pressure (column reversed) |
| val_20039_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20040_c5_perm_div1000 | c5 | permeability_scale | ['fluid_density', 'permeability_scale'] | faulty | no | yes | 0.782 | oil and water surface densities swapped, so oil is heavier than water; permeability off by a factor of 0.001: darcies typed where millidarci |
| val_20041_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20042_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.708 | oil-water contact entered as an elevation (negative) instead of a depth; oil and water surface densities swapped, so oil is heavier than wat |
| val_20043_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20044_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20045_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares only OIL, missing WATER |
| val_20046_two_fault_density_swap_poro_div10 | two_fault | ['fluid_density', 'porosity_scale'] | unit_system | faulty | no | yes | 0.698 | unit system declared FIELD but values are in METRIC units |
| val_20047_c11_prod_bhp_above_initial | c11 | well_controls | ['fluid_density', 'contact_depth', 'permeability_scale'] | faulty | no | yes | 0.548 | oil and water surface densities swapped, so oil is heavier than water; producer's BHP limit entered in psi and not converted |
| val_20048_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 1.690 | oil and water surface densities swapped, so oil is heavier than water |
| val_20049_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20050_c3_inj_rate_x1000 | c3 | convergence | ['contact_depth', 'convergence'] | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (2219.8) instead of a pressure (238.4); injector set 1000x the brief's injection rate, a ratio tha |
| val_20051_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20052_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20053_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20054_c8_owc_wrong_unit | c8 | contact_depth | ['unit_system', 'contact_depth', 'fluid_density'] | faulty | no | yes | 1.400 | unit system declared FIELD but values are in METRIC units; oil-water contact entered in feet in a FIELD deck, 10x too shallow; oil and water |
| val_20055_c10_poro_div10 | c10 | porosity_scale | ['porosity_scale', 'fluid_density'] | faulty | no | yes | 0.448 | porosity 10x too low, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20056_c12_dz_div10 | c12 | thickness_scale | ['fluid_density', 'thickness_scale'] | faulty | no | yes | 0.641 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ 10x too small, a decimal slip |
| val_20057_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20058_two_fault_poro_percent_owc_wrong_unit | two_fault | ['porosity_scale', 'contact_depth'] | ['porosity_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | porosity entered in percent, 101x the fraction; oil-water contact entered in metres in a FIELD deck |
| val_20059_c11_prod_bhp_above_initial | c11 | well_controls | unit_system | faulty | no | yes | 0.972 | unit system declared METRIC but values are in FIELD units |
| val_20060_healthy_healthy | healthy | healthy | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.721 | unit system declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water |
| val_20061_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20062_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20063_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.922 | unit system declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water |
| val_20064_c5_perm_x1000 | c5 | permeability_scale | unit_system | faulty | no | yes | 3.915 | unit system declared FIELD but values are in METRIC units |
| val_20065_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20066_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20067_c10_poro_percent | c10 | porosity_scale | ['contact_depth', 'permeability_scale', 'porosity_scale', 'unit_system'] | faulty | no | yes | 0.945 | unit system declared FIELD but values are in METRIC units; porosity 100x the brief's range; layer thicknesses in DZ slightly over 88.58 ft a |
| val_20068_c12_dz_x10 | c12 | thickness_scale | ['thickness_scale', 'unit_system'] | faulty | no | yes | 2.319 | layer thicknesses in DZ 10x too large, a decimal slip; unit system declared FIELD but values are in METRIC units |
| val_20069_c13_gas_for_water | c13 | phase_declaration | ['phase_declaration', 'fluid_density'] | faulty | no | yes | 0.668 | RUNSPEC declares GAS where this oil-water model needs WATER; oil and water surface densities are swapped, so oil is heavier than water |
| val_20070_two_fault_dz_div10_poro_div10 | two_fault | ['thickness_scale', 'porosity_scale'] | ['thickness_scale', 'porosity_scale'] | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip; porosity 10x too low, a decimal slip |
| val_20071_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | no | yes | 0.975 | producer's bottom-hole pressure limit 308.9 sits too low, so it can never flow |
| val_20072_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20073_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20075_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20076_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability 1000x too low, a decimal slip |
| val_20077_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20078_c8_owc_wrong_unit | c8 | contact_depth | ['thickness_scale', 'contact_depth'] | faulty | yes | yes | 0.004 | layer thicknesses in DZ add up to 56.8 ft against the brief's 57 ft, a ratio of 0.996; oil-water contact entered in metres in a FIELD deck |
| val_20079_c10_poro_percent | c10 | porosity_scale | ['porosity_scale', 'fluid_density'] | faulty | no | yes | 0.713 | porosity entered in percent, 100x the fraction; oil and water surface densities swapped, so oil is heavier than water |
| val_20080_c12_dz_x10 | c12 | thickness_scale | ['thickness_scale', 'porosity_scale'] | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip; porosity is the brief's values scaled up by 0.982, a decimal slip |
| val_20081_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20082_two_fault_perm_div1000_poro_div10 | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip; permeability off by a factor of 0.001: daries misread as millidarcies |
| val_20083_c11_prod_bhp_x10 | c11 | well_controls | convergence | faulty | no | yes | 0.925 | production rate higher than the brief's maximum; the producer's BHP limit is too high |
| val_20084_healthy_healthy | healthy | healthy | convergence | faulty | no | yes | 0.989 | producer limit 146.0 bars too low; runs away to 353.98 bar |
| val_20085_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20086_c3_bo_increasing | c3 | convergence | unit_system | faulty | no | no | - | unit system declared FIELD but values are in METRIC units |
| val_20087_c4_unit_swap | c4 | unit_system | ['fluid_density', 'unit_system'] | faulty | no | yes | 0.471 | oil and water surface densities swapped, so oil is heavier than water; also RUNSPEC declares FIELD while the values are METRIC |
| val_20088_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20089_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20090_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20091_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20092_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20093_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20094_two_fault_owc_wrong_unit_dz_x10 | two_fault | ['contact_depth', 'thickness_scale'] | ['unit_system', 'contact_depth', 'thickness_scale', 'pressure_scale', 'completed_depth'] | faulty | no | no | - | unit system declared FIELD but values are in METRIC units; depths and pressure entered in the wrong scale |
| val_20095_c11_prod_bhp_above_initial | c11 | well_controls | unit_system | faulty | no | yes | 0.998 | unit system declared FIELD but values are in METRIC units |
| val_20096_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.430 | unit system declared FIELD but values are in METRIC units |
| val_20097_c1_slash | c1 | deck_structure | unit_system | faulty | no | no | - | unit system declared FIELD but values are in METRIC units |
| val_20099_c4_unit_swap | c4 | unit_system | fluid_density | faulty | no | yes | 0.931 | oil and water surface densities swapped, so oil is heavier than water |
| val_20100_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20101_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20102_c8_owc_elevation | c8 | contact_depth | ['unit_system', 'contact_depth'] | faulty | no | no | - | unit system declared FIELD but values are in VERTICAL coordinates; oil-water contact entered as an elevation (negative) instead of a depth |
| val_20103_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20104_c12_dz_div10 | c12 | thickness_scale | ['thickness_scale', 'fluid_density'] | faulty | no | yes | 0.409 | layer thicknesses in DZ 10x too small, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20105_c13_gas_for_water | c13 | phase_declaration | ['phase_declaration', 'unit_system'] | faulty | no | no | - | RUNSPEC declares GAS where this oil-water model needs WATER; FIELD unit system declared but values are in FIELD units already |
| val_20106_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['permeability_scale', 'porosity_scale'] | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); porosity entered in percent, 100x the fraction |
| val_20107_c11_prod_bhp_x10 | c11 | well_controls | ['unit_system', 'contact_depth'] | faulty | no | yes | 0.986 | unit system declared FIELD but values are in METRIC units; in EQUIL the water cut contact 8097.8 is METRIC while the brief works in ft, and  |
| val_20108_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.648 | unit system declared FIELD but values are in METRIC units |
| val_20109_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20110_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20111_c4_unit_swap | c4 | unit_system | ['unit_system', 'contact_depth'] | faulty | yes | yes | 0.016 | units set to FIELD instead of METRIC; oil-water contact entered as an elevation (1787.9) instead of a depth |
| val_20112_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20113_c6_density_swap | c6 | fluid_density | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.344 | oil and water surface densities swapped, so oil is heavier than water; oil-water contact entered as an elevation (5,213.3) instead of a dept |
| val_20114_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'unit_system'] | faulty | no | no | - | oil-water contact entered as an elevation (negative) instead of a depth; units declared FIELD but values are in FIELD units, so the deck is  |
| val_20115_c10_poro_div10 | c10 | porosity_scale | ['fluid_density', 'porosity_scale'] | faulty | no | yes | 0.436 | oil and water surface densities swapped, so oil is heavier than water; porosity 10x too low, a decimal slip |
| val_20116_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20117_c13_gas_for_water | c13 | phase_declaration | ['phase_declaration', 'unit_system'] | faulty | no | yes | 1.144 | RUNSPEC declares GAS where this oil-water model needs WATER; unit system declared FIELD but values are in METRIC units |
| val_20118_two_fault_density_swap_dz_x10 | two_fault | ['fluid_density', 'thickness_scale'] | ['thickness_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20119_c11_prod_bhp_x10 | c11 | well_controls | ['phase_declaration', 'contact_depth', 'convergence'] | faulty | no | no | - | RUNSPEC declares FIELD but the values are FIELD; contact in EQUIL is the logged oil-water contact, 5,767.1 ft, as the brief says. WCONINJE i |
| val_20120_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.569 | oil and water surface densities swapped, so oil is heavier than water |
| val_20121_c1_section | c1 | deck_structure | ['phase_declaration', 'unit_system', 'thickness_scale', 'relperm_endpoint', 'rate_scale'] | faulty | no | no | - | phase_declaration: FIELD instead of METRIC; unit_system: values in METRIC units declared FIELD; thickness_scale: layer thicknesses in DZ giv |
| val_20123_c4_unit_swap | c4 | unit_system | ['unit_system', 'contact_depth'] | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units; oil-water contact entered 10x lower than its logged value, a decimal slip |
| val_20124_c5_perm_x1000 | c5 | permeability_scale | ['unit_system', 'permeability_scale'] | faulty | no | yes | 0.877 | unit system declared FIELD but values are in METRIC units; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20125_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20126_c8_owc_wrong_unit | c8 | contact_depth | ['unit_system', 'contact_depth'] | faulty | no | yes | 0.765 | unit system declared METRIC but values are in FIELD units; oil-water contact entered in feet in a METRIC deck |
| val_20127_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20128_c12_dz_div10 | c12 | thickness_scale | ['thickness_scale', 'unit_system'] | faulty | no | yes | 0.515 | layers 10x too thin, a decimal slip; unit system declared FIELD but values are in METRIC |
| val_20129_c13_gas_for_water | c13 | phase_declaration | ['phase_declaration', 'contact_depth'] | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER; oil-water contact entered as an elevation (8236.5) instead of a depth |
| val_20130_two_fault_dz_div10_perm_x1000 | two_fault | ['thickness_scale', 'permeability_scale'] | ['fluid_density', 'permeability_scale'] | faulty | no | no | - | oil density 807.2 too low for 44 API; water density 1045.6 too high; permeability off by a factor of 1000: millidarcies scaled up 1000x (uni |
| val_20131_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.961 | No fault: the deck matches the brief. |
| val_20132_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20133_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20134_c3_inj_rate_x1000 | c3 | convergence | ['convergence', 'fluid_density'] | faulty | no | yes | 50.896 | oil and water surface densities swapped, so oil is heavier than water; injection rate 1000x too high; porosity slightly scaled down; permeab |
| val_20135_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20136_c5_perm_div1000 | c5 | permeability_scale | ['fluid_density', 'permeability_scale'] | faulty | no | yes | 1.637 | oil and water surface densities swapped, so oil is heavier than water; permeability off by a factor of 0.001: darcies typed where millidarci |
| val_20137_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20138_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20139_c10_poro_percent | c10 | porosity_scale | ['thickness_scale', 'porosity_scale', 'viscosity_scale'] | faulty | no | no | - | porosity entered in percent, 100x the fraction; water viscosity %.42543; units set FIELD in a ft-psia brief |
| val_20140_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20141_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model has no free gas |
| val_20142_two_fault_owc_elevation_poro_div10 | two_fault | ['contact_depth', 'porosity_scale'] | ['contact_depth', 'porosity_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth; porosity 10x too low, a decimal slip |
| val_20143_c11_prod_bhp_x10 | c11 | well_controls | ['unit_system', 'contact_depth'] | faulty | no | no | - | unit system declared METRIC but values are in English values; producer's BHP limit 10x too high, a decimal slip |
| val_20144_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 1.354 | unit system declared FIELD but values are in METRIC units |
| val_20145_c1_typo | c1 | deck_structure | ['phase_declaration', 'unit_system'] | faulty | no | yes | 0.531 | unit system declared FIELD but values are in METRIC units; DENSTIY is a typo for DENSITY |
| val_20146_c3_inj_rate_x1000 | c3 | convergence | ['fluid_density', 'convergence'] | faulty | no | yes | 0.514 | oil and water surface densities swapped, so oil is heavier than water; injection rate 1000x too high |
| val_20147_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20148_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20149_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20150_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'unit_system'] | faulty | no | no | - | oil-water contact entered as an elevation (negative) instead of a depth; units system declared FIELD but values are in FEET and PSIA |
| val_20151_c10_poro_percent | c10 | porosity_scale | ['fluid_density', 'porosity_scale'] | faulty | no | yes | 0.823 | oil and water surface densities swapped, so oil is heavier than water; porosity 100x the stated value |
| val_20152_c12_dz_x10 | c12 | thickness_scale | ['fluid_density', 'dthickness'] | faulty | no | yes | 0.533 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ 10x the brief |
| val_20153_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20154_two_fault_density_swap_owc_elevation | two_fault | ['fluid_density', 'contact_depth'] | ['unit_system', 'contact_depth', 'fluid_density'] | faulty | no | yes | 0.903 | unit system declared FIELD but values are in METRIC units; oil-water contact entered as an elevation (negative) instead of a depth; oil and  |
| val_20155_c11_prod_bhp_above_initial | c11 | well_controls | unit_system | faulty | no | yes | 0.994 | unit system declared FIELD but values are in METRIC units |
| val_20156_healthy_healthy | healthy | healthy | ['fluid_density', 'convergence'] | faulty | no | yes | 0.655 | oil and water surface densities swapped, so oil is heavier than water; injection rate 13x what balances production |
| val_20157_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20158_c3_bo_increasing | c3 | convergence | ['convergence', 'fluid_density'] | faulty | no | yes | 0.748 | oil formation volume factor increases with pressure (column reversed); oil and water surface densities swapped |
| val_20159_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | no | yes | 1.161 | unit system declared METRIC but values are in FIELD units; oil and water surface densities swapped, so oil is lighter than water |
| val_20160_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20161_c6_density_swap | c6 | fluid_density | ['thickness_scale', 'fluid_density'] | faulty | yes | yes | 0.009 | layer thicknesses in DZ add up to 30.4 m against the brief's 30 m; oil and water surface densities swapped, so oil is heavier than water |
| val_20162_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20163_c10_poro_percent | c10 | porosity_scale | ['thickness_scale', 'porosity_scale', 'fluid_density', 'contact_depth', 'viscosity_scale', 'rpms'] | faulty | no | no | - | porosity 101x too large, entered in percent |
| val_20164_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20165_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20166_two_fault_density_swap_poro_div10 | two_fault | ['fluid_density', 'porosity_scale'] | ['unit_system', 'porosity_scale', 'fluid_density'] | faulty | no | yes | 0.697 | unit system declared FIELD but values are in METRIC units; porosity 10x too low, a decimal slip; oil and water surface densities swapped, so |
| val_20167_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 0.998 | producer completing at I 14, J 8 inside NX 14 and NY 8, but the completion code 4 is the fourth layer, below the oil-water contact in layer  |
| val_20168_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.720 | oil and water surface densities swapped, so oil is heavier than water |
| val_20169_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20171_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | no | yes | 1.029 | unit system declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water |
| val_20172_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20173_c6_density_swap | c6 | fluid_density | ['fluid_density', 'thickness_scale'] | faulty | yes | yes | 0.011 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ slightly over 26 m, 2.0 pct too much |
| val_20174_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20175_c10_poro_percent | c10 | porosity_scale | ['fluid_density', 'porosity_scale'] | faulty | no | yes | 0.393 | oil and water surface densities swapped, so oil is heavier than water; porosity entered in percent, 101 times the fraction |
| val_20176_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20177_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20178_two_fault_dz_x10_owc_wrong_unit | two_fault | ['thickness_scale', 'contact_depth'] | ['thickness_scale', 'fluid_density', 'contact_depth', 'sw_endpoint', 'density_scale'] | faulty | no | no | - | layer thicknesses in DZ 10x too large, a decimal slip; oil and water surface densities swapped, so oil is heavier than water; water relative |
| val_20179_c11_prod_bhp_x10 | c11 | well_controls | unit_system | faulty | no | yes | 0.998 | unit system declared FIELD but values are in METRIC units |
| val_20180_healthy_healthy | healthy | healthy | ['unit_system', 'fluid_density'] | faulty | no | yes | 1.180 | units declared FIELD but values are in METRIC; oil and water surface densities swapped, so oil is heavier than water |
| val_20181_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20183_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20184_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20185_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20186_c8_owc_wrong_unit | c8 | contact_depth | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.512 | oil-water contact entered in metres in a FIELD deck; oil and water surface densities swapped, so oil is heavier than water |
| val_20187_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20188_c12_dz_x10 | c12 | thickness_scale | ['thickness_scale', 'fluid_density'] | faulty | no | yes | 0.392 | layer thicknesses in DZ 10x too large, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20189_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model has no free gas, and the unit system is FIELD instead of PETROLEUM |
| val_20190_two_fault_dz_div10_poro_div10 | two_fault | ['thickness_scale', 'porosity_scale'] | ['thickness_scale', 'porosity_scale'] | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too short, a decimal slip; porosity 10x too low, a decimal slip |
| val_20191_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.964 | No fault: the deck matches the brief. |
| val_20192_healthy_healthy | healthy | healthy | phase_declaration | faulty | no | yes | 1.310 | RUNSPEC declares FIELD while the brief works in ft and psia, so the unit system is declared incorrectly |
| val_20193_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20195_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20196_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20197_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20198_c8_owc_wrong_unit | c8 | contact_depth | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.525 | oil-water contact entered in feet in a METRIC deck; oil and water surface densities swapped, so oil is heavier than water |
| val_20199_c10_poro_percent | c10 | porosity_scale | ['thickness_scale', 'unit_system'] | faulty | no | yes | 0.545 | porosity 100x too high, entered in percent; the unit system is declared FIELD but values are in METRIC units |
| val_20200_c12_dz_div10 | c12 | thickness_scale | unit_system | faulty | no | yes | 0.586 | unit system declared FIELD but values are in METRIC units |
| val_20201_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20202_two_fault_owc_wrong_unit_poro_div10 | two_fault | ['contact_depth', 'porosity_scale'] | ['porosity_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | porosity 1000x too low, a decimal slip; oil-water contact entered in feet in a METRIC deck |
| val_20203_c11_prod_bhp_x10 | c11 | well_controls | contact_depth | faulty | yes | yes | 0.000 | producer bottom-hole pressure limit 10x too high, a decimal slip |
| val_20204_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.758 | unit system declared METRIC but values are in FIELD units |
| val_20205_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20207_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.657 | unit system declared METRIC but values are in FIELD units; oil and water surface densities swapped, so oil is heavier than water |
| val_20208_c5_perm_div1000 | c5 | permeability_scale | ['permeability_scale', 'convergence'] | faulty | no | yes | 0.659 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant; injection rate 10x too high |
| val_20209_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20210_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20211_c10_poro_percent | c10 | porosity_scale | ['porosity_scale', 'fluid_density'] | faulty | no | yes | 1.779 | porosity entered in percent, 100x the fraction; oil and water surface densities swapped, so oil is heavier than water |
| val_20212_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20213_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20214_two_fault_density_swap_dz_x10 | two_fault | ['fluid_density', 'thickness_scale'] | ['thickness_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | layers in DZ 10x too thick, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20215_c11_prod_bhp_above_initial | c11 | well_controls | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.991 | oil and water surface densities swapped, so oil is heavier than water; oil-water contact entered as an elevation (6964.6) instead of a depth |
| val_20216_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20217_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20218_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20219_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20220_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20221_c6_density_swap | c6 | fluid_density | unit_system | faulty | no | yes | 0.639 | unit system declared FIELD but values are in METRIC units |
| val_20222_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20223_c10_poro_percent | c10 | porosity_scale | ['porosity_scale', 'fluid_density'] | faulty | no | yes | 0.962 | porosity entered in percent, 100x the fraction; oil and water surface densities swapped, so oil is heavier than water |
| val_20224_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20225_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20226_two_fault_density_swap_dz_x10 | two_fault | ['fluid_density', 'thickness_scale'] | ['density_scale', 'thickness_scale'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ 10x too large, a decimal slip |
| val_20227_c11_prod_bhp_x10 | c11 | well_controls | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.423 | oil and water surface densities swapped, so oil is heavier than water; the producer's minimum bottom-hole pressure limit is 10 bar too high |
| val_20228_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.398 | oil and water surface densities swapped, so oil is heavier than water |
| val_20229_c1_slash | c1 | deck_structure | unit_system | faulty | no | no | - | unit system declared FIELD but values are in METRIC units |
| val_20230_c3_inj_rate_x1000 | c3 | convergence | unit_system | faulty | no | yes | 210.651 | unit system declared FIELD but values are in METRIC units |
| val_20231_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | no | yes | 1.000 | unit system declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water |
| val_20232_c5_perm_x1000 | c5 | permeability_scale | ['permeability_scale', 'convergence'] | faulty | no | yes | 0.575 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); injection rate exceeds the producer's BHP limit |
| val_20233_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20234_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20235_c10_poro_div10 | c10 | porosity_scale | ['porosity_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip; oil-water contact entered in metres in a METRIC deck, so it is effectively 1000x too deep |
| val_20236_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20237_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20238_two_fault_dz_div10_owc_elevation | two_fault | ['thickness_scale', 'contact_depth'] | ['contact_depth', 'thickness_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth; layer thicknesses in DZ 10x too small, a decimal slip |
| val_20239_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.854 | No fault: the deck matches the brief. |
| val_20240_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20241_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20242_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20243_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | no | yes | 1.705 | unit system declared METRIC but values are in FIELD units; oil and water surface densities swapped, so oil is heavier than water |
| val_20244_c5_perm_x1000 | c5 | permeability_scale | ['permeability_scale', 'unit_system'] | faulty | no | yes | 1.091 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); units declared FIELD but values are in FIELD |
| val_20245_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20246_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.592 | oil-water contact entered as an elevation (negative) instead of a depth; oil and water surface densities swapped, so oil is heavier than wat |
| val_20247_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20248_c12_dz_x10 | c12 | thickness_scale | ['unit_system', 'thickness_scale', 'fluid_density'] | faulty | no | yes | 0.685 | unit system declared FIELD but values are in METRIC units; layer thicknesses in DZ 10x too large, a decimal slip; oil and water surface dens |
| val_20249_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | no | yes | 3.758 | RUNSPEC declares FIELD instead of WATER |
| val_20250_two_fault_poro_percent_owc_wrong_unit | two_fault | ['porosity_scale', 'contact_depth'] | ['porosity_scale', 'contact_depth', 'fluid_density'] | faulty | no | yes | 0.580 | porosity entered in percent, 100x the fraction; oil and water surface densities swapped, so oil is heavier than water; oil-water contact ent |
| val_20251_c11_prod_bhp_above_initial | c11 | well_controls | fluid_density | faulty | no | yes | 1.006 | oil and water surface densities swapped, so oil is heavier than water |
| val_20252_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 2.330 | unit system declared FIELD but values are in METRIC units |
| val_20253_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20254_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20255_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.475 | unit system declared METRIC but values are in FIELD units; oil and water surface densities swapped, so oil is heavier than water |
| val_20256_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20257_c6_density_swap | c6 | fluid_density | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.665 | units declared FIELD but values are in METRIC; oil and water surface densities swapped, so oil is heavier than water |
| val_20258_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20259_c10_poro_percent | c10 | porosity_scale | ['porosity_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | porosity 100x too high, a decimal slip; EQUIL datum pressure set to the brief's final value instead of the initial one |
| val_20260_c12_dz_x10 | c12 | thickness_scale | fluid_density | faulty | no | yes | 0.902 | oil and water surface densities swapped, so oil is heavier than water |
| val_20261_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20262_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['phase_declaration', 'porosity_scale', 'permeability_scale', 'fluid_density'] | faulty | no | yes | 0.411 | oil and water surface densities swapped, so oil floats on water; porosity 100x too large, entered in percent; permeability off by a factor o |
| val_20263_c11_prod_bhp_x10 | c11 | well_controls | ['fluid_density', 'contact_depth', 'pressure_scale'] | faulty | no | yes | 0.451 | oil and water surface densities swapped, so oil is heavier than water; producer's minimum bottom-hole pressure entered 10x too high, in cfs  |
| val_20264_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.693 | oil and water surface densities swapped, so oil is heavier than water |
| val_20265_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20267_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | yes | yes | 0.035 | unit system declared METRIC but values are in FIELD units; oil and water surface densities swapped, so oil is heavier than water |
| val_20268_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20269_c6_density_swap | c6 | fluid_density | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.400 | unit system declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water |
| val_20270_c8_owc_wrong_unit | c8 | contact_depth | ['contact_depth', 'thickness_scale'] | faulty | no | yes | 0.664 | oil-water contact entered in metres in a FIELD deck |
| val_20271_c10_poro_div10 | c10 | porosity_scale | ['porosity_scale', 'unit_system'] | faulty | no | no | - | porosity 10x too low, a decimal slip; units declared FIELD instead of US |
| val_20272_c12_dz_div10 | c12 | thickness_scale | ['unit_system', 'thickness_scale', 'density_scale', 'pressure_scale'] | faulty | no | no | - | unit system: metric values in a FIELD deck; depth entered in ft, as are the TOPS and the EQUIL contact. DZ layer thicknesses are 10x too sma |
| val_20273_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20274_two_fault_owc_wrong_unit_perm_x1000 | two_fault | ['contact_depth', 'permeability_scale'] | ['contact_depth', 'permeability_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20275_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 1.009 | No fault: the deck matches the brief. |
| val_20276_healthy_healthy | healthy | healthy | phase_declaration | faulty | no | yes | 0.667 | RUNSPEC declares FIELD, a gas phase, even though the brief is an oil-water waterflood and the deck has no gas component |
| val_20277_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20278_c3_inj_rate_x1000 | c3 | convergence | ['unit_system', 'fluid_density', 'permeability_scale', 'contact_depth', 'relperm_endpoint', 'injection_rate'] | faulty | no | yes | 0.830 | unit system declared FIELD but values are in METRIC units; porosity and permeability within range; oil and water surface densities swapped,  |
| val_20279_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | no | yes | 2.603 | units declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water |
| val_20280_c5_perm_div1000 | c5 | permeability_scale | unit_system | faulty | no | yes | 0.911 | unit system declared FIELD but values are in METRIC units |
| val_20281_c6_density_swap | c6 | fluid_density | ['contact_depth', 'fluid_density', 'unit_system'] | faulty | no | no | - | oil and water surface densities swapped, so oil is heavier than water; RUNSPEC declared FIELD instead of METRIC; EQUIL places the contact at |
| val_20282_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20283_c10_poro_div10 | c10 | porosity_scale | ['porosity_scale', 'fluid_density'] | faulty | no | yes | 0.428 | porosity 10x too low, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20284_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20285_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20286_two_fault_density_swap_owc_wrong_unit | two_fault | ['fluid_density', 'contact_depth'] | ['fluid_density', 'contact_depth'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; oil-water contact entered in metres in a FIELD deck |
| val_20287_c11_prod_bhp_above_initial | c11 | well_controls | ['contact_depth', 'unit_system', 'viscosity_scale'] | faulty | no | no | - | RUNSPEC declares FIELD instead of NAT; oil and water surface densities swapped, so oil is heavier than water; WCONPROD limits PROD's bottom- |
| val_20288_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.546 | oil and water surface densities swapped, so oil is heavier than water |
| val_20289_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20290_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20291_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.989 | unit system declared METRIC but values are in FIELD units; oil and water surface densities swapped, so oil is heavier than water |
| val_20292_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20293_c6_density_swap | c6 | fluid_density | ['fluid_density', 'contact_depth'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; oil-water contact entered as an elevation (7016.7) instead of a depth |
| val_20294_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.500 | oil-water contact entered as an elevation (negative) instead of a depth; oil and water surface densities swapped, so oil is lighter than wat |
| val_20295_c10_poro_div10 | c10 | porosity_scale | ['porosity_scale', 'fluid_density'] | faulty | no | yes | 2.390 | porosity 10x too low, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20296_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20297_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20298_two_fault_perm_div1000_owc_wrong_unit | two_fault | ['permeability_scale', 'contact_depth'] | ['contact_depth', 'permeability_scale'] | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck; permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20299_c11_prod_bhp_above_initial | c11 | well_controls | fluid_density | faulty | no | yes | 0.990 | oil and water surface densities swapped, so oil is heavier than water |
| val_20300_healthy_healthy | healthy | healthy | ['fluid_density', 'viscosity_scale'] | faulty | no | yes | 0.702 | oil and water surface densities swapped, so oil is heavier than water; oil viscosity barely decreases with pressure (dead oil should soften) |
| val_20301_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20302_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20303_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20304_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20305_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20306_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20307_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20308_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20309_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20310_two_fault_perm_div1000_poro_div10 | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'fluid_density'] | faulty | no | yes | 0.892 | porosity 10x too low, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20311_c11_prod_bhp_above_initial | c11 | well_controls | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.994 | oil and water surface densities swapped, so oil is heavier than water; oil-water contact entered as an elevation (0) instead of a depth |
| val_20312_healthy_healthy | healthy | healthy | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.701 | unit system declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water |
| val_20313_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20314_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20315_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20316_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20317_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20318_c8_owc_wrong_unit | c8 | contact_depth | ['unit_system', 'contact_depth'] | faulty | no | yes | 1.093 | unit system declared FIELD but values are in METRIC units; oil-water contact entered in metres in a FIELD deck |
| val_20319_c10_poro_percent | c10 | porosity_scale | ['porosity_scale', 'unit_system'] | faulty | no | yes | 0.797 | porosity entered in percent, 101x the fraction; unit system declared FIELD but values are in METRIC units |
| val_20320_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20321_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20322_two_fault_poro_div10_density_swap | two_fault | ['porosity_scale', 'fluid_density'] | ['porosity_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20323_c11_prod_bhp_above_initial | c11 | well_controls | ['contact_depth', 'pressure_unit'] | faulty | yes | yes | 0.001 | oil-water contact entered in feet in a METRIC deck; producer's minimum bottom-hole pressure entered in psi in a METRIC deck |
| val_20324_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20325_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20327_c4_unit_swap | c4 | unit_system | None | None | no | yes | 0.681 | Expecting ',' delimiter: line 1 column 1644 (char 1643) |
| val_20328_c5_perm_x1000 | c5 | permeability_scale | ['unit_system', 'permeability_scale'] | faulty | no | yes | 0.836 | unit system declared METRIC but values are in FIELD units; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20329_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20330_c8_owc_wrong_unit | c8 | contact_depth | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.783 | oil-water contact entered in metres in a FIELD deck; oil and water surface densities swapped, so oil is heavier than water |
| val_20331_c10_poro_div10 | c10 | porosity_scale | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.756 | unit system declared METRIC but values are in FIELD units; oil and water surface densities swapped, so oil is heavier than water |
| val_20332_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20333_c13_gas_for_water | c13 | phase_declaration | ['phase_declaration', 'fluid_density'] | faulty | no | yes | 0.460 | RUNSPEC declares GAS where this oil-water model needs WATER; oil and water surface densities are swapped, so oil is heavier than water |
| val_20334_two_fault_perm_x1000_owc_wrong_unit | two_fault | ['permeability_scale', 'contact_depth'] | ['contact_depth', 'permeability_scale', 'fluid_density'] | faulty | no | yes | 0.626 | oil-water contact entered in feet in a METRIC deck; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); oil and  |
| val_20335_c11_prod_bhp_x10 | c11 | well_controls | convergence | faulty | yes | yes | 0.000 | producer's bottom‑hole pressure limit 10x too high, being interpreted as 100 times the intended value |
| val_20336_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 1.008 | oil and water surface densities swapped, so oil is heavier than water |
| val_20337_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20338_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (unphysical for dead oil) |
| val_20339_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20340_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20341_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20342_c8_owc_wrong_unit | c8 | contact_depth | ['unit_system', 'contact_depth'] | faulty | no | yes | 0.639 | unit system declared FIELD but values are in METRIC units; EQUIL pressure and contact depth are the brief's ft and psia values scaled down |
| val_20343_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20344_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20345_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20346_two_fault_density_swap_poro_percent | two_fault | ['fluid_density', 'porosity_scale'] | ['porosity_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; oil and water surface densities swapped, so oil is heavier than water |
| val_20347_c11_prod_bhp_above_initial | c11 | well_controls | unit_system | faulty | no | yes | 0.993 | unit system declared FIELD but values are in METRIC units |
| val_20348_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 1.020 | oil and water surface densities swapped, so oil is heavier than water |
| val_20349_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20351_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density', 'contact_depth', 'porosity_scale', 'permeability_scale', 'rock_compressibility', 'sw_endpoint'] | faulty | no | yes | 1.298 | unit system declared METRIC but values are in FIELD units; oil and water surface densities swapped, so oil is heavier than water; ROCK compr |
| val_20352_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20353_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20354_c8_owc_wrong_unit | c8 | contact_depth | ['thickness_scale', 'contact_depth', 'unit_system'] | faulty | no | yes | 0.450 | layer thicknesses in DZ add up 62.3 ft against the brief's 62 ft; oil-water contact entered in metres in a FIELD deck |
| val_20355_c10_poro_percent | c10 | porosity_scale | ['contact_depth', 'fluid_density', 'porosity_scale', 'unit_system'] | faulty | no | yes | 0.811 | oil and water surface densities swapped, so oil is heavier than water; porosity 100x the brief's maximum; elevation in feet treated as metre |
| val_20356_c12_dz_x10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too large, a decimal slip |
| val_20357_c13_water_missing | c13 | phase_declaration | ['phase_declaration', 'fluid_density'] | faulty | no | yes | 0.449 | RUNSPEC does not declare the WATER phase of this oil-water model; oil and water surface densities are swapped, so oil is heavier than water |
| val_20358_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20359_c11_prod_bhp_x10 | c11 | well_controls | ['contact_depth', 'convergence'] | faulty | no | yes | 0.961 | oil-water contact entered as an elevation (5724.7) instead of a depth; producer's minimum bottom‑hole pressure 100x too high |
| val_20360_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.621 | oil and water surface densities swapped, so oil is heavier than water |
| val_20361_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20363_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20364_c5_perm_x1000 | c5 | permeability_scale | ['unit_system', 'permeability_scale'] | faulty | no | yes | 0.757 | unit system declared FIELD but values are in METRIC units; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit error) |
| val_20365_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20366_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20367_c10_poro_div10 | c10 | porosity_scale | ['porosity_scale', 'fluid_density'] | faulty | no | yes | 0.606 | porosity 10x too low, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20368_c12_dz_div10 | c12 | thickness_scale | ['thickness_scale', 'fluid_density'] | faulty | no | yes | 0.674 | layer thicknesses in DZ 10x too small, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20369_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20370_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity 100x too high, a decimal slip; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20371_c11_prod_bhp_x10 | c11 | well_controls | ['unit_system', 'fluid_density', 'viscosity_scale', 'contact_depth', 'relperm_endpoint', 'healthy'] | faulty | no | no | - | unit system declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water; oil viscos |
| val_20372_healthy_healthy | healthy | healthy | convergence | faulty | no | yes | 0.957 | injection rate too high and rising above the brief's initial pressure |
| val_20373_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20375_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20376_c5_perm_x1000 | c5 | permeability_scale | ['fluid_density', 'permeability_scale'] | faulty | no | yes | 0.720 | unit system declared FIELD but values are in METRIC units; permeability off by a factor of 1000: darning-needle scale error |
| val_20377_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20378_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'unit_system'] | faulty | no | yes | 0.733 | oil-water contact entered as an elevation (negative) instead of a depth; depth units declared FIELD but values are in METRIC |
| val_20379_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20380_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20381_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20382_two_fault_perm_x1000_density_swap | two_fault | ['permeability_scale', 'fluid_density'] | ['permeability_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); oil and water surface densities swapped, so oil is heavier t |
| val_20383_c11_prod_bhp_above_initial | c11 | well_controls | ['convergence', 'unit_system'] | faulty | no | no | - | producer's bottom-hole pressure limit too low, set below initial pressure; RUNSPEC declares METRIC while the values are in IMPERIAL units |
| val_20384_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20385_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20386_c3_inj_rate_x1000 | c3 | convergence | ['fluid_density', 'convergence'] | faulty | no | yes | 0.502 | oil and water surface densities swapped, so oil is heavier than water; injector flow 1000x too high |
| val_20387_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20388_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20389_c6_density_swap | c6 | fluid_density | ['fluid_density', 'permeability_scale'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; vertical permeability over 5x the brief's maximum |
| val_20390_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20391_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20392_c12_dz_x10 | c12 | thickness_scale | ['convergence', 'thickness_scale'] | faulty | no | yes | 0.951 | layer thicknesses in DZ 10x too large, a decimal slip; injector rate 5233.8 too high, 10x the brief's proportional value |
| val_20393_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20394_two_fault_poro_percent_perm_x1000 | two_fault | ['porosity_scale', 'permeability_scale'] | ['porosity_scale', 'fluid_density'] | faulty | no | yes | 0.642 | porosity 100x too large, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20395_c11_prod_bhp_above_initial | c11 | well_controls | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.555 | oil and water surface densities swapped, so oil is heavier than water; producer's minimum bottom-hole pressure too low, 3437.4 instead of 1, |
| val_20396_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20397_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20398_c3_inj_rate_x1000 | c3 | convergence | None | None | no | yes | 229.392 | Expecting ',' delimiter: line 1 column 2660 (char 2659) |
| val_20399_c4_unit_swap | c4 | unit_system | unit_system | faulty | no | no | - | unit system declared FIELD but values are in METRIC units |
| val_20400_c5_perm_x1000 | c5 | permeability_scale | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.001 | porosity 0.978 times too high (0.983 off), and PERMX off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20401_c6_density_swap | c6 | fluid_density | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.676 | units: RUNSPEC declares FIELD, brief works in ft and psia; oil and water surface densities swapped, so oil is heavier than water |
| val_20402_c8_owc_elevation | c8 | contact_depth | ['contact_depth', 'thickness_scale'] | faulty | yes | yes | 0.004 | oil-water contact entered as an elevation (negative) instead of a depth; layer thicknesses in DZ add up 0.2 ft too much, a decimal slip |
| val_20403_c10_poro_div10 | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity 10x too low, a decimal slip |
| val_20404_c12_dz_div10 | c12 | thickness_scale | ['permeability_scale', 'fluid_density'] | faulty | no | yes | 0.697 | layer thicknesses in DZ 10x too small, a decimal slip; oil and water surface densities swapped, so oil is heavier than water |
| val_20405_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20406_two_fault_owc_elevation_density_swap | two_fault | ['contact_depth', 'fluid_density'] | ['fluid_density', 'contact_depth'] | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; oil-water contact depth entered as an elevation (negative) instead of |
| val_20407_c11_prod_bhp_above_initial | c11 | well_controls | contact_depth | faulty | no | yes | 0.848 | oil-water contact entered as an elevation (1820.9) instead of a depth |
| val_20408_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.584 | unit system declared FIELD but values are in METRIC units |
| val_20409_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20411_c4_unit_swap | c4 | unit_system | unit_system | faulty | no | no | - | unit system declared FIELD instead of MSP |
| val_20412_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability 1000x too low, a decimal slip |
| val_20413_c6_density_swap | c6 | fluid_density | ['fluid_density', 'contact_depth'] | faulty | no | no | - | oil and water surface densities swapped, so oil is heavier than water; top of reservoir entered as a plain number, 2139, without the .1 tent |
| val_20414_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20415_c10_poro_percent | c10 | porosity_scale | porosity_scale | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction |
| val_20416_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20417_c13_gas_for_water | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC declares GAS where this oil-water model needs WATER |
| val_20418_two_fault_perm_div1000_owc_wrong_unit | two_fault | ['permeability_scale', 'contact_depth'] | ['thickness_scale', 'permeability_scale', 'contact_depth'] | faulty | no | yes | 0.713 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant; layer thicknesses in feet in a METRIC deck; oil-water con |
| val_20419_c11_prod_bhp_x10 | c11 | well_controls | ['fluid_density', 'rock_compressibility', 'permeability_scale', 'thickness_scale', 'convergence_rate'] | faulty | no | yes | 0.970 | oil and water surface densities swapped, so oil is heavier than water; rock compressibility entered with a negative sign; permeability off b |
| val_20420_healthy_healthy | healthy | healthy | ['fluid_density', 'viscosity_scale'] | faulty | no | yes | 0.375 | oil and water surface densities swapped, so oil is heavier than water; oil relative permeability curve endpoint too high by a factor of 0.8 |
| val_20421_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20422_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | injection rate too high and the BHP limit effectively removed |
| val_20423_c4_unit_swap | c4 | unit_system | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.650 | unit system declared METRIC but values are in FIELD units; oil and water surface densities swapped, so oil is heavier than water |
| val_20424_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20425_c6_density_swap | c6 | fluid_density | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.617 | unit system declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water |
| val_20426_c8_owc_wrong_unit | c8 | contact_depth | ['contact_depth', 'fluid_density'] | faulty | no | yes | 0.391 | oil-water contact entered in feet in a METRIC deck; oil and water surface densities swapped, so oil is heavier than water |
| val_20427_c10_poro_div10 | c10 | porosity_scale | ['porosity_scale', 'injection_rate_scale'] | faulty | no | yes | 0.962 | porosity 10x too low, a decimal slip; injection rate 2.75 times too high, so it overpowers the brief's pressure |
| val_20428_c12_dz_div10 | c12 | thickness_scale | thickness_scale | faulty | yes | yes | 0.000 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20429_c13_water_missing | c13 | phase_declaration | phase_declaration | faulty | yes | yes | 0.000 | RUNSPEC does not declare the WATER phase of this oil-water model |
| val_20430_two_fault_perm_x1000_poro_percent | two_fault | ['permeability_scale', 'porosity_scale'] | ['porosity_scale', 'permeability_scale'] | faulty | yes | yes | 0.000 | porosity entered in percent, 100x the fraction; permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20431_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.994 | No fault: the deck matches the brief. |
| val_20432_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20434_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20443_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 0.989 | No fault: the deck matches the brief. |
| val_20444_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20455_c11_prod_bhp_x10 | c11 | well_controls | healthy | healthy | no | yes | 0.986 | No fault: the deck matches the brief. |
| val_20456_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20467_c11_prod_bhp_x10 | c11 | well_controls | unit_system | faulty | no | yes | 0.949 | unit system declared FIELD but values are in METRIC units |
| val_20468_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.526 | oil and water surface densities swapped, so oil is heavier than water |
| val_20479_c11_prod_bhp_x10 | c11 | well_controls | unit_system | faulty | no | yes | 0.971 | producer's minimum bottom-hole pressure entered in cN/m2 instead of bar |
| val_20480_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20491_c11_prod_bhp_above_initial | c11 | well_controls | ['contact_depth', 'pressure_unit'] | faulty | yes | yes | 0.000 | oil-water contact entered correctly but producer's minimum bottom-hole pressure entered in feet of water |
| val_20492_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.435 | oil and water surface densities swapped, so oil is heavier than water |
| val_20494_c3_inj_rate_x1000 | c3 | convergence | unit_system | faulty | no | no | - | unit system declared FIELD but values are in METRICFUT |
| val_20503_c11_prod_bhp_x10 | c11 | well_controls | ['viscosity_scale', 'contact_depth'] | faulty | no | yes | 0.917 | oil and water surface densities swapped, so oil is heavier than water; the producer's minimum bottom-hole pressure is 10x too high, 19522 vs |
| val_20504_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 1.469 | unit system declared FIELD but values are in METRIC units |
| val_20506_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20515_c11_prod_bhp_x10 | c11 | well_controls | ['unit_system', 'contact_depth'] | faulty | no | yes | 0.973 | unit system declared FIELD but values are in METRIC units; oil-water contact entered as an elevation (5774.9) instead of a depth |
| val_20516_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.969 | unit system declared FIELD but values are in METRIC units |
| val_20518_c3_inj_rate_x1000 | c3 | convergence | unit_system | faulty | no | yes | 220.860 | unit system declared FIELD but values are in METRIC units |
| val_20527_c11_prod_bhp_above_initial | c11 | well_controls | fluid_density | faulty | no | yes | 0.990 | oil and water surface densities swapped, so oil is heavier than water |
| val_20528_healthy_healthy | healthy | healthy | ['fluid_density', 'viscosity_scale'] | faulty | no | yes | 0.377 | oil and water surface densities swapped, so oil is heavier than water; water viscosity slightly out of range |
| val_20530_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20539_c11_prod_bhp_above_initial | c11 | well_controls | ['fluid_density', 'convergence'] | faulty | no | yes | 1.886 | oil and water surface densities swapped, so oil is heavier than water; producer's bottom-hole pressure limit too low, so it can flow below t |
| val_20540_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.397 | oil and water surface densities swapped, so oil is heavier than water |
| val_20541_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20542_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | no | yes | 0.997 | producer's BHP limit too low, so it can never flow |
| val_20543_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20544_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20545_c11_prod_bhp_above_initial | c11 | well_controls | thickness_scale | faulty | no | yes | 1.003 | layer thicknesses in DZ add up to 23.7 against the brief's 24 m |
| val_20546_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20548_c11_prod_bhp_above_initial | c11 | well_controls | convergence | faulty | yes | yes | 0.000 | producer's minimum bottom‑pressure limit too high, so it never flows |
| val_20549_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.544 | oil and water surface densities swapped, so oil is heavier than water |
| val_20550_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20551_c11_prod_bhp_above_initial | c11 | well_controls | fluid_density | faulty | no | yes | 0.979 | oil and water surface densities swapped, so oil is heavier than water |
| val_20552_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20553_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor increases with pressure (column reversed) |
| val_20554_c11_prod_bhp_above_initial | c11 | well_controls | ['fluid_density', 'convergence'] | faulty | no | yes | 1.001 | oil and water surfacedensity swapped, so oil is heavier than water; layer thicknesses in DZ add up 1 ft short; the EQUIL contact 5987.5 is t |
| val_20555_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.718 | unit system declared FIELD but values are in METRIC units |
| val_20557_c11_prod_bhp_x10 | c11 | well_controls | ['thickness_scale', 'porosity_scale', 'RUNSPEC_body', 'ROCK_body', 'contact_depth', 'depth_units', 'saturation_settling'] | faulty | no | yes | 0.900 | layer thicknesses in DZ 10x too large, a decimal slip; porosity scaled down by a factor of 0.1, a decimal slip; Rock compressibility 5.0E-5  |
| val_20558_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.386 | oil and water surface densities swapped, so oil is heavier than water |
| val_20560_c11_prod_bhp_x10 | c11 | well_controls | fluid_density | faulty | no | yes | 0.992 | oil and water surface densities swapped, so oil is heavier than water |
| val_20561_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20562_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high, so the injection swamps the producer and the water cut reaches 1 |
| val_20563_c11_prod_bhp_above_initial | c11 | well_controls | ['thickness_scale', 'fluid_density'] | faulty | no | yes | 0.880 | layer thicknesses in DZ slightly wrong; oil and water surface densities swapped, so oil is heavier than water |
| val_20564_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 1.509 | unit system declared FIELD but values are in METRIC units |
| val_20565_c3_inj_rate_x1000 | c3 | convergence | fluid_density | faulty | no | yes | 225.722 | oil and water surface densities swapped, so oil is heavier than water |
| val_20566_c11_prod_bhp_above_initial | c11 | well_controls | healthy | healthy | no | yes | 1.014 | No fault: the deck matches the brief. |
| val_20567_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.587 | oil and water surface densities swapped, so oil is heavier than water |
| val_20570_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20573_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.529 | oil and water surface densities swapped, so oil is heavier than water |
| val_20574_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | no | yes | 0.634 | surface/depth mix: unit system declared FIELD but values are in METRIC units; injection rate 1000x too high, a decimal slip |
| val_20576_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 0.000 | oil-water contact entered as an elevation (ft) instead of a depth |
| val_20579_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 1.475 | unit system declared FIELD but values are in METRIC units |
| val_20582_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.799 | oil and water surface densities swapped, so oil is heavier than water |
| val_20583_c3_inj_rate_x1000 | c3 | convergence | ['contact_depth', 'unit_system'] | faulty | no | yes | 3.526 | oil-water contact entered in metres in a FIELD deck; injection rate 100 000 times too high; producer BHP limit too low; pressure unit in RUN |
| val_20585_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20588_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20589_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil viscosity increases with pressure (column reversed) |
| val_20591_healthy_healthy | healthy | healthy | ['unit_system', 'fluid_density'] | faulty | no | yes | 0.707 | units declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water |
| val_20594_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20597_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.541 | oil and water surface densities swapped, so oil is heavier than water |
| val_20600_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 1.366 | unit system declared FIELD but values are in METRIC units |
| val_20603_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20605_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 1.148 | unit system declared FIELD but values are in METRIC units |
| val_20607_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20609_healthy_healthy | healthy | healthy | ['fluid_density', 'convergence'] | faulty | no | yes | 0.749 | oil and water surface densities swapped, so oil is heavier than water |
| val_20611_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20612_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.413 | unit system declared FIELD but values are in METRIC units |
| val_20613_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20614_healthy_healthy | healthy | healthy | unit_system | faulty | no | no | - | unit system declared METRIC but values are in US units |
| val_20615_healthy_healthy | healthy | healthy | ['fluid_density', 'thickness_scale'] | faulty | no | yes | 0.963 | oil and water surface densities swapped, so oil is heavier than water; layer thicknesses in DZ add up to 16.5 m instead of the brief's 16 m |
| val_20616_healthy_healthy | healthy | healthy | ['unit_system', 'fluid_density'] | faulty | no | yes | 1.559 | unit system declared FIELD but values are in METRIC units; oil and water surface densities swapped, so oil is heavier than water |
| val_20617_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.721 | unit system declared METRIC but values are in FIELD units |
| val_20618_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20619_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.851 | unit system declared FIELD but values are in METRIC units |
| val_20620_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.628 | oil and water surface densities swapped, so oil is heavier than water |
| val_20621_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.772 | unit system declared FIELD but values are in METRIC units |
| val_20622_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.007 | layer thicknesses in DZ add up to 22.1 instead of the brief's 22 m |
| val_20623_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.704 | unit system declared FIELD but values are in METRIC units |
| val_20624_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.665 | oil and water surface densities swapped, so oil is heavier than water |
| val_20625_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20626_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20627_healthy_healthy | healthy | healthy | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.382 | oil and water surface densities swapped, so oil is heavier than water; oil-water contact entered as an elevation (ft) instead of a depth |
| val_20628_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20629_healthy_healthy | healthy | healthy | thickness_scale | faulty | no | yes | 0.860 | layer thicknesses in DZ 10x too small, a decimal slip |
| val_20630_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20631_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20632_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.450 | oil and water surface densities swapped, so oil is heavier than water |
| val_20633_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20634_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 1.151 | unit system declared FIELD but values are in METRIC units |
| val_20635_healthy_healthy | healthy | healthy | unit_system | faulty | no | yes | 0.542 | unit system declared FIELD but values are in METRIC units |
| val_20636_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20637_healthy_healthy | healthy | healthy | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.380 | oil and water surface densities swapped, so oil is heavier than water; oil-water contact entered in metres in a FIELD deck |
| val_20638_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20639_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.399 | oil and water surface densities swapped, so oil is heavier than water |
| val_20640_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.855 | oil and water surface densities swapped, so oil is heavier than water |
