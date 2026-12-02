"""Alcatraz world builder.   python3 world.py CAST_DIR OUT.blend"""
import os, sys
FILMDIR = os.path.dirname(os.path.abspath(__file__)); COMMON = os.path.normpath(os.path.join(FILMDIR, '..', 'common'))
exec(open(os.path.join(COMMON, 'core_world.py')).read())
