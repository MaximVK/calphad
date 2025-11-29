from pycalphad import Database, binplot, variables as v
import matplotlib.pyplot as plt
import numpy as np

# 1. Загружаем базу COST507
db = Database("db/multicomponent-databases/COST507.pycalphad.tdb")

# 2. Бинарная система Cr–Si
components = ['CR', 'SI', 'VA']

# Оставляем только ключевые фазы
phases = [
    'LIQUID',
    'BCC_A2',
    'DIAMOND_A4',
    'CR3SI_A15',
    'CR5SI3',
    'CRSI',
    'CRSI2'
]

# 3. Условия расчёта
conditions = {
    v.X('SI'): (0.0, 1.0, 0.01),
    v.T: (600, 2200, 10),
    v.P: 101325,
    v.N: 1
}

# 4. Рисуем диаграмму
fig, ax = plt.subplots(figsize=(12, 6), dpi=160)

binplot(
    db,
    components,
    phases,
    conditions,
    x=v.X('SI'),
    y=v.T,
    plot_kwargs={'ax': ax}
)

# ---- Оформление и детальная градуировка ----

# Ограничения осей
ax.set_xlim(0, 1)
ax.set_ylim(600, 2200)

# Большие деления по X: каждые 0.05
ax.set_xticks(np.arange(0, 1.01, 0.05))
# Маленькие: каждые 0.01
ax.set_xticks(np.arange(0, 1.01, 0.01), minor=True)

# Большие деления по Y: каждые 100 K
ax.set_yticks(np.arange(600, 2201, 100))
# Маленькие: каждые 25 K
ax.set_yticks(np.arange(600, 2201, 25), minor=True)

ax.tick_params(axis='both', which='major', labelsize=9, length=7)
ax.tick_params(axis='both', which='minor', length=4)

# Сетка
ax.grid(which='major', linestyle='-', linewidth=0.3, alpha=0.4)
ax.grid(which='minor', linestyle=':', linewidth=0.2, alpha=0.3)

# Подписи и заголовок
ax.set_xlabel("X(Si)", fontsize=12)
ax.set_ylabel("Temperature (K)", fontsize=12)
ax.set_title("Cr–Si phase diagram (COST507, detailed ticks)", fontsize=14, pad=10)

# Вертикальные линии — стехиометрии
compound_lines = [
    (0.25,  "Cr\u2083Si"),
    (0.375, "Cr\u2085Si\u2083"),
    (0.50,  "CrSi"),
    (0.667, "CrSi\u2082")
]

for x_pos, label in compound_lines:
    ax.axvline(x_pos, color='k', linestyle=':', linewidth=0.9, alpha=0.8)
    ax.text(x_pos, 620, label, rotation=90, ha='center', va='bottom', fontsize=9)

# Легенда
leg = ax.legend(fontsize=9, framealpha=0.9)
leg.get_frame().set_linewidth(0.5)

plt.tight_layout()
plt.show()