from dataclasses import dataclass

from .nsvm import Datatype

@dataclass
class Allocation:
    datatype: Datatype
    start: int
    length: int
