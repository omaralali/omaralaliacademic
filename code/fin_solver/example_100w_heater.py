"""
Example: 100W Heater with Aluminum Rectangular Fin

This example demonstrates solving the temperature distribution for
a realistic scenario with a 100W heater attached to an aluminum fin.
"""

import sys
import numpy as np
import matplotlib.pyplot as plt
from fin_solver import FinSolver


def main():
    print("=" * 70)
    print("Example: 100W Heater with Aluminum Rectangular Fin")
    print("=" * 70)
    print()

    # Create solver
    solver = FinSolver(fin_geometry='rectangular', material='aluminum')

    # Typical parameters for a CPU cooler or similar application
    # Let's design a fin that could dissipate 100W effectively
    solver.set_parameters(
        length=0.1,              # 10 cm long fin
        thickness=0.002,         # 2 mm thick
        width=0.05,              # 5 cm wide
        heat_input=100,          # 100 W heater
        T_inf=25,                # 25°C room temperature
        h=25                     # 25 W/m²·K (natural convection)
    )

    print("Problem Setup:")
    print(f"  Heater power: 100 W")
    print(f"  Fin material: Aluminum (k = {solver.k} W/m·K)")
    print(f"  Fin dimensions: {solver.L*1000:.0f} mm × {solver.w*1000:.0f} mm × {solver.t*1000:.1f} mm")
    print(f"  Ambient temperature: {solver.T_inf}°C")
    print(f"  Convection coefficient: {solver.h} W/m²·K (natural convection)")
    print(f"  Estimated base temperature: {solver.T_base:.1f}°C")
    print()

    # Solve with different boundary conditions
    print("Solving for different boundary conditions...")
    print()

    boundaries = {
        'insulated_tip': 'Insulated Tip (dT/dx = 0)',
        'convective_tip': 'Convective Tip',
        'infinite_fin': 'Infinite Fin Approximation'
    }

    results_summary = {}

    plt.figure(figsize=(14, 10))

    # Plot 1: Temperature distributions
    plt.subplot(2, 2, 1)
    for bc, label in boundaries.items():
        x, T = solver.solve_analytical(boundary=bc)
        results = solver.calculate_heat_transfer(x, T)
        results_summary[bc] = results

        plt.plot(x * 1000, T, linewidth=2, label=label)

    plt.axhline(y=solver.T_inf, color='gray', linestyle=':', linewidth=1, label='Ambient')
    plt.xlabel('Position (mm)', fontsize=11)
    plt.ylabel('Temperature (°C)', fontsize=11)
    plt.title('Temperature Distribution for Different Boundary Conditions', fontsize=12, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize=9)

    # Plot 2: Excess temperature (normalized)
    plt.subplot(2, 2, 2)
    for bc, label in boundaries.items():
        x, T = solver.solve_analytical(boundary=bc)
        theta = T - solver.T_inf
        theta_norm = theta / (solver.T_base - solver.T_inf)
        plt.plot(x * 1000, theta_norm, linewidth=2, label=label)

    plt.xlabel('Position (mm)', fontsize=11)
    plt.ylabel('Normalized Excess Temperature θ/θ₀', fontsize=11)
    plt.title('Normalized Temperature Distribution', fontsize=12, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize=9)

    # Plot 3: Heat flux distribution
    plt.subplot(2, 2, 3)
    for bc, label in boundaries.items():
        x, T = solver.solve_analytical(boundary=bc, n_points=200)
        # Local heat flux: q'' = h * (T - T_inf)
        q_local = solver.h * (T - solver.T_inf)
        plt.plot(x * 1000, q_local, linewidth=2, label=label)

    plt.xlabel('Position (mm)', fontsize=11)
    plt.ylabel('Local Heat Flux (W/m²)', fontsize=11)
    plt.title('Local Convective Heat Flux Distribution', fontsize=12, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize=9)

    # Plot 4: Performance comparison bar chart
    plt.subplot(2, 2, 4)
    bc_names = [boundaries[bc] for bc in results_summary.keys()]
    efficiencies = [results_summary[bc]['efficiency'] * 100 for bc in results_summary.keys()]
    effectiveness = [results_summary[bc]['effectiveness'] for bc in results_summary.keys()]

    x_pos = np.arange(len(bc_names))
    width = 0.35

    plt.bar(x_pos - width/2, efficiencies, width, label='Efficiency (%)', alpha=0.8)
    plt.bar(x_pos + width/2, effectiveness, width, label='Effectiveness', alpha=0.8)

    plt.xlabel('Boundary Condition', fontsize=11)
    plt.ylabel('Value', fontsize=11)
    plt.title('Fin Performance Comparison', fontsize=12, fontweight='bold')
    plt.xticks(x_pos, ['Insulated', 'Convective', 'Infinite'], fontsize=9)
    plt.legend(fontsize=9)
    plt.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()
    plt.savefig('example_100w_heater_analysis.png', dpi=300, bbox_inches='tight')
    print("Comprehensive analysis plot saved as 'example_100w_heater_analysis.png'")
    print()

    # Print detailed results
    print("-" * 70)
    print("RESULTS SUMMARY")
    print("-" * 70)
    print()

    for bc, label in boundaries.items():
        res = results_summary[bc]
        print(f"{label}:")
        print(f"  Base heat transfer:      {res['Q_base']:6.2f} W")
        print(f"  Convective heat transfer:{res['Q_convection']:6.2f} W")
        print(f"  Fin efficiency:          {res['efficiency']*100:6.2f} %")
        print(f"  Fin effectiveness:       {res['effectiveness']:6.2f}")
        print(f"  Tip temperature:         {res['T_tip']:6.2f} °C")
        print()

    # Design evaluation
    print("-" * 70)
    print("DESIGN EVALUATION")
    print("-" * 70)
    print()

    # Use insulated tip as most realistic for this case
    res = results_summary['insulated_tip']

    print(f"Heat dissipation: {res['Q_convection']:.1f} W out of {solver.Q_input} W input")
    print(f"Temperature rise at base: {solver.T_base - solver.T_inf:.1f}°C")
    print()

    if res['effectiveness'] > 2:
        print("✓ GOOD: Fin effectiveness > 2 (fin is beneficial)")
    elif res['effectiveness'] > 1:
        print("⚠ FAIR: Fin effectiveness > 1 but < 2 (marginal benefit)")
    else:
        print("✗ POOR: Fin effectiveness < 1 (fin may not be worth it)")

    print()

    if res['efficiency'] > 0.8:
        print("✓ GOOD: High fin efficiency (> 80%)")
    elif res['efficiency'] > 0.6:
        print("⚠ FAIR: Moderate fin efficiency (60-80%)")
    else:
        print("⚠ Consider: Lower efficiency suggests longer fin may help")

    print()

    # Suggestions for improvement
    print("-" * 70)
    print("DESIGN RECOMMENDATIONS")
    print("-" * 70)
    print()

    if solver.T_base > 85:
        print("⚠ Base temperature is high (>85°C)")
        print("  Consider:")
        print("    - Increasing fin surface area (length or width)")
        print("    - Using multiple fins")
        print("    - Improving convection (add fan for forced convection)")
        print("    - Using higher conductivity material (copper)")

    if res['effectiveness'] < 2:
        print("⚠ Low effectiveness suggests:")
        print("    - Fin may be too short or too thin")
        print("    - Convection coefficient may be too low")
        print("    - Consider forced convection (fan)")

    print()
    print("=" * 70)
    print("Analysis Complete!")
    print("=" * 70)

    plt.show()


if __name__ == "__main__":
    main()
