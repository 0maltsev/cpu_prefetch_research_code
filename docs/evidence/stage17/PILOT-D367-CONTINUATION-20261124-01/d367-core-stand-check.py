import importlib.util,json,os,time,hashlib,subprocess
from pathlib import Path
path=Path('/opt/cpu-prefetch-s180-service-2/stage17_s180_service_v1.py')
spec=importlib.util.spec_from_file_location('qualified_s180_service',path);service=importlib.util.module_from_spec(spec);spec.loader.exec_module(service)
digest='5d918ab2e315228ad98e9eb7fbc42e5433709a92689ea7239958017030c49bcc'
profile,execution,exit_check=service.authenticate(digest)
core=execution.environment._load_core();p=Path(core.__file__)
assert p==service.PACKAGE/'tools/stage17_recovery_isolation_core_v1.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()==execution.environment.CORE_SHA
sizing=execution.archive.parse_json((service.PACKAGE/execution.author.SIZING_PATH).read_bytes())
observed=execution.compaction._pre_hardware_observation(sizing['hardware']['prestate'],time.monotonic_ns()+120*10**9)
assert not os.path.lexists(execution.ROOT) and not os.path.lexists(service.RUN)
print(json.dumps(dict(status='D367_PACKAGED_CORE_AND_ORIGINAL_PRESTATE_PASSED',source_revision=profile['source_revision'],profile_sha256=digest,
 frozen_core_sha256=execution.environment.CORE_SHA,observed_original_pre_hardware=observed,
 operational_window_started=False,hardware_writes=0,qualification_performed=False,pilot_captures_collected=0,execution_authority=False),sort_keys=True,indent=2))
