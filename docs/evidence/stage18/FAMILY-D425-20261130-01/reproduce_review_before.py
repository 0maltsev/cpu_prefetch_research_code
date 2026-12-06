"""Reproduce the context-digest regression against retained pre-repair source."""
import importlib.util
from pathlib import Path
import runpy
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[3]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
spec=importlib.util.spec_from_file_location('stage18_pilot_family_v1',P/'review-before-source.py')
module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
sys.argv=[str(ROOT/'tests/test_stage18_pilot_family_v1.py'),'FamilyTests.test_distinct_contexts_cannot_reuse_a_context_bound_replay_digest']
runpy.run_path(sys.argv[0],run_name='__main__')
