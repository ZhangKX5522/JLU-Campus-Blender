"""Regenerate the JLU Campus 2.3 model from the checked 2.2 scene."""
import sys
sys.dont_write_bytecode=True
from rebuild20 import main

if __name__=='__main__':
    main('8c30c1143b05029e25488702303421d916f10579',
         '31623b5464e62499fbced8486781f10f36df97b7767e1919053e7caffcc8b394',
         'source/upgrade23.py',__doc__)
