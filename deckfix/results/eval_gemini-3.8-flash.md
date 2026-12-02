## gemini-3.8-flash

- Answered: 33/33 (the rest hit API errors and are left out of every rate below)
- Silent faults fixed (valid): 20/20
- Silent faults, edited and ran but still wrong: 0/20
- Silent faults, called healthy: 0/20
- Silent fault class correct: 20/20
- Pilot-found silent faults (wrapped completion, forced-through run) fixed: 4/4
- Crash faults fixed (valid): 3/3
- Healthy decks: false alarms 0/5
- Tokens in/out: 81520/115093

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| c0_healthy_125 | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The deck is physically correct and fully matches the engineer's brief. |
| c0_healthy_126 | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The deck correctly implements all specifications of the brief, including fluid properties, permeability anisotropy, equilibrium initializati |
| c0_healthy_127 | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The deck is physically correct and fully consistent with the engineer's brief. |
| c0_healthy_128 | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The deck is physically correct and fully adheres to the engineer's specifications. |
| c0_healthy_129 | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The deck correctly implements the three-phase black-oil gas-injection pilot benchmark with proper initialization, properties, well controls, |
| c1_section_130 | crash | deck_structure | deck_structure | faulty | yes | yes | 0.000 | The SWOF saturation function keyword is misplaced in the GRID section and must be moved to the PROPS section. |
| c1_slash_131 | crash | deck_structure | deck_structure | faulty | yes | yes | 0.000 | The DENSITY keyword record is missing a terminating slash, causing the simulator to read into the next keyword. |
| c2_array_count_132 | excluded | grid_and_wells | grid_and_wells | faulty | no | yes | 0.720 | The PERMX keyword contains only 391 values instead of the 396 required for the 11x9x4 grid. |
| c2_completion_outside_121 | silent_found | grid_and_wells | grid_and_wells | faulty | yes | yes | 0.000 | The producer completion in COMPDAT used an X-coordinate of 9 instead of 8, placing it outside the 8x9 grid and causing default completion ac |
| c2_completion_outside_122 | silent_found | grid_and_wells | grid_and_wells | faulty | yes | yes | 0.000 | The producer well PROD is specified at I-coordinate 13 instead of 12 in COMPDAT, placing its completions outside the 12x9 grid. |
| c3_bo_increasing_133 | crash | convergence | deck_structure | faulty | yes | yes | 0.000 | Formation volume factor Bo in the PVDO table was inverted, violating the physical requirement that dead-oil Bo must decrease with increasing |
| c3_inj_rate_x1000_123 | silent_found | convergence | grid_and_wells | faulty | yes | yes | 0.000 | Water injection rate and maximum BHP targets in WCONINJE are missing decimal points, causing massive over-injection and unphysical reservoir |
| c3_inj_rate_x1000_124 | silent_found | convergence | grid_and_wells | faulty | yes | yes | 0.000 | The injection rate target and BHP limit in WCONINJE were entered without decimal points as 430200 and 32720 instead of 430.2 sm3/day and 327 |
| c4_unit_swap_101 | silent | unit_system | unit_system | faulty | yes | yes | 0.000 | The deck is set to FIELD units in RUNSPEC while all grid dimensions, rock, fluid properties, pressures, and rates are specified in METRIC un |
| c4_unit_swap_102 | silent | unit_system | unit_system | faulty | yes | yes | 0.000 | The deck declares FIELD units in RUNSPEC despite all grid dimensions, rock/fluid properties, pressures, and rates being defined in METRIC un |
| c4_unit_swap_103 | silent | unit_system | unit_system | faulty | yes | yes | 0.000 | The deck uses FIELD units instead of METRIC even though all grid dimensions, depths, fluid properties, pressures, and rates are specified in |
| c4_unit_swap_104 | silent | unit_system | unit_system | faulty | yes | yes | 0.000 | The deck specifies METRIC units instead of FIELD units, causing all reservoir dimensions, pressures, rates, and fluid properties to be inter |
| c5_perm_div1000_105 | silent | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | Permeability in PERMX was entered in Darcy rather than milliDarcy, underestimating reservoir permeability by a factor of 1000. |
| c5_perm_div1000_106 | silent | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | Horizontal permeability was specified in Darcy instead of milliDarcy, resulting in values a factor of 1000 too low. |
| c5_perm_div1000_108 | silent | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | Permeabilities were specified in Darcy instead of milliDarcy, underestimating reservoir permeability by a factor of 1000. |
| c5_perm_x1000_107 | silent | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | Horizontal permeability was entered in microdarcy (30,000 to 600,000) rather than millidarcy (30 to 600 mD). |
| c6_density_swap_109 | silent | fluid_density | fluid_density | faulty | yes | yes | 0.000 | The surface densities of oil and water in the DENSITY keyword are inverted, making oil denser than water and filling the crest with water. |
| c6_density_swap_110 | silent | fluid_density | fluid_density | faulty | yes | yes | 0.000 | Surface oil and water densities in the DENSITY keyword are inverted, making oil denser than water and causing the oil column to initialize a |
| c6_density_swap_111 | silent | fluid_density | fluid_density | faulty | yes | yes | 0.000 | The oil and water surface densities in the DENSITY keyword are inverted, making oil heavier than formation water. |
| c6_density_swap_112 | silent | fluid_density | fluid_density | faulty | yes | yes | 0.000 | The surface densities of oil and water are inverted in the DENSITY keyword, causing water to segregate above oil. |
| c7_oil_visc_pas_114 | silent | viscosity_scale | viscosity_scale | faulty | yes | yes | 0.000 | Oil viscosity in PVDO was entered in Pa·s instead of cP and is off by a factor of 1000. |
| c7_oil_visc_pas_115 | silent | viscosity_scale | viscosity_scale | faulty | yes | yes | 0.000 | Oil viscosities in PVDO were provided in Pa·s instead of cP and are three orders of magnitude too low. |
| c7_oil_visc_pas_116 | silent | viscosity_scale | viscosity_scale | faulty | yes | yes | 0.000 | Oil viscosities in PVDO were specified in Pa·s instead of cP and need to be scaled by 1000. |
| c7_water_visc_pas_113 | silent | viscosity_scale | viscosity_scale | faulty | yes | yes | 0.000 | Water viscosity in PVTW was entered in Pa·s (0.000304) instead of cP (0.304), leading to an artificially low water viscosity by a factor of  |
| c8_owc_elevation_117 | silent | contact_depth | contact_depth | faulty | yes | yes | 0.000 | The oil-water contact depth in EQUIL was set to a negative value (-2228.5 m), placing the contact above the reservoir top and initializing t |
| c8_owc_wrong_unit_118 | silent | contact_depth | contact_depth | faulty | yes | yes | 0.000 | The water-oil contact depth in EQUIL was entered in feet (6040.03) instead of meters (1841.0), placing it far below the reservoir. |
| c8_owc_wrong_unit_119 | silent | contact_depth | contact_depth | faulty | yes | yes | 0.012 | The oil-water contact depth in EQUIL was entered in feet (5577.1) instead of meters (1700), placing it thousands of meters below the reservo |
| c8_owc_wrong_unit_120 | silent | contact_depth | contact_depth | faulty | yes | yes | 0.000 | The oil-water contact depth in EQUIL was entered in feet (5775.92 ft) instead of meters (1760.5 m), placing the contact far below the reserv |
