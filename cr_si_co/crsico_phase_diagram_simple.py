from pycalphad import Database, ternplot, variables as v
import matplotlib.pyplot as plt

db = Database("db/multicomponent-databases/mc_fe_v2.059.pycalphad.tdb")

components = ['CR', 'CO', 'SI', 'VA']
phases = list(db.phases.keys())

conditions = {
    v.T: 1200,               # фиксированная температура (можно менять)
    v.P: 101325,
    v.X('CR'): (0, 1, 0.05), # сетка по Cr
    v.X('CO'): (0, 1, 0.05), # сетка по Co
    # X(SI) = 1 - X(CR) - X(CO)
}

fig = plt.figure()
ax = ternplot(
    db,
    components,
    phases,
    conditions,
    x=v.X('CR'),      # первая ось треугольника
    y=v.X('CO')       # вторая ось, третья получается как 1 - x - y
)

ax.set_title("Cr–Co–Si at 1600 K (mc_fe_v2.059.pycalphad.tdb)")
plt.show()