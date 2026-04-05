# HYPERCAR HYBRID DEPLOYMENT OPTIMIZER
## The "MacGyver" Race Engineer Toolkit

**Author:** Alexandru Budau  
**Focus:** Powertrain Physics, Energy Constraints, Strategy Automation

---

## The Racing Problem

In LMDh/LMH racing, the hybrid system is strictly regulated. 
You get a spec Bosch electric motor (120kW) and a fixed 
energy budget per lap: exactly **1.35 Megajoules (MJ)**.

Think of it like a bank account. You have $1.35 to spend 
every lap. If you spend it all at once in a slow corner, 
you go fast for 5 seconds but have $0 left for the straights.

The challenge: The Toyota GR010 (V6 Twin-Turbo) and the 
Cadillac V-Series.R (V8 Naturally Aspirated) have 
fundamentally different engines. Therefore, they MUST 
spend their energy in completely different ways.

---

## The Physics: Torque Fill vs. Efficiency

**Toyota (V6 Turbo):** Suffers from severe turbo lag 
below 3500 RPM. The engine makes almost no power. The 
electric motor MUST fill this "torque hole" at low speeds, 
even if it is energy-inefficient.

**Cadillac (V8 NA):** No turbo lag. Breathes instantly 
at low RPM. It doesn't need the hybrid to survive slow 
corners, meaning it can save energy and deploy it at high 
speed to push through aerodynamic drag.

---

## Project Architecture

---

## Module Specifications

### 1. `engine_models.py` (The DNA)

Defines the physics curves:
- **Toyota:** Exponential torque build after 3500 RPM
- **Cadillac:** Linear torque build from idle
- Outputs a side-by-side graph showing the "Electric Torque Fill" gap

### 2. `track_simulator.py` (The Physics Engine)

Simulates a car accelerating through track zones:
- **The Gearbox Fix:** Initially, the car was stuck in one gear. 
  Implemented a 6-speed gearbox logic that automatically picks 
  the gear keeping the RPM closest to 6500 (peak power)
- **Energy Tracking:** Calculates exactly how many Joules the 
  electric motor consumes in each zone
- Outputs: `simulation_results.csv` (Time, Energy Cost, Penalty)

### 3. `strategy_optimizer.py` (The Brain)

The algorithm that makes the strategic decision:
- Calculates "Efficiency" = Seconds Gained / Energy Spent
- Generates a raw deployment curve based on efficiency
- **The Constraint:** Mathematically scales the curve so the 
  total area equals exactly 1.35 MJ (FIA rule)
- Uses SciPy spline interpolation to output a smooth, 
  continuous line chart (like a real steering wheel display)

---

## The Output (`index.html`)

An auto-generated, dark-mode HTML dashboard containing:
- The physics explanation of Torque Fill
- The Engine DNA torque curves
- The final continuous deployment map
- A data grid comparing exact deployment percentages

---

## How to Run

### 1. Install dependencies:
- pip install pandas numpy matplotlib scipy
### 2. Generate Engine DNA graph:
- python src/engine_models.py
### 3. Run Track Simulation (calculates times & energy):
- python src/track_simulator.py
### 4. Run Optimizer (generates strategy curve & HTML):
- python src/strategy_optimizer.py
### 5. View the report:
Open output/index.html in your browser.


## Engineering Dev Log (Why it looks like this)

### v1.0: Built basic torque curves.

### v2.0: Added kinematic track simulator.

## BUG: Car took 70 seconds for 2km.

## FIX: Realized the car was simulating in 6th gear at 60 km/h. Added a 6-speed automatic downshift logic.

### v3.0: Added energy tracking.

## BUG: Toyota and Cadillac chose the exact same strategy.

## FIX: Realized the code optimized for pure time, not energy density. Added the 1.35 MJ hard constraint.

### v4.0: Upgraded from "pick 2 zones" logic to continuous spline curve interpolation.


# Built by Alexandru Budau