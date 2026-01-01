from powerlab.utils import *
from dataclasses import field

class RintCell(Model):
    ''' Simple battery cell model with open-circuit voltage and 
        internal resistance. 
        Attributes:
            V_ocv (Var): Open-circuit voltage [V]
            R_int (Var): Internal resistance [Ohm]
            v_cell (Var): Cell voltage [V]
            i_cell (Var): Cell current [A]
    '''
    _is_source: bool = True
    V_ocv: Var = Const(3.8)
    R_int: Var = Const(1.0)
    v_cell: Var = field(default_factory=lambda: Var(0.0))
    i_cell: Var = field(default_factory=lambda: Var(0.0))

    def action(self): pass
    def reaction(self):
        self.v_cell(self.V_ocv() - self.i_cell() * self.R_int())
