## nemotron-3.5-lightning-nothink

- Answered: 33/33 (the rest hit API errors and are left out of every rate below)
- Silent faults fixed (valid): 0/20
- Silent faults, edited and ran but still wrong: 11/20
- Silent faults, called healthy: 0/20
- Silent fault class correct: 0/20
- Pilot-found silent faults (wrapped completion, forced-through run) fixed: 0/4
- Crash faults fixed (valid): 0/3
- Healthy decks: false alarms 5/5
- Tokens in/out: 83857/40443

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| c0_healthy_125 | healthy | healthy | deck_structure | faulty | no | no | - | Injector is completed in all 5 layers including the water zone below the oil-water contact, which causes unwanted crossflow and violates the |
| c0_healthy_126 | healthy | healthy | grid_and_wells | faulty | no | no | - | Injector completed across all 5 layers including the water zone below the oil-water contact, while producer is only open to 3 layers above t |
| c0_healthy_127 | healthy | healthy | contact_depth | faulty | no | yes | 0.793 | Water-oil contact depth does not match reservoir top and oil column configuration; producer is placed above the contact but SWOF shows no oi |
| c0_healthy_128 | healthy | healthy | grid_and_wells | faulty | no | yes | 1.000 | The injector is completed in all 4 layers, but the producer is only completed in the upper 3 layers (1 3), which excludes the layer containi |
| c0_healthy_129 | healthy | healthy | grid_and_wells | faulty | no | yes | 0.000 | Gas injection rate of 100,000 STB/D exceeds reservoir injectivity, causing unphysical bottom-hole pressure behavior and early water producti |
| c1_section_130 | crash | deck_structure | deck_structure | faulty | no | no | - | SWOF keyword is placed in the GRID section, but it belongs in the INIT section where relative permeability tables are defined. |
| c1_slash_131 | crash | deck_structure | unit_system | faulty | no | no | - | DENSITY keyword has 6 values instead of the required 3 for a fully compositional deck; three values should be removed to match the single-ph |
| c2_array_count_132 | excluded | grid_and_wells | grid_and_wells | faulty | no | no | - | PERMX data array has 391 elements, but grid dimensions DIMENS (11x9x4) require 396 elements for full permeability distribution. |
| c2_completion_outside_121 | silent_found | grid_and_wells | contact_depth | faulty | no | no | - | The SWOF table extends to Saturations above 1.0, but the OWC is in the lower reservoir with water below oil, requiring Sw > 1 to represent c |
| c2_completion_outside_122 | silent_found | grid_and_wells | deck_structure | faulty | no | yes | 1.000 | The producer index (13,9) exceeds the maximum grid dimension IMAX=12, causing a structural error in the well definitions. |
| c3_bo_increasing_133 | crash | convergence | convergence | faulty | no | no | - | PVDO has non-monotonic pressure values, which violates ECLIPSE requirements and causes the simulation to abort immediately at time zero. |
| c3_inj_rate_x1000_123 | silent_found | convergence | convergence | faulty | no | yes | 211.948 | The model is initialized without aquifer pressure support, causing rapid pressure depletion and convergence failures when injecting water at |
| c3_inj_rate_x1000_124 | silent_found | convergence | convergence | faulty | no | yes | 122.403 | The producer is completed in all 3 layers (1,2,3) and the water-oil contact lies in the lower part of the reservoir; producing oil from the  |
| c4_unit_swap_101 | silent | unit_system | contact_depth | faulty | no | yes | 1.304 | The water producer is completed in all layers (1*), allowing production of water from below the oil-water contact, which violates the brief' |
| c4_unit_swap_102 | silent | unit_system | grid_and_wells | faulty | no | yes | 0.759 | The producer is completed only in layers 1-3 (above the OWC), but the brief requires the producer to be completed across all layers to produ |
| c4_unit_swap_103 | silent | unit_system | deck_structure | faulty | no | yes | 0.982 | Injection rate (903.3 m³/day) exceeds the maximum economical/physical deliverability for a 5-layer, 31m thick waterflood with ~20-600 mD per |
| c4_unit_swap_104 | silent | unit_system | deck_structure | faulty | no | no | - | The INIT keyword is missing, which is required to initialize the reservoir fluid saturation and pressure states, and it was incorrectly plac |
| c5_perm_div1000_105 | silent | permeability_scale | grid_and_wells | faulty | no | yes | 0.978 | The producer is completed across all 5 layers (including the water leg below the oil-water contact), causing excessive water production and  |
| c5_perm_div1000_106 | silent | permeability_scale | contact_depth | faulty | no | yes | 0.944 | The WCONINJE rate of 1677.5 m³/day and WCONPROD LRAT of 1677.5 m³/day are extremely high, far exceeding the pore volumes and capable of exce |
| c5_perm_div1000_108 | silent | permeability_scale | None | None | no | yes | 0.714 | Invalid control character at: line 1 column 582 (char 581) |
| c5_perm_x1000_107 | silent | permeability_scale | grid_and_wells | faulty | no | no | - | Injector is completed in all 5 layers (1* 5) but the producer is only completed in the top 3 layers (1* 3), which is inconsistent with a wat |
| c6_density_swap_109 | silent | fluid_density | convergence | faulty | no | yes | 0.413 | Vertical-to-horizontal permeability ratio 0.05 is applied after copy/perm multiplication, but initial porosity values are inconsistent with  |
| c6_density_swap_110 | silent | fluid_density | grid_and_wells | faulty | no | yes | 2.467 | Injection and production rates are misaligned, causing the water cut to prematurely reach 1.0 and FOPR to remain at zero, violating the engi |
| c6_density_swap_111 | silent | fluid_density | None | None | no | yes | 0.595 | Expecting ',' delimiter: line 1 column 2860 (char 2859) |
| c6_density_swap_112 | silent | fluid_density | deck_structure | faulty | no | no | - | The water producer is completed in only 3 layers (layers 1-3), but the reservoir has 5 layers and the oil column extends into the lower part |
| c7_oil_visc_pas_114 | silent | viscosity_scale | contact_depth | faulty | no | yes | 4.936 | The EQUIL block references a reservoir pressure of 2038.5 bar, but the engineer specified a normal pressure of ~220 bar at 2038 m true verti |
| c7_oil_visc_pas_115 | silent | viscosity_scale | convergence | faulty | no | no | - | INJ and PROD well completion intervals overlap across the oil-water contact, causing producer to produce water and inject oil, violating the |
| c7_oil_visc_pas_116 | silent | viscosity_scale | convergence | faulty | no | yes | 2.945 | Injection rate of 2732.5 m³/day is unreasonably high for a 5-layer, 27 m gross-thickness waterflood, causing a pressure drawdown that is inc |
| c7_water_visc_pas_113 | silent | viscosity_scale | convergence | faulty | no | no | - | The bottomhole pressure of the producer (173.5 bar) is higher than the reservoir pressure at the producer depth (1639.4 bar), making the wel |
| c8_owc_elevation_117 | silent | contact_depth | deck_structure | faulty | no | no | - | Oil production (FOPR) is zero throughout the 5-year simulation, but the deck specifies two wells: an injector and a producer. Without a vali |
| c8_owc_wrong_unit_118 | silent | contact_depth | permeability_scale | faulty | no | yes | 79.054 | Vertical-to-horizontal permeability ratio is 1 instead of the intended 0.2, failing the geological constraint. |
| c8_owc_wrong_unit_119 | silent | contact_depth | grid_and_wells | faulty | no | no | - | Injector produced in all layers and producer shut in layers above the oil-water contact, violating the brief requirement of a single-zone in |
| c8_owc_wrong_unit_120 | silent | contact_depth | deck_structure | faulty | no | yes | 15.562 | Producer completed in grid block (12,9,1) which is in the upper layer; producer must be completed below the oil-water contact in the lower l |
