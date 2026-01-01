from powerlab.utils import *
from dataclasses import field


class IdealSource(Model):
    ''' Ideal voltage source. Set v/i Vars as Const to get fixed voltage/current.
        Attributes:
            v (Var): Output voltage [V]
            i (Var): Output current [A]
    '''
    _is_source: bool = True
    v: Var = field(default_factory=lambda: Var(1.0))
    i: Var = field(default_factory=lambda: Var(1.0))
    def action(self): pass # Source sets voltage/current directly
    def reaction(self): pass  # No state


class Resistor(Model):
    ''' Simple resistor model 
        Attributes:
            r (Var): Resistance [Ohm]
            v (Var): Voltage across resistor [V]
            i (Var): Current through resistor [A]
    '''
    _is_source: bool = True
    r: Var = field(default_factory=lambda: Const(1.0))
    v: Var = field(default_factory=lambda: Var(0.0))
    i: Var = field(default_factory=lambda: Var(0.0))

    def action(self): self.i(self.v() / self.r())
    def reaction(self): pass # No state to update


class RCLoad(Model):
    ''' RC Load model with series resistance and parallel RC branch 
        Attributes:
            Rs (Var): Series resistance [Ohm]
            Rp (Var): Parallel resistance [Ohm]
            Cp (Var): Parallel capacitance [F]
            v (Var): Voltage [V]
            i (Var): Current [A]
            v_cap (Var): Capacitor voltage [V]
    '''
    _is_source: bool = True
    Rs: Var = field(default_factory=lambda: Const(0.0))
    Rp: Var = field(default_factory=lambda: Const(1.0)) 
    Cp: Var = field(default_factory=lambda: Const(0.0))
    v: Var = field(default_factory=lambda: Var(0.0))
    i: Var = field(default_factory=lambda: Var(0.0))
    v_cap: Var = field(default_factory=lambda: Var(0.0))

    def action(self): 
        # Current through series resistance and into parallel RC branch
        # i = (v - v_cap) / Rs
        if self.Rs() > 0:
            self.i((self.v() - self.v_cap()) / self.Rs())
        else:
            # If Rs = 0, voltage directly applied to parallel RC
            self.v_cap(self.v())
            # Current is sum of resistive and capacitive currents
            i_rp = self.v_cap() / self.Rp() if self.Rp() > 0 else 0
            i_cp = self.i()  # Capacitive current from previous step
            self.i(i_rp + i_cp)

    def reaction(self):
        # Update capacitor voltage by integrating current
        # Current splits between Rp and Cp in parallel
        if self.Rs() > 0:
            i_rp = self.v_cap() / self.Rp() if self.Rp() > 0 else 0
            i_cp = self.i() - i_rp  # Capacitive current
            if self.Cp() > 0:
                self.v_cap.integrate(i_cp / self.Cp())
        else:
            # Rs = 0 case: capacitor current based on dv/dt
            if self.Cp() > 0:
                i_rp = self.v() / self.Rp() if self.Rp() > 0 else 0
                i_cp = self.i() - i_rp
                self.v_cap.integrate(i_cp / self.Cp())
