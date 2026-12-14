"""Roads and courts already use scene17 in the base pass. Keep the 2.4 facades."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from upgrade24 import run

if __name__=='__main__':
    run('2.5','ca924b631b4cb56b46089a0a363e1db7aa5bf0a2')
