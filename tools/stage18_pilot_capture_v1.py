"""One original-control-derived raw/arena/control consistency path.

Offline only. Native publisher/layout/custody, whole-family validity,
restoration/recovery and all execution/resource admission remain unqualified.
"""
from contextlib import ExitStack, contextmanager
from functools import lru_cache
import json
import os
from pathlib import Path
import stat
from types import SimpleNamespace

from jsonschema import Draft202012Validator
import stage18_pilot_arena_v1 as arena
import stage18_pilot_controls_v1 as controls

phase=arena.phase
lifecycle=arena.publication.lifecycle
SCHEMA='cpu-prefetch-stage18-pilot-capture/1'
FAILURE='cpu-prefetch-stage18-pilot-capture-failure/1'
FALSE_FLAGS=tuple(k for k in dict.fromkeys((*arena.FALSE_FLAGS,*controls.FALSE_FLAGS)) if k!='raw_reconciliation_performed')


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 capture: '+str(message))
        self.audit=dict(schema_version=FAILURE,status='FAILED_NO_PUBLICATION',reason=str(message)[:2048],
            partial_evidence_must_be_retained=True,raw_reconciliation_performed=False,**{k:False for k in FALSE_FLAGS})


def need(value,message):
    if not value:raise Error(message)


@lru_cache(maxsize=1)
def _validator():
    with (phase.ROOT/'config/schemas/stage18-pilot-capture-v1.schema.json').open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded capture schema required')
    schema=json.loads(raw);Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


