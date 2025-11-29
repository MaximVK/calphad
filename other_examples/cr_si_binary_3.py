from pycalphad import Database, equilibrium, variables as v
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr  # <--- добавили xarray

# 1. Загружаем базу COST507
db = Database("db/multicomponent-databases/COST507.pycalphad.tdb")

# 2. Компоненты и фазы Cr–Si
components = ['CR', 'SI', 'VA']

phases = [
    'LIQUID',
    'BCC_A2',
    'DIAMOND_A4',
    'CR3SI_A15',
    'CR5SI3',
    'CRSI',
    'CRSI2'
]

# 3. Сетка условий
conds = {
    v.X('SI'): (0.0, 1.0, 0.01),
    v.T: (600, 2200, 10),
    v.P: 101325
}

print("Calculating equilibrium, this may take some time...")
eq = equilibrium(db, components, phases, conds)

# --- КЛЮЧЕВОЙ МОМЕНТ: всё приводим к одной сетке через xarray.broadcast ---

X_xr = eq['X'].sel(component='SI')
T_xr = eq['T']
Phase_xr = eq['Phase']

# broadcast: xarray сам приведёт их к одной размерности
X_b, T_b, Phase_b = xr.broadcast(X_xr, T_xr, Phase_xr)

# теперь у всех трёх один и тот же shape
X_flat = X_b.values.ravel()
T_flat = T_b.values.ravel()
Phase_flat = np.array(Phase_b.values, dtype=object).ravel()

# 4. Фигура
fig, ax = plt.subplots(figsize=(12, 6), dpi=160)

phase_colors = {
    'LIQUID':      'tab:red',
    'BCC_A2':      'tab:blue',
    'DIAMOND_A4':  'tab:gray',
    'CR3SI_A15':   'tab:green',
    'CR5SI3':      'tab:orange',
    'CRSI':        'tab:purple',
    'CRSI2':       'tab:brown'
}

for ph in phases:
    mask = (Phase_flat == ph)
    if not mask.any():
        continue
    ax.scatter(
        X_flat[mask],
        T_flat[mask],
        s=5,
        alpha=0.7,
        label=ph,
        marker='o',
        linewidths=0,
        color=phase_colors.get(ph, 'k')
    )

# --- оформление осей и сетки ---

ax.set_xlim(0, 1)
ax.set_ylim(600, 2200)

ax.set_xticks(np.arange(0, 1.01, 0.05))
ax.set_xticks(np.arange(0, 1.01, 0.01), minor=True)
ax.set_yticks(np.arange(600, 2201, 100))
ax.set_yticks(np.arange(600, 2201, 25), minor=True)

ax.tick_params(axis='both', which='major', labelsize=9, length=7)
ax.tick_params(axis='both', which='minor', length=4)

ax.grid(which='major', linestyle='-', linewidth=0.3, alpha=0.4)
ax.grid(which='minor', linestyle=':', linewidth=0.2, alpha=0.3)

ax.set_xlabel("X(Si)", fontsize=12)
ax.set_ylabel("Temperature (K)", fontsize=12)
ax.set_title("Cr–Si phase diagram (COST507, lines-only style)", fontsize=14, pad=10)

# Стехиометрические вертикали
compound_lines = [
    (0.25,  "Cr\u2083Si"),
    (0.375, "Cr\u2085Si\u2083"),
    (0.50,  "CrSi"),
    (0.667, "CrSi\u2082")
]

for x_pos, label in compound_lines:
    ax.axvline(x_pos, color='k', linestyle=':', linewidth=0.9, alpha=0.7)
    ax.text(
        x_pos,
        620,
        label,
        rotation=90,
        ha='center',
        va='bottom',
        fontsize=9
    )

# Ключевые температуры (грубые оценки, можно потом подогнать)
key_temps = [
    (2180, "Tmelt(Cr) ≈ 2180 K"),
    (1687, "Tmelt(Si) ≈ 1687 K"),
    (1800, "Peritectic ~ Cr\u2083Si"),
    (1900, "Peritectic ~ Cr\u2085Si\u2083"),
    (1730, "CrSi stability limit"),
    (1700, "CrSi\u2082 upper stability")
]

for T_line, label in key_temps:
    if 600 <= T_line <= 2200:
        ax.axhline(T_line, color='k', linestyle='--', linewidth=0.6, alpha=0.6)
        ax.text(
            0.01,
            T_line + 10,
            label,
            ha='left',
            va='bottom',
            fontsize=8,
            bbox=dict(
                boxstyle="round,pad=0.2",
                fc='white',
                ec='none',
                alpha=0.6
            )
        )

leg = ax.legend(fontsize=8, framealpha=0.9, ncol=4)
leg.get_frame().set_linewidth(0.5)

plt.tight_layout()
plt.show()