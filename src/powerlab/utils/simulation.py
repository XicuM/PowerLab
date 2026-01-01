from typing import Any, Dict, Iterable, List, Sequence, Tuple, TYPE_CHECKING
from abc import ABC, abstractmethod

if TYPE_CHECKING:  # Avoid circular import at runtime
    from utils.var import Var


class Simulation:
    '''Singleton class to hold sim-wide parameters and state.'''
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(Simulation, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        self._models: List[Any] = []
        self._signals: List[Any] = []
        self._controllers: List[Any] = []
        # self._strategies: List[Any] = []
        self.t: Sequence = []
        self.t_idx: int = 0
        self.dt: float = 0.0
        self.relax: float = 0.0 # Relaxation factor for convergence aid


    def run(self, t: int | Sequence):
        if isinstance(t, int): self.t = range(t)
        else: self.t = t
        self.dt = self.t[1] - self.t[0] if len(self.t) > 1 else 0.0
        self.t_idx = 0
        for _ in self.t: self.tick()

    def reset(self):
        self._models = []
        self._signals = []
        self._controllers = []
        #self._strategies = []
        self.t = []
        self.t_idx = 0
        self.dt = 0.0
        self.relax = 0.0

    def reset_models(self): self._models = []
    def reset_signals(self): self._signals = []
    def reset_strategies(self): self._strategies = []
            
    def tick(self):
        for signal in self._signals: signal.start_tick()

        for _ in range(200):
            for model in self._models: model.action()
            for model in self._models: model.reaction()
            for controller in self._controllers: controller.update()
            
            max_diff = 0.0
            for signal in self._signals: 
                diff = signal.update()
                if diff > max_diff: max_diff = diff
            
            if max_diff < 1e-5: break
        else:
            print(f"Warning: Simulation did not converge at t={self.t_idx}, max_diff={max_diff}")

        for signal in self._signals: signal.post_tick()
        #for strategy in self._strategies: strategy.apply()
        self.t_idx += 1

sim = Simulation()


# class Strategy(ABC):
#     ''' Base class for defining strategies. '''
#     def __post_init__(self, func, **vars):
#         self.func = func
#         sim._strategies.append(self)
#     @abstractmethod
#     def apply(self): self.func()
