from typing import Any, List, Sequence
from os import PathLike
from powerlab.utils.simulation import sim
import inspect


# ----------------------------------------------------------------------
# Helper function to extract variable name


def _get_var_name() -> str:
    ''' Extract the variable name from the calling context using inspect. '''
    try:
        frame = inspect.currentframe()
        if frame is None:
            return ''
        
        # Check which class we're being initialized from
        caller_frame = frame.f_back
        caller_class = None
        if caller_frame and 'self' in caller_frame.f_locals:
            # Being called from a method, check the class
            caller_class = caller_frame.f_locals['self'].__class__.__name__
        
        # Walk up frames to find assignment
        for frames_up in range(1, 12):
            try:
                curr_frame = frame
                for _ in range(frames_up):
                    curr_frame = curr_frame.f_back
                    if curr_frame is None:
                        break
                if curr_frame is None:
                    continue
                
                import linecache
                filename = curr_frame.f_code.co_filename
                lineno = curr_frame.f_lineno
                line = linecache.getline(filename, lineno).strip()
                
                # Look for assignment pattern: VAR_NAME = ...
                if '=' not in line or line.startswith('#'):
                    continue
                
                # Check if this looks like module-level (no indentation for common patterns)
                parts = line.split('=')
                if len(parts) < 2:
                    continue
                    
                left = parts[0].strip()
                right = parts[1].strip()
                
                # Adjust what we search for based on calling class
                if caller_class == 'Const':
                    search_patterns = ['Const(']
                elif caller_class == 'Output':
                    search_patterns = ['Output(', 'Outputs(']
                else:
                    search_patterns = ['Const(', 'Var(', 'Output(', 'Input(', 'Outputs(']
                
                # Skip if right side doesn't contain our common constructor names
                if not any(x in right for x in search_patterns):
                    continue
                
                # Try to extract variable name from tuple unpacking or simple assignment
                # Case 1: Single assignment: VAR = ...
                # Case 2: Tuple unpacking: v1, v2, v3, v4 = ...
                
                var_names = []
                if ',' in left:
                    # Tuple unpacking: split by comma
                    for item in left.split(','):
                        name = item.strip().split(':')[0].strip()  # handle type hints
                        if name and name.isidentifier():
                            var_names.append(name)
                else:
                    # Single assignment
                    var_name = left.split(':')[0].strip() if ':' in left else left.strip()
                    if var_name and var_name.isidentifier():
                        var_names.append(var_name)
                
                if var_names:
                    # Return first name for single assignment, full list for tuple unpacking
                    return var_names if len(var_names) > 1 else var_names[0] #type: ignore
            except Exception:
                continue
    except Exception:
        pass
    return ''


# ----------------------------------------------------------------------
# Base Var class


# Global state for tuple unpacking (kept for potential future use)
_tuple_names: List[str] = []
_tuple_index: int = 0
_tuple_frame_id: int = -1


class Var:
    ''' Represents a variable in the simulation. '''
    def __init__(self, initial: Any = 0.0, name: str = ''):
        self.current = initial
        self._start = initial
        self.next = []
        self.name = name or _get_var_name()
        if isinstance(self.name, list):
            # Fallback: if a list is returned, just use empty string
            self.name = ''
        sim._signals.append(self)

    def __repr__(self) -> str:
        cname = self.__class__.__name__
        nxt = sum(self.next) if len(self.next) > 0 else '[]'
        return f'{cname}(name={self.name}, current={self.current}, next={nxt})'

    def __call__(self, new_value=None): 
        if new_value is not None: self.next.append(new_value)
        return self.current
    
    def start_tick(self):
        self._start = self.current

    def post_tick(self):
        pass

    def update(self):
        if len(self.next) == 0: raise RuntimeError(
            f'{self.name} is not connected anywhere.'
        )
        new_value = (1-sim.relax)*sum(self.next) + sim.relax*self.current
        diff = abs(new_value - self.current)
        self.current = new_value
        self.next = []
        return diff

    def accumulate(self, term):
        new_value = self._start + term
        self.next.append(new_value)
        return new_value

    def integrate(self, term):
        new_value = self._start + term*sim.dt
        self.next.append(new_value)
        return new_value
    
    def derivate(self, term):
        derivative = (term - self._start)/sim.dt
        self.next.append(term)
        return derivative

# ----------------------------------------------------------------------
# Const class


class Const(Var):
    ''' Represents a constant value in the simulation. '''
    def __init__(self, value: Any, name: str = ''):
        super().__init__(value, name=name)
    
    def __call__(self): return self.current

    def __repr__(self) -> str:
        return f'Const(name={self.name}, value={self.current})'

    def update(self): return 0.0
    def not_allowed(self):
        raise NotImplementedError("Cannot modify a constant value.")
    def accumulate(self, _): self.not_allowed()
    def integrate(self, _): self.not_allowed()
    def derivate(self, _): self.not_allowed()
    def plot(self): 
        import matplotlib.pyplot as plt
        plt.plot(sim.t, [self.current]*len(sim.t))


