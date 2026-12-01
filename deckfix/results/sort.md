| base | # | class | variant | outcome | new log messages | caught by (if it runs) | ref err | GT fix valid |
|---|---|---|---|---|---|---|---|---|
| gen1 | - | healthy | reference | runs (0.47 s) | 0 | shut-in dSw 0.0008 dP 0.0; matbal 3.0e-04; flags 0 | - | - |
| gen1 | 1 | deck_structure | section | STOPS | Error: Unrecoverable errors while loading input: The keyword 'SWOF' is located in the 'GRI | runs | - | yes |
| gen1 | 1 | deck_structure | slash | STOPS | Error: Record contains too many items in keyword DENSITY. Expected 3 items, found 6. In fi; Error: Unrecoverable errors while loading input: Problem with keyword DENSITY In CASE.DATA | runs | - | yes |
| gen1 | 1 | deck_structure | typo | STOPS | Error: Unknown keyword: DENSTIY Error: Unrecoverable errors while loading input:; Error: Unrecoverable errors while loading input: Problem with keyword DENSTIY In CASE.DATA | runs | - | yes |
| gen1 | 2 | grid_and_wells | array_count | STOPS | Error: An error occurred while creating the reservoir properties Internal error: Fundament; Error: Unrecoverable errors while loading input: Fundamental error with keyword: PERMX at: | runs | - | yes |
| gen1 | 2 | grid_and_wells | completion_outside | runs | - | ref | 0.452 | yes |
| gen1 | 3 | convergence | neg_rock_compressibility | runs | - | consistency | 0.009 | yes |
| gen1 | 3 | convergence | inj_rate_x1000 | runs | Problem: Solver convergence failure - Iteration limit reached ([./opm/simulators/flow/Nonl; Problem: Solver convergence failure - Iteration limit reached ([./opm/simulators/flow/Nonl | matbal, ref | 222.494 | yes |
| gen1 | 3 | convergence | bo_increasing | STOPS | Error: Problem with keyword PVDO In CASE.DATA line 99. Non-monotonic values in keyword PVD; Error: Unrecoverable errors while loading input: Problem with keyword PVDO In CASE.DATA li | runs | - | yes |
| gen1 | 4 | unit_system | unit_swap | runs | - | consistency, matbal, ref | 0.839 | yes |
| gen1 | 5 | permeability_scale | perm_div1000 | runs | - | consistency, ref | 0.903 | yes |
| gen1 | 5 | permeability_scale | perm_x1000 | runs | - | consistency, ref | 0.569 | yes |
| gen1 | 6 | fluid_density | density_swap | runs | - | consistency, ref | 0.528 | yes |
| gen1 | 7 | viscosity_scale | oil_visc_pas | runs | Problem: Solver convergence failure - Iteration limit reached ([./opm/simulators/flow/Nonl; Problem: Solver convergence failure - Iteration limit reached ([./opm/simulators/flow/Nonl | consistency, matbal, ref | 2.958 | yes |
| gen1 | 7 | viscosity_scale | water_visc_pas | runs | - | consistency, ref | 0.656 | yes |
| gen1 | 8 | contact_depth | owc_wrong_unit | runs | - | consistency, matbal, ref | 3.231 | yes |
| gen1 | 8 | contact_depth | owc_elevation | runs | - | consistency, ref | 0.527 | yes |
| gen2 | - | healthy | reference | runs (0.52 s) | 0 | shut-in dSw 0.0008 dP 0.0; matbal 3.1e-04; flags 0 | - | - |
| gen2 | 1 | deck_structure | section | STOPS | Error: Unrecoverable errors while loading input: The keyword 'SWOF' is located in the 'GRI | runs | - | yes |
| gen2 | 1 | deck_structure | slash | STOPS | Error: Record contains too many items in keyword DENSITY. Expected 3 items, found 6. In fi; Error: Unrecoverable errors while loading input: Problem with keyword DENSITY In CASE.DATA | runs | - | yes |
| gen2 | 1 | deck_structure | typo | STOPS | Error: Unknown keyword: DENSTIY Error: Unrecoverable errors while loading input:; Error: Unrecoverable errors while loading input: Problem with keyword DENSTIY In CASE.DATA | runs | - | yes |
| gen2 | 2 | grid_and_wells | array_count | STOPS | Error: An error occurred while creating the reservoir properties Internal error: Fundament; Error: Unrecoverable errors while loading input: Fundamental error with keyword: PERMX at: | runs | - | yes |
| gen2 | 2 | grid_and_wells | completion_outside | runs | - | ref | 0.360 | yes |
| gen2 | 3 | convergence | neg_rock_compressibility | runs | - | consistency | 0.040 | yes |
| gen2 | 3 | convergence | inj_rate_x1000 | runs | Problem: Solver convergence failure - Iteration limit reached ([./opm/simulators/flow/Nonl; Problem: Solver convergence failure - Iteration limit reached ([./opm/simulators/flow/Nonl | matbal, ref | 162.665 | yes |
| gen2 | 3 | convergence | bo_increasing | STOPS | Error: Problem with keyword PVDO In CASE.DATA line 132. Non-monotonic values in keyword PV; Error: Unrecoverable errors while loading input: Problem with keyword PVDO In CASE.DATA li | runs | - | yes |
| gen2 | 4 | unit_system | unit_swap | runs | - | consistency, matbal, ref | 0.936 | yes |
| gen2 | 5 | permeability_scale | perm_div1000 | runs | - | consistency, ref | 0.979 | yes |
| gen2 | 5 | permeability_scale | perm_x1000 | runs | - | consistency, ref | 0.835 | yes |
| gen2 | 6 | fluid_density | density_swap | runs | - | consistency, ref | 0.373 | yes |
| gen2 | 7 | viscosity_scale | oil_visc_pas | runs | Problem: Solver convergence failure - Iteration limit reached ([./opm/simulators/flow/Nonl | consistency, matbal, ref | 3.899 | yes |
| gen2 | 7 | viscosity_scale | water_visc_pas | runs | - | consistency, ref | 0.368 | yes |
| gen2 | 8 | contact_depth | owc_wrong_unit | runs | - | consistency, matbal, ref | 10.134 | yes |
| gen2 | 8 | contact_depth | owc_elevation | runs | - | consistency, ref | 0.373 | yes |
| gen3 | - | healthy | reference | runs (0.55 s) | 0 | shut-in dSw 0.0021 dP 1e-05; matbal 2.5e-04; flags 0 | - | - |
| gen3 | 1 | deck_structure | section | STOPS | Error: Unrecoverable errors while loading input: The keyword 'SWOF' is located in the 'GRI | runs | - | yes |
| gen3 | 1 | deck_structure | slash | STOPS | Error: Record contains too many items in keyword DENSITY. Expected 3 items, found 6. In fi; Error: Unrecoverable errors while loading input: Problem with keyword DENSITY In CASE.DATA | runs | - | yes |
| gen3 | 1 | deck_structure | typo | STOPS | Error: Unknown keyword: DENSTIY Error: Unrecoverable errors while loading input:; Error: Unrecoverable errors while loading input: Problem with keyword DENSTIY In CASE.DATA | runs | - | yes |
| gen3 | 2 | grid_and_wells | array_count | STOPS | Error: An error occurred while creating the reservoir properties Internal error: Fundament; Error: Unrecoverable errors while loading input: Fundamental error with keyword: PERMX at: | runs | - | yes |
| gen3 | 2 | grid_and_wells | completion_outside | runs | - | ref | 0.465 | yes |
| gen3 | 3 | convergence | neg_rock_compressibility | runs | - | consistency | 0.050 | yes |
| gen3 | 3 | convergence | inj_rate_x1000 | runs | Problem: Solver convergence failure - Numerical problem encountered ([./opm/simulators/flo | matbal, ref | 192.968 | yes |
| gen3 | 3 | convergence | bo_increasing | STOPS | Error: Problem with keyword PVDO In CASE.DATA line 126. Non-monotonic values in keyword PV; Error: Unrecoverable errors while loading input: Problem with keyword PVDO In CASE.DATA li | runs | - | yes |
| gen3 | 4 | unit_system | unit_swap | runs | Problem: Solver convergence failure - Iteration limit reached ([./opm/simulators/flow/Nonl | consistency, matbal, ref | 0.612 | yes |
| gen3 | 5 | permeability_scale | perm_div1000 | runs | - | consistency, ref | 0.932 | yes |
| gen3 | 5 | permeability_scale | perm_x1000 | runs | - | consistency, ref | 0.717 | yes |
| gen3 | 6 | fluid_density | density_swap | runs | - | consistency, ref | 0.491 | yes |
| gen3 | 7 | viscosity_scale | oil_visc_pas | runs | - | consistency, ref | 1.722 | yes |
| gen3 | 7 | viscosity_scale | water_visc_pas | runs | - | consistency, ref | 0.485 | yes |
| gen3 | 8 | contact_depth | owc_wrong_unit | runs | - | consistency, matbal, ref | 2.160 | yes |
| gen3 | 8 | contact_depth | owc_elevation | runs | - | consistency, ref | 0.491 | yes |
| spe1 | - | healthy | reference | runs (0.91 s) | 1 | shut-in dSw 0.0 dP 0.0; matbal 7.1e-05; flags 0 | - | - |
| spe1 | 1 | deck_structure | section | STOPS | Error: Unrecoverable errors while loading input: The keyword 'SWOF' is located in the 'GRI | runs | - | yes |
| spe1 | 1 | deck_structure | slash | STOPS | Error: Record contains too many items in keyword DENSITY. Expected 3 items, found 34. In f; Error: Unrecoverable errors while loading input: Problem with keyword DENSITY In CASE.DATA | runs | - | yes |
| spe1 | 1 | deck_structure | typo | STOPS | Error: Unknown keyword: DENSTIY Error: Unrecoverable errors while loading input:; Error: Unrecoverable errors while loading input: Problem with keyword DENSTIY In CASE.DATA | runs | - | yes |
| spe1 | 2 | grid_and_wells | array_count | STOPS | Error: An error occurred while creating the reservoir properties Internal error: Fundament; Error: Unrecoverable errors while loading input: Fundamental error with keyword: PERMX at: | runs | - | yes |
| spe1 | 2 | grid_and_wells | completion_outside | STOPS | Error: Problem with keyword COMPDAT In CASE.DATA line 236 Internal error: Input global ind; Error: Unrecoverable errors while loading input: Problem with keyword COMPDAT In CASE.DATA | runs | - | yes |
| spe1 | 3 | convergence | neg_rock_compressibility | runs | - | consistency | 0.040 | yes |
| spe1 | 3 | convergence | inj_rate_x1000 | runs | Problem: Solver convergence failure - Iteration limit reached ([./opm/simulators/flow/Nonl; Problem: Solver convergence failure - Iteration limit reached ([./opm/simulators/flow/Nonl | ref | 1.419 | yes |
| spe1 | 4 | unit_system | unit_swap | runs | - | consistency, ref | 0.677 | yes |
| spe1 | 5 | permeability_scale | perm_div1000 | runs | - | consistency, ref | 0.714 | yes |
| spe1 | 5 | permeability_scale | perm_x1000 | runs | Problem: Solver convergence failure - Iteration limit reached ([./opm/simulators/flow/Nonl; Problem: Solver convergence failure - Iteration limit reached ([./opm/simulators/flow/Nonl | consistency, ref | 1.150 | yes |
| spe1 | 6 | fluid_density | density_swap | runs | - | consistency | 0.008 | yes |
| spe1 | 7 | viscosity_scale | water_visc_pas | runs | - | consistency | 0.000 | yes |
| spe1 | 8 | contact_depth | owc_wrong_unit | STOPS | Error: Problem with keyword EQUIL In CASE.DATA line 152 Equilibration input error for regi; Error: Unrecoverable errors while loading input: Problem with keyword EQUIL In CASE.DATA l | runs | - | yes |
| spe1 | 8 | contact_depth | owc_elevation | STOPS | Error: Problem with keyword EQUIL In CASE.DATA line 152 Equilibration input error for regi; Error: Unrecoverable errors while loading input: Problem with keyword EQUIL In CASE.DATA l | runs | - | yes |
