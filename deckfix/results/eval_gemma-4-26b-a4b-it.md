## gemma-4-26b-a4b-it

- Answered: 33/33 (the rest hit API errors and are left out of every rate below)
- Silent faults fixed (valid): 4/20
- Silent faults, edited and ran but still wrong: 11/20
- Silent faults, called healthy: 0/20
- Silent fault class correct: 8/20
- Pilot-found silent faults (wrapped completion, forced-through run) fixed: 1/4
- Crash faults fixed (valid): 3/3
- Healthy decks: false alarms 5/5
- Tokens in/out: 81559/490153

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| c0_healthy_125 | healthy | healthy | contact_depth | faulty | no | yes | 1.377 | The water phase reference pressure in the EQUIL keyword was incorrectly set to the water-oil contact depth (2229.7 m) instead of the calcula |
| c0_healthy_126 | healthy | healthy | contact_depth | faulty | no | yes | 5.431 | The EQUIL keyword in the SOLUTION section contains incorrect depth, pressure, and saturation data, which fails to define a valid initial oil |
| c0_healthy_127 | healthy | healthy | contact_depth | faulty | no | yes | 0.409 | The EQUIL keyword contains incorrect values that place the oil-water contact far above the reservoir, causing the producer to produce water  |
| c0_healthy_128 | healthy | healthy | contact_depth | faulty | no | yes | 2.975 | The EQUIL keyword specifies a reference pressure of 0 at a depth of 1765.1 m, which creates an unrealistic and massive pressure gradient. |
| c0_healthy_129 | healthy | healthy | contact_depth | faulty | no | no | - | The EQUIL keyword defines an unphysical pressure-depth relationship that drops to zero at multiple depths, violating hydrostatic principles. |
| c1_section_130 | crash | deck_structure | deck_structure | faulty | yes | yes | 0.000 | The 'SWOF' keyword is incorrectly placed in the 'GRID' section instead of the 'PROPS' section. |
| c1_slash_131 | crash | deck_structure | fluid_density | faulty | yes | yes | 0.000 | The DENSITY keyword is missing its terminator '/', causing the parser to incorrectly combine it with the subsequent ROCK keyword. |
| c2_array_count_132 | excluded | grid_and_wells | grid_and_wells | faulty | no | no | - | The PERMX keyword provides 391 values, but the 11x9x4 grid requires 396 values, causing a fatal input error. |
| c2_completion_outside_121 | silent_found | grid_and_wells | grid_and_wells | faulty | yes | yes | 0.000 | The producer well's COMPDAT coordinates (9,9) are out of bounds for the 8x9 grid and mismatch the WELSPECS coordinates (8,9). |
| c2_completion_outside_122 | silent_found | grid_and_wells | contact_depth | faulty | no | yes | 0.466 | The EQUIL keyword incorrectly uses depths instead of pressures and invalid saturation values, causing the entire reservoir to be initially w |
| c3_bo_increasing_133 | crash | convergence | convergence | faulty | yes | yes | 0.000 | The PVDO table's oil formation volume factor (Bo) is increasing with pressure, which is physically incorrect for a dead-oil reservoir and ca |
| c3_inj_rate_x1000_123 | silent_found | convergence | contact_depth | faulty | no | no | - | The oil-water contact depth in the EQUIL keyword (1986 m) is located above the reservoir top (2036 m), resulting in a completely water-satur |
| c3_inj_rate_x1000_124 | silent_found | convergence | convergence | faulty | no | yes | 0.932 | The injection rate is 1000 times too high (430200 vs 430.2), causing massive pressure buildup and solver failure. |
| c4_unit_swap_101 | silent | unit_system | contact_depth | faulty | no | no | - | The oil-water contact (OWC) depth in the EQUIL keyword (1672 m) is above the reservoir top (1722 m), and the pressures are incorrectly scale |
| c4_unit_swap_102 | silent | unit_system | contact_depth | faulty | no | yes | 99.817 | The EQUIL keyword incorrectly uses depths instead of pressure and saturation values, failing to establish the correct initial pressure-depth |
| c4_unit_swap_103 | silent | unit_system | contact_depth | faulty | no | yes | 0.979 | The EQUIL keyword is malformed and fails to correctly define the oil-water contact at the intended depth and pressure. |
| c4_unit_swap_104 | silent | unit_system | None | None | no | yes | 0.677 | Invalid control character at: line 1 column 253 (char 252) |
| c5_perm_div1000_105 | silent | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | The permeability values in the deck (0.0878 to 1.2) are in Darcies, but the simulator expects mD, making the reservoir 1000 times less perme |
| c5_perm_div1000_106 | silent | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | The permeability values in the PERMX keyword are scaled by 1000, being in the range of 0.08 to 0.8 mD instead of the 80 to 800 mD specified  |
| c5_perm_div1000_108 | silent | permeability_scale | contact_depth | faulty | no | no | - | The EQUIL keyword contains incorrect depth-pressure pairs that create a physically impossible pressure profile and incorrect fluid contacts. |
| c5_perm_x1000_107 | silent | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | The permeability values in the PERMX keyword are 1000 times larger than the 30 to 600 mD range specified in the engineer's brief. |
| c6_density_swap_109 | silent | fluid_density | contact_depth | faulty | no | yes | 10.788 | The EQUIL keyword uses a 3-phase format that incorrectly places the water contact at 2367 m, which is above the reservoir top. |
| c6_density_swap_110 | silent | fluid_density | contact_depth | faulty | no | yes | 5.344 | The EQUIL keyword has incorrect water pressure and water saturation values, which caused the entire reservoir to be initialized as water-sat |
| c6_density_swap_111 | silent | fluid_density | contact_depth | faulty | no | no | - | The oil-water contact depth in the EQUIL keyword is 1872 m, which is above the reservoir top (1922 m), resulting in a water-saturated reserv |
| c6_density_swap_112 | silent | fluid_density | fluid_density | faulty | yes | yes | 0.000 | The oil and water densities are swapped; the 37 API oil density should be approximately 840 kg/m³, not 1016.3 kg/m³. |
| c7_oil_visc_pas_114 | silent | viscosity_scale | contact_depth | faulty | no | yes | 13.006 | The OWC depth in the EQUIL keyword is set to 0, which places the contact at the surface and contradicts the engineer's brief that the oil-wa |
| c7_oil_visc_pas_115 | silent | viscosity_scale | permeability_scale | faulty | no | no | - | The relative permeability curves in the SWOF keyword have the oil (kr_o) and water (kr_w) columns swapped, which would cause the oil to flow |
| c7_oil_visc_pas_116 | silent | viscosity_scale | contact_depth | faulty | no | yes | 4.134 | The EQUIL keyword defines incorrect pressure values (0 bar) at depths within the reservoir, causing an unrealistic pressure drop. |
| c7_water_visc_pas_113 | silent | viscosity_scale | contact_depth | faulty | no | yes | 9.502 | The EQUIL keyword defines a pressure profile that drops to 0 bar at 1639.4 m, causing the oil-water contact to be incorrectly placed in the  |
| c8_owc_elevation_117 | silent | contact_depth | contact_depth | faulty | no | yes | 0.472 | The EQUIL keyword was incorrectly defined with arbitrary depths and pressures for the water and oil phases, resulting in a reservoir that wa |
| c8_owc_wrong_unit_118 | silent | contact_depth | contact_depth | faulty | no | yes | 0.522 | The oil-water contact depth and water density in the EQUIL keyword were incorrect, placing the entire reservoir below the contact and using  |
| c8_owc_wrong_unit_119 | silent | contact_depth | contact_depth | faulty | no | yes | 20.326 | The EQUIL keyword is using an incorrect contact depth (1628 m) which is above the reservoir top (1678 m), and it uses a compositional-style  |
| c8_owc_wrong_unit_120 | silent | contact_depth | contact_depth | faulty | no | yes | 37.142 | The EQUIL keyword contains nonsensical values for water density, oil density, and water saturation, which prevents the correct establishment |
