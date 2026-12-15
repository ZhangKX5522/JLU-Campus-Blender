"""Replay the shared survey and architecture against the original ungraded campus."""
import sys
sys.dont_write_bytecode=True
from rebuild18 import main

if __name__=='__main__':
    main(('upgrade20','upgrade21','upgrade23','upgrade27'),'2.7')
