# In app/models/run.py
from pydantic import BaseModel
from typing import List, Optional

class GARunParams(BaseModel):
    benchmark_name: Optional[str] = "pinedo"
    machine_data: Optional[List]
    ptime_data: Optional[List]
    distance_matrix: List[List[float]]
    m: int = 4
    n: int
    N: int = 200
    T: int = 200
    Pm: float = 0.5
    Pc: float = 0.7
    a: int = 2
    stagnation_limit: int = 40