"""
Extended Fin Heat Transfer Solver

This module solves the temperature distribution along an extended fin
with heat input at the base and convective cooling along its surface.

The governing equation is the 1D steady-state heat equation:
    d²T/dx² - m²(T - T_inf) = 0

where m² = hP/(kA_c)
    h = convection coefficient [W/m²·K]
    P = perimeter [m]
    k = thermal conductivity [W/m·K]
    A_c = cross-sectional area [m²]
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import odeint
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve


class FinSolver:
    """
    Solver for extended fin heat transfer problems.
    """

    def __init__(self, fin_geometry='rectangular', material='aluminum'):
        """
        Initialize the fin solver.

        Parameters:
        -----------
        fin_geometry : str
            Geometry type: 'rectangular', 'cylindrical', 'pin'
        material : str
            Material: 'aluminum', 'copper', 'steel', 'custom'
        """
        self.geometry = fin_geometry
        self.material = material

        # Material properties database [W/m·K]
        self.materials = {
            'aluminum': 237,
            'copper': 401,
            'steel': 50.2,
            'brass': 109,
            'custom': None
        }

        self.k = self.materials.get(material, 237)

    def set_parameters(self, length, thickness=None, width=None, diameter=None,
                      base_temp=None, heat_input=None, T_inf=25, h=10, k=None):
        """
        Set fin parameters.

        Parameters:
        -----------
        length : float
            Fin length [m]
        thickness : float
            Fin thickness for rectangular fin [m]
        width : float
            Fin width for rectangular fin [m]
        diameter : float
            Diameter for cylindrical/pin fin [m]
        base_temp : float
            Base temperature [°C] (either this or heat_input)
        heat_input : float
            Heat input at base [W] (either this or base_temp)
        T_inf : float
            Ambient temperature [°C]
        h : float
            Convection coefficient [W/m²·K]
        k : float
            Thermal conductivity [W/m·K] (overrides material property)
        """
        self.L = length
        self.T_inf = T_inf
        self.h = h

        if k is not None:
            self.k = k

        # Calculate geometric parameters based on fin type
        if self.geometry == 'rectangular':
            if thickness is None or width is None:
                raise ValueError("Rectangular fin requires thickness and width")
            self.t = thickness
            self.w = width
            self.A_c = thickness * width  # Cross-sectional area
            self.P = 2 * (thickness + width)  # Perimeter

        elif self.geometry in ['cylindrical', 'pin']:
            if diameter is None:
                raise ValueError("Cylindrical/pin fin requires diameter")
            self.d = diameter
            self.A_c = np.pi * diameter**2 / 4
            self.P = np.pi * diameter

        # Calculate fin parameter m
        self.m = np.sqrt(self.h * self.P / (self.k * self.A_c))

        # Handle base temperature or heat input
        if base_temp is not None and heat_input is not None:
            raise ValueError("Specify either base_temp or heat_input, not both")

        self.T_base = base_temp
        self.Q_input = heat_input

        # If heat input is given, estimate base temperature
        if heat_input is not None and base_temp is None:
            # Use approximation for fin efficiency
            self.T_base = self._estimate_base_temp_from_heat(heat_input)

    def _estimate_base_temp_from_heat(self, Q):
        """
        Estimate base temperature from heat input using fin efficiency.

        Parameters:
        -----------
        Q : float
            Heat input [W]

        Returns:
        --------
        float
            Estimated base temperature [°C]
        """
        # For an infinitely long fin: Q = sqrt(h*P*k*A_c) * (T_b - T_inf)
        # This gives: T_b = Q / sqrt(h*P*k*A_c) + T_inf

        # Use corrected fin efficiency for finite length
        mL = self.m * self.L

        # For insulated tip (most common):
        # eta_fin = tanh(mL) / mL
        eta_fin = np.tanh(mL) / mL

        # Q = eta_fin * h * A_surf * (T_b - T_inf)
        A_surf = self.P * self.L  # Surface area

        T_base_est = Q / (eta_fin * self.h * A_surf) + self.T_inf

        return T_base_est

    def solve_analytical(self, boundary='insulated_tip', n_points=100):
        """
        Solve using analytical solution for constant cross-section fin.

        Parameters:
        -----------
        boundary : str
            Tip boundary condition: 'insulated_tip', 'infinite_fin', 'convective_tip'
        n_points : int
            Number of points for solution

        Returns:
        --------
        x : ndarray
            Position along fin [m]
        T : ndarray
            Temperature distribution [°C]
        """
        x = np.linspace(0, self.L, n_points)
        theta_b = self.T_base - self.T_inf  # Excess temperature at base

        if boundary == 'insulated_tip':
            # Insulated tip: dT/dx = 0 at x = L
            theta = theta_b * np.cosh(self.m * (self.L - x)) / np.cosh(self.m * self.L)

        elif boundary == 'infinite_fin':
            # Infinitely long fin approximation
            theta = theta_b * np.exp(-self.m * x)

        elif boundary == 'convective_tip':
            # Convective tip with same h as sides
            # More complex solution involving both cosh and sinh
            mL = self.m * self.L
            h_term = self.h / (self.m * self.k)

            numerator = np.cosh(self.m * (self.L - x)) + h_term * np.sinh(self.m * (self.L - x))
            denominator = np.cosh(mL) + h_term * np.sinh(mL)
            theta = theta_b * numerator / denominator

        T = theta + self.T_inf

        return x, T

    def solve_numerical(self, n_nodes=100, boundary='insulated_tip'):
        """
        Solve using finite difference method (allows for variable properties).

        Parameters:
        -----------
        n_nodes : int
            Number of nodes
        boundary : str
            Tip boundary condition

        Returns:
        --------
        x : ndarray
            Position along fin [m]
        T : ndarray
            Temperature distribution [°C]
        """
        dx = self.L / (n_nodes - 1)
        x = np.linspace(0, self.L, n_nodes)

        # Build coefficient matrix for d²T/dx² - m²(T - T_inf) = 0
        # Discretized: (T[i+1] - 2*T[i] + T[i-1])/dx² - m²(T[i] - T_inf) = 0

        # Rearrange: T[i-1] - (2 + m²*dx²)*T[i] + T[i+1] = -m²*dx²*T_inf

        m_sq_dx_sq = (self.m * dx)**2

        # Main diagonal
        main_diag = -(2 + m_sq_dx_sq) * np.ones(n_nodes)
        # Off diagonals
        off_diag = np.ones(n_nodes - 1)

        # Construct matrix
        A = diags([off_diag, main_diag, off_diag], [-1, 0, 1], format='csr')

        # Right-hand side
        b = -m_sq_dx_sq * self.T_inf * np.ones(n_nodes)

        # Apply boundary conditions
        # Base (x=0): T = T_base
        A = A.tolil()  # Convert to lil for efficient modification
        A[0, :] = 0
        A[0, 0] = 1
        b[0] = self.T_base

        # Tip boundary condition
        if boundary == 'insulated_tip':
            # dT/dx = 0: (T[n] - T[n-1])/dx = 0 => T[n] = T[n-1]
            A[-1, :] = 0
            A[-1, -1] = 1
            A[-1, -2] = -1
            b[-1] = 0

        elif boundary == 'convective_tip':
            # -k*dT/dx = h*(T - T_inf) at tip
            # Using backward difference: -k*(T[n] - T[n-1])/dx = h*(T[n] - T_inf)
            # Rearrange: -k*T[n-1] + (k + h*dx)*T[n] = h*dx*T_inf
            A[-1, :] = 0
            A[-1, -2] = -self.k
            A[-1, -1] = self.k + self.h * dx
            b[-1] = self.h * dx * self.T_inf

        A = A.tocsr()  # Convert back to csr for efficient solving

        # Solve the system
        T = spsolve(A, b)

        return x, T

    def calculate_heat_transfer(self, x, T):
        """
        Calculate heat transfer from the fin.

        Parameters:
        -----------
        x : ndarray
            Position array
        T : ndarray
            Temperature array

        Returns:
        --------
        dict
            Heat transfer results
        """
        # Heat transfer at base (Fourier's law)
        dT_dx_base = (T[1] - T[0]) / (x[1] - x[0])
        Q_base = -self.k * self.A_c * dT_dx_base

        # Total convective heat transfer (integrate over surface)
        dx = x[1] - x[0]
        Q_conv = np.sum(self.h * self.P * (T - self.T_inf) * dx)

        # Fin efficiency
        Q_max = self.h * self.P * self.L * (self.T_base - self.T_inf)
        eta_fin = Q_conv / Q_max if Q_max > 0 else 0

        # Fin effectiveness
        Q_no_fin = self.h * self.A_c * (self.T_base - self.T_inf)
        epsilon = Q_conv / Q_no_fin if Q_no_fin > 0 else 0

        return {
            'Q_base': Q_base,
            'Q_convection': Q_conv,
            'efficiency': eta_fin,
            'effectiveness': epsilon,
            'T_tip': T[-1]
        }

    def plot_temperature_distribution(self, x, T, save_path=None):
        """
        Plot temperature distribution along the fin.

        Parameters:
        -----------
        x : ndarray
            Position array [m]
        T : ndarray
            Temperature array [°C]
        save_path : str, optional
            Path to save figure
        """
        plt.figure(figsize=(10, 6))
        plt.plot(x * 1000, T, 'b-', linewidth=2, label='Temperature')
        plt.axhline(y=self.T_inf, color='r', linestyle='--', label=f'Ambient ({self.T_inf}°C)')
        plt.xlabel('Position along fin (mm)', fontsize=12)
        plt.ylabel('Temperature (°C)', fontsize=12)
        plt.title('Temperature Distribution in Extended Fin', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.legend(fontsize=10)

        # Add annotations
        plt.annotate(f'Base: {T[0]:.1f}°C',
                    xy=(x[0]*1000, T[0]),
                    xytext=(10, 10),
                    textcoords='offset points',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                    fontsize=9)

        plt.annotate(f'Tip: {T[-1]:.1f}°C',
                    xy=(x[-1]*1000, T[-1]),
                    xytext=(-50, 10),
                    textcoords='offset points',
                    bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5),
                    fontsize=9)

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Figure saved to {save_path}")

        plt.show()

        return plt.gcf()


def example_usage():
    """
    Example usage of the FinSolver class.
    """
    print("=" * 70)
    print("Extended Fin Heat Transfer Solver")
    print("=" * 70)
    print()

    # Create solver for aluminum rectangular fin
    solver = FinSolver(fin_geometry='rectangular', material='aluminum')

    # Set parameters
    # Example: 100W heater, 10cm long aluminum fin
    solver.set_parameters(
        length=0.1,              # 10 cm
        thickness=0.002,         # 2 mm
        width=0.05,              # 5 cm
        heat_input=100,          # 100 W
        T_inf=25,                # 25°C ambient
        h=25                     # 25 W/m²·K convection coefficient
    )

    print(f"Fin Parameters:")
    print(f"  Geometry: {solver.geometry}")
    print(f"  Material: {solver.material} (k = {solver.k} W/m·K)")
    print(f"  Length: {solver.L*1000:.1f} mm")
    print(f"  Cross-section: {solver.t*1000:.1f} mm × {solver.w*1000:.1f} mm")
    print(f"  Heat input: {solver.Q_input} W")
    print(f"  Estimated base temperature: {solver.T_base:.1f}°C")
    print(f"  Ambient temperature: {solver.T_inf}°C")
    print(f"  Convection coefficient: {solver.h} W/m²·K")
    print(f"  Fin parameter m: {solver.m:.2f} m⁻¹")
    print()

    # Solve analytically
    print("Solving analytically (insulated tip)...")
    x_ana, T_ana = solver.solve_analytical(boundary='insulated_tip')
    results_ana = solver.calculate_heat_transfer(x_ana, T_ana)

    print(f"\nAnalytical Solution Results:")
    print(f"  Heat transfer at base: {results_ana['Q_base']:.2f} W")
    print(f"  Total convective heat transfer: {results_ana['Q_convection']:.2f} W")
    print(f"  Fin efficiency: {results_ana['efficiency']*100:.2f}%")
    print(f"  Fin effectiveness: {results_ana['effectiveness']:.2f}")
    print(f"  Tip temperature: {results_ana['T_tip']:.2f}°C")
    print()

    # Solve numerically
    print("Solving numerically (insulated tip)...")
    x_num, T_num = solver.solve_numerical(n_nodes=100, boundary='insulated_tip')
    results_num = solver.calculate_heat_transfer(x_num, T_num)

    print(f"\nNumerical Solution Results:")
    print(f"  Heat transfer at base: {results_num['Q_base']:.2f} W")
    print(f"  Total convective heat transfer: {results_num['Q_convection']:.2f} W")
    print(f"  Fin efficiency: {results_num['efficiency']*100:.2f}%")
    print(f"  Fin effectiveness: {results_num['effectiveness']:.2f}")
    print(f"  Tip temperature: {results_num['T_tip']:.2f}°C")
    print()

    # Plot comparison
    plt.figure(figsize=(12, 6))
    plt.plot(x_ana * 1000, T_ana, 'b-', linewidth=2, label='Analytical')
    plt.plot(x_num * 1000, T_num, 'r--', linewidth=2, label='Numerical', alpha=0.7)
    plt.axhline(y=solver.T_inf, color='gray', linestyle=':', label=f'Ambient ({solver.T_inf}°C)')
    plt.xlabel('Position along fin (mm)', fontsize=12)
    plt.ylabel('Temperature (°C)', fontsize=12)
    plt.title('Temperature Distribution: Analytical vs Numerical', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize=10)
    plt.tight_layout()
    plt.savefig('fin_temperature_distribution.png', dpi=300, bbox_inches='tight')
    print("Temperature distribution plot saved as 'fin_temperature_distribution.png'")
    plt.show()

    print("\n" + "=" * 70)
    print("Analysis complete!")
    print("=" * 70)


if __name__ == "__main__":
    example_usage()