@contextmanager
def _validated_capture(root,*,declaration,population,owner,pair,execution_ordinal,replay,control_artifact,final,
                     requested_geometry,resources,monitoring,hardware_control,expected_layout,phase_bounds,capacity_policy,
                     family_context_cleanup,expected_hardware_cpus,reader_limits,scratch_parent,maximum_metadata_bytes,
                     maximum_metadata_nodes,maximum_record_count,maximum_schedule_payload_bytes,candidates,deadline_ns,_checkpoint_artifacts=None):
    """Retain all originals and both unpublished candidates, including on failure."""
    try:
        controls.before(deadline_ns)
        need(type(replay) is arena._Replay,'owned deterministic arena replay required');replay.check(deadline_ns)
        root=Path(root);need(root.is_absolute() and root.resolve(strict=True)==root,'canonical original root required')
        info=root.stat(follow_symlinks=False)
        need(stat.S_ISDIR(info.st_mode) and info.st_uid==os.geteuid() and not info.st_mode&0o022,'private owned original root required')
        artifact=phase.tail._snapshot_report(control_artifact,deadline_ns)
        control_binding=phase.kernel.raw._binding(dict(path=artifact['file_name'],size_bytes=artifact['size_bytes'],
            sha256=artifact['sha256'],row_count=artifact['size_bytes']),'original control',1)
        need(type(candidates) is list and len(candidates)==2,'two private candidates required')
        with ExitStack() as stack:
            fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC);stack.callback(os.close,fd)
            original=phase.kernel.raw._open_stream(stack,fd,control_binding,'original control')
            control_epoch=phase._stamp(original.file);initial_dirs=lifecycle._directories(stack,fd,[original])
            with controls._validated_control_file(root,declaration=declaration,owner=owner,pair=pair,execution_ordinal=execution_ordinal,
                    control_artifact=artifact,final=final,requested_geometry=requested_geometry,resources=resources,monitoring=monitoring,
                    hardware_control=hardware_control,expected_layout=expected_layout,phase_bounds=phase_bounds,capacity_policy=capacity_policy,
                    family_context_cleanup=family_context_cleanup,expected_hardware_cpus=expected_hardware_cpus,reader_limits=reader_limits,
                    scratch_parent=scratch_parent,maximum_metadata_bytes=maximum_metadata_bytes,maximum_metadata_nodes=maximum_metadata_nodes,
                    maximum_record_count=maximum_record_count,deadline_ns=deadline_ns) as evidence:
                need(lifecycle._fd_epoch(evidence.root_fd)[:2]==lifecycle._fd_epoch(fd)[:2],'control and raw roots differ')
                lifecycle._originals_unchanged(root,fd,initial_dirs,[original],[control_epoch],deadline_ns)
                c=evidence.control;p=evidence.parameters;ordinal=evidence.report['execution_ordinal'];doc=evidence.document
                selected,pages=controls._snapshot({k:doc[k] for k in ('phases','arena','node_order','node_order_count')},
                    maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns)
                need(not pages,'page vectors cannot substitute for native publication metadata')
                if _checkpoint_artifacts is not None:
                    expected=[dict(p[role],media_type='application/octet-stream') for p in selected['phases'] for role in ('producer','consumer')]
                    expected.extend([dict(selected['node_order'],media_type='application/octet-stream'),dict(artifact,media_type='application/json')])
                    arena.exact(_checkpoint_artifacts,expected,'checkpoint receipts before any candidate join writes')
                geometry={k:p['geometry'][k] for k in ('capacity','cache_line_bytes','base_page_bytes')}
                arena.exact(geometry,replay._meta['geometry'],'same control/replay geometry')
                native=c['native_result_before_publication_returns'];caps=p['resources']['phase_capacity'];bounds=p['bounds']
                initial=p['resources']['initial_consumer_state'];request,_=pair.native_input(deadline_ns=deadline_ns)
                prospective=phase.tail.inputs.verify(declaration,deadline_ns=deadline_ns)['captures'][ordinal]
                _,_,raw_bindings=arena.publication._prepare(prospective,native,selected['phases'],caps,bounds,request['sources'],capacity_policy,initial)
                node_binding=arena.publication.native._binding(selected['node_order'],'STAGE18_NODE_ORDER','NODEORDER-U64LE-v1',len(replay._nodes),8)
                streams=[original,*[phase.kernel.raw._open_stream(stack,fd,b,'capture original') for b in [*raw_bindings,node_binding]]]
                epochs=[phase._stamp(s.file) for s in streams];need(epochs[0]==control_epoch,'original control changed during parsing')
                directories=lifecycle._directories(stack,fd,streams);ids={e[:2] for e in epochs}
                need(len(ids)==6,'six original control/raw/node artifacts must be distinct')
                reserved=ids|{e[:2] for e in owner._originals.values()}|{e[:2] for e in pair._identities}
                outputs=[phase._stamp(c) for c in candidates]
                need(len({e[:2] for e in outputs})==2 and not any(e[:2] in reserved for e in outputs),'candidate aliases an original/source/other output')
                for out,e in zip(candidates,outputs,strict=True):
                    need(stat.S_ISREG(e[2]) and e[3]==os.geteuid() and e[4]==1 and e[5]==0 and not e[2]&0o022 and out.tell()==0,'fresh private empty candidate required')
                report=arena.validate_capture(root,declaration=declaration,population=population,owner=owner,pair=pair,execution_ordinal=ordinal,
                    replay=replay,native_before=native,native_final=p['final'],phase_bounds=bounds,phase_publications=selected['phases'],phase_capacities=caps,
                    capacity_policy=capacity_policy,initial_consumer_state=initial,arena_publication=selected['arena'],shared_publication=c['shared_data'],
                    declared_shared_regions=evidence.report['regions'][7:],node_order_artifact=selected['node_order'],node_order_count=selected['node_order_count'],
                    maximum_schedule_payload_bytes=maximum_schedule_payload_bytes,candidates=candidates,deadline_ns=deadline_ns,primary_root_fd=fd)
                joined=[phase._stamp(out) for out in candidates]
                for k in ('execution_ordinal','run_id','declaration_sha256'):
                    arena.exact(report[k],evidence.report[k],'combined capture '+k)
                arena.exact(report['publication_report']['source_bank_report_sha256'],evidence.report['source_bank_report_sha256'],'same complete source bank')
                result=dict(schema_version=SCHEMA,execution_ordinal=ordinal,run_id=report['run_id'],declaration_sha256=report['declaration_sha256'],
                    original_control_artifact=artifact,combined_recorded_capture_evidence_verified=True,raw_reconciliation_performed=True,
                    controls_report=evidence.report,arena_report=report,measurement_estimability_gate=report['measurement_estimability_gate'],
                    **{k:False for k in FALSE_FLAGS})
                phase.tail._preencode('candidate',result,deadline_ns)
                need(next(_validator().iter_errors(result),None) is None,'combined capture output schema differs')
                yield SimpleNamespace(report=result,control=c,parameters=p,selected=selected,capture=prospective)
            # Reader final guards run before this outer original/candidate verification.
            replay.check(deadline_ns);pair._check();population._check(deadline_ns)
            phases=report['publication_report']['lifecycle_report']['phase_reports']
            for i,out in enumerate(candidates):phase._verified_candidate_epoch(out,phases[i]['reconciliation'],joined[i],deadline_ns)
            lifecycle._originals_unchanged(root,fd,directories,streams,epochs,deadline_ns)
            need([phase._stamp(out) for out in candidates]==joined and [phase._stamp(s.file) for s in streams]==epochs,'final original/candidate epochs changed')
            controls.before(deadline_ns)
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,IndexError) as error:raise Error(str(error)) from error


def validate_capture(root,**arguments):
    with _validated_capture(root,**arguments) as evidence:return evidence.report
