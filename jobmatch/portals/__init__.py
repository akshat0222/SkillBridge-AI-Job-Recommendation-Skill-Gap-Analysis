from .base import Job, Portal
from .global_boards import Arbeitnow, Himalayas, Jobicy, RemoteOK, Remotive
from .india import Cutshort, Freshersworld, Internshala, Shine

PORTALS = [Internshala, Shine, Freshersworld, Cutshort, Remotive, Arbeitnow, RemoteOK, Jobicy, Himalayas]

__all__ = ["Job", "Portal", "PORTALS"]
