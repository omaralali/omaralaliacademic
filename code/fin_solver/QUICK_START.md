# Quick Start Guide - Fin Heat Transfer Solver

## Installation

```bash
cd code/fin_solver
pip install -r requirements.txt
```

## Quick Examples

### 1. Run the basic example (100W heater)
```bash
python fin_solver.py
```

This runs the built-in example with a 100W heater and generates a temperature distribution plot.

### 2. Run the comprehensive 100W heater analysis
```bash
python example_100w_heater.py
```

This performs a detailed analysis comparing different boundary conditions and provides design recommendations.

### 3. Run parametric studies
```bash
python example_parametric_study.py
```

This generates parametric studies showing:
- Effect of fin length
- Effect of convection coefficient (natural vs forced)
- Material comparison

### 4. Interactive solver
```bash
python interactive_solver.py
```

This provides an interactive command-line interface where you can input your own parameters.

## Basic Python Usage

```python
from fin_solver import FinSolver

# Create solver
solver = FinSolver(fin_geometry='rectangular', material='aluminum')

# Configure parameters
solver.set_parameters(
    length=0.1,          # 10 cm
    thickness=0.002,     # 2 mm
    width=0.05,          # 5 cm
    heat_input=100,      # 100 W
    T_inf=25,            # 25°C ambient
    h=25                 # 25 W/m²·K convection
)

# Solve
x, T = solver.solve_analytical()

# Get results
results = solver.calculate_heat_transfer(x, T)
print(f"Fin efficiency: {results['efficiency']*100:.1f}%")
print(f"Base temperature: {solver.T_base:.1f}°C")
print(f"Tip temperature: {results['T_tip']:.1f}°C")

# Plot
solver.plot_temperature_distribution(x, T, save_path='my_results.png')
```

## Key Parameters

### Geometry Types
- `'rectangular'`: Rectangular cross-section fin (requires `thickness` and `width`)
- `'cylindrical'` or `'pin'`: Circular cross-section (requires `diameter`)

### Materials
- `'aluminum'`: k = 237 W/m·K
- `'copper'`: k = 401 W/m·K
- `'steel'`: k = 50.2 W/m·K
- `'brass'`: k = 109 W/m·K
- `'custom'`: Specify your own `k` value

### Boundary Conditions
- `'insulated_tip'`: Most common, dT/dx = 0 at tip
- `'convective_tip'`: Convection at tip
- `'infinite_fin'`: Approximation for very long fins

### Typical Convection Coefficients
- **Natural convection**: 5-25 W/m²·K
- **Forced convection (fan)**: 25-250 W/m²·K
- **Forced convection (liquid)**: 50-10,000 W/m²·K

## Understanding Results

### Fin Efficiency (η)
- **η > 80%**: Excellent, fin is well-utilized
- **η = 60-80%**: Good
- **η < 60%**: Consider shorter fin or better material

### Fin Effectiveness (ε)
- **ε > 2**: Excellent, fin is very beneficial
- **ε > 1**: Good, fin improves heat transfer
- **ε < 1**: Poor, fin may not be worth it

## Troubleshooting

**Problem**: Base temperature is too high

**Solutions**:
- Increase fin surface area (make it longer or wider)
- Use multiple fins instead of one
- Switch to higher conductivity material (copper instead of aluminum)
- Increase convection (add a fan)

**Problem**: Low fin effectiveness

**Solutions**:
- Make fin longer
- Improve convection coefficient
- Reduce fin cross-sectional area (thinner fin)

## Output Files

The solver generates publication-quality PNG plots:
- `fin_temperature_distribution.png` - Basic temperature profile
- `example_100w_heater_analysis.png` - Comprehensive analysis
- `parametric_study_*.png` - Parametric study results
- `interactive_solver_results.png` - Results from interactive solver

## For More Information

See `README.md` for detailed documentation, theory, and advanced usage examples.
