"""Regenerate the JLU Campus 2.1–2.2 model from the checked 2.0 scene."""
import sys
sys.dont_write_bytecode=True
from rebuild20 import main

if __name__=='__main__':
    main('05c897f1b3c0f2c973b887eadbbb7d9439b6a541',
         '32cef5243465432659cfae2b15f9cf55e011ceb764e4d7d725e60ad30b335146',
         'source/upgrade21.py',__doc__)
