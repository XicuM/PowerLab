from powerlab.utils.model import Model
from powerlab.utils.simulation import sim
from powerlab.utils.diagram import Diagram
from powerlab.utils.var import (
    Var, Const, Input, Output, Vars, Inputs, Outputs, 
    TXTInput, CSVInput, CSVOutput, TXTOutput
)


def run(t): sim.run(t)
def reset(): sim.reset()
def diagram(*, show_internal: bool = False, to_file: str | None = None):
    diagram = Diagram()
    return diagram.draw(show_int=show_internal, to_file=to_file)

__all__ = [
    'Model', 'Var', 'Const', 'Input', 'Output', 'Vars', 'Inputs', 'Outputs',
    'TXTInput', 'CSVInput', 'CSVOutput', 'TXTOutput',
    'run', 'reset', 'diagram', 'Diagram', 'sim'
]
