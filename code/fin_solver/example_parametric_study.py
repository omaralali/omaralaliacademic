"""
Example: Parametric Study of Fin Design

This script demonstrates how to perform parametric studies to optimize
fin design for different operating conditions.
"""

import numpy as np
import matplotlib.pyplot as plt
from fin_solver import FinSolver


def study_fin_length(heat_input=100, material='aluminum'):
    """
    Study the effect of fin length on performance.
    """
    print("=" * 70)
    print("Parametric Study: Effect of Fin Length")
    print("=" * 70)
    print()

    # Range of fin lengths to study
    lengths = np.linspace(0.02, 0.20, 20)  # 2 cm to 20 cm

    efficiencies = []
    effectiveness = []
    base_temps = []
    heat_dissipated = []

    for L in lengths:
        solver = FinSolver(fin_geometry='rectangular', material=material)
        solver.set_parameters(
            length=L,
            thickness=0.002,
            width=0.05,
            heat_input=heat_input,
            T_inf=25,
            h=25
        )

        x, T = solver.solve_analytical(boundary='insulated_tip')
        results = solver.calculate_heat_transfer(x, T)

        efficiencies.append(results['efficiency'])
        effectiveness.append(results['effectiveness'])
        base_temps.append(solver.T_base)
        heat_dissipated.append(results['Q_convection'])

    # Plotting
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))

    # Plot 1: Efficiency vs Length
    ax1.plot(lengths * 100, np.array(efficiencies) * 100, 'b-', linewidth=2, marker='o')
    ax1.set_xlabel('Fin Length (cm)', fontsize=11)
    ax1.set_ylabel('Fin Efficiency (%)', fontsize=11)
    ax1.set_title('Efficiency vs Fin Length', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)

    # Plot 2: Effectiveness vs Length
    ax2.plot(lengths * 100, effectiveness, 'r-', linewidth=2, marker='s')
    ax2.axhline(y=1, color='gray', linestyle='--', label='Effectiveness = 1')
    ax2.set_xlabel('Fin Length (cm)', fontsize=11)
    ax2.set_ylabel('Fin Effectiveness', fontsize=11)
    ax2.set_title('Effectiveness vs Fin Length', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.legend()

    # Plot 3: Base Temperature vs Length
    ax3.plot(lengths * 100, base_temps, 'g-', linewidth=2, marker='^')
    ax3.set_xlabel('Fin Length (cm)', fontsize=11)
    ax3.set_ylabel('Base Temperature (°C)', fontsize=11)
    ax3.set_title('Base Temperature vs Fin Length', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3)

    # Plot 4: Heat Dissipated vs Length
    ax4.plot(lengths * 100, heat_dissipated, 'm-', linewidth=2, marker='d')
    ax4.axhline(y=heat_input, color='gray', linestyle='--', label=f'Input: {heat_input}W')
    ax4.set_xlabel('Fin Length (cm)', fontsize=11)
    ax4.set_ylabel('Heat Dissipated (W)', fontsize=11)
    ax4.set_title('Heat Dissipation vs Fin Length', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3)
    ax4.legend()

    plt.tight_layout()
    plt.savefig('parametric_study_length.png', dpi=300, bbox_inches='tight')
    print("Length parametric study saved as 'parametric_study_length.png'")
    print()

    # Find optimal length
    optimal_idx = np.argmax(effectiveness)
    print(f"Optimal fin length: {lengths[optimal_idx]*100:.1f} cm")
    print(f"  Effectiveness: {effectiveness[optimal_idx]:.2f}")
    print(f"  Efficiency: {efficiencies[optimal_idx]*100:.1f}%")
    print(f"  Base temperature: {base_temps[optimal_idx]:.1f}°C")
    print()

    return fig


def study_convection_coefficient(heat_input=100, material='aluminum'):
    """
    Study the effect of convection coefficient (e.g., natural vs forced convection).
    """
    print("=" * 70)
    print("Parametric Study: Effect of Convection Coefficient")
    print("=" * 70)
    print()

    # Range of convection coefficients
    # Natural convection: 5-25 W/m²·K
    # Forced convection: 25-250 W/m²·K
    h_values = np.logspace(np.log10(5), np.log10(250), 20)

    efficiencies = []
    effectiveness = []
    base_temps = []
    tip_temps = []

    for h in h_values:
        solver = FinSolver(fin_geometry='rectangular', material=material)
        solver.set_parameters(
            length=0.1,
            thickness=0.002,
            width=0.05,
            heat_input=heat_input,
            T_inf=25,
            h=h
        )

        x, T = solver.solve_analytical(boundary='insulated_tip')
        results = solver.calculate_heat_transfer(x, T)

        efficiencies.append(results['efficiency'])
        effectiveness.append(results['effectiveness'])
        base_temps.append(solver.T_base)
        tip_temps.append(results['T_tip'])

    # Plotting
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))

    # Plot 1: Efficiency vs h
    ax1.semilogx(h_values, np.array(efficiencies) * 100, 'b-', linewidth=2, marker='o')
    ax1.set_xlabel('Convection Coefficient h (W/m²·K)', fontsize=11)
    ax1.set_ylabel('Fin Efficiency (%)', fontsize=11)
    ax1.set_title('Efficiency vs Convection Coefficient', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.axvline(x=25, color='gray', linestyle='--', alpha=0.5, label='Natural→Forced')
    ax1.legend()

    # Plot 2: Effectiveness vs h
    ax2.semilogx(h_values, effectiveness, 'r-', linewidth=2, marker='s')
    ax2.axhline(y=1, color='gray', linestyle='--', alpha=0.5)
    ax2.set_xlabel('Convection Coefficient h (W/m²·K)', fontsize=11)
    ax2.set_ylabel('Fin Effectiveness', fontsize=11)
    ax2.set_title('Effectiveness vs Convection Coefficient', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.axvline(x=25, color='gray', linestyle='--', alpha=0.5, label='Natural→Forced')
    ax2.legend()

    # Plot 3: Base Temperature vs h
    ax3.semilogx(h_values, base_temps, 'g-', linewidth=2, marker='^')
    ax3.set_xlabel('Convection Coefficient h (W/m²·K)', fontsize=11)
    ax3.set_ylabel('Base Temperature (°C)', fontsize=11)
    ax3.set_title('Base Temperature vs Convection Coefficient', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.axvline(x=25, color='gray', linestyle='--', alpha=0.5, label='Natural→Forced')
    ax3.legend()

    # Plot 4: Temperature drop (base to tip) vs h
    temp_drop = np.array(base_temps) - np.array(tip_temps)
    ax4.semilogx(h_values, temp_drop, 'm-', linewidth=2, marker='d')
    ax4.set_xlabel('Convection Coefficient h (W/m²·K)', fontsize=11)
    ax4.set_ylabel('Temperature Drop (°C)', fontsize=11)
    ax4.set_title('Base-to-Tip Temperature Drop vs h', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3)
    ax4.axvline(x=25, color='gray', linestyle='--', alpha=0.5, label='Natural→Forced')
    ax4.legend()

    plt.tight_layout()
    plt.savefig('parametric_study_convection.png', dpi=300, bbox_inches='tight')
    print("Convection parametric study saved as 'parametric_study_convection.png'")
    print()

    # Compare natural vs forced convection
    idx_natural = np.argmin(np.abs(h_values - 10))  # h ≈ 10 W/m²·K
    idx_forced = np.argmin(np.abs(h_values - 100))  # h ≈ 100 W/m²·K

    print("Comparison: Natural vs Forced Convection")
    print(f"\nNatural Convection (h ≈ {h_values[idx_natural]:.1f} W/m²·K):")
    print(f"  Base temperature: {base_temps[idx_natural]:.1f}°C")
    print(f"  Effectiveness: {effectiveness[idx_natural]:.2f}")

    print(f"\nForced Convection (h ≈ {h_values[idx_forced]:.1f} W/m²·K):")
    print(f"  Base temperature: {base_temps[idx_forced]:.1f}°C")
    print(f"  Effectiveness: {effectiveness[idx_forced]:.2f}")

    temp_reduction = base_temps[idx_natural] - base_temps[idx_forced]
    print(f"\nTemperature reduction with forced convection: {temp_reduction:.1f}°C")
    print()

    return fig


def study_material_comparison(heat_input=100):
    """
    Compare different materials.
    """
    print("=" * 70)
    print("Parametric Study: Material Comparison")
    print("=" * 70)
    print()

    materials = ['aluminum', 'copper', 'steel', 'brass']
    colors = ['blue', 'orange', 'red', 'purple']

    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))

    for material, color in zip(materials, colors):
        solver = FinSolver(fin_geometry='rectangular', material=material)
        solver.set_parameters(
            length=0.1,
            thickness=0.002,
            width=0.05,
            heat_input=heat_input,
            T_inf=25,
            h=25
        )

        x, T = solver.solve_analytical(boundary='insulated_tip')
        results = solver.calculate_heat_transfer(x, T)

        # Plot temperature distribution
        ax1.plot(x * 100, T, linewidth=2, label=f'{material.capitalize()} (k={solver.k})', color=color)

        # Store results for bar charts
        if material == materials[0]:
            base_temps = []
            efficiencies = []
            effectiveness = []
            heat_diss = []

        base_temps.append(solver.T_base)
        efficiencies.append(results['efficiency'] * 100)
        effectiveness.append(results['effectiveness'])
        heat_diss.append(results['Q_convection'])

    ax1.axhline(y=25, color='gray', linestyle=':', label='Ambient')
    ax1.set_xlabel('Position (cm)', fontsize=11)
    ax1.set_ylabel('Temperature (°C)', fontsize=11)
    ax1.set_title('Temperature Distribution: Material Comparison', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=9)

    # Bar charts
    x_pos = np.arange(len(materials))
    width = 0.6

    ax2.bar(x_pos, base_temps, width, color=colors, alpha=0.7)
    ax2.set_ylabel('Base Temperature (°C)', fontsize=11)
    ax2.set_title('Base Temperature by Material', fontsize=12, fontweight='bold')
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels([m.capitalize() for m in materials], fontsize=9)
    ax2.grid(True, alpha=0.3, axis='y')

    ax3.bar(x_pos, efficiencies, width, color=colors, alpha=0.7)
    ax3.set_ylabel('Efficiency (%)', fontsize=11)
    ax3.set_title('Fin Efficiency by Material', fontsize=12, fontweight='bold')
    ax3.set_xticks(x_pos)
    ax3.set_xticklabels([m.capitalize() for m in materials], fontsize=9)
    ax3.grid(True, alpha=0.3, axis='y')

    ax4.bar(x_pos, effectiveness, width, color=colors, alpha=0.7)
    ax4.set_ylabel('Effectiveness', fontsize=11)
    ax4.set_title('Fin Effectiveness by Material', fontsize=12, fontweight='bold')
    ax4.set_xticks(x_pos)
    ax4.set_xticklabels([m.capitalize() for m in materials], fontsize=9)
    ax4.grid(True, alpha=0.3, axis='y')
    ax4.axhline(y=1, color='gray', linestyle='--', alpha=0.5)

    plt.tight_layout()
    plt.savefig('parametric_study_materials.png', dpi=300, bbox_inches='tight')
    print("Material comparison study saved as 'parametric_study_materials.png'")
    print()

    # Print results table
    print(f"{'Material':<12} {'k (W/m·K)':<12} {'T_base (°C)':<14} {'Efficiency (%)':<15} {'Effectiveness':<15}")
    print("-" * 70)
    for i, material in enumerate(materials):
        solver = FinSolver(fin_geometry='rectangular', material=material)
        print(f"{material.capitalize():<12} {solver.k:<12.1f} {base_temps[i]:<14.1f} {efficiencies[i]:<15.1f} {effectiveness[i]:<15.2f}")

    print()
    return fig


def main():
    """
    Run all parametric studies.
    """
    print()
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 15 + "PARAMETRIC DESIGN STUDY FOR FIN HEAT TRANSFER" + " " * 8 + "║")
    print("╚" + "═" * 68 + "╝")
    print()

    # Study 1: Fin length
    study_fin_length(heat_input=100)

    # Study 2: Convection coefficient
    study_convection_coefficient(heat_input=100)

    # Study 3: Material comparison
    study_material_comparison(heat_input=100)

    print("=" * 70)
    print("All parametric studies complete!")
    print("Generated plots:")
    print("  1. parametric_study_length.png")
    print("  2. parametric_study_convection.png")
    print("  3. parametric_study_materials.png")
    print("=" * 70)

    plt.show()


if __name__ == "__main__":
    main()
