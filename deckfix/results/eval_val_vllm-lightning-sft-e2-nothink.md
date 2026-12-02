## vllm-lightning-sft-e2-nothink on val

- Request settings: `{"route": "vllm", "model": "lightning-sft-e2", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "chat_template_kwargs": {"enable_thinking": false}}`
- Answered: 398/398 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| val | 312/318 | 0/80 | 314/318 | 0 | 0 | 1003371/109312 |

| split | group | valid | class right |
|---|---|---|---|
| val | c1 | 52/53 | 53/53 |
| val | c3 | 52/53 | 53/53 |
| val | c4 | 53/53 | 53/53 |
| val | c5 | 53/53 | 53/53 |
| val | c6 | 49/53 | 49/53 |
| val | c8 | 53/53 | 53/53 |
| val | healthy | 80/80 | 80/80 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| val_20000_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20001_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20002_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20003_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20004_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20005_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20006_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20007_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20008_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20009_c3_neg_rock_compressibility | c3 | convergence | convergence | faulty | yes | yes | 0.000 | rock compressibility entered with a negative sign |
| val_20010_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20011_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20012_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20013_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20014_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20015_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20016_c3_neg_rock_compressibility | c3 | convergence | convergence | faulty | no | yes | 0.116 | rock compressibility entered with a negative sign |
| val_20017_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20018_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20019_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20020_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20021_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20022_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20024_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20025_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20026_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20027_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20028_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20029_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20030_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20031_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20032_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20033_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20034_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20035_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20036_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20038_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20039_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20040_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20041_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20042_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20043_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20044_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20045_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20046_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20047_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20048_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20049_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20050_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20051_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20052_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20053_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20054_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20055_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20056_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20057_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20058_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20059_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20060_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20061_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20062_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20063_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20064_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20065_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20066_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20067_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20068_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 1.167 | No fault: the deck matches the brief. |
| val_20069_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20070_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20071_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20073_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20074_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20075_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20076_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20077_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20078_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20079_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20080_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20081_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20082_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20083_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20084_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20085_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20086_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20087_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20088_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20089_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20090_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20091_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20092_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20093_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20094_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20095_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20096_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20097_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20098_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20099_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20101_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20102_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20103_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20104_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20105_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20106_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20107_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20108_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20109_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20110_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20111_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20112_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20113_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20114_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20115_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20116_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20117_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20118_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20119_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20120_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20122_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20123_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20124_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20125_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20126_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20127_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20128_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20129_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20130_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20131_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20132_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20133_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20134_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20135_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20136_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20137_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20138_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20139_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20140_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20141_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20142_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20143_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20144_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20145_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20146_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20147_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20148_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20149_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20150_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20151_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20152_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20153_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20154_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20155_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20156_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20157_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20158_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20159_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20160_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20161_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20162_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20163_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20164_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20165_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20166_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20167_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20168_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20169_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20171_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20172_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20173_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20174_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20175_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20176_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20178_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20179_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20180_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20181_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20182_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20183_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20184_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20185_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20186_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20187_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20188_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20189_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20190_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20191_c3_neg_rock_compressibility | c3 | convergence | convergence | faulty | yes | yes | 0.005 | rock compressibility entered with a negative sign |
| val_20192_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20193_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20194_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20195_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20196_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20197_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20198_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20199_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20200_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20201_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20202_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20203_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20204_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20205_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20206_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20207_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20208_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20209_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20210_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20211_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20213_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20214_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20215_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.721 | No fault: the deck matches the brief. |
| val_20216_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20217_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20218_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20219_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20220_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20221_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20222_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20223_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20224_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20225_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20227_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20228_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20229_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20230_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20231_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20232_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20234_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20235_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20236_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20237_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20238_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20239_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20240_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20241_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20242_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20243_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20244_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20245_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20246_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20247_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20248_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20249_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20250_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20251_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20252_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20253_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20254_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20255_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20256_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20257_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.496 | No fault: the deck matches the brief. |
| val_20258_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20259_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20260_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20262_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20263_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20264_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20265_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20266_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20267_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20268_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20269_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20270_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20271_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20272_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20273_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20274_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20275_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20276_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20277_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20278_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20279_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20280_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20281_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20283_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20284_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20285_c6_density_swap | c6 | fluid_density | healthy | healthy | no | yes | 0.362 | No fault: the deck matches the brief. |
| val_20286_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20287_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20288_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20289_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20290_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20291_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20292_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20293_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20294_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20295_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20297_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20298_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20299_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20300_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20301_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20302_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20303_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20304_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20305_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20306_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20307_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20308_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20309_c1_typo | c1 | deck_structure | deck_structure | faulty | no | no | - | DENSITY keyword misspelled as DENSTIY |
| val_20311_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20312_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20313_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20314_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20315_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20316_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20317_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20318_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20319_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20320_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20321_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20322_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20323_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20324_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20325_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20326_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20327_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20328_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20329_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20330_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20331_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20332_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20333_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20334_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20335_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20336_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20337_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY record is missing its terminating slash |
| val_20338_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20339_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20340_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20341_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20342_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20343_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20344_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword misspelled as DENSTIY |
| val_20346_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20347_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20348_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20349_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20350_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20351_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20352_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20353_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20354_c5_perm_div1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 0.001: darcies typed where millidarcies are meant |
| val_20355_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20356_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in metres in a FIELD deck |
| val_20357_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20358_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20359_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20360_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared METRIC but values are in FIELD units |
| val_20361_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20362_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20363_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered as an elevation (negative) instead of a depth |
| val_20364_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20365_c1_section | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF table placed in the GRID section instead of PROPS |
| val_20366_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20367_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | unit system declared FIELD but values are in METRIC units |
| val_20368_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | permeability off by a factor of 1000: millidarcies scaled up 1000x (unit slip) |
| val_20369_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | oil and water surface densities swapped, so oil is heavier than water |
| val_20370_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | oil-water contact entered in feet in a METRIC deck |
| val_20371_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20373_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20378_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20380_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20385_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20387_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20392_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20394_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20399_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20401_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20406_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20413_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20420_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20422_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20427_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20434_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20436_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20441_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20448_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20455_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20456_c3_bo_increasing | c3 | convergence | convergence | faulty | yes | yes | 0.000 | oil formation volume factor increases with pressure (column reversed) |
| val_20457_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20459_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20460_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20461_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20462_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20463_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20464_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20465_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20466_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20467_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20468_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20469_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20471_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20473_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20475_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20476_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20477_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20479_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20480_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | injection rate 1000x too high and the BHP limit effectively removed |
| val_20481_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
| val_20483_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | No fault: the deck matches the brief. |
