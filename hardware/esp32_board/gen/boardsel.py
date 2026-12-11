"""Which board the generator works on: BOARD=bff selects the XIAO add-on board (bff.py),
anything else the oyadori board (board.py)."""
import importlib
import os

board = importlib.import_module(os.environ.get('BOARD', 'board'))
