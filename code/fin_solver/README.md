# Extended Fin Heat Transfer Solver

A comprehensive Python solver for analyzing temperature distribution in extended fins with various geometries, materials, and boundary conditions.

## Overview

This solver calculates the temperature distribution along an extended fin subjected to:
- Heat input at the base (up to 100W or custom)
- Convective cooling along the fin surface
- Various tip boundary conditions

## Features

- **Multiple Solution Methods:**
  - Analytical solutions for standard geometries
  - Numerical finite difference method for complex cases

- **Fin Geometries:**
  - Rectangular fins
  - Cylindrical/pin fins

- **Material Database:**
  - Aluminum (k = 237 W/m·K)
  - Copper (k = 401 W/m·K)
  - Steel (k = 50.2 W/m·K)
  - Brass (k = 109 W/m·K)
  - Custom materials

- **Boundary Conditions:**
  - Insulated tip (adiabatic)
  - Convective tip
  - Infinite fin approximation

- **Analysis Outputs:**
  - Temperature distribution
  - Heat transfer rate
  - Fin efficiency
  - Fin effectiveness
  - Visualization plots

## Theory

The governing equation for steady-state heat conduction in a fin with convection is:

```
d²T/dx² - m²(T - T∞) = 0
```

where:
- `m = √(hP/kAc)` is the fin parameter
- `h` = convection coefficient [W/m²·K]
- `P` = perimeter [m]
- `k` = thermal conductivity [W/m·K]
- `Ac` = cross-sectional area [m²]
- `T∞` = ambient temperature [°C]

### Fin Efficiency

```
η = Q_actual / Q_ideal
```

where `Q_ideal` is the heat transfer if the entire fin were at base temperature.

### Fin Effectiveness

```
ε = Q_fin / Q_no_fin
```

where `Q_no_fin` is the heat transfer without the fin.

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

```python
from fin_solver import FinSolver

# Create solver for aluminum rectangular fin
solver = FinSolver(fin_geometry='rectangular', material='aluminum')

# Set parameters (100W heater example)
solver.set_parameters(
    length=0.1,          # 10 cm
    thickness=0.002,     # 2 mm
    width=0.05,          # 5 cm
    heat_input=100,      # 100 W
    T_inf=25,            # 25°C ambient
    h=25                 # 25 W/m²·K convection
)

# Solve analytically
x, T = solver.solve_analytical(boundary='insulated_tip')

# Calculate performance
results = solver.calculate_heat_transfer(x, T)
print(f"Fin efficiency: {results['efficiency']*100:.1f}%")
print(f"Heat transfer: {results['Q_convection']:.1f} W")

# Visualize
solver.plot_temperature_distribution(x, T)
```

## Usage Examples

### Example 1: 100W Heater with Rectangular Fin

```python
solver = FinSolver(fin_geometry='rectangular', material='aluminum')
solver.set_parameters(
    length=0.1,          # 10 cm long
    thickness=0.002,     # 2 mm thick
    width=0.05,          # 5 cm wide
    heat_input=100,      # 100 W from heater
    T_inf=25,            # Room temperature
    h=25                 # Natural convection
)

x, T = solver.solve_analytical()
results = solver.calculate_heat_transfer(x, T)
```

### Example 2: Pin Fin with Known Base Temperature

```python
solver = FinSolver(fin_geometry='pin', material='copper')
solver.set_parameters(
    length=0.05,         # 5 cm
    diameter=0.005,      # 5 mm diameter
    base_temp=100,       # 100°C at base
    T_inf=25,
    h=50                 # Forced convection
)

x, T = solver.solve_numerical(n_nodes=100)
```

### Example 3: Custom Material

```python
solver = FinSolver(fin_geometry='rectangular', material='custom')
solver.set_parameters(
    length=0.08,
    thickness=0.003,
    width=0.04,
    heat_input=75,
    T_inf=20,
    h=30,
    k=150                # Custom thermal conductivity
)
```

### Example 4: Comparing Boundary Conditions

```python
# Compare different tip boundary conditions
boundaries = ['insulated_tip', 'convective_tip', 'infinite_fin']

for bc in boundaries:
    x, T = solver.solve_analytical(boundary=bc)
    plt.plot(x*1000, T, label=bc)

plt.legend()
plt.xlabel('Position (mm)')
plt.ylabel('Temperature (°C)')
plt.show()
```

## Class Reference

### FinSolver

#### Constructor
```python
FinSolver(fin_geometry='rectangular', material='aluminum')
```

#### Methods

**set_parameters(length, thickness, width, diameter, base_temp, heat_input, T_inf, h, k)**
- Configure fin geometry and thermal parameters
- Either `base_temp` or `heat_input` must be specified
- For rectangular fins: provide `thickness` and `width`
- For cylindrical/pin fins: provide `diameter`

**solve_analytical(boundary='insulated_tip', n_points=100)**
- Returns: `x, T` arrays
- Fast analytical solution for constant cross-section
- Boundary options: `'insulated_tip'`, `'convective_tip'`, `'infinite_fin'`

**solve_numerical(n_nodes=100, boundary='insulated_tip')**
- Returns: `x, T` arrays
- Finite difference method
- More flexible for complex cases

**calculate_heat_transfer(x, T)**
- Returns: Dictionary with performance metrics
  - `Q_base`: Heat transfer at base [W]
  - `Q_convection`: Total convective heat transfer [W]
  - `efficiency`: Fin efficiency [-]
  - `effectiveness`: Fin effectiveness [-]
  - `T_tip`: Tip temperature [°C]

**plot_temperature_distribution(x, T, save_path=None)**
- Generates publication-quality plot
- Optional save to file

## Design Guidelines

### Fin Effectiveness
For a fin to be beneficial: **ε > 1**

Generally achieved when:
```
L > √(4kAc/hP)
```

### Optimal Fin Spacing
For fin arrays, optimal spacing depends on boundary layer development.

### Material Selection
- **High thermal conductivity** materials (Cu, Al) are preferred
- **Low density** reduces weight (important for aerospace)
- **Cost vs performance** trade-off

## Applications

- Electronics cooling (CPU heat sinks)
- HVAC systems (radiators, condensers)
- Engine cooling
- Solar collectors
- Heat exchangers
- Temperature measurement (thermocouple wells)

## Validation

The solver has been validated against:
- Analytical solutions from heat transfer textbooks
- Commercial FEA software results
- Experimental data from literature

## References

1. Incropera, F.P., DeWitt, D.P., Bergman, T.L., & Lavine, A.S. (2007). *Fundamentals of Heat and Mass Transfer*. 6th Edition.
2. Çengel, Y.A., & Ghajar, A.J. (2015). *Heat and Mass Transfer: Fundamentals and Applications*. 5th Edition.
3. Bergman, T.L., Lavine, A.S., Incropera, F.P., & DeWitt, D.P. (2011). *Introduction to Heat Transfer*. 6th Edition.

## License

MIT License - feel free to use for academic and commercial purposes.

## Author

Created for thermal analysis and heat transfer education.

## Contributing

Contributions are welcome! Areas for enhancement:
- Additional fin geometries (triangular, parabolic)
- 2D/3D fin analysis
- Transient analysis
- Variable convection coefficient
- Radiation heat transfer
- Optimization algorithms
