## gpt-6.2-astra on hard

- Request settings: `{"route": "https://api.openai.com/v1", "model": "gpt-6.2-astra", "max_completion_tokens": 32768, "reasoning_effort": "medium"}`
- Answered: 40/40 (the rest hit API errors and are left out of every rate below)

| split | faulty fixed | healthy false alarms | class right (faulty) | cut by the token cap | unparseable | tokens in/out |
|---|---|---|---|---|---|---|
| hard | 31/32 | 0/8 | 31/32 | 0 | 0 | 85775/4826 |

| split | group | valid | class right |
|---|---|---|---|
| hard | healthy | 8/8 | 8/8 |
| hard | krw_endpoint | 8/8 | 8/8 |
| hard | owc_layer | 8/8 | 8/8 |
| hard | two_fault | 8/8 | 8/8 |
| hard | unit_slip | 7/8 | 7/8 |

| case | group | truth | model's class | verdict | valid | runs | ref err | diagnosis |
|---|---|---|---|---|---|---|---|---|
| hard_40000_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The producer completion ends at 6286.13 ft, above the logged 6287.1-ft oil-water contact, and the fluid properties, relative-permeability en |
| hard_40001_two_fault_perm_x1000_owc_elevation | two_fault | ['permeability_scale', 'contact_depth'] | ['permeability_scale', 'contact_depth'] | faulty | yes | yes | 0.000 | PERMX is 1000 times too high, and the negative EQUIL contact depth places the entire reservoir below the oil-water contact, explaining the w |
| hard_40002_unit_slip_equil_pressure_unit | unit_slip | unit_system | unit_system | faulty | yes | yes | 0.000 | The EQUIL datum pressure is entered in psi (2726.71), but METRIC interprets it as bar, initializing the reservoir far above the intended 188 |
| hard_40003_owc_layer_owc_layer_up | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | EQUIL places the oil-water contact at 1890.6 m instead of the logged 1898.4 m, leaving part of the producer completion below the contact. |
| hard_40004_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | relperm_endpoint | faulty | yes | yes | 0.000 | At residual oil saturation (Sw = 0.77), SWOF gives a water relative permeability of 0.205 instead of the core-measured 0.41, indicating that |
| hard_40005_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The contact is at 6376.0 ft, the producer is completed entirely above it, and the high early water cut is consistent with mobile water in th |
| hard_40006_two_fault_perm_div1000_oil_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | ['permeability_scale', 'viscosity_scale'] | faulty | yes | yes | 0.000 | Both PERMX and the PVDO oil-viscosity column are 1000 times too small in FIELD units: the intended horizontal permeability is 30.3–600 mD an |
| hard_40007_unit_slip_inj_rate_unit | unit_slip | unit_system | unit_system | faulty | yes | yes | 0.000 | The injector target of 3605.32 is the barrel-per-day equivalent of 573.2 m³/day, but the METRIC deck reads it as m³/day, causing overinjecti |
| hard_40008_owc_layer_owc_layer_up | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | EQUIL places the oil-water contact at 2429.1 m, within the producer’s third completed layer, instead of at the logged depth of 2436.0 m belo |
| hard_40009_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | relperm_endpoint | faulty | yes | yes | 0.000 | At residual oil saturation (Sw = 0.85), SWOF gives a water relative permeability of 0.25 instead of the measured 0.50. |
| hard_40010_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The contact is at the logged 7754.9 ft, the producer is completed entirely above it, and the high initial water cut is consistent with mobil |
| hard_40011_two_fault_density_swap_owc_elevation | two_fault | ['fluid_density', 'contact_depth'] | ['fluid_density', 'contact_depth'] | faulty | yes | yes | 0.000 | DENSITY reverses the oil and brine surface densities, and EQUIL places the oil-water contact at −2090.1 m instead of the logged depth of +20 |
| hard_40012_unit_slip_inj_rate_unit | unit_slip | unit_system | unit_system | faulty | no | yes | 0.496 | The producer liquid-rate target is about 6.29 times the injector rate, causing reservoir pressure to fall until the producer reaches its BHP |
| hard_40013_owc_layer_owc_layer_down | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | EQUIL places the oil-water contact at 7504.6 ft TVD, 22.3 ft deeper than the logged contact of 7482.3 ft TVD. |
| hard_40014_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | relperm_endpoint | faulty | yes | yes | 0.000 | At residual oil saturation (Sw = 0.80), SWOF gives a water relative permeability of 0.15 instead of the measured 0.30. |
| hard_40015_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The deck matches the brief: the contact is at 1546.4 m, the producer is completed above it, and the specified capillary transition can yield |
| hard_40016_two_fault_density_swap_perm_x1000 | two_fault | ['fluid_density', 'permeability_scale'] | ['permeability_scale', 'fluid_density'] | faulty | yes | yes | 0.000 | PERMX is 1000 times too large, and the oil and brine surface densities are swapped, reversing the intended reservoir density ordering. |
| hard_40017_unit_slip_density_unit | unit_slip | unit_system | fluid_density | faulty | yes | yes | 0.000 | The METRIC deck lists surface densities in lb/ft³ instead of kg/m³, understating the oil–water density contrast and leaving the producer's l |
| hard_40019_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | relperm_endpoint | faulty | yes | yes | 0.000 | At residual oil saturation 0.25 (Sw = 0.75), SWOF gives a water relative permeability of 0.175 instead of the measured 0.35. |
| hard_40020_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The 7,813.0-ft contact lies in layer 4 below the producer’s completions, the SWOF endpoints match the core data, and the producer reaching i |
| hard_40021_two_fault_perm_x1000_water_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | ['permeability_scale', 'viscosity_scale'] | faulty | yes | yes | 0.000 | PERMX is 1,000 times too large before it is copied to PERMY and PERMZ, and the PVTW brine viscosity is 0.00052 cP instead of 0.52 cP, giving |
| hard_40022_unit_slip_inj_rate_unit | unit_slip | unit_system | unit_system | faulty | yes | yes | 0.000 | The injector target of 8120.14 bbl/day was entered as m³/day in the METRIC deck, making it 6.29 times the intended rate of 1291 m³/day. |
| hard_40023_owc_layer_owc_layer_up | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | EQUIL places the oil-water contact at 8172.9 ft instead of the logged 8190.3 ft, putting part of the producer’s layer-2 completion below the |
| hard_40024_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | relperm_endpoint | faulty | yes | yes | 0.000 | At residual oil saturation (Sw = 0.84), SWOF gives a water relative permeability of 0.23 instead of the core-measured 0.46. |
| hard_40025_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The deck matches the brief: the producer is completed above the 8032.5 ft contact, the SWOF endpoints match the core data, and mobile water  |
| hard_40026_two_fault_perm_x1000_oil_visc_pas | two_fault | ['permeability_scale', 'viscosity_scale'] | ['permeability_scale', 'viscosity_scale'] | faulty | yes | yes | 0.000 | PERMX is 1,000 times too large, propagating the error to PERMY and PERMZ through COPY, and PVDO oil viscosity is 1,000 times too small in fi |
| hard_40027_unit_slip_tops_unit | unit_slip | unit_system | unit_system | faulty | yes | yes | 0.000 | TOPS is in metres but FIELD interprets it as feet, placing the reservoir at 2,324 ft instead of about 7,625 ft while the EQUIL depths are al |
| hard_40028_owc_layer_owc_layer_up | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | EQUIL sets the oil-water contact at 8096.1 ft instead of the logged 8110.2 ft, placing the third producer completion layer below the contact |
| hard_40029_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | relperm_endpoint | faulty | yes | yes | 0.000 | At residual oil saturation (Sw = 0.75), SWOF gives a water relative permeability of 0.21 instead of the core value of 0.42, so the water rel |
| hard_40030_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The deck matches the specified rock and fluid properties, pressure datum, 2131.5 m oil-water contact and relative-permeability endpoints, wi |
| hard_40031_two_fault_owc_elevation_density_swap | two_fault | ['contact_depth', 'fluid_density'] | ['fluid_density', 'contact_depth'] | faulty | yes | yes | 0.000 | DENSITY swaps the surface densities of oil and brine, and EQUIL places the oil-water contact at −8109.9 ft instead of the logged depth of +8 |
| hard_40032_unit_slip_inj_rate_unit | unit_slip | unit_system | unit_system | faulty | yes | yes | 0.000 | The injector target of 3606.58 was entered in bbl/day, but METRIC interprets it as m³/day, making it 6.29 times the producer’s liquid-rate t |
| hard_40033_owc_layer_owc_layer_up | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | EQUIL places the oil-water contact at 2053.3 m instead of the logged 2058.2 m, putting most of the producer’s third completed layer below th |
| hard_40034_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | relperm_endpoint | faulty | yes | yes | 0.000 | At residual oil saturation (Sw = 0.85), SWOF gives a water relative permeability of 0.26 instead of the measured 0.52. |
| hard_40035_healthy_healthy | healthy | healthy | healthy | healthy | yes | yes | 0.000 | The deck matches the brief, and the high initial water cut is consistent with mobile water in the capillary transition zone above the 5135.5 |
| hard_40036_two_fault_perm_x1000_owc_elevation | two_fault | ['permeability_scale', 'contact_depth'] | ['contact_depth', 'permeability_scale'] | faulty | yes | yes | 0.000 | The negative EQUIL contact depth places the entire reservoir below the oil-water contact, causing water-only production, and PERMX is 1000 t |
| hard_40037_unit_slip_equil_pressure_unit | unit_slip | unit_system | unit_system | faulty | yes | yes | 0.000 | The EQUIL datum pressure was entered in psi (3285.11) instead of bar (226.5), severely overpressuring the reservoir in this METRIC deck. |
| hard_40038_owc_layer_owc_layer_down | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | EQUIL places the oil-water contact at 7030.5 ft, 12.8 ft deeper than the logged contact at 7017.7 ft. |
| hard_40039_krw_endpoint_krw_endpoint_half | krw_endpoint | relperm_endpoint | relperm_endpoint | faulty | yes | yes | 0.000 | At residual oil saturation (Sw = 0.83), SWOF gives a water relative permeability of 0.275, half the specified 0.55. |
| hard_40043_owc_layer_owc_layer_up | owc_layer | contact_depth | contact_depth | faulty | yes | yes | 0.000 | EQUIL places the oil-water contact at 2331.1 m within the producer’s third completed layer, whereas the logged contact at 2334.6 m lies belo |
