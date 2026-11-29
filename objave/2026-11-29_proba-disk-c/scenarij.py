"""Test tri uvoda, verzija C (vidi alati/proba_disk.py)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "alati"))
from proba_disk import napravi

napravi("C", os.path.dirname(os.path.abspath(__file__)))
