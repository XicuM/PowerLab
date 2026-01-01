from powerlab.utils import Model, Var, Const
from dataclasses import dataclass, field


@dataclass
class MechanicalLoad(Model):
    ''' Mechanical Load Model
        Attributes:
            i (Var): Inertia [kg.m^2]
            tq (Var): Load torque [Nm]
            w (Var): Angular velocity [rad/s]
    '''
    i: Var = field(default_factory=lambda: Const(0.0))
    tq: Var = field(default_factory=lambda: Var(0.0))
    w: Var = field(default_factory=lambda: Var(0.0))
    def action(self): pass
    def reaction(self): self.w(self.w().integrate(-self.tq() / self.i()))
