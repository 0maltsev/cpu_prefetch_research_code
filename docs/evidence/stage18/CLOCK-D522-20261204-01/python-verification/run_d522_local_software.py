"""SOFTWARE-only host identity mappings; no stand or experiment authority."""
import json
import os
from pathlib import Path
import runpy
import sys

sys.path[:0]=[str(Path.cwd()/'tools'),str(Path.cwd()/'tests')]
import stage18_demo_platform_v1 as platform
import stage17_process_group_supervisor_v2 as v2
import stage17_process_group_supervisor_v3 as v3

platform.PYTHON=Path(sys.executable).resolve()
namespace=v2._namespace_inode
def fixture_namespace(path):
    return namespace(Path('/proc/self/ns/pid') if str(path)=='/proc/1/ns/pid' else path)
v2._namespace_inode=fixture_namespace
v3._namespace_inode=fixture_namespace
identity=v3.ProcfsIdentityModel._identity_at
def fixture_identity(self,pid):
    try:
        if (self.proc_root/str(pid)).stat().st_uid!=os.geteuid():return None
    except FileNotFoundError:return None
    try:return identity(self,pid)
    except v3.SupervisorError as error:
        # Managed hosts expose unrelated same-UID tasks whose namespace symlink
        # cannot be read. Never hide an owned direct child's identity failure.
        if isinstance(error.__cause__,PermissionError):
            try:status=(self.proc_root/str(pid)/'status').read_text()
            except FileNotFoundError:return None
            parent=next(int(line.split()[1]) for line in status.splitlines() if line.startswith('PPid:'))
            if parent!=os.getpid():return None
        raise
v3.ProcfsIdentityModel._identity_at=fixture_identity
print(json.dumps(dict(software_verification_only=True,stand_execution=False,
    interpreter_identity_fixture_mapping=str(platform.PYTHON),
    procfs_discovery_fixture_mapping={'/proc/1/ns/pid':'/proc/self/ns/pid'},
    foreign_process_discovery_fixture='unrelated foreign UID or inaccessible namespace entries excluded',actual_owned_direct_child_identity_checks=True)),flush=True)
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')
