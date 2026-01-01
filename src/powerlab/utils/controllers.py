from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from powerlab.utils.var import Var, Const
from powerlab.utils.simulation import sim


@dataclass
class AbstractController(ABC):
    ''' Abstract base class defining the Controller interface. '''
    ref: Var = Const(0.0)
    fb: Var = Const(0.0)
    out: Var = Const(0.0)
    @abstractmethod
    def update(self): pass
    @abstractmethod
    def reset(self): pass


@dataclass
class OpenLoop(AbstractController):
    ''' Open Loop Controller '''
    k: float = 1.0
    def update(self): self.out(self.k * self.ref())
    def reset(self): pass


@dataclass
class P(AbstractController):
    ''' Proportional Controller '''
    kp: float = 0.0
    def update(self): self.out(self.kp * (self.ref() - self.fb()))
    def reset(self): pass

@dataclass
class PI(AbstractController):
    ''' Proportional-Integral Controller '''
    kp: float = 0.0
    ki: float = 0.0
    _state: Var = field(default_factory=lambda: Var(0.0))
    def update(self):
        error = self.ref() - self.fb()
        self.out(self.kp * error + self.ki * self._state.integrate(error))
    def reset(self): 
        self._state(0.0)


@dataclass
class PD(AbstractController):
    ''' Proportional-Derivative Controller '''
    kp: float = 0.0
    kd: float = 0.0
    _state: Var = field(default_factory=lambda: Var(0.0))
    def update(self):
        error = self.ref() - self.fb()
        self.out(self.kp * error + self.kd * self._state.derivate(error))
    def reset(self): 
        self._state(0.0)


@dataclass
class PID(AbstractController):
    ''' PID Controller '''
    kp: float = 0.0
    ki: float = 0.0
    kd: float = 0.0
    _istate: Var = field(default_factory=lambda: Var(0.0))
    _dstate: Var = field(default_factory=lambda: Var(0.0))
    def update(self):
        error = self.ref() - self.fb()
        self.out(
            self.kp * error + 
            self.ki * self._istate.integrate(error) + 
            self.kd * self._dstate.derivate(error)
        )
    def reset(self):
        self._istate(0.0)
        self._dstate(0.0)


@dataclass
class Controller:
    ''' Main controller wrapper to interface with PowerLab '''
    type: AbstractController
    ref: Var = Const(0.0)
    fb: Var = field(default_factory=lambda: Var(0.0))
    out: Var = field(default_factory=lambda: Var(0.0))
    def __post_init__(self):
        self.type.ref = self.ref
        self.type.fb = self.fb
        self.type.out = self.out
        sim._controllers.append(self)
    def update(self): self.type.update()
    def reset(self): self.type.reset()
