from abc import ABC, ABCMeta, abstractmethod
from dataclasses import dataclass
from typing import Any, Generator, cast, dataclass_transform
from powerlab.utils.simulation import sim

    
@dataclass_transform()
class AutoDataclassMeta(ABCMeta):
    """
    Metaclass that automatically applies @dataclass to any class that uses it,
    compatible with ABC (Abstract Base Classes).
    """
    def __new__(cls, name: str, bases: tuple[type, ...], namespace: dict[str, Any]) -> type:
        new_class = super().__new__(cls, name, bases, namespace)
        return dataclass(cast(type, new_class))


class Model(ABC, metaclass=AutoDataclassMeta):
    ''' Base class for all models in the simulation. '''
    _is_source: bool = False
    
    def __post_init__(self):
        ''' Register the model with the simulation upon initialization. '''
        sim._models.append(self)

    @abstractmethod
    def action(self) -> Generator: 
        ''' Action method that defines the behavior of the model. '''
        pass

    @abstractmethod
    def reaction(self) -> Generator: 
        ''' Reaction method that defines the behavior of the model after the action. '''
        pass
