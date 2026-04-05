import numpy as np
import matplotlib.pyplot as plt
import os

class HypercarEngine:
    def __init__(self, name, ice_max_torque, electric_max_torque):
        self.name = name
        self.ice_max_torque = ice_max_torque
        self.electric_max_torque = electric_max_torque

    def get_ice_torque(self, rpm):
        raise NotImplementedError("Subclass must implement ICE torque curve")
    
    def get_electric_torque(self, rpm):
        if rpm < 6000:
            return self.electric_max_torque
        elif rpm < 8000:
            return self.electric_max_torque * (8000 - rpm) / 2000
        else:
            return 0

    def get_combined_torque(self, rpm):
        return self.get_ice_torque(rpm) + self.get_electric_torque(rpm)
    
    def get_power_kw(self, rpm):
        torque = self.get_combined_torque(rpm)
        omega = rpm * (2 * np.pi / 60)
        return (torque * omega) / 1000


class ToyotaGR010(HypercarEngine):
    def __init__(self):
        super().__init__("Toyota GR010 (V6 Twin-Turbo)", ice_max_torque=500, electric_max_torque=160)

    def get_ice_torque(self, rpm):
        # V6 TWIN TURBO: Severe turbo lag below 3500 RPM
        if rpm < 3500:
            return 100 # Struggling to spool turbos
        elif rpm < 6000:
            # Exponential torque curve as turbos spool
            return 100 + (self.ice_max_torque - 100) * (1 - np.exp(-0.002 * (rpm - 3500)))
        else:
            return self.ice_max_torque * np.exp(-0.0008 * (rpm - 6000))


class CadillacVDirect(HypercarEngine):
    def __init__(self):
        super().__init__("Cadillac V-Series.R (V8 NA)", ice_max_torque=450, electric_max_torque=160)

    def get_ice_torque(self, rpm):
        # V8 NATURALLY ASPIRATED FIX: Instant throttle response, builds torque immediately
        if rpm < 2000:
            # Already making 80% of max torque at 2000 RPM (No turbo lag!)
            return self.ice_max_torque * 0.8 
        elif rpm < 7000:
            # Broad, flat torque plateau
            return self.ice_max_torque
        else:
            return self.ice_max_torque * np.exp(-0.0005 * (rpm - 7000))


def plot_dna_comparison():
    os.makedirs('../output', exist_ok=True)
    
    rpm_range = np.arange(1000, 8500, 100)
    toyota = ToyotaGR010()
    cadillac = CadillacVDirect()

    toyota_ice = [toyota.get_ice_torque(r) for r in rpm_range]
    toyota_combined = [toyota.get_combined_torque(r) for r in rpm_range]
    cadillac_ice = [cadillac.get_ice_torque(r) for r in rpm_range]
    cadillac_combined = [cadillac.get_combined_torque(r) for r in rpm_range]

    plt.style.use('dark_background')
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

    # TOYOTA
    ax1.plot(rpm_range, toyota_ice, '--', color='#ef4444', label='ICE Only (V6 Turbo)')
    ax1.plot(rpm_range, toyota_combined, '-', color='#22c55e', linewidth=2.5, label='ICE + Electric (Combined)')
    ax1.fill_between(rpm_range, toyota_ice, toyota_combined, color='#22c55e', alpha=0.15, label='Electric Torque Fill')
    ax1.set_title('TOYOTA GR010\n(Hybrid is MANDATORY at low RPM)', fontsize=13, fontweight='bold', color='#f1f5f9')
    ax1.set_xlabel('RPM', color='#94a3b8')
    ax1.set_ylabel('Torque (Nm)', color='#94a3b8')
    ax1.legend()
    ax1.grid(color='#334155', linestyle='--', alpha=0.5)
    ax1.annotate('TURBO LAG\nZONE', xy=(2500, 130), fontsize=11, color='#ef4444', fontweight='bold')

    # CADILLAC (Notice the difference at low RPM now!)
    ax2.plot(rpm_range, cadillac_ice, '--', color='#3b82f6', label='ICE Only (V8 NA)')
    ax2.plot(rpm_range, cadillac_combined, '-', color='#22c55e', linewidth=2.5, label='ICE + Electric (Combined)')
    ax2.fill_between(rpm_range, cadillac_ice, cadillac_combined, color='#22c55e', alpha=0.15, label='Electric Torque Fill')
    ax2.set_title('CADILLAC V-SERIES.R\n(Already strong at low RPM)', fontsize=13, fontweight='bold', color='#f1f5f9')
    ax2.set_xlabel('RPM', color='#94a3b8')
    ax2.set_ylabel('Torque (Nm)', color='#94a3b8')
    ax2.legend()
    ax2.grid(color='#334155', linestyle='--', alpha=0.5)
    # Highlight the NA low-end strength
    ax2.annotate('STRONG NA\nLOW END', xy=(2000, 360), fontsize=11, color='#3b82f6', fontweight='bold')

    plt.tight_layout()
    plt.savefig('../output/engine_dna.png', dpi=150, facecolor='#0f172a')
    print("Engine DNA updated. Saved to output/engine_dna.png")
    plt.show()

if __name__ == "__main__":
    plot_dna_comparison()