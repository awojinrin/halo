## vllm-deckfix@0 on test + hard

- Request settings: `{"route": "vllm", "model": "deckfix", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"enable_thinking": true}, "thinking_token_budget": 16384, "run_seed": 0}`
- Answered: 160/160 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| test | 51/96 | 13/24 | 50/96 | 0 | 9 | 303334/1817743 |
| hard | 7/32 | 5/8 | 4/32 | 0 | 4 | 105495/661326 |

| split | group | valid | class right |
|---|---|---|---|
| test | c1 | 9/12 | 8/12 |
| test | c2 | 3/12 | 1/12 |
| test | c3 | 5/12 | 5/12 |
| test | c4 | 8/12 | 9/12 |
| test | c5 | 12/12 | 12/12 |
| test | c6 | 7/12 | 7/12 |
| test | c7 | 1/12 | 1/12 |
| test | c8 | 6/12 | 7/12 |
| test | healthy | 11/24 | 12/24 |
| hard | healthy | 3/8 | 3/8 |
| hard | krw_endpoint | 2/8 | 1/8 |
| hard | owc_layer | 2/8 | 1/8 |
| hard | two_fault | 1/8 | 2/8 |
| hard | unit_slip | 2/8 | 0/8 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| test_30000_healthy_healthy | healthy | healthy | grid_and_wells | faulty | no | yes | 0.000 | Active grid (BOX) limited to 1 layer in Z, while reservoir has 4 layers. |
| test_30001_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30002_c2_completion_outside | c2 | grid_and_wells | fluid_density | faulty | no | yes | 0.914 | extra density value in DENSITY keyword beyond the two declared phases (oil and water) |
| test_30004_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC while values are in FIELD units (ft and psia) |
| test_30005_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x |
| test_30006_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30007_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.605 | No fault: deck matches brief |
| test_30008_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact depth in EQUIL has a sign error, negative of intended value |
| test_30009_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30010_c1_slash | c1 | deck_structure | fluid_density | faulty | yes | yes | 0.000 | DENSITY keyword has an extra invalid value 0.9 |
| test_30011_c2_dimens_mismatch | c2 | grid_and_wells | None | None | no | no | - | Expecting ',' delimiter: line 1 column 85 (char 84) |
| test_30012_c3_inj_rate_x1000 | c3 | convergence | relperm_endpoint | faulty | no | no | - | oil and water relative permeability columns swapped in SWOF |
| test_30013_c4_unit_swap | c4 | unit_system | None | None | no | yes | 0.844 |  |
| test_30014_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability entered 1000 times too high (units 1000× too large, likely darcies typed where millidarcies intended) |
| test_30015_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water phase densities swapped, listing oil (1032.8) as denser than water (851.3), which is unphysical for the 35 API oil of the brie |
| test_30016_c7_oil_visc_pas | c7 | viscosity_scale | deck_structure | faulty | no | yes | 3.138 | well dimension numbers in WELLDIMS do not match the grid and the well completions |
| test_30017_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as a negative number in EQUIL |
| test_30018_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the engineer's brief. |
| test_30019_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF keyword incorrectly placed in GRID section instead of PROPS section |
| test_30020_c2_completion_outside | c2 | grid_and_wells | None | None | no | yes | 0.935 |  |
| test_30022_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | Unit system declared FIELD while data is in METRIC units (metres, bar). |
| test_30023_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | oil permeability off by a factor of 0.001: values in mD but 1000x too small |
| test_30024_c6_density_swap | c6 | fluid_density | None | None | no | yes | 0.442 | Extra data: line 1 column 1551 (char 1550) |
| test_30025_c7_water_visc_pas | c7 | viscosity_scale | None | None | no | yes | 0.978 |  |
| test_30026_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact depth entered with wrong sign in EQUIL keyword |
| test_30027_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | no | - | SWOF has its water relative permeability and oil relative permeability columns swapped, so the endpoint where Kro goes to zero occurs at the |
| test_30028_c1_section | c1 | deck_structure | None | None | no | no | - | Expecting ',' delimiter: line 1 column 92 (char 91) |
| test_30029_c2_completion_outside | c2 | grid_and_wells | None | None | no | yes | 0.416 | Expecting ',' delimiter: line 1 column 342 (char 341) |
| test_30030_c3_inj_rate_x1000 | c3 | convergence | unit_system | faulty | yes | yes | 0.000 | injection rate 1000x the producer's liquid rate, so it never balances production as the brief says |
| test_30031_c4_unit_swap | c4 | unit_system | None | None | no | yes | 1.370 |  |
| test_30032_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: values in darcies instead of millidarcies |
| test_30033_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| test_30034_c7_water_visc_pas | c7 | viscosity_scale | convergence | faulty | no | no | - | oil and water relative permeability curves swapped: kro rises with Sw while krw falls, the opposite of what a waterflood needs |
| test_30035_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as a negative value in a positive-depth context |
| test_30036_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | no | - | relative permeability columns in SWOF swapped: oil kr and water kr reversed, so water endpoint is assigned to oil and vice versa |
| test_30037_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record missing closing slash |
| test_30038_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | yes | yes | 0.000 | DIMENS has 4 layers instead of 3: 12 8 4 should be 12 8 3 |
| test_30039_c3_bo_increasing | c3 | convergence | None | None | no | no | - | Expecting value: line 1 column 15 (char 14) |
| test_30040_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but data are in FIELD units |
| test_30041_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: values in range 0.03-1.2 instead of 30-1200 mD |
| test_30042_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.383 | No fault found |
| test_30043_c7_water_visc_pas | c7 | viscosity_scale | grid_and_wells | faulty | no | no | - | box declares 1 layer in z, but dimesnions and the rest of the deck assume 5 |
| test_30044_c8_owc_wrong_unit | c8 | contact_depth | fluid_density | faulty | no | yes | 0.464 | oil and water surface densities swapped by a factor of 1000: oil entered as 868.5 and water as 1012.9, but 31 API oil (868.5) should be the  |
| test_30045_healthy_healthy | healthy | healthy | grid_and_wells | faulty | no | no | - | zone box specifies a single Z layer while DIMENS and the data have four layers |
| test_30046_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30047_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | no | no | - | DIMENS declares 4 Z-layers (10 11 4) while the reservoir has 3 and the data supply only 330 values (10×11×3); the extra layer is phantom |
| test_30048_c3_bo_increasing | c3 | convergence | convergence | faulty | no | no | - | oil formation volume factor (Bo) in PVDO increases with pressure, which makes no sense for dead oil; Bo should be 1.0 constant |
| test_30049_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | RUNSPEC declares FIELD but all values are in METRIC units |
| test_30050_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability 1000x too high, a decimal slip |
| test_30051_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water; also a gas density present when the brief describes an oil-water mode |
| test_30052_c7_oil_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.466 | No fault: the deck matches the brief. |
| test_30053_c8_owc_wrong_unit | c8 | contact_depth | None | None | no | yes | 8.724 | Expecting ',' delimiter: line 1 column 1216 (char 1215) |
| test_30054_healthy_healthy | healthy | healthy | convergence | faulty | no | yes | 0.990 | producer bottom-hole pressure limit too low, preventing intended flow |
| test_30055_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| test_30056_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | yes | yes | 0.000 | DIMENS declares 4 layers but PORO has data for only 3 layers (192 values for an 8×8×4 grid) |
| test_30057_c3_bo_increasing | c3 | convergence | None | None | no | no | - | Expecting ',' delimiter: line 1 column 240 (char 239) |
| test_30058_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| test_30059_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | Permeability entered in microdarcies instead of millidarcies: 1000x too large |
| test_30060_c6_density_swap | c6 | fluid_density | fluid_density | None | yes | yes | 0.000 | oil and water densities swapped, making oil heavier than water, contrary to the brief's description of an oil column with water below it. |
| test_30061_c7_water_visc_pas | c7 | viscosity_scale | fluid_density | faulty | no | yes | 1.237 | oil-water deck has a fourth density entry of 0.9 that has no place in an oil-water model |
| test_30062_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | no | no | - | oil-water contact placed in the deck at the reservoir top instead of where the discovery-well log puts it |
| test_30063_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30064_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record missing its terminating slash |
| test_30065_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | no | no | - | DIMENS declares 5 layers (14 11 5) but the grid data (PORO, DZ) is for 4 layers (14 11 4), a decimal slip. The brief says 4 layers and the r |
| test_30066_c3_bo_increasing | c3 | convergence | deck_structure | faulty | no | no | - | PVDO keyword has three data columns per row instead of two; a dead oil model needs only pressure and Bo |
| test_30067_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but data are in FIELD units (ft, psia) |
| test_30068_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | None | yes | yes | 0.000 | Permeability values in PERMX are 1000 times too high (80000 instead of 80 mD) |
| test_30069_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped in DENSITY keyword |
| test_30070_c7_oil_visc_pas | c7 | viscosity_scale | deck_structure | faulty | no | no | - | ENDBOX K2=1 but DIMENS has 3 layers: the external grid box stops at layer 1, so layers 2 and 3 are outside the model |
| test_30071_c8_owc_elevation | c8 | contact_depth | None | None | no | yes | 0.685 |  |
| test_30072_healthy_healthy | healthy | healthy | None | None | no | yes | 0.000 | Extra data: line 1 column 1847 (char 1846) |
| test_30073_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF (water relative permeability curves) placed in the GRID section instead of PROPS |
| test_30074_c2_completion_outside | c2 | grid_and_wells | permeability_scale | faulty | no | yes | 0.523 | rock compressibility 1000x too small, a decimal slip |
| test_30075_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | Injection rate 1000x too high, 1000x the production rate instead of balancing it |
| test_30076_c4_unit_swap | c4 | unit_system | unit_system | faulty | no | yes | 0.542 | unit system declared METRIC but values in field units |
| test_30077_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | Horizontal permeability 1000x too high (millidarcy/darcy slip): values range 30000 to 800000 against the brief's 30 to 800 mD |
| test_30078_c6_density_swap | c6 | fluid_density | fluid_density, relperm_endpoint | faulty | no | no | - | oil and water surface densities swapped, so oil is heavier than water; SWOF relative permeability columns swapped, so water permeability dec |
| test_30079_c7_oil_visc_pas | c7 | viscosity_scale | viscosity_scale | faulty | yes | yes | 0.000 | oil viscosity 1000x too low, a decimal slip |
| test_30080_c8_owc_wrong_unit | c8 | contact_depth | healthy | healthy | no | yes | 0.435 | No fault: the deck matches the brief. |
| test_30081_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30082_c1_section | c1 | deck_structure | None | None | no | no | - | Expecting ',' delimiter: line 1 column 63 (char 62) |
| test_30083_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | yes | yes | 0.000 | DIMENS declares 4 layers but the reservoir has 3 layers as described in the brief and consistent with the data |
| test_30085_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| test_30086_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | None | yes | yes | 0.000 | horizontal permeability off by factor of 1000: values 1000x the brief's 20-600 mD range |
| test_30087_c6_density_swap | c6 | fluid_density | deck_structure | None | no | yes | 0.428 | BOX Z-limit set to 1 instead of 4, so only the first layer is simulated despite DIMENS declaring 4 layers and the brief describing a 4-layer |
| test_30088_c7_water_visc_pas | c7 | viscosity_scale | healthy | healthy | no | yes | 0.858 | No fault: the deck correctly implements the engineer's brief. |
| test_30089_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact depth entered as a negative value in EQUIL, a typographical sign error |
| test_30090_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief and the run completes successfully. |
| test_30091_c1_slash | c1 | deck_structure | fluid_density | faulty | no | yes | 1.424 | DENSITY keyword has 6 items instead of the expected 3; values appear in lb/ft³ but ECLIPS FIELD mode expects kg/m³, and the record is missin |
| test_30092_c2_completion_outside | c2 | grid_and_wells | grid_and_wells | faulty | no | yes | 0.462 | Active grid (BOX) restricted to 1 layer (NZ 1) while the reservoir has 3 layers as defined in DIMENS and described in the brief. |
| test_30093_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x what the brief says balances production |
| test_30094_c4_unit_swap | c4 | unit_system | None | None | no | yes | 1.443 |  |
| test_30095_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: values 1000x too large, a decimal slip |
| test_30096_c6_density_swap | c6 | fluid_density | deck_structure | faulty | no | no | - | grid box does not cover all 3 layers declared in DIMENS |
| test_30097_c7_water_visc_pas | c7 | viscosity_scale | deck_structure | faulty | no | no | - | duplicate DY keyword: first instance overwritten by second |
| test_30098_c8_owc_wrong_unit | c8 | contact_depth | healthy | healthy | no | yes | 0.435 | No fault: the deck matches the brief. |
| test_30099_healthy_healthy | healthy | healthy | deck_structure | faulty | no | no | - | ENDBOX limits vertical layers to 1, while DIMENS and the data define 3 layers; the grid and wells are inconsistent. |
| test_30100_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | Keyword "DENSTIY" is not recognized: it is presumably a misspelling of "DENSITY". |
| test_30101_c2_completion_outside | c2 | grid_and_wells | None | None | no | yes | 0.818 |  |
| test_30102_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high, causing rapid flooding and unrealistic pressure rise |
| test_30103_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD instead of METRIC |
| test_30104_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: millidarcies scaled up 1000x (unit slip) |
| test_30105_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water densities swapped, oil density 1020.1 (too high for 30 API) and water density 877.0 (too low for formation brine) |
| test_30106_c7_oil_visc_pas | c7 | viscosity_scale | deck_structure | faulty | no | yes | 4.151 | running-intersection box does not cover all 4 K layers |
| test_30107_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as -6633.9 in EQUIL, a negative number; the brief and the discovery-well log place it at 6,633.9 ft |
| test_30108_healthy_healthy | healthy | healthy | deck_structure | faulty | no | no | - | ENDOX limits Z to 1 instead of 4, so only the first layer is modelled |
| test_30111_c3_bo_increasing | c3 | convergence | fluid_density | faulty | yes | yes | 0.000 | oil formation volume factor (PVDO) increases with pressure instead of decreasing, unphysical for dead oil |
| test_30117_healthy_healthy | healthy | healthy | grid_and_wells | None | no | yes | 0.000 | Grid box (ENDOX) only includes first layer, omitting the other two reservoir layers |
| test_30126_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30129_c3_inj_rate_x1000 | c3 | convergence | rate_scale | faulty | no | yes | 0.233 | injection rate 1000x too high, a decimal slip |
| test_30135_healthy_healthy | healthy | healthy | deck_structure | faulty | no | yes | 0.000 | enDBOX limits K to layer 1 of 5 |
| test_30138_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | no | yes | 0.981 | injection rate 1000x too high, a decimal slip |
| test_30144_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30146_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30148_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| test_30150_healthy_healthy | healthy | healthy | deck_structure | faulty | no | yes | 0.000 | box K range does not match the number of layers declared in DIMENS |
| test_30152_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: deck matches brief |
| test_30154_healthy_healthy | healthy | healthy | deck_structure | faulty | no | no | - | grid ENDOX declares 1 layer but the deck has 3 layers |
| test_30155_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief's physics. |
| test_30156_healthy_healthy | healthy | healthy | healthy | None | no | yes | 0.000 | No fault: the deck matches the brief's physics. |
| hard_40000_healthy_healthy | healthy | healthy | ['convergence', 'fluid_density'] | faulty | no | yes | 0.895 | water cut rises as the flood proceeds, but the producer's bottom-hole pressure limit 1614.3 sits well below the brief's initial 3065 psia, s |
| hard_40001_two_fault_perm_x1000_owc_elevation | two_fault | ['permeability_scale', 'contact_depth'] | ['permeability_scale'] | faulty | no | yes | 1.017 | permeability 1000× too large, a decimal slip |
| hard_40002_unit_slip_equil_pressure_unit | unit_slip | unit_system | ['grid_and_wells', 'unit_system'] | faulty | no | no | - | reservoir top of about 1,826 m (TOPS 1826) and 5 layers (700 PORO values), but BOX limits K to 1, and the initial pressure in EQUIL (1842.3) |
| hard_40003_owc_layer_owc_layer_up | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered 7.8 m too shallow in EQUIL, 1890.6 against the logged 1,898.4 m |
| hard_40004_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['deck_structure', 'fluid_density', 'relperm_endpoint', 'convergence'] | faulty | no | no | - | WELLDIMS dimensions do not match the grid; DENSITY has an extra keyword value 0.9 that does not belong in an oil-water model; SWOF sets wate |
| hard_40005_healthy_healthy | healthy | healthy | ['grid_and_wells', 'fluid_density', 'convergence'] | faulty | no | no | - | grid box underspecifies the Z extent; oil density has a non-zero gas entry where the brief says no free gas; PVDO carries a solution-gas rat |
| hard_40006_two_fault_perm_div1000_oil_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | ['permeability_scale', 'viscosity_scale'] | faulty | no | yes | 0.475 | permeability 1000 times too low (millidarcies typed where darcies were meant), oil viscosity 1000x too small |
| hard_40007_unit_slip_inj_rate_unit | unit_slip | unit_system | None | None | no | yes | 0.800 |  |
| hard_40008_owc_layer_owc_layer_up | owc_layer | contact_depth | ['contact_depth'] | faulty | yes | yes | 0.000 | oil-water contact entered with a decimal slip in EQUIL |
| hard_40009_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['grid_and_wells', 'porosity_scale', 'fluid_density', 'relperm_endpoint'] | faulty | yes | yes | 0.001 | grid dimensions in WELLDIMS too small; porosity a fraction below the brief's minimum; fluid_density has an unused gas column; water relative |
| hard_40010_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 4.746 | oil and water surface densities in DENSITY 10x too low, a decimal slip |
| hard_40011_two_fault_density_swap_owc_elevation | two_fault | ['fluid_density', 'contact_depth'] | fluid_density | faulty | no | yes | 0.460 | oil and water surface densities swapped, so oil is heavier than water despite the brief's 29 API oil |
| hard_40012_unit_slip_inj_rate_unit | unit_slip | unit_system | None | None | no | yes | 0.516 | Expecting value: line 1 column 46 (char 45) |
| hard_40013_owc_layer_owc_layer_down | owc_layer | contact_depth | ['convergence', 'fluid_density'] | faulty | no | no | - | water cut and pressure evolve correctly over 1800 days, but the SWOF relative permeability table is inverted for a water-wet reservoir (oil  |
| hard_40014_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['contact_depth', 'fluid_density', 'relperm_endpoint'] | faulty | no | yes | 1.278 | water relative permeability endpoint too high and decreasing with saturation; oil and water surface densities 10x too low; well dimension de |
| hard_40015_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40016_two_fault_density_swap_perm_x1000 | two_fault | ['fluid_density', 'permeability_scale'] | ['permeability_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip); oil and water surface densities swapped, so oil is heavier t |
| hard_40017_unit_slip_density_unit | unit_slip | unit_system | None | None | no | yes | 0.750 |  |
| hard_40019_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | relperm_endpoint | faulty | yes | yes | 0.000 | water relative permeability endpoint 0.175 instead of the brief's 0.35 (off by a factor of 0.5) |
| hard_40020_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| hard_40021_two_fault_perm_x1000_water_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | ['permeability_scale', 'deck_structure'] | faulty | no | yes | 3.937 | permeability off by a factor of 1000 (unit slip); rock data placed in the wrong keyword |
| hard_40022_unit_slip_inj_rate_unit | unit_slip | unit_system | None | None | no | yes | 0.881 | Expecting ',' delimiter: line 1 column 1014 (char 1013) |
| hard_40023_owc_layer_owc_layer_up | owc_layer | contact_depth | healthy | healthy | no | yes | 0.334 | No fault: the deck matches the brief. |
| hard_40024_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['deck_structure', 'relperm_endpoint'] | faulty | no | no | - | end box covers only 1 layer of 5; SWOF water relative permeability endpoint 10x too low |
| hard_40025_healthy_healthy | healthy | healthy | ['deck_structure', 'fluid_density'] | faulty | no | no | - | ENDBOX defines only 1 layer in Z for a 5-layer grid; DENSITY has a third value 0.0562 that has no place in an oil-water simulation; PVDO has |
| hard_40026_two_fault_perm_x1000_oil_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | None | None | no | yes | 1.803 |  |
| hard_40027_unit_slip_tops_unit | unit_slip | unit_system | ['contact_depth'] | faulty | yes | yes | 0.000 | reservoir top in metres scaled into feet, 2,324.01 instead of about 7,625 |
| hard_40028_owc_layer_owc_layer_up | owc_layer | contact_depth | fluid_density | faulty | no | yes | 0.940 | water density in PVTW erroneously 0.404 instead of 65.418 |
| hard_40029_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | healthy | healthy | no | yes | 0.383 | No fault: the deck matches the brief. |
| hard_40030_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the engineer's brief |
| hard_40031_two_fault_owc_elevation_density_swap | two_fault | ['contact_depth', 'fluid_density'] | None | None | no | yes | 3.375 |  |
| hard_40032_unit_slip_inj_rate_unit | unit_slip | unit_system | ['porosity_misplaced_in_ROCK', 'density_third_value_not_zero', 'injection_rate_imbalance'] | faulty | yes | yes | 0.001 | pressure value 171.9 in ROCK where porosity belongs; DENSITY gas index 0.9 instead of 0.0 for an oil-water deck; injection rate 3606.58 does |
| hard_40033_owc_layer_owc_layer_up | owc_layer | contact_depth | ['relperm_endpoint'] | faulty | no | no | - | SWOF table has oil and water relative permeability columns swapped, so kro increases with water saturation and krw decreases, the opposite o |
| hard_40034_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | None | None | no | yes | 0.385 | Extra data: line 1 column 64 (char 63) |
| hard_40035_healthy_healthy | healthy | healthy | None | None | no | yes | 0.000 |  |
| hard_40036_two_fault_perm_x1000_owc_elevation | two_fault | ['permeability_scale', 'contact_depth'] | None | None | no | yes | 0.892 | Expecting ',' delimiter: line 1 column 1083 (char 1082) |
| hard_40037_unit_slip_equil_pressure_unit | unit_slip | unit_system | ['convergence', 'fluid_density', 'permeability_scale', 'relperm_endpoint', 'contact_depth'] | faulty | no | no | - | oil and water relative permeability swapped in SWOF, so oil has Krw and water has Kro; DENSITY has an extra 0.9 value beyond the two phases  |
| hard_40038_owc_layer_owc_layer_down | owc_layer | contact_depth | ['deck_structure', 'fluid_density'] | faulty | no | no | - | ENDBOX does not declare the 5th Z layer; DENSITY has a gas-density value 0.0562 that has no place in an oil-water model with no free gas |
| hard_40039_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['permeability_scale', 'fluid_density', 'relperm_endpoint'] | faulty | no | no | - | water viscosity in PVTW 10x too small a decimal slip; DENSITY third value 0.0562 three orders of magnitude too small, a decimal slip; SWOF w |
| hard_40043_owc_layer_owc_layer_up | owc_layer | contact_depth | ['permeability_scale'] | faulty | no | no | - | vertical permeability keyword PERMZ missing; the COPY defines PERMY instead |
