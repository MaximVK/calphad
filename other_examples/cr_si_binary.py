from pycalphad import Database, binplot, variables as v
import matplotlib.pyplot as plt

# Загружаем базу COST507
db = Database("db/multicomponent-databases/COST507.pycalphad.tdb")

# Бинарная система Cr–Si
components = ['CR', 'SI', 'VA']

# Явно выбираем интересующие фазы:
phases = [
    'LIQUID',      # жидкость
    'BCC_A2',      # твёрдый Cr (куб. ОЦК)
    'DIAMOND_A4',  # твёрдый Si (алмазная решётка)
    'CR3SI_A15',
    'CR5SI3',
    'CRSI',
    'CRSI2'
]

conditions = {
    v.X('SI'): (0, 1, 0.01),   # состав по Si: 0 → 1 с шагом 0.01
    v.T: (400, 2400, 10),      # температура: 400–2400 K
    v.P: 101325,
    v.N: 1
}

fig = plt.figure(figsize=(10, 6))  # Увеличиваем размер графика
ax = fig.gca()

# Создаем фазовую диаграмму
binplot(
    db,
    components,
    phases,
    conditions,
    x=v.X('SI'),
    y=v.T,
    plot_kwargs={'ax': ax}
)

# Настроим градуировку осей
ax.set_xlabel("X(SI)")
ax.set_ylabel("T (K)")
ax.set_title("Cr–Si phase diagram (COST507, with Cr3Si/Cr5Si3/CrSi2)")

# Устанавливаем детализированную градуировку
ax.xaxis.set_major_locator(plt.MultipleLocator(0.1))  # Детализированная градуировка по оси X (шаг 0.1)
ax.yaxis.set_major_locator(plt.MultipleLocator(100))  # Детализированная градуировка по оси Y (шаг 100)

# Добавляем сетку
ax.grid(True, which='both', linestyle='--', linewidth=0.5)

plt.show()
