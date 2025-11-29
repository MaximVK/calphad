from pycalphad import Database, equilibrium, variables as v
import matplotlib.pyplot as plt
import numpy as np

# ---- 1. База и общие настройки ----

db = Database("db/multicomponent-databases/COST507.pycalphad.tdb")

components = ['CR', 'SI', 'VA']
P = 101325
T_MIN, T_MAX, T_STEP = 600, 2200, 20  # можно сделать шаг меньше, если хочется

# стехиометрии фаз (мольная доля Si)
stoich = {
    'CR3SI_A15': 1.0 / (3.0 + 1.0),      # 0.25
    'CR5SI3':    3.0 / (5.0 + 3.0),      # 0.375
    'CRSI':      0.5,                    # CrSi
    'CRSI2':     2.0 / (1.0 + 2.0),      # 0.667
}

intermetal_phases = ['CR3SI_A15', 'CR5SI3', 'CRSI', 'CRSI2']

# все релевантные фазы Cr–Si
all_phases = [
    'LIQUID',
    'BCC_A2',
    'DIAMOND_A4',
    'CR3SI_A15',
    'CR5SI3',
    'CRSI',
    'CRSI2'
]


def extract_T_G(eq):
    """
    Универсальный извлекатель: берёт xarray Dataset от equilibrium
    и возвращает 1D T и 1D GM (мольную энергию Гиббса системы).
    """
    gm = eq['GM']  # DataArray

    # индексы 0 по всем измерениям, кроме T
    indexers = {dim: 0 for dim in gm.dims if dim != 'T'}
    gm_sel = gm.isel(**indexers)

    T_vals = np.asarray(eq['T'].values).reshape(-1)
    G_vals = np.asarray(gm_sel.values).reshape(-1)

    return T_vals, G_vals


def phase_gibbs_vs_T_single_phase(phase_name, x_si):
    """
    G(T) для ОДНОЙ фазы (метастабильной), при фиксированном составе X(SI)=x_si.
    """
    conds = {
        v.T: (T_MIN, T_MAX, T_STEP),
        v.X('SI'): x_si,
        v.P: P,
    }

    eq = equilibrium(
        db,
        components,
        [phase_name],   # только эта фаза разрешена
        conds,
        output='GM'
    )

    return extract_T_G(eq)


def mixture_gibbs_vs_T_equilibrium(x_si):
    """
    G(T) для ПОЛНОГО равновесия (все фазы разрешены) при фиксированном составе X(SI)=x_si.
    """
    conds = {
        v.T: (T_MIN, T_MAX, T_STEP),
        v.X('SI'): x_si,
        v.P: P,
    }

    eq = equilibrium(
        db,
        components,
        all_phases,
        conds,
        output='GM'
    )

    return extract_T_G(eq)


# ---- 2. Считаем и рисуем по фазам ----

colors = {
    'CR3SI_A15': 'tab:green',
    'CR5SI3':    'tab:orange',
    'CRSI':      'tab:purple',
    'CRSI2':     'tab:brown',
}

for ph in intermetal_phases:
    x_si = stoich[ph]

    print(f"Calculating G(T) for {ph} at X(SI)={x_si:.3f} ...")

    # 1) интерметаллид (метастабильный однородный)
    T_phase, G_phase = phase_gibbs_vs_T_single_phase(ph, x_si)

    # 2) равновесная смесь при том же составе
    T_mix, G_mix = mixture_gibbs_vs_T_equilibrium(x_si)

    # на всякий случай интерполируем смесь на сетку T_phase,
    # чтобы аккуратно сравнивать
    G_mix_interp = np.interp(T_phase, T_mix, G_mix)

    # фильтр нефинитных значений
    mask = np.isfinite(G_phase) & np.isfinite(G_mix_interp)
    T_plot = T_phase[mask]
    G_phase_plot = G_phase[mask]
    G_mix_plot = G_mix_interp[mask]

    # ---- Рисуем отдельную картинку для каждого интерметаллида ----

    plt.figure(figsize=(8, 5), dpi=140)

    plt.plot(T_plot, G_phase_plot,
             label=f"{ph} (single phase)", color=colors.get(ph, 'tab:blue'))
    plt.plot(T_plot, G_mix_plot,
             label="Equilibrium mixture", color='k', linestyle='--', alpha=0.7)

    plt.xlabel("T (K)")
    plt.ylabel("G (J/mol atoms)")
    plt.title(f"G(T) at X(SI)={x_si:.3f} for {ph}")
    plt.grid(True, linestyle=':', alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.show()