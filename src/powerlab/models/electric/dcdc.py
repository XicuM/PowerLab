from abc import ABC
from powerlab.utils import *
from dataclasses import field


class AbstractDCDC(Model, ABC):
    v_in: Var = field(default_factory=lambda: Var(0.0))   # Input voltage [V]
    i_in: Var = field(default_factory=lambda: Var(0.0))   # Input current [A]
    v_out: Var = field(default_factory=lambda: Var(0.0))  # Output voltage [V]
    i_out: Var = field(default_factory=lambda: Var(0.0))  # Output current [A]
    d: Var = Const(0.5)    # Duty cycle (0 to 1)


class BuckConverter(AbstractDCDC):
    ''' Simple buck converter model
        Attributes:
            v_in (Var): Input voltage [V]
            i_in (Var): Input current [A]
            v_out (Var): Output voltage [V]
            i_out (Var): Output current [A]
    '''
    def action(self): self.v_out(self.v_in()*self.d())
    def reaction(self): self.i_in(self.i_out()*self.d())


class BoostConverter(AbstractDCDC):
    ''' Simple boost converter model
        Attributes:
            v_in (Var): Input voltage [V]
            i_in (Var): Input current [A]
            v_out (Var): Output voltage [V]
            i_out (Var): Output current [A]
    '''
    def action(self):
        if self.d() < 1.0:
            self.v_out(self.v_in() / (1 - self.d()))
        else: self.v_out(float('inf')) 

    def reaction(self):
        if self.d() < 1.0:
            self.i_in(self.i_out() / (1 - self.d()))
        else: self.i_in(float('inf'))


class BuckBoostConverter(AbstractDCDC):
    ''' Simple buck-boost converter model
        Attributes:
            v_in (Var): Input voltage [V]
            i_in (Var): Input current [A]
            v_out (Var): Output voltage [V]
            i_out (Var): Output current [A]
    '''
    def action(self):
        if self.d() < 1.0: 
            self.v_out(self.v_in() * self.d() / (1 - self.d()))
        else: self.v_out(float('inf')) 
    
    def reaction(self):
        if self.d() < 1.0:
            self.i_in(self.i_out() / (1 - self.d()))
        else: self.i_in(float('inf'))
