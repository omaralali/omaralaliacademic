"""
Interactive Fin Solver

This script provides an interactive interface for solving fin heat transfer
problems with user-specified parameters.
"""

import sys
import numpy as np
import matplotlib.pyplot as plt
from fin_solver import FinSolver


def get_input(prompt, value_type=float, default=None, valid_range=None):
    """
    Get user input with validation.
    """
    while True:
        try:
            if default is not None:
                user_input = input(f"{prompt} [{default}]: ").strip()
                if user_input == "":
                    return default
            else:
                user_input = input(f"{prompt}: ").strip()

            value = value_type(user_input)

            if valid_range is not None:
                min_val, max_val = valid_range
                if not (min_val <= value <= max_val):
                    print(f"  Error: Value must be between {min_val} and {max_val}")
                    continue

            return value

        except ValueError:
            print(f"  Error: Please enter a valid {value_type.__name__}")
        except KeyboardInterrupt:
            print("\n\nExiting...")
            sys.exit(0)


def get_choice(prompt, options):
    """
    Get user choice from a list of options.
    """
    print(f"\n{prompt}")
    for i, option in enumerate(options, 1):
        print(f"  {i}. {option}")

    while True:
        try:
            choice = get_input(f"Enter choice (1-{len(options)})", int, valid_range=(1, len(options)))
            return options[choice - 1]
        except KeyboardInterrupt:
            print("\n\nExiting...")
            sys.exit(0)


