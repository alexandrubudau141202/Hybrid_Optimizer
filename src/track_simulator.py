import pandas as pd
import numpy as np
import os
import sys
sys.path.append('.')
from engine_models import ToyotaGR010, CadillacVDirect

# --- PHYSICS CONSTANTS ---
CAR_MASS = 1030  
AIR_DENSITY = 1.225 
DRAG_COEFFICIENT = 0.45
FRONTAL_AREA = 1.8 
ROLLING_RESISTANCE = 300 
TIRE_RADIUS = 0.34 
GEAR_RATIOS = [4.5, 3.2, 2.4, 1.8, 1.4, 1.1] 

def get_rpm_from_speed(speed_mps):
    if speed_mps < 1: return 5000 
    best_rpm = 8500
    for ratio in GEAR_RATIOS:
        rpm = (speed_mps / (2 * np.pi * TIRE_RADIUS)) * ratio * 60
        if 4500 < rpm < 8000 and abs(rpm - 6500) < abs(best_rpm - 6500):
            best_rpm = rpm
    return best_rpm

def simulate_zone(engine, zone_name, start_speed_kmh, end_speed_kmh, distance_m, use_hybrid=True):
    dt = 0.05 
    speed_mps = start_speed_kmh / 3.6
    distance_covered = 0
    time_elapsed = 0.0  
    energy_used_joules = 0.0 # THE FIX: Track the battery drain
    
    while distance_covered < distance_m:
        rpm = get_rpm_from_speed(speed_mps)
        
        if use_hybrid:
            power_watts = engine.get_power_kw(rpm) * 1000
            # THE FIX: Calculate exactly how many Joules the electric motor used in this 0.05s step
            electric_power_watts = engine.get_electric_torque(rpm) * (rpm * (2 * np.pi / 60))
            energy_used_joules += electric_power_watts * dt 
        else:
            ice_torque = engine.get_ice_torque(rpm)
            omega = rpm * (2 * np.pi / 60)
            power_watts = (ice_torque * omega)
        
        drag_force = 0.5 * AIR_DENSITY * (speed_mps**2) * DRAG_COEFFICIENT * FRONTAL_AREA
        
        if speed_mps > 1:
            traction_force = power_watts / speed_mps
        else:
            traction_force = power_watts 
            
        net_force = traction_force - drag_force - ROLLING_RESISTANCE
        acceleration = net_force / CAR_MASS
        
        speed_mps += acceleration * dt
        distance_covered += speed_mps * dt
        time_elapsed += dt 
        
        if distance_covered > distance_m:
            break

    return time_elapsed, energy_used_joules / 1000000 # Return time and Energy in MegaJoules (MJ)

def main():
    os.makedirs('./output', exist_ok=True)
    df = pd.read_csv('./data/track_map.csv')
    
    toyota = ToyotaGR010()
    cadillac = CadillacVDirect()
    
    results = []

    print("\n" + "="*70)
    print("   TRACK SIMULATION: TIME vs ENERGY BUDGET")
    print("="*70)

    for index, row in df.iterrows():
        zone = row['Zone']
        start_speed = row['Start_Speed_kmh']
        end_speed = row['End_Speed_kmh']
        distance = row['Distance_m']
        
        # HYBRID RUN
        t_time, t_energy = simulate_zone(toyota, zone, start_speed, end_speed, distance, use_hybrid=True)
        c_time, c_energy = simulate_zone(cadillac, zone, start_speed, end_speed, distance, use_hybrid=True)
        
        # ICE ONLY RUN
        t_time_ice, _ = simulate_zone(toyota, zone, start_speed, end_speed, distance, use_hybrid=False)
        c_time_ice, _ = simulate_zone(cadillac, zone, start_speed, end_speed, distance, use_hybrid=False)
        
        t_penalty = t_time_ice - t_time
        c_penalty = c_time_ice - c_time
        
        results.append({
            'Zone': zone,
            'Toyota_Time': t_time,
            'Toyota_Energy_MJ': t_energy,
            'Toyota_Penalty': t_penalty,
            'Cadillac_Time': c_time,
            'Cadillac_Energy_MJ': c_energy,
            'Cadillac_Penalty': c_penalty
        })
        
        print(f"\n--- {zone.upper()} ---")
        print(f"Toyota | Time: {t_time:.3f}s | Energy Cost: {t_energy:.3f} MJ | Time Saved vs ICE: {t_penalty:.3f}s")
        print(f"Caddy  | Time: {c_time:.3f}s | Energy Cost: {c_energy:.3f} MJ | Time Saved vs ICE: {c_penalty:.3f}s")

    results_df = pd.DataFrame(results)
    results_df.to_csv('./output/simulation_results.csv', index=False)
    print("\n" + "="*70 + "\n")

if __name__ == "__main__":
    main()