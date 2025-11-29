from pycalphad import Database, equilibrium, variables as v
import numpy as np
import matplotlib.pyplot as plt

# --- база и система ---
db = Database("db/multicomponent-databases/COST507.pycalphad.tdb")
components = ['CR', 'SI', 'VA']

phases = [
    'LIQUID',
    'BCC_A2',
    'DIAMOND_A4',
    'CR3SI_A15',
    'CR5SI3',
    'CRSI',
    'CRSI2',
]

P = 101325
T_fixed = 1200.0

# Сетка по составу
X_SI_vals = np.linspace(0.0, 0.8, 81)
TOL = 1e-4

phase_to_fractions = {ph: [] for ph in phases}

print(f"=== Composition slice at T = {T_fixed} K ===")

for x_si in X_SI_vals:
    conds = {v.T: T_fixed, v.P: P, v.X('SI'): float(x_si)}
    eq = equilibrium(db, components, phases, conds, output='GM')

    # Переводим результаты в таблицу
    df = eq[['Phase', 'NP']].to_dataframe().reset_index()

    # Фильтруем только строки с ненулевым NP
    df = df[df['NP'] > 0]

    # Группируем по имени фазы и суммируем количество фазы (с учётом всех vertex)
    grouped = df.groupby('Phase')['NP'].sum()

    # Собираем словарь "фаза -> количество" только для наших фаз
    phase_amounts = {ph: float(grouped.get(ph, 0.0)) for ph in phases}

    total = sum(phase_amounts.values())
    if total > 0:
        for ph in phases:
            phase_to_fractions[ph].append(phase_amounts[ph] / total)
    else:
        for ph in phases:
            phase_to_fractions[ph].append(0.0)

# Матрица (nX, nPhase)
phase_order = phases
fractions_vs_X = np.vstack([phase_to_fractions[ph] for ph in phase_order]).T

# --- sanity check ---
print("\nПроверка сумм фазовых долей:")
for x_test in [0.0, 0.3, 0.5, 0.64, 0.7]:
    idx = int(round((x_test - X_SI_vals[0]) / (X_SI_vals[1] - X_SI_vals[0])))
    idx = max(0, min(idx, len(X_SI_vals) - 1))
    s = fractions_vs_X[idx].sum()
    print(f"  X(SI)≈{X_SI_vals[idx]:.2f}: sum = {s:.6f}")

print("\nФазовый состав при нескольких X(SI):")
for x_test in [0.0, 0.2, 0.38, 0.5, 0.6, 0.7]:
    idx = int(round((x_test - X_SI_vals[0]) / (X_SI_vals[1] - X_SI_vals[0])))
    idx = max(0, min(idx, len(X_SI_vals) - 1))
    x_real = X_SI_vals[idx]
    fr = fractions_vs_X[idx]
    print(f"\nX(SI) ≈ {x_real:.2f}:")
    for ph, f in zip(phase_order, fr):
        if f > TOL:
            print(f"  {ph}: {f:.3f}")

# --- график ---
plt.figure(figsize=(10, 6), dpi=150)
for j, ph in enumerate(phase_order):
    if np.all(np.abs(fractions_vs_X[:, j]) < 1e-6):
        continue
    plt.plot(X_SI_vals, fractions_vs_X[:, j], label=ph)

plt.xlabel("X(SI), atomic fraction")
plt.ylabel("Phase fraction (NP normalized by total)")
plt.title(f"Cr–Si: phase fractions vs composition at T = {T_fixed:.1f} K")
plt.grid(True, linestyle=':')
plt.legend()
plt.tight_layout()
plt.show()