def main():
    """
    Interactive solver main function.
    """
    print()
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 18 + "INTERACTIVE FIN HEAT TRANSFER SOLVER" + " " * 14 + "║")
    print("╚" + "═" * 68 + "╝")
    print()
    print("This solver calculates temperature distribution in extended fins.")
    print()

    # Get geometry type
    geometries = ["Rectangular fin", "Cylindrical/Pin fin"]
    geometry_choice = get_choice("Select fin geometry:", geometries)

    if "Rectangular" in geometry_choice:
        geometry = 'rectangular'
    else:
        geometry = 'cylindrical'

    # Get material
    materials_list = ["Aluminum (k=237 W/m·K)", "Copper (k=401 W/m·K)",
                      "Steel (k=50.2 W/m·K)", "Brass (k=109 W/m·K)",
                      "Custom material"]
    material_choice = get_choice("Select material:", materials_list)

    material_map = {
        "Aluminum": 'aluminum',
        "Copper": 'copper',
        "Steel": 'steel',
        "Brass": 'brass',
        "Custom": 'custom'
    }

    material = None
    for key, value in material_map.items():
        if key in material_choice:
            material = value
            break

    # Create solver
    solver = FinSolver(fin_geometry=geometry, material=material)

    print("\n" + "-" * 70)
    print("FIN DIMENSIONS")
    print("-" * 70)

    # Get dimensions
    print("\nNote: Enter dimensions in millimeters (mm)")
    length = get_input("Fin length (mm)", float, default=100, valid_range=(1, 1000)) / 1000

    if geometry == 'rectangular':
        thickness = get_input("Fin thickness (mm)", float, default=2, valid_range=(0.1, 100)) / 1000
        width = get_input("Fin width (mm)", float, default=50, valid_range=(1, 500)) / 1000
        diameter = None
    else:
        diameter = get_input("Fin diameter (mm)", float, default=5, valid_range=(0.5, 100)) / 1000
        thickness = None
        width = None

    print("\n" + "-" * 70)
    print("THERMAL CONDITIONS")
    print("-" * 70)

    # Heat input or base temperature
    input_options = ["Heat input (W)", "Base temperature (°C)"]
    input_choice = get_choice("\nHow do you want to specify the heat load?", input_options)

    if "Heat input" in input_choice:
        heat_input = get_input("\nHeat input (W)", float, default=100, valid_range=(0.1, 1000))
        base_temp = None
    else:
        base_temp = get_input("\nBase temperature (°C)", float, default=100, valid_range=(25, 500))
        heat_input = None

    # Ambient conditions
    T_inf = get_input("Ambient temperature (°C)", float, default=25, valid_range=(-50, 100))

    # Convection coefficient
    print("\nTypical convection coefficients:")
    print("  Natural convection: 5-25 W/m²·K")
    print("  Forced convection (fan): 25-250 W/m²·K")
    h = get_input("Convection coefficient (W/m²·K)", float, default=25, valid_range=(1, 1000))

    # Custom thermal conductivity
    k = None
    if material == 'custom':
        k = get_input("Thermal conductivity (W/m·K)", float, default=200, valid_range=(0.1, 500))

    # Set parameters
    solver.set_parameters(
        length=length,
        thickness=thickness,
        width=width,
        diameter=diameter,
        base_temp=base_temp,
        heat_input=heat_input,
        T_inf=T_inf,
        h=h,
        k=k
    )

    # Boundary condition
    bc_options = ["Insulated tip (most common)", "Convective tip", "Infinite fin (approximation)"]
    bc_choice = get_choice("\nSelect tip boundary condition:", bc_options)

    bc_map = {
        "Insulated": 'insulated_tip',
        "Convective": 'convective_tip',
        "Infinite": 'infinite_fin'
    }

    boundary = None
    for key, value in bc_map.items():
        if key in bc_choice:
            boundary = value
            break

    # Solution method
    method_options = ["Analytical (fast)", "Numerical (flexible)"]
    method_choice = get_choice("\nSelect solution method:", method_options)

    print("\n" + "=" * 70)
    print("SOLVING...")
    print("=" * 70)
    print()

    # Solve
    if "Analytical" in method_choice:
        x, T = solver.solve_analytical(boundary=boundary, n_points=200)
        method = "Analytical"
    else:
        x, T = solver.solve_numerical(n_nodes=200, boundary=boundary)
        method = "Numerical"

    # Calculate results
    results = solver.calculate_heat_transfer(x, T)

    # Display results
    print("PROBLEM SUMMARY")
    print("-" * 70)
    print(f"Geometry: {geometry.capitalize()}")
    print(f"Material: {solver.material.capitalize()} (k = {solver.k} W/m·K)")
    if geometry == 'rectangular':
        print(f"Dimensions: {length*1000:.1f} mm × {width*1000:.1f} mm × {thickness*1000:.1f} mm")
    else:
        print(f"Dimensions: Length = {length*1000:.1f} mm, Diameter = {diameter*1000:.1f} mm")
    print(f"Base temperature: {solver.T_base:.1f}°C")
    if heat_input:
        print(f"Heat input: {heat_input} W")
    print(f"Ambient: {T_inf}°C, h = {h} W/m²·K")
    print(f"Boundary: {bc_choice}")
    print(f"Method: {method}")
    print()

    print("RESULTS")
    print("-" * 70)
    print(f"Base temperature:           {solver.T_base:8.2f} °C")
    print(f"Tip temperature:            {results['T_tip']:8.2f} °C")
    print(f"Temperature drop (base-tip):{solver.T_base - results['T_tip']:8.2f} °C")
    print()
    print(f"Heat transfer at base:      {results['Q_base']:8.2f} W")
    print(f"Convective heat transfer:   {results['Q_convection']:8.2f} W")
    print()
    print(f"Fin efficiency:             {results['efficiency']*100:8.2f} %")
    print(f"Fin effectiveness:          {results['effectiveness']:8.2f}")
    print()

    # Performance evaluation
    print("PERFORMANCE EVALUATION")
    print("-" * 70)

    if results['effectiveness'] > 2:
        print("✓ EXCELLENT: Fin effectiveness > 2")
        print("  The fin is highly effective and significantly enhances heat transfer.")
    elif results['effectiveness'] > 1:
        print("✓ GOOD: Fin effectiveness > 1")
        print("  The fin improves heat transfer compared to no fin.")
    else:
        print("✗ POOR: Fin effectiveness < 1")
        print("  The fin may not be beneficial. Consider redesign.")

    print()

    if results['efficiency'] > 0.8:
        print("✓ High fin efficiency (>80%)")
        print("  The fin is well-utilized along its length.")
    elif results['efficiency'] > 0.6:
        print("⚠ Moderate fin efficiency (60-80%)")
        print("  The fin is reasonably effective but could be optimized.")
    else:
        print("⚠ Low fin efficiency (<60%)")
        print("  Consider shorter fin or higher thermal conductivity material.")

    print()

    if solver.T_base > 85:
        print("⚠ WARNING: Base temperature > 85°C")
        print("  Consider improving cooling:")
        print("    - Increase fin surface area")
        print("    - Add forced convection (fan)")
        print("    - Use higher conductivity material")
        print("    - Add multiple fins")

    print()
    print("=" * 70)

    # Plot
    print("\nGenerating plot...")
    fig = plt.figure(figsize=(12, 8))

    # Temperature distribution
    ax1 = plt.subplot(2, 2, 1)
    ax1.plot(x * 1000, T, 'b-', linewidth=2.5)
    ax1.axhline(y=T_inf, color='r', linestyle='--', linewidth=1.5, label=f'Ambient ({T_inf}°C)')
    ax1.scatter([0, x[-1]*1000], [T[0], T[-1]], color='red', s=100, zorder=5)
    ax1.set_xlabel('Position (mm)', fontsize=11)
    ax1.set_ylabel('Temperature (°C)', fontsize=11)
    ax1.set_title('Temperature Distribution', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.legend()

    # Excess temperature
    ax2 = plt.subplot(2, 2, 2)
    theta = T - T_inf
    ax2.plot(x * 1000, theta, 'g-', linewidth=2.5)
    ax2.set_xlabel('Position (mm)', fontsize=11)
    ax2.set_ylabel('Excess Temperature (°C)', fontsize=11)
    ax2.set_title('Excess Temperature (T - T∞)', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3)

    # Local heat flux
    ax3 = plt.subplot(2, 2, 3)
    q_local = h * (T - T_inf)
    ax3.plot(x * 1000, q_local, 'r-', linewidth=2.5)
    ax3.set_xlabel('Position (mm)', fontsize=11)
    ax3.set_ylabel('Heat Flux (W/m²)', fontsize=11)
    ax3.set_title('Local Convective Heat Flux', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3)

    # Performance metrics
    ax4 = plt.subplot(2, 2, 4)
    metrics = ['Efficiency\n(%)', 'Effectiveness']
    values = [results['efficiency'] * 100, results['effectiveness']]
    colors = ['#3498db', '#e74c3c']
    bars = ax4.bar(metrics, values, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)

    # Add value labels on bars
    for bar, value in zip(bars, values):
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height,
                f'{value:.2f}',
                ha='center', va='bottom', fontsize=12, fontweight='bold')

    ax4.set_ylabel('Value', fontsize=11)
    ax4.set_title('Performance Metrics', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()
    plt.savefig('interactive_solver_results.png', dpi=300, bbox_inches='tight')
    print("Results plot saved as 'interactive_solver_results.png'")

    plt.show()

    print("\n" + "=" * 70)
    print("Analysis complete! Thank you for using the fin solver.")
    print("=" * 70)
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Exiting...")
        sys.exit(0)
