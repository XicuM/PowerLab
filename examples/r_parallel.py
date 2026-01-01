import powerlab as pl
import matplotlib.pyplot as plt

N = 5

for i in range(N):
    v_cell, i_cell = pl.Outputs(4.0, 2.0)

    pl.RintCell(v_cell=v_cell, i_cell=i_cell)

    for j in range(i): # Add i resistors in parallel
        pl.Resistor(r=pl.Const(5.0), v=v_cell, i=i_cell)

    pl.run(100)
    # pl.reset()

    v_cell.plot()
    i_cell.plot()

    # pl.diagram(show_internal=False)

    # plt.show()
    pl.reset()

legend_labels = []
for i in range(N):
    legend_labels.append(f'v_cell ({i} Resistors)')
    legend_labels.append(f'i_cell ({i} Resistors)')
plt.legend(legend_labels)

plt.show()
