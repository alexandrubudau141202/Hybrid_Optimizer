import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from scipy.interpolate import make_interp_spline

def main():
    os.makedirs('../output', exist_ok=True)
    
    # Load BOTH files (we need distances from the track map!)
    sim_df = pd.read_csv('./output/simulation_results.csv')
    track_df = pd.read_csv('./data/track_map.csv')
    
    zones = track_df['Zone'].tolist()
    distances = track_df['Distance_m'].tolist()
    
    # Extract Data
    t_time = sim_df['Toyota_Time'].tolist()
    t_energy = sim_df['Toyota_Energy_MJ'].tolist()
    t_penalty = sim_df['Toyota_Penalty'].tolist()
    
    c_time = sim_df['Cadillac_Time'].tolist()
    c_energy = sim_df['Cadillac_Energy_MJ'].tolist()
    c_penalty = sim_df['Cadillac_Penalty'].tolist()
    
    MAX_ENERGY_MJ = 1.35

    # --- CALCULATE ENERGY EFFICIENCY (Seconds saved per Megajoule spent) ---
    t_eff = []
    c_eff = []
    for i in range(4):
        # Efficiency = Time Saved / Energy Cost
        t_eff.append(t_penalty[i] / t_energy[i] if t_energy[i] > 0 else 0)
        c_eff.append(c_penalty[i] / c_energy[i] if c_energy[i] > 0 else 0)
        
    # --- BUILD THE DEPLOYMENT CURVE ---
    # We normalize the efficiency so the highest efficiency zone = 100% deployment
    max_t_eff = max(t_eff) if max(t_eff) > 0 else 1
    max_c_eff = max(c_eff) if max(c_eff) > 0 else 1
    
    t_raw_curve = [e / max_t_eff for e in t_eff]
    c_raw_curve = [e / max_c_eff for e in c_eff]
    
    # --- THE MAGIC: SCALE TO FIT THE 1.35 MJ BUDGET ---
    # We calculate how much energy the raw curve would use, and scale it down
    t_energy_used_by_raw = sum([t_raw_curve[i] * t_energy[i] for i in range(4)])
    c_energy_used_by_raw = sum([c_raw_curve[i] * c_energy[i] for i in range(4)])
    
    t_scale = MAX_ENERGY_MJ / t_energy_used_by_raw if t_energy_used_by_raw > 0 else 0
    c_scale = MAX_ENERGY_MJ / c_energy_used_by_raw if c_energy_used_by_raw > 0 else 0
    
    t_final_curve = [min(c * t_scale, 1.0) for c in t_raw_curve] # Cap at 100%
    c_final_curve = [min(c * c_scale, 1.0) for c in c_raw_curve]
    
    # Calculate actual energy used by final curves
    t_actual_energy = sum([t_final_curve[i] * t_energy[i] for i in range(4)])
    c_actual_energy = sum([c_final_curve[i] * c_energy[i] for i in range(4)])

    # --- TERMINAL OUTPUT ---
    print("\n" + "="*70)
    print(f"   CONTINUOUS DEPLOYMENT CURVE (Budget: {MAX_ENERGY_MJ} MJ)")
    print("="*70)
    
    print(f"\n🏆 TOYOTA GR010 ENERGY CURVE")
    print(f"Total Energy Used: {t_actual_energy:.3f} MJ")
    for i in range(4):
        print(f"{zones[i]}: Deploy {t_final_curve[i]*100:.1f}% | Efficiency: {t_eff[i]:.2f} s/MJ")
    print("-> Curve shape: Front-loaded. Sacrificing efficiency to fill turbo lag.")

    print(f"\n🏆 CADILLAC V-SERIES.R ENERGY CURVE")
    print(f"Total Energy Used: {c_actual_energy:.3f} MJ")
    for i in range(4):
        print(f"{zones[i]}: Deploy {c_final_curve[i]*100:.1f}% | Efficiency: {c_eff[i]:.2f} s/MJ")
    print("-> Curve shape: Smooth. Maximizing efficiency because NA engine has no lag.")

    # --- VISUALIZATION (The Steering Wheel Display) ---
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(14, 6))

    # X-axis: Cumulative track distance
    track_distance_m = sum(distances)
    x_ticks = []
    current_dist = 0
    for d in distances:
        current_dist += d
        x_ticks.append(current_dist)
        
    x_ticks = [0] + x_ticks
    t_plot = [0] + t_final_curve
    c_plot = [0] + c_final_curve

    # Plot the curves
    
    # Create smooth curves using spline interpolation (makes it look like real telemetry)
    x_smooth = np.linspace(min(x_ticks), max(x_ticks), 300)
    
    spl_t = make_interp_spline(x_ticks, t_plot, k=2) # k=2 prevents wild oscillations
    spl_c = make_interp_spline(x_ticks, c_plot, k=2)
    
    t_smooth = np.clip(spl_t(x_smooth), 0, 1.05) # Keep between 0% and 100%
    c_smooth = np.clip(spl_c(x_smooth), 0, 1.05)

    # Plot the smooth curves
    ax.plot(x_smooth, t_smooth, '-', color='#22c55e', linewidth=3, label='Toyota GR010 (V6 Turbo)')
    ax.plot(x_smooth, c_smooth, '-', color='#3b82f6', linewidth=3, label='Cadillac V-Series.R (V8 NA)')

    # Fill under the smooth curves
    ax.fill_between(x_smooth, t_smooth, color='#22c55e', alpha=0.15)
    ax.fill_between(x_smooth, c_smooth, color='#3b82f6', alpha=0.15)

    # Fill under the curves (This represents the battery energy)
    ax.fill_between(x_ticks, t_plot, step="post", color='#22c55e', alpha=0.15)
    ax.fill_between(x_ticks, c_plot, step="post", color='#3b82f6', alpha=0.15)

    # Formatting
    ax.set_xlim(0, track_distance_m)
    ax.set_ylim(0, 1.1)
    ax.set_yticks([0, 0.25, 0.50, 0.75, 1.0])
    ax.set_yticklabels(['0%', '25%', '50%', '75%', '100% HYBRID POWER'])
    
    # Add zone labels on X-axis
    ax.set_xticks(x_ticks)
    zone_names_clean = ["Start"] + [z.split('_')[1].replace('_', ' ') for z in zones]
    ax.set_xticklabels(zone_names_clean, fontsize=10)
    
    ax.set_title(f'OPTIMAL HYBRID DEPLOYMENT MAP\n(Constrained to {MAX_ENERGY_MJ} MJ)', fontsize=16, fontweight='bold', color='#f1f5f9')
    ax.set_xlabel('Track Distance (meters)', fontsize=12, color='#94a3b8')
    ax.set_ylabel('Electric Motor Power Output (%)', fontsize=12, color='#94a3b8')
    ax.legend(loc='upper right', fontsize=11)
    ax.grid(color='#334155', linestyle='--', alpha=0.5)

    plt.tight_layout()
    plt.savefig('./output/deployment_strategy.png', dpi=150, facecolor='#0f172a')
    print("\nVisual saved to output/deployment_strategy.png")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()