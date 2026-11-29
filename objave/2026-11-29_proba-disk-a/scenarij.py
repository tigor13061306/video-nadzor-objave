"""Test tri uvoda, verzija A (vidi alati/proba_disk.py)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "alati"))
from proba_disk import napravi

napravi("A", os.path.dirname(os.path.abspath(__file__)))
