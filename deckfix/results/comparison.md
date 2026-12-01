| Metric | gemini-3.8-flash | gemma-4-26b-a4b-it |
|---|---|---|
| Cases answered | 29/33 | 33/33 |
| Silent faults: valid fix (one shot) | 16/16 | 4/20 |
| Silent faults: edited, ran, still wrong | 0/16 | 11/20 |
| Silent faults: called healthy | 0/16 | 0/20 |
| Silent faults: right class | 16/16 | 8/20 |
| Pilot-found silent faults: valid fix | 4/4 | 1/4 |
| Crash faults: valid fix | 3/3 | 3/3 |
| Healthy decks: false alarms | 0/5 | 5/5 |
| API errors / unparseable answers | 0 / 0 | 0 / 1 |
| Tokens in / out (answered) | 72k / 106k | 81k / 490k |

Per silent class (valid / n):
  gemini-3.8-flash: contact_depth 3/3, convergence 2/2, fluid_density 2/2, grid_and_wells 2/2, permeability_scale 3/3, unit_system 4/4, viscosity_scale 4/4
  gemma-4-26b-a4b-it: contact_depth 0/4, convergence 0/2, fluid_density 1/4, grid_and_wells 1/2, permeability_scale 3/4, unit_system 0/4, viscosity_scale 0/4

Failures (silent, both groups):
  gemma-4-26b-a4b-it c2_completion_outside_122: said faulty/contact_depth; runs=True ref_err=0.47 edits=[('replace', 'EQUIL')] :: The EQUIL keyword incorrectly uses depths instead of pressures and invalid saturation values, causing the entire reservoir to be initially water-satur
  gemma-4-26b-a4b-it c3_inj_rate_x1000_123: said faulty/contact_depth; runs=False ref_err=- edits=[('replace', 'EQUIL')] :: The oil-water contact depth in the EQUIL keyword (1986 m) is located above the reservoir top (2036 m), resulting in a completely water-saturated reser
  gemma-4-26b-a4b-it c3_inj_rate_x1000_124: said faulty/convergence; runs=True ref_err=0.93 edits=[('replace', 'WCONINJE')] :: The injection rate is 1000 times too high (430200 vs 430.2), causing massive pressure buildup and solver failure.
  gemma-4-26b-a4b-it c4_unit_swap_101: said faulty/contact_depth; runs=False ref_err=- edits=[('replace', 'EQUIL')] :: The oil-water contact (OWC) depth in the EQUIL keyword (1672 m) is above the reservoir top (1722 m), and the pressures are incorrectly scaled by 10.
  gemma-4-26b-a4b-it c4_unit_swap_102: said faulty/contact_depth; runs=True ref_err=99.82 edits=[('replace', 'EQUIL')] :: The EQUIL keyword incorrectly uses depths instead of pressure and saturation values, failing to establish the correct initial pressure-depth and satur
  gemma-4-26b-a4b-it c4_unit_swap_103: said faulty/contact_depth; runs=True ref_err=0.98 edits=[('replace', 'EQUIL')] :: The EQUIL keyword is malformed and fails to correctly define the oil-water contact at the intended depth and pressure.
  gemma-4-26b-a4b-it c4_unit_swap_104: said None/None; runs=True ref_err=0.68 edits=[] :: Invalid control character at: line 1 column 253 (char 252)
  gemma-4-26b-a4b-it c5_perm_div1000_108: said faulty/contact_depth; runs=False ref_err=- edits=[('replace', 'EQUIL')] :: The EQUIL keyword contains incorrect depth-pressure pairs that create a physically impossible pressure profile and incorrect fluid contacts.
  gemma-4-26b-a4b-it c6_density_swap_109: said faulty/contact_depth; runs=True ref_err=10.79 edits=[('replace', 'EQUIL')] :: The EQUIL keyword uses a 3-phase format that incorrectly places the water contact at 2367 m, which is above the reservoir top.
  gemma-4-26b-a4b-it c6_density_swap_110: said faulty/contact_depth; runs=True ref_err=5.34 edits=[('replace', 'EQUIL')] :: The EQUIL keyword has incorrect water pressure and water saturation values, which caused the entire reservoir to be initialized as water-saturated.
  gemma-4-26b-a4b-it c6_density_swap_111: said faulty/contact_depth; runs=False ref_err=- edits=[('replace', 'EQUIL')] :: The oil-water contact depth in the EQUIL keyword is 1872 m, which is above the reservoir top (1922 m), resulting in a water-saturated reservoir.
  gemma-4-26b-a4b-it c7_oil_visc_pas_114: said faulty/contact_depth; runs=True ref_err=13.01 edits=[('replace', 'EQUIL')] :: The OWC depth in the EQUIL keyword is set to 0, which places the contact at the surface and contradicts the engineer's brief that the oil-water contac
  gemma-4-26b-a4b-it c7_oil_visc_pas_115: said faulty/permeability_scale; runs=False ref_err=- edits=[('replace', 'SWOF')] :: The relative permeability curves in the SWOF keyword have the oil (kr_o) and water (kr_w) columns swapped, which would cause the oil to flow more easi
  gemma-4-26b-a4b-it c7_oil_visc_pas_116: said faulty/contact_depth; runs=True ref_err=4.13 edits=[('replace', 'EQUIL')] :: The EQUIL keyword defines incorrect pressure values (0 bar) at depths within the reservoir, causing an unrealistic pressure drop.
  gemma-4-26b-a4b-it c7_water_visc_pas_113: said faulty/contact_depth; runs=True ref_err=9.50 edits=[('replace', 'EQUIL')] :: The EQUIL keyword defines a pressure profile that drops to 0 bar at 1639.4 m, causing the oil-water contact to be incorrectly placed in the upper part
  gemma-4-26b-a4b-it c8_owc_elevation_117: said faulty/contact_depth; runs=True ref_err=0.47 edits=[('replace', 'EQUIL')] :: The EQUIL keyword was incorrectly defined with arbitrary depths and pressures for the water and oil phases, resulting in a reservoir that was entirely
  gemma-4-26b-a4b-it c8_owc_wrong_unit_118: said faulty/contact_depth; runs=True ref_err=0.52 edits=[('replace', 'EQUIL')] :: The oil-water contact depth and water density in the EQUIL keyword were incorrect, placing the entire reservoir below the contact and using an unreali
  gemma-4-26b-a4b-it c8_owc_wrong_unit_119: said faulty/contact_depth; runs=True ref_err=20.33 edits=[('replace', 'EQUIL')] :: The EQUIL keyword is using an incorrect contact depth (1628 m) which is above the reservoir top (1678 m), and it uses a compositional-style format ins
  gemma-4-26b-a4b-it c8_owc_wrong_unit_120: said faulty/contact_depth; runs=True ref_err=37.14 edits=[('replace', 'EQUIL')] :: The EQUIL keyword contains nonsensical values for water density, oil density, and water saturation, which prevents the correct establishment of the in
