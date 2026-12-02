## vllm-lightning-base

- Answered: 33/33 (the rest hit API errors and are left out of every rate below)
- Silent faults fixed (valid): 2/20
- Silent faults, edited and ran but still wrong: 14/20
- Silent faults, called healthy: 0/20
- Silent fault class correct: 3/20
- Pilot-found silent faults (wrapped completion, forced-through run) fixed: 0/4
- Crash faults fixed (valid): 2/3
- Healthy decks: false alarms 4/5
- Tokens in/out: 83857/529056

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| c0_healthy_125 | healthy | healthy | grid_and_wells | faulty | no | yes | 0.000 | The BOX keyword limits the active grid to only the first layer, contradicting the brief's specification of a 5-layer reservoir. |
| c0_healthy_126 | healthy | healthy | None | None | yes | yes | 0.000 | Extra data: line 2 column 1 (char 344) |
| c0_healthy_127 | healthy | healthy | grid_and_wells | faulty | no | yes | 0.000 | The GRID BOX keyword restricts simulation to layer 1 only (K1=K2=1), contradicting the 5-layer reservoir model required by the brief and all |
| c0_healthy_128 | healthy | healthy | grid_and_wells | faulty | no | yes | 0.000 | The BOX keyword limits the active grid to only layer 1 (K1=K2=1), contradicting the engineer's brief of a 4-layer reservoir with gross thick |
| c0_healthy_129 | healthy | healthy | grid_and_wells | faulty | no | no | - | Missing SOOF relative permeability keyword required for three-phase black-oil simulation; deck only provides SWOF and SGOF but brief explici |
| c1_section_130 | crash | deck_structure | deck_structure | faulty | yes | yes | 0.000 | SWOF keyword is positioned after PORO outside the PROPS section, causing the OPM Flow parser to interpret it as within the GRID section wher |
| c1_slash_131 | crash | deck_structure | deck_structure | faulty | yes | yes | 0.000 | DENSITY keyword is missing '/' terminator, causing parser to read into ROCK keyword data (3 items from DENSITY + 3 items from ROCK = 6, exce |
| c2_array_count_132 | excluded | grid_and_wells | deck_structure | faulty | no | no | - | PERMX keyword specifies 391 values but the 11x9x4 grid requires 396 values, causing a fundamental error during deck loading |
| c2_completion_outside_121 | silent_found | grid_and_wells | grid_and_wells | faulty | no | yes | 0.874 | Producer well COMPDAT grid indices are set to (9,9) instead of (8,9), placing the well outside the 8×9 reservoir grid. |
| c2_completion_outside_122 | silent_found | grid_and_wells | grid_and_wells | faulty | no | no | - | BOX keyword restricts simulation to 1 of 5 reservoir layers despite brief specifying 5 layers with injector completed in all layers and prod |
| c3_bo_increasing_133 | crash | convergence | deck_structure | faulty | no | no | - | PVDO keyword contains non-monotonic pressure/Bo/Rs values, likely due to incompatible Rs values for a dead-oil reservoir; the first data row |
| c3_inj_rate_x1000_123 | silent_found | convergence | grid_and_wells | faulty | no | yes | 210.159 | The BOX keyword limits the active grid to layer 1 only (K=1-1), contradicting the brief's specification of a 3-layer reservoir with water in |
| c3_inj_rate_x1000_124 | silent_found | convergence | grid_and_wells | faulty | no | yes | 364.596 | BOX keyword restricts active grid to only the top layer (z=1), contradicting the brief's specification of 3 reservoir layers, injector compl |
| c4_unit_swap_101 | silent | unit_system | deck_structure | faulty | no | yes | 1.304 | The BOX keyword restricts the simulation to a single layer (Z2=1), contradicting the engineer's brief which specifies a 3-layer reservoir wi |
| c4_unit_swap_102 | silent | unit_system | permeability_scale | faulty | no | yes | 0.949 | Injection and production liquid rates are mismatched (379.6 vs 129.6 m³/day), violating the brief's requirement that injection roughly balan |
| c4_unit_swap_103 | silent | unit_system | grid_and_wells | faulty | no | yes | 0.664 | The BOX keyword limits the simulation to a single vertical layer (Z1=Z2=1), but the engineer's brief specifies a 5-layer reservoir with gros |
| c4_unit_swap_104 | silent | unit_system | unit_system | faulty | no | yes | 0.677 | METRIC keyword present with field unit values (depths in feet, permeability in mD), causing inconsistent unit interpretation - reservoir top |
| c5_perm_div1000_105 | silent | permeability_scale | unit_system | faulty | no | no | - | The initial pressure in the EQUIL keyword (2263.3) is about nine times the intended normally‑pressured value of ~246 bar at 2263 m depth. |
| c5_perm_div1000_106 | silent | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | Horizontal permeability values are input 1000× too small (0.08–0.8 instead of the intended ~80–800 mD), while the vertical/horizontal ratio  |
| c5_perm_div1000_108 | silent | permeability_scale | deck_structure | faulty | no | yes | 0.714 | The BOX keyword restricts the active grid to only the top layer (k=1), but the engineer's brief requires three layers (20, 30, 50 ft thick)  |
| c5_perm_x1000_107 | silent | permeability_scale | permeability_scale | faulty | yes | yes | 0.000 | PERMX values are approximately 1000 times larger than the brief's specified 30–600 mD range (deck has 30,000–600,000), violating the intende |
| c6_density_swap_109 | silent | fluid_density | grid_and_wells | faulty | no | yes | 0.413 | The BOX keyword defines only 1 K-layer (K1=1 K2=1) while DIMENS specifies 4 layers, causing the model to simulate a single-layer reservoir w |
| c6_density_swap_110 | silent | fluid_density | grid_and_wells | faulty | no | yes | 0.833 | BOX keyword defines only 1 active layer (KMAX=1) but DIMENS specifies 5 layers, causing the simulator to run with just the top layer active  |
| c6_density_swap_111 | silent | fluid_density | grid_and_wells | faulty | no | yes | 1.000 | Producer completed above the contact per brief, but COMPDAT assigns it to layers 1-2 while the oil-water contact lies in the lower reservoir |
| c6_density_swap_112 | silent | fluid_density | grid_and_wells | faulty | no | yes | 2.836 | The GRID BOX card specifies K extent 1 1, activating only the first layer, while the deck defines 5 layers with total thickness 26 m, incons |
| c7_oil_visc_pas_114 | silent | viscosity_scale | contact_depth | faulty | no | no | - | The SOLUTION EQUIL keyword sets bubble-point pressure (2041.0) higher than initial reservoir pressure (2038.5), violating the dead-oil (no f |
| c7_oil_visc_pas_115 | silent | viscosity_scale | grid_and_wells | faulty | no | yes | 62.382 | The BOX keyword restricts the grid to a single layer (K1=K2=1) while the deck defines a 3-layer reservoir with DZ, PORO, and PERMX spanning  |
| c7_oil_visc_pas_116 | silent | viscosity_scale | permeability_scale | faulty | no | no | - | SWOF data is in krw/kro order but ECLIPSE expects kro/krw order, resulting in physically backwards relative permeability functions (oil perm |
| c7_water_visc_pas_113 | silent | viscosity_scale | contact_depth | faulty | no | no | - | The initial pressure in the SOLUTION EQUIL block is 1636.9 bar, which is inconsistent with the normally pressured reservoir (≈174 bar at 163 |
| c8_owc_elevation_117 | silent | contact_depth | grid_and_wells | faulty | no | yes | 0.472 | BOX keyword restricts active grid to only the first K-layer (1 1), but the brief specifies 3 layers, porosity/k_perm vary by layer, injector |
| c8_owc_wrong_unit_118 | silent | contact_depth | deck_structure | faulty | no | yes | 79.054 | The BOX keyword only activates 1 vertical layer (K1=1, K2=1), but the reservoir has 3 layers as specified in the engineer's brief and as ind |
| c8_owc_wrong_unit_119 | silent | contact_depth | grid_and_wells | faulty | no | yes | 8.437 | The GRID BOX keyword defines only one K-layer (1 1) while the reservoir has 5 layers with gross thickness ~28 m, contradicting the brief and |
| c8_owc_wrong_unit_120 | silent | contact_depth | deck_structure | faulty | no | yes | 15.562 | The BOX keyword restricts the active grid to a single vertical layer (Z1=1, Z2=1), but the reservoir is intended to have 3 layers with gross |
