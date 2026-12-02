## gpt-oss-120b on test + hard

- Request settings: `{"route": "https://openrouter.ai/api/v1", "model": "openai/gpt-oss-120b", "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "reasoning": {"effort": "high"}, "provider": {"quantizations": ["bf16"]}, "usage": {"include": true}}`
- Answered: 160/160 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| test | 42/96 | 23/24 | 48/96 | 0 | 0 | 254802/1110161 |
| hard | 3/32 | 8/8 | 7/32 | 0 | 0 | 88257/518313 |

| split | group | valid | class right |
|---|---|---|---|
| test | c1 | 7/12 | 10/12 |
| test | c2 | 10/12 | 6/12 |
| test | c3 | 6/12 | 5/12 |
| test | c4 | 2/12 | 2/12 |
| test | c5 | 10/12 | 10/12 |
| test | c6 | 3/12 | 3/12 |
| test | c7 | 1/12 | 1/12 |
| test | c8 | 3/12 | 11/12 |
| test | healthy | 1/24 | 1/24 |
| hard | healthy | 0/8 | 0/8 |
| hard | krw_endpoint | 2/8 | 1/8 |
| hard | owc_layer | 0/8 | 2/8 |
| hard | two_fault | 1/8 | 4/8 |
| hard | unit_slip | 0/8 | 0/8 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| test_30000_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | Deck matches the engineer's brief; no physical fault identified. |
| test_30001_c1_typo | c1 | deck_structure | deck_structure | faulty | no | no | - | Keyword 'DENSTIY' is misspelled; rename to 'DENSTY'. |
| test_30002_c2_completion_outside | c2 | grid_and_wells | grid_and_wells | faulty | yes | yes | 0.000 | The producer well completion references cell I=9 which exceeds the I dimension of 8, causing an invalid grid location. |
| test_30004_c4_unit_swap | c4 | unit_system | contact_depth | faulty | no | yes | 52.883 | Water and oil contact depths are swapped in EQUIL, causing the entire reservoir to be water‑saturated. |
| test_30005_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | PERMX values are three orders of magnitude too high (md vs darcy), giving unrealistically high permeability |
| test_30006_c6_density_swap | c6 | fluid_density | contact_depth | faulty | no | yes | 5.912 | The EQUIL keyword mis‑specifies the oil‑water contact depth and includes a spurious gas column, initializing the reservoir fully water‑satur |
| test_30007_c7_water_visc_pas | c7 | viscosity_scale | contact_depth | faulty | no | no | - | The EQUIL card has pressure and datum depth swapped, mis‑locating the water‑oil contact and causing unrealistic water‑cut. |
| test_30008_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | no | yes | 0.327 | EQUIL card has an invalid negative depth and unrealistic saturation values, causing the reservoir to start fully water‑saturated. |
| test_30009_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.832 | Water and oil densities are swapped, making oil heavier than water. |
| test_30010_c1_slash | c1 | deck_structure | deck_structure | healthy | yes | yes | 0.000 | Missing terminating slash on the DENSITY keyword caused the parser to treat subsequent lines as part of DENSITY. |
| test_30011_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | healthy | no | yes | 7.528 | DIMENS declared 6 layers while the grid and property arrays contain data for only 5 layers, causing a PORO size mismatch |
| test_30012_c3_inj_rate_x1000 | c3 | convergence | deck_structure | faulty | no | yes | 195.553 | EQUIL pressure and datum depth are swapped, giving unrealistic pressure and causing convergence failures. |
| test_30013_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | The deck uses metric values (bars, meters, kg/m3) but declares FIELD units. |
| test_30014_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | PERMX values are three orders of magnitude too high for field units. |
| test_30015_c6_density_swap | c6 | fluid_density | contact_depth | faulty | no | yes | 6.567 | EQUIL keyword had swapped pressure/depth and zero water saturation, causing incorrect initial saturation distribution. |
| test_30016_c7_oil_visc_pas | c7 | viscosity_scale | contact_depth | faulty | no | no | - | The EQUIL card puts the oil‑water contact (2250.3 m) in the water‑depth field and uses an unrealistic shallow water depth (2182 m), violatin |
| test_30017_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | no | yes | 0.915 | Oil‑water contact depth is mis‑specified, causing the whole model to be water saturated and yielding zero oil production. |
| test_30018_healthy_healthy | healthy | healthy | deck_structure | faulty | no | yes | 0.000 | The INIT keyword is misplaced before the grid definition; it should be removed (or moved after the SOLUTION block). |
| test_30019_c1_section | c1 | deck_structure | deck_structure | healthy | yes | yes | 0.000 | SWOF keyword was placed inside the GRID block; moving it to the PROPS section restores correct deck structure. |
| test_30020_c2_completion_outside | c2 | grid_and_wells | relperm_endpoint | faulty | no | no | - | SWOF water/oil relative permeability columns are swapped, causing water to flow at low water saturation |
| test_30022_c4_unit_swap | c4 | unit_system | contact_depth | faulty | no | yes | 163.603 | EQUIL keyword has reference pressure and depth swapped and missing correct water saturation at OWC, leading to an incorrect initial pressure |
| test_30023_c5_perm_div1000 | c5 | permeability_scale | contact_depth | faulty | no | yes | 0.955 | EQUIL defines an incorrect water‑oil contact depth and zero pressures, causing an initially fully water‑saturated reservoir. |
| test_30024_c6_density_swap | c6 | fluid_density | contact_depth | faulty | no | yes | 0.234 | EQUIL incorrectly sets zero water saturation and an oil contact above the reservoir, causing the whole model to start fully water‑saturated. |
| test_30025_c7_water_visc_pas | c7 | viscosity_scale | contact_depth | faulty | no | yes | 0.598 | EQUIL card misplaces the water‑oil contact and reference pressure, causing an initially fully water‑saturated reservoir. |
| test_30026_c8_owc_elevation | c8 | contact_depth | relperm_endpoint | faulty | no | no | - | SWOF relative permeability endpoints are reversed (oil and water swapped), causing zero oil production. |
| test_30027_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 0.000 | EQUIL includes a non‑zero gas contact depth despite the model being a dead‑oil reservoir with no free gas. |
| test_30028_c1_section | c1 | deck_structure | deck_structure | healthy | no | no | - | SWOF keyword was placed in the GRID section (invalid) and an empty SOLUTION keyword lacked a terminator; moved SWOF into PROPS and removed S |
| test_30029_c2_completion_outside | c2 | grid_and_wells | grid_and_wells | faulty | yes | yes | 0.000 | Producer well completion references cell I=9, which is outside the defined 8×10 grid. |
| test_30030_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | Injection rate was 1000× too high, causing unrealistic pressures and solver convergence failures. |
| test_30031_c4_unit_swap | c4 | unit_system | contact_depth | faulty | no | yes | 1.370 | EQUIL contains a non‑zero depth (4911.4) for the non‑existent oil‑gas contact, making the initial condition fully water‑saturated and preven |
| test_30032_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | PERMX values are three orders of magnitude too high (50–600 Darcy instead of the intended 50–600 mD) |
| test_30033_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.003 | Oil and water densities are swapped, making oil heavier than water and causing the whole reservoir to be water‑saturated. |
| test_30034_c7_water_visc_pas | c7 | viscosity_scale | contact_depth | faulty | no | yes | 1.397 | EQUIL entry contains an erroneous extra value (1453) causing the reservoir to be initialized water‑saturated. |
| test_30035_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | The EQUIL oil‑water contact depth is negative, causing the reservoir to start fully water saturated. |
| test_30036_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | yes | 0.000 | SWOF entry for Sw=0.7900 incorrectly sets water relative permeability to zero (and oil to one), violating the required Krw≈0.45 at residual  |
| test_30037_c1_slash | c1 | deck_structure | fluid_density | faulty | yes | yes | 0.000 | The DENSITY keyword is missing its terminating '/', causing extra numbers from the following ROCK line to be read and leading to a 'too many |
| test_30038_c2_dimens_mismatch | c2 | grid_and_wells | grid_and_wells | faulty | yes | yes | 0.000 | DIMENS declares 4 layers while PORO and PERM arrays contain data for 3 layers, causing a cell count mismatch. |
| test_30039_c3_bo_increasing | c3 | convergence | deck_structure | healthy | no | no | - | PVDO pressure values are listed in ascending order; OPM Flow requires descending pressures, causing a non‑monotonic error. |
| test_30040_c4_unit_swap | c4 | unit_system | contact_depth | faulty | no | yes | 0.619 | Water level depth in EQUIL is set above the reservoir (7093.2 ft), causing the entire model to be water saturated; set water level to 0 (no  |
| test_30041_c5_perm_div1000 | c5 | permeability_scale | fluid_density | faulty | no | yes | 0.778 | Water density is incorrectly set to 0.9 kg/m³ due to wrong ordering in the DENSITY keyword. |
| test_30042_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | Oil density is greater than water density, making oil heavier than water and resulting in no oil production. |
| test_30043_c7_water_visc_pas | c7 | viscosity_scale | contact_depth | faulty | no | yes | 0.409 | EQUIL sets water saturation at the oil‑water contact to zero instead of the connate water saturation (0.25) required by the reservoir descri |
| test_30044_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | no | yes | 2.529 | EQUIL uses oil and water column depths in feet despite METRIC units, placing the water column far below the reservoir and preventing water p |
| test_30045_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 7.735 | EQUIL keyword has wrong water/oil contact depths and oil pressure set to zero, causing an unrealistic initial pressure distribution. |
| test_30046_c1_typo | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | Keyword DENSTIY is misspelled; should be DENSITY. |
| test_30047_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | healthy | yes | yes | 0.000 | DIMENS declares 4 layers while PORO, PERMX, etc. contain only 330 values (3 layers). |
| test_30048_c3_bo_increasing | c3 | convergence | fluid_density | faulty | yes | yes | 0.000 | PVDO oil formation volume factor values increase with pressure, violating the required monotonic decrease. |
| test_30049_c4_unit_swap | c4 | unit_system | contact_depth | faulty | no | no | - | EQUIL defines a contact depth (1928 m) above the reservoir top and zero pressures, giving an impossible initial pressure distribution. |
| test_30050_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | Horizontal permeabilities are three orders of magnitude too high (given in D rather than mD). |
| test_30051_c6_density_swap | c6 | fluid_density | relperm_endpoint | faulty | no | no | - | EQUIL sets water saturation at the oil‑water contact to zero (and uses an incorrect reference depth), initializing the reservoir fully water |
| test_30052_c7_oil_visc_pas | c7 | viscosity_scale | viscosity_scale | faulty | yes | yes | 0.000 | Oil viscosity values in PVDO are off by a factor of 1000 (units mismatch). |
| test_30053_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | no | no | - | EQUIL card incorrectly specifies depth, pressure and saturation values, so the oil‑water contact is not set as intended. |
| test_30054_healthy_healthy | healthy | healthy | contact_depth | faulty | no | no | - | The EQUIL card has pressure and depth swapped, giving an incorrect initial pressure distribution. |
| test_30055_c1_typo | c1 | deck_structure | deck_structure | faulty | no | no | - | Keyword DENSTIY is misspelled (should be DENSITY) and WELLDIMS limits the number of completions per well to 1, which is too low for the defi |
| test_30056_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | healthy | yes | yes | 0.000 | DIMENS specifies 4 layers while the property arrays (PORO, PERMX, etc.) contain only 3 layers of data, causing a size mismatch. |
| test_30057_c3_bo_increasing | c3 | convergence | deck_structure | healthy | no | no | - | PVDO table had oil formation volume factor (Bo) increasing with pressure, violating the required monotonic decrease. |
| test_30058_c4_unit_swap | c4 | unit_system | unit_system | faulty | yes | yes | 0.000 | Unit system declared as FIELD but all dimensional data (depths, pressures, densities) are in metric units. |
| test_30059_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | PERMX values are three orders of magnitude too high relative to the intended 30–1200 mD range, requiring scaling down. |
| test_30060_c6_density_swap | c6 | fluid_density | contact_depth | faulty | no | yes | 0.224 | EQUIL incorrectly defines the gas‑oil contact depth and water saturation, initializing the reservoir as water‑saturated and yielding zero oi |
| test_30061_c7_water_visc_pas | c7 | viscosity_scale | contact_depth | faulty | no | yes | 1.227 | The EQUIL datum depth is shallower than the water‑oil contact, causing the whole reservoir to be initialized water‑saturated. |
| test_30062_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | EQUIL water‑oil contact depth is given in feet, placing the contact far below the reservoir and missing the intended water zone. |
| test_30063_healthy_healthy | healthy | healthy | grid_and_wells | faulty | no | yes | 0.000 | BOX limits the model to only the top layer, omitting the lower water zone and contradicting the 4‑layer reservoir described in the brief. |
| test_30064_c1_slash | c1 | deck_structure | deck_structure | faulty | yes | yes | 0.000 | Missing terminating '/' for the DENSITY keyword causes a parsing error (too many items). |
| test_30065_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | faulty | yes | yes | 0.000 | DIMENS specifies 5 layers while PORO, PERMX, and other property arrays contain 616 values for 4 layers, causing a size mismatch. |
| test_30066_c3_bo_increasing | c3 | convergence | viscosity_scale | healthy | no | no | - | PVDO table had formation volume factor and viscosity increasing with pressure, violating monotonicity; corrected Bo and mu to decrease with  |
| test_30067_c4_unit_swap | c4 | unit_system | deck_structure | faulty | no | no | - | The EQUIL keyword has depth and pressure swapped, causing the reservoir to start fully water‑saturated and no oil production. |
| test_30068_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | Horizontal permeability (PERMX) values are three orders of magnitude too high, exceeding the intended 80‑800 mD range. |
| test_30069_c6_density_swap | c6 | fluid_density | contact_depth | faulty | no | yes | 6.425 | EQUIL card misordered, giving unrealistic saturations and a fully water‑saturated initial condition. |
| test_30070_c7_oil_visc_pas | c7 | viscosity_scale | grid_and_wells | faulty | no | yes | 112.904 | BOX limits the model to only the first layer, but the brief specifies a three‑layer reservoir. |
| test_30071_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | no | no | - | EQUIL mis‑specifies pressure/depth order and gives a negative OWC depth, leading to an all‑water initial condition. |
| test_30072_healthy_healthy | healthy | healthy | grid_and_wells | faulty | no | yes | 0.000 | BOX limits the model to K=1, removing the lower two layers required for the three‑layer reservoir described. |
| test_30073_c1_section | c1 | deck_structure | deck_structure | healthy | yes | yes | 0.000 | SWOF table was incorrectly placed in the GRID section; moved it to the PROPS section. |
| test_30074_c2_completion_outside | c2 | grid_and_wells | grid_and_wells | faulty | yes | yes | 0.000 | Producer completion uses i=15, which is outside the grid dimensions, causing incorrect well placement. |
| test_30075_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | The water injection rate (8.69e+06 STB/d) and BHP (5.1e5 psi) are far too high, causing pressure blow‑up and solver convergence failures. |
| test_30076_c4_unit_swap | c4 | unit_system | contact_depth | faulty | no | yes | 0.533 | The EQUIL keyword incorrectly includes a gas contact depth and zero water saturation, leaving the reservoir fully water‑saturated. |
| test_30077_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | PERMX values are three orders of magnitude too high (30 000–800 000 md) compared with the expected 30–800 md range. |
| test_30078_c6_density_swap | c6 | fluid_density | contact_depth | faulty | no | yes | 1.011 | EQUIL contains a non‑zero gas‑oil contact depth (4858.9 ft) despite no gas, initializing the reservoir as water‑filled. |
| test_30079_c7_oil_visc_pas | c7 | viscosity_scale | contact_depth | faulty | no | yes | 1.924 | EQUIL card sets water saturation at the oil‑water contact to 0 instead of 1, implying no water present at the contact. |
| test_30080_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | no | yes | 0.963 | EQUIL defines an incorrect water‑oil contact depth and unrealistic gradient, resulting in a fully water‑saturated initial state and no oil p |
| test_30081_healthy_healthy | healthy | healthy | unit_system | faulty | no | no | - | EQUIL contains an oil pressure value (1959.5) that is inconsistent with the metric unit system and the expected reservoir pressure (~207 bar |
| test_30082_c1_section | c1 | deck_structure | deck_structure | faulty | no | no | - | The GRID block is never terminated and a stray INIT keyword appears before the grid geometry, causing SWOF to be parsed inside the GRID sect |
| test_30083_c2_dimens_mismatch | c2 | grid_and_wells | deck_structure | healthy | yes | yes | 0.000 | Number of layers in DIMENS (4) did not match the number of property entries (330), causing a size mismatch. |
| test_30085_c4_unit_swap | c4 | unit_system | contact_depth | faulty | no | no | - | EQUIL datum pressure and depth are swapped, initializing the reservoir as fully water‑saturated. |
| test_30086_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | Horizontal permeability values are three orders of magnitude too high (20 k‑434 k md) and exceed the expected 20‑600 md range. |
| test_30087_c6_density_swap | c6 | fluid_density | fluid_density | faulty | yes | yes | 0.000 | Oil and water densities are swapped, putting water at the top and eliminating oil production. |
| test_30088_c7_water_visc_pas | c7 | viscosity_scale | grid_and_wells | faulty | no | yes | 0.858 | BOX keyword limits the model to layer 1 only, omitting layers 2‑3 and placing the water‑oil contact outside the simulated domain. |
| test_30089_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | no | yes | 0.964 | The EQUIL keyword defines a water column that fills the entire reservoir, placing the oil‑water contact incorrectly and resulting in 100% wa |
| test_30090_healthy_healthy | healthy | healthy | grid_and_wells | faulty | no | yes | 0.000 | BOX limits the model to only the top layer, preventing injection in all layers as intended. |
| test_30091_c1_slash | c1 | deck_structure | fluid_density | faulty | yes | yes | 0.000 | Missing '/' terminator after DENSITY keyword caused the following ROCK line to be parsed as part of DENSITY. |
| test_30092_c2_completion_outside | c2 | grid_and_wells | grid_and_wells | faulty | yes | yes | 0.000 | Producer completion uses I-index 15, which is outside the grid (max I=14), so the well is not correctly placed above the oil‑water contact. |
| test_30093_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | Water injection rate is three orders of magnitude too high, causing imbalance and solver convergence failures. |
| test_30094_c4_unit_swap | c4 | unit_system | contact_depth | faulty | no | yes | 1.295 | The EQUIL card has pressure and depth values swapped, causing the reservoir to be initialized as fully water‑filled. |
| test_30095_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | PERMX values are about three orders of magnitude too high, exceeding the 80‑1200 mD range specified in the brief. |
| test_30096_c6_density_swap | c6 | fluid_density | contact_depth | faulty | no | yes | 3.570 | EQUIL defines the water column incorrectly, making the whole reservoir water‑saturated and preventing oil production. |
| test_30097_c7_water_visc_pas | c7 | viscosity_scale | grid_and_wells | faulty | no | yes | 1.181 | BOX limits the model to only one active layer, contradicting the intended 5‑layer reservoir. |
| test_30098_c8_owc_wrong_unit | c8 | contact_depth | contact_depth | faulty | yes | yes | 0.000 | EQUIL water‑oil contact depth is set incorrectly, making the whole reservoir water saturated and yielding zero oil production |
| test_30099_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.408 | Water and oil densities are swapped; oil should be lighter than water. |
| test_30100_c1_typo | c1 | deck_structure | deck_structure | healthy | no | no | - | Keyword 'DENSTIY' is misspelled; rename it to 'DENSTY' so the parser can read the fluid densities. |
| test_30101_c2_completion_outside | c2 | grid_and_wells | grid_and_wells | faulty | yes | yes | 0.000 | The producer COMPDAT entry uses I=14, which exceeds the grid dimension (max I=13); it should be I=13. |
| test_30102_c3_inj_rate_x1000 | c3 | convergence | contact_depth | faulty | no | yes | 340.226 | EQUIL water and oil contact depths are reversed and a gas contact is defined for a dead‑oil reservoir. |
| test_30103_c4_unit_swap | c4 | unit_system | contact_depth | faulty | no | yes | 0.846 | EQUIL sets zero oil pressure at the oil‑water contact, giving a non‑hydrostatic initial condition; the oil pressure at the contact should ma |
| test_30104_c5_perm_x1000 | c5 | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | Horizontal permeability values are three orders of magnitude too high; scale PERMX to the intended 30‑600 mD range (PERMY and PERMZ are copi |
| test_30105_c6_density_swap | c6 | fluid_density | contact_depth | faulty | no | yes | 3.490 | EQUIL keyword incorrectly defines water saturation and the oil‑water contact depth, resulting in a fully water‑saturated initial condition. |
| test_30106_c7_oil_visc_pas | c7 | viscosity_scale | contact_depth | faulty | no | yes | 4.392 | EQUIL sets water saturation below the oil‑water contact to 0 instead of 1, leaving the water zone initially dry. |
| test_30107_c8_owc_elevation | c8 | contact_depth | contact_depth | faulty | no | yes | 4.905 | The EQUIL keyword contains an extraneous gas‑oil contact depth (6407.5 ft), creating a spurious gas cap and leaving the reservoir water‑fill |
| test_30108_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | yes | 0.000 | Water relative permeability at residual oil (Sw≈0.25) is set to 0.0005 instead of the required 0.5. |
| test_30111_c3_bo_increasing | c3 | convergence | deck_structure | faulty | no | no | - | PVDO table values increase with pressure (Bo and viscosity), violating the required monotonic relationship and causing a parsing error. |
| test_30117_healthy_healthy | healthy | healthy | grid_and_wells | faulty | no | yes | 0.998 | Production well THP of 1541.8 psi is too low, limiting liquid production and preventing the intended balanced waterflood. |
| test_30126_healthy_healthy | healthy | healthy | unit_system | faulty | no | no | - | Oil pressure in EQUIL is given in bar at ~2350 bar instead of the intended ~243 bar, a unit mismatch. |
| test_30129_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | Water injection rate and BHP are orders of magnitude too high, causing solver convergence failures. |
| test_30135_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 5.160 | The EQUIL keyword mis‑specifies the oil‑water contact depth and assigns zero pressure, making the initial reservoir water‑saturated. |
| test_30138_c3_inj_rate_x1000 | c3 | convergence | convergence | faulty | yes | yes | 0.000 | Injection rate is three orders of magnitude too high, causing solver divergence. |
| test_30144_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 5.818 | EQUIL keyword misorders pressure, depth and water‑oil contact values, giving an incorrect initial water distribution. |
| test_30146_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 2.387 | EQUIL incorrectly defines a non‑zero gas‑oil contact depth and zero water saturation at the datum, conflicting with the gas‑free, 0.20 conna |
| test_30148_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | yes | 0.470 | SWOF water relative permeability at the residual oil saturation (Sw≈0.24) is 0.00033 instead of the required 0.33, violating the core analys |
| test_30150_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | yes | 0.256 | Water relative permeability at the residual‑oil saturation (S_w≈0.8) is 0.5578 instead of the intended 0.40. |
| test_30152_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.373 | Water and gas densities are swapped in the DENSITY keyword (order should be oil, gas, water). |
| test_30154_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 77.690 | EQUIL keyword has oil and water pressures and depths swapped, placing the oil‑water contact at ~171 m instead of the intended 1596.8 m. |
| test_30155_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 0.000 | EQUIL's water saturation at the oil‑water contact is set to 1647 instead of the expected 0.23 (connate water saturation). |
| test_30156_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 0.000 | EQUIL has temperature set to 1865°C and datum depth to 0, giving an unrealistic initial saturation distribution and excessive water cut. |
| hard_40000_healthy_healthy | healthy | healthy | ['relperm_endpoint', 'contact_depth'] | faulty | no | yes | 0.354 | The water relative permeability at the residual oil saturation is incorrect and the EQUIL keyword contains extra gas‑related depth values th |
| hard_40001_two_fault_perm_x1000_owc_elevation | two_fault | ['permeability_scale', 'contact_depth'] | ['contact_depth', 'permeability_scale'] | faulty | no | yes | 28.505 | EQUIL defines pressure and oil‑water contact depth incorrectly, yielding a fully water‑saturated initial state, and PERMX values are orders  |
| hard_40002_unit_slip_equil_pressure_unit | unit_slip | unit_system | ['contact_depth', 'relperm_endpoint'] | faulty | no | no | - | Oil-water contact depth and relative permeability endpoints are incorrectly defined. |
| hard_40003_owc_layer_owc_layer_up | owc_layer | contact_depth | ['contact_depth'] | faulty | no | no | - | The EQUIL keyword sets an incorrect oil‑water contact depth (1890.6 m) and invalid saturation values, placing the contact in the wrong reser |
| hard_40004_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['relperm_endpoint', 'viscosity_scale'] | faulty | no | yes | 0.937 | Water relative permeability at residual oil saturation is too low and water viscosity/compressibility are swapped in PVTW. |
| hard_40005_healthy_healthy | healthy | healthy | relperm_endpoint | faulty | no | yes | 0.044 | EQUIL sets water saturation at the oil‑water contact to 0 instead of the required connate water saturation of 0.22, violating the reservoir  |
| hard_40006_two_fault_perm_div1000_oil_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | ['permeability_scale', 'viscosity_scale', 'contact_depth'] | faulty | no | no | - | Permeability and oil viscosity values are off by a factor of 1000 and the EQUIL water level depth is set above the reservoir, violating the  |
| hard_40007_unit_slip_inj_rate_unit | unit_slip | unit_system | ['deck_structure'] | faulty | no | yes | 0.969 | Injection rate and pressure limits are unrealistic and injection far exceeds production, violating the intended balanced waterflood. |
| hard_40008_owc_layer_owc_layer_up | owc_layer | contact_depth | ['contact_depth'] | faulty | no | no | - | The EQUIL keyword is malformed and does not correctly define the oil‑water contact at the intended depth (~2436 m). |
| hard_40009_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | relperm_endpoint | faulty | yes | yes | 0.000 | Water relative permeability at residual oil saturation is too low (0.25 instead of the required 0.50). |
| hard_40010_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 5.108 | EQUIL keyword has water pressure and depth values swapped, mis‑positioning the oil‑water contact and giving unrealistic pressures. |
| hard_40011_two_fault_density_swap_owc_elevation | two_fault | ['fluid_density', 'contact_depth'] | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.436 | Oil and water densities are swapped and the water‑oil contact depth is negative, resulting in an unphysical pressure setup. |
| hard_40012_unit_slip_inj_rate_unit | unit_slip | unit_system | ['deck_structure'] | faulty | no | yes | 0.514 | The TSTEP schedule sums to 2520 days, exceeding the 5‑year (≈1825 days) period described in the brief. |
| hard_40013_owc_layer_owc_layer_down | owc_layer | contact_depth | ['grid_and_wells', 'contact_depth'] | faulty | no | no | - | BOX limits the model to a single layer and EQUIL uses an incorrect oil‑water contact depth. |
| hard_40014_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['relperm_endpoint', 'contact_depth'] | faulty | no | yes | 1.351 | Water relative permeability at Sw≈0.8 is only 0.15 (should be 0.30) and EQUIL incorrectly uses the oil‑water contact depth as oil pressure,  |
| hard_40015_healthy_healthy | healthy | healthy | fluid_density | faulty | no | yes | 0.000 | The EQUIL keyword uses an unrealistic water density of 1480 kg/m3, which contradicts the brine density of ~1034 kg/m3 and normal water prope |
| hard_40016_two_fault_density_swap_perm_x1000 | two_fault | ['fluid_density', 'permeability_scale'] | ['permeability_scale', 'contact_depth', 'fluid_density'] | faulty | no | yes | 8.359 | EQUIL depth and water saturation are mis‑specified, permeability values are three orders of magnitude too high, and oil/water densities are  |
| hard_40017_unit_slip_density_unit | unit_slip | unit_system | ['grid_and_wells', 'contact_depth', 'fluid_density', 'unit_system'] | faulty | no | no | - | The EQUIL water‑oil contact and active layer range are incorrect, and the fluid density and PVTW temperature units are unrealistic, resultin |
| hard_40019_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['grid_and_wells', 'relperm_endpoint', 'deck_structure'] | faulty | yes | yes | 0.000 | BOX limits the model to a single layer, water relative permeability at residual oil is too low (KRW = 0.175 instead of 0.35), and the stray  |
| hard_40020_healthy_healthy | healthy | healthy | contact_depth | faulty | no | yes | 1.965 | EQUIL keyword has depth and pressure values swapped and an invalid water‑oil contact depth, resulting in an incorrect hydrostatic pressure i |
| hard_40021_two_fault_perm_x1000_water_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | permeability_scale | faulty | no | yes | 3.937 | PERMX values are in Darcy (≈20–1200 D) instead of the expected 20–1200 mD, making permeability far too high. |
| hard_40022_unit_slip_inj_rate_unit | unit_slip | unit_system | ['grid_and_wells', 'deck_structure', 'unit_system', 'contact_depth'] | faulty | no | yes | 19.009 | The model was limited to a single layer by the BOX keyword, EQUIL values were misordered causing incorrect pressure/depth, ROCK data order w |
| hard_40023_owc_layer_owc_layer_up | owc_layer | contact_depth | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.396 | The DENSITY keyword has water and oil densities reversed and the EQUIL oil‑water contact depth is set too shallow (should be 8190.3 ft). |
| hard_40024_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['relperm_endpoint', 'contact_depth'] | faulty | no | yes | 0.497 | Water relative permeability at residual oil (Sw≈0.84) is too low and the EQUIL card incorrectly defines a gas contact, contradicting the no‑ |
| hard_40025_healthy_healthy | healthy | healthy | ['contact_depth', 'grid_and_wells'] | faulty | no | yes | 0.959 | The EQUIL card has pressure and depth swapped and contains an extraneous depth entry, and the producer well is completed into a layer that i |
| hard_40026_two_fault_perm_x1000_oil_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | ['permeability_scale', 'viscosity_scale', 'contact_depth'] | faulty | no | yes | 0.002 | Permeability values were three orders of magnitude too high, oil viscosity three orders of magnitude too low, and the oil‑water contact dept |
| hard_40027_unit_slip_tops_unit | unit_slip | unit_system | ['contact_depth', 'grid_and_wells'] | faulty | no | no | - | EQUIL and TOPS depths are inconsistent with the reservoir geometry, putting the oil‑water contact far below the model and yielding no oil pr |
| hard_40028_owc_layer_owc_layer_up | owc_layer | contact_depth | ['grid_and_wells', 'contact_depth', 'viscosity_scale'] | faulty | no | no | - | BOX limits the model to a single layer, EQUIL swaps pressure/depth and mis‑places fluid contacts (no oil‑water contact), and PVTW has water  |
| hard_40029_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['grid_and_wells', 'relperm_endpoint', 'contact_depth'] | faulty | no | no | - | BOX limits the model to a single layer, SWOF relperm endpoints are swapped (and water kr at Sor is too low), and EQUIL has pressure/depth pa |
| hard_40030_healthy_healthy | healthy | healthy | ['deck_structure'] | faulty | no | yes | 0.167 | The EQUIL keyword uses zero water and oil gradients (and an erroneous gas gradient), giving an unrealistic pressure distribution. |
| hard_40031_two_fault_owc_elevation_density_swap | two_fault | ['contact_depth', 'fluid_density'] | ['fluid_density', 'contact_depth'] | faulty | no | yes | 0.943 | EQUIL data were mis‑ordered and used a negative water‑oil contact depth, and DENSITY values for oil and water were swapped, giving wrong ini |
| hard_40032_unit_slip_inj_rate_unit | unit_slip | unit_system | ['fluid_density', 'contact_depth'] | faulty | no | yes | 5.894 | Oil and water densities are swapped and the EQUIL card mixes up pressure and datum depth, giving an unrealistic pressure field. |
| hard_40033_owc_layer_owc_layer_up | owc_layer | contact_depth | contact_depth | faulty | no | yes | 5.800 | The EQUIL card places the oil‑water contact far too shallow and includes bogus gas‑oil and water‑column depths, causing an initially water‑f |
| hard_40034_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['relperm_endpoint', 'contact_depth'] | faulty | no | yes | 3.671 | Water relative permeability at residual oil is too low and the EQUIL contact depths are mis‑specified (temperature and contact depths are mi |
| hard_40035_healthy_healthy | healthy | healthy | ['fluid_density', 'viscosity_scale'] | faulty | no | no | - | The PVTW and SWOF tables contain misordered and unrealistic water viscosity values, causing incorrect fluid properties. |
| hard_40036_two_fault_perm_x1000_owc_elevation | two_fault | ['permeability_scale', 'contact_depth'] | ['permeability_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | PERMX values are three orders of magnitude too high and the EQUIL water‑oil contact depth is negative (and pressure at the contact unrealist |
| hard_40037_unit_slip_equil_pressure_unit | unit_slip | unit_system | ['unit_system', 'contact_depth'] | faulty | no | yes | 0.252 | EQUIL uses psi units and reversed water/oil depth ordering, giving an unrealistic ~3285 bar pressure and wrong saturation distribution, caus |
| hard_40038_owc_layer_owc_layer_down | owc_layer | contact_depth | viscosity_scale | faulty | no | no | - | The PVTW entry has water compressibility and viscosity swapped, giving an unphysically high water compressibility and near‑zero viscosity. |
| hard_40039_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | ['relperm_endpoint', 'fluid_density'] | faulty | no | yes | 0.390 | Water relative permeability at residual oil is too low (0.275 vs required 0.55) and the water and oil densities are swapped, giving water li |
| hard_40043_owc_layer_owc_layer_up | owc_layer | contact_depth | contact_depth | faulty | no | yes | 5.704 | The EQUIL keyword has pressure, depth and water saturation values swapped and an incorrect oil‑water contact depth, causing the reservoir to |
