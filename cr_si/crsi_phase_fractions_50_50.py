from pycalphad import Database, equilibrium, variables as v
import numpy as np
import matplotlib.pyplot as plt

# ------------------ БАЗА И НАСТРОЙКИ ------------------

db = Database("db/multicomponent-databases/COST507.pycalphad.tdb")

components = ['CR', 'SI', 'VA']

# Ограничим список фаз Cr–Si + жидкость, чтобы не тащить весь зоопарк
phases = [
    'LIQUID',
    'BCC_A2',
    'DIAMOND_A4',
    'CR3SI_A15',
    'CR5SI3',
    'CRSI',
    'CRSI2'
]

P = 101325
X_SI = 0.5

T_min, T_max, dT = 600, 2200, 20
T_list = np.arange(T_min, T_max + dT, dT)

print("Calculating equilibrium vs T for X(SI)=0.5 ...")

# ---------- КОПИМ ДОЛИ ФАЗ ПО ИМЕНАМ (НЕ ПО ИНДЕКСАМ!) ----------

# для каждой фазы будет список долей по всем T
phase_to_fractions = {ph: [] for ph in phases}

for T in T_list:
    conds = {
        v.T: T,
        v.P: P,
        v.X('SI'): X_SI
    }
    eq = equilibrium(db, components, phases, conds, output='GM')

    # --- фазы в этом расчёте (ось 'P') ---
    phase_da = eq['Phase']
    for dim in list(phase_da.dims):
        if dim != 'P':
            phase_da = phase_da.isel({dim: 0})
    phase_labels_here = np.asarray(phase_da.values).reshape(-1)

    # --- NP по оси 'P' ---
    np_da = eq['NP']
    for dim in list(np_da.dims):
        if dim != 'P':
            np_da = np_da.isel({dim: 0})
    np_vals_here = np.asarray(np_da.values).reshape(-1)

    # строим словарь: имя фазы -> доля при этом T
    frac_dict = {ph_name: frac for ph_name, frac in zip(phase_labels_here, np_vals_here)}

    # заполняем глобальный словарь: если фазы нет – доля 0
    for ph in phases:
        phase_to_fractions[ph].append(frac_dict.get(ph, 0.0))

# переведём в матрицу (nT, nPhase) и упорядоченный список фаз
phase_order = [ph for ph in phases]  # можно переупорядочить, если хочешь
fractions_vs_T = np.vstack([phase_to_fractions[ph] for ph in phase_order]).T  # shape (nT, nPhase)

# ------------------ АНАЛИЗ "ТОЛЬКО CRSI" ------------------

TOL = 1e-3
if 'CRSI' not in phase_order:
    raise RuntimeError("Phase CRSI not found in phase list.")

crsi_idx = phase_order.index('CRSI')

only_crsi_mask = []
for i in range(len(T_list)):
    fr = fractions_vs_T[i]
    active = fr > TOL
    active_names = [phase_order[j] for j, fl in enumerate(active) if fl]
    only_crsi_mask.append(len(active_names) == 1 and active_names[0] == 'CRSI')
only_crsi_mask = np.array(only_crsi_mask, dtype=bool)

# интервалы T, где только CRSI
intervals = []
if np.any(only_crsi_mask):
    idx = np.where(only_crsi_mask)[0]
    start = idx[0]
    prev = idx[0]
    for k in idx[1:]:
        if k == prev + 1:
            prev = k
        else:
            intervals.append((start, prev))
            start = k
            prev = k
    intervals.append((start, prev))

print("\nTemperature ranges where only CRSI is stable at X(SI)=0.5:")
if not intervals:
    print("  No purely single-phase CRSI region found in this T range.")
else:
    for i_start, i_end in intervals:
        print(f"  ~ {T_list[i_start]:.1f} K to {T_list[i_end]:.1f} K")

# ------------------ ГРАФИК ФАЗОВЫХ ДОЛЕЙ ------------------

plt.figure(figsize=(10, 6), dpi=150)

interesting = ['LIQUID', 'CR3SI_A15', 'CR5SI3', 'CRSI', 'CRSI2']

for j, ph in enumerate(phase_order):
    if ph not in interesting:
        continue
    plt.plot(T_list, fractions_vs_T[:, j], label=ph)

for i_start, i_end in intervals:
    t1, t2 = T_list[i_start], T_list[i_end]
    plt.axvspan(t1, t2, color='green', alpha=0.1)
    plt.text(
        0.5 * (t1 + t2),
        0.9,
        "only CRSI",
        ha='center',
        va='center',
        transform=plt.gca().get_xaxis_transform(),
        fontsize=8,
        color='green'
    )

plt.gca().invert_xaxis()  # справа горячо, слева холодно
plt.xlabel("T (K)")
plt.ylabel("Phase fraction (NP)")
plt.title("Cr–Si, X(SI)=0.5: phase fractions vs T")
plt.grid(True, linestyle=':', alpha=0.4)
plt.legend()
plt.tight_layout()
plt.show()