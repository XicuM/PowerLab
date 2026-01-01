import powerlab as pl
import matplotlib.pyplot as plt
import numpy as np

V_REF = pl.Const(3.0)
V_IN = pl.Const(5.0)
R = pl.Const(10.0)

# Variables
v_in, i_in, v_out, i_out = pl.Outputs(V_IN, 2.0, 0.0, 0.0)
d = pl.Var(0.5)

# Models
pl.IdealSource(v=v_in, i=i_in)
pl.BuckConverter(d=d, v_in=v_in, i_in=i_in, v_out=v_out, i_out=i_out)
pl.Resistor(r=R, v=v_out, i=i_out)

# Controller
pl.Controller(type=pl.PID(kp=0.1, ki=0.05, kd=0.01), ref=V_REF, fb=v_out, out=d)

# Render diagram for visualization
# pl.diagram()
# plt.show()

pl.run(np.linspace(0, 50, 201))

v_in.plot()
i_in.plot()
v_out.plot()
i_out.plot()

plt.legend(['v_in', 'i_in', 'v_out', 'i_out'])
plt.show()