# ----------------------------------------------------------------------
# Output classes


class Output(Var):
    ''' Represents an output from the simulation. '''
    def __init__(self, initial: Any = 0, name: str = ''):
        # Don't call super().__init__ - manually initialize to avoid registration
        self.current = initial
        self.next = []
        self.name = name or _get_var_name()
        self.captured: List = []
        # Register with sim but mark as output so it doesn't require updates
        sim._signals.append(self)

    def update(self):
        # Capture the current value without requiring an update
        diff = 0.0
        if len(self.next) > 0:
            new_value = (1-sim.relax)*sum(self.next) + sim.relax*self.current
            diff = abs(new_value - self.current)
            self.current = new_value
            self.next = []
        return diff
    
    def post_tick(self):
        self.captured.append(self.current)

    @property
    def result(self) -> List:
        ''' Get the captured output as a list. '''
        return self.captured
    def to_numpy(self): 
        ''' Convert captured output to a numpy array. '''
        import numpy as np
        return np.array(self.captured)
    def plot(self): 
        ''' Wrapper to plot the captured output. '''
        import matplotlib.pyplot as plt
        plt.plot(sim.t, self.captured)


class Outputs:
    ''' Generates multiple Output instances with names from tuple unpacking. '''
    def __new__(cls, *values) -> tuple[Const | Output, ...]:
        # Extract the names from the assignment line
        names = _get_var_name()
        if not isinstance(names, list):
            names = []
        
        # Create Output/Const objects and assign names
        result = []
        for i, value in enumerate(values):
            if isinstance(value, Const):
                result.append(value)
            else:
                output = Output(value)
                # Override the name with the unpacking name if available
                if i < len(names):
                    output.name = names[i]
                result.append(output)
        
        return tuple(result)


class TXTOutput(Output):
    ''' Write output sequence to a text file. '''
    def __init__(self, filename: PathLike, initial: Any = 0):
        super().__init__(initial)
        self.filename = filename
    def write(self):
        with open(self.filename, 'w') as f:
            for value in self.captured: f.write(f'{value}\n')


class CSVOutput:
    ''' Gets multiple output sequences from a CSV file. '''
    def __init__(self, filename: PathLike, *outputs: Any):
        self.outputs = outputs
        self.filename = filename
    def get_vars(self) -> tuple[Output | Const, ...]:
        return Outputs(*self.outputs)
    def write(self):
        with open(self.filename, 'w') as f:
            for i in range(len(self.outputs[0].captured)):
                f.write(','.join(
                    str(o.captured[i]) if not isinstance(o, Const) else str(o())
                    for o in self.outputs
                )+'\n')


# ----------------------------------------------------------------------
# Input classes


class Input(Var):
    ''' Inputs a sequence of values into the simulation, one value per time step. '''
    def __init__(self, values: Sequence):
        super().__init__(values[0])
        self.values = values

    def update(self):
        try: 
            self.current = self.values[sim.t_idx]
            return 0.0
        except IndexError: raise IndexError(
            f'{self.__class__.__name__}: Input values exhausted.'
        )


class TXTInput(Input):
    ''' Represents an input from a text file. '''
    def __init__(self, filename: PathLike):
        self.filename = filename
        with open(filename, 'r') as f:
            values = [float(line.strip()) for line in f if line.strip()]
        super().__init__(values)


# ----------------------------------------------------------------------
# Multiple Var generators


class Vars:
    ''' Generates multiple Var instances. '''
    def __new__(cls, *values) -> tuple[Var | Const, ...]:
        return tuple(
            Var(value) if not isinstance(value, Const) else value 
            for value in values
        )
    

class Consts:
    ''' Generates multiple Const instances. '''
    def __new__(cls, *values) -> tuple[Const, ...]:
        return tuple(Const(value) for value in values)
    

class Inputs:
    ''' Generates multiple Input instances. '''
    def __new__(cls, *values) -> tuple[Input | Const, ...]:
        return tuple(
            Input(value) if not isinstance(value, Const) else value 
            for value in values
        )
    

class CSVInput(Inputs):
    ''' Gets multiple input sequences from a CSV file. '''
    def __init__(self, filename: PathLike):
        self.filename = filename
        inputs: List[List[float]] = []
        with open(filename, 'r') as f:
            for line in f:
                values = [float(value) for value in line.strip().split(',')]
                inputs.append(values)
        super().__init__(*inputs)
