"""Demo-only signed Q15-R/W carriers; no dispatch or admission issuer.

The qualified parent independently supplies the live context, exact image/source/
operator profile and authenticated original-seven lineage. No saved authorization
can select those inputs, sign itself or authorize a Stage18 measurement.
"""
from dataclasses import dataclass
from pathlib import Path
from functools import lru_cache
import json
import re
import time

from jsonschema import Draft202012Validator

import stage18_demo_clocks_v1 as clocks
import stage17_s180_q15_authority_v1 as prior

records=clocks.records
pilot=prior.pilot
carrier=prior.carrier
ROOT=clocks.platform.isolation.EVIDENCE.parent/'q15-qualification'
ROLE=prior.ROLE
PROFILE=prior.PROFILE
SCHEMA='cpu-prefetch-stage18-demo-q15-authorization/12'
CONTEXT='cpu-prefetch-stage18-demo-q15-input-context/1'
RELEASE_ID='STAGE18-DEMO-Q15-QUALIFIED-PROFILE-v1'
LIMIT=1024**2
COMMON=('binding_scope platform_owner_sha256 window_binding qualification_started_monotonic_ns '
    'qualification_deadline_monotonic_ns evidence_root_binding runtime_binding release_binding '
    'action_inputs session_id qualification_id stand_id action_id').split()
AUTH_FIELDS=set(COMMON)|set(('schema_version authorization_id request_id attempt_id actor trust_context '
    'base_resolutions issued_at_epoch_seconds expires_at_epoch_seconds permission_scope '
    'synthetic_test_only phase18_authority').split())
PERMISSIONS=dict(prior.PERMISSIONS)


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 demo Q15 authority: '+message)


def fields(value,names,label):need(type(value) is dict and set(value)==set(names),label+' fields differ')


def same(a,b,label):need(records.canonical(a)==records.canonical(b),label+' differs')


@lru_cache(maxsize=1)
def _schema():
    value=json.loads((clocks.platform.isolation.contract.ROOT/'config/schemas/stage18-demo-q15-authorization-v12.schema.json').read_bytes())
    Draft202012Validator.check_schema(value);return Draft202012Validator(value)


def _context(value,*,qualified_image,source_revision,operator_profile_sha256):
    raw=records.canonical(value);need(len(raw)<=LIMIT,'bounded independently derived context required')
    value=records.parse_json(raw);fields(value,set(COMMON)|{'schema_version','phase18_authority'},'demo Q15 context')
    need(value['schema_version']==CONTEXT and value['phase18_authority'] is False,'demo qualification-only context required')
    need(type(qualified_image) is clocks.runtime.ImageBinding and 0<qualified_image.size_bytes<=256*1024**2,
         'independently qualified image binding required')
    records.uint(qualified_image.size_bytes,'qualified Q15 image size',positive=True)
    records.sha(qualified_image.sha256,'qualified Q15 image');records.sha(operator_profile_sha256,'qualified operator/profile')
    need(type(source_revision) is str and re.fullmatch('[0-9a-f]{40}',source_revision),'exact qualified source revision required')
    for name in ('session_id','qualification_id','stand_id'):prior._opaque(value[name],name)
    scope=value['binding_scope'];fields(scope,clocks.platform.isolation.base.SCOPE_FIELDS,'original demo scope')
    for name in scope:
        if name.endswith('_sha256'):records.sha(scope[name],name)
    need(type(scope['session_id']) is str and 0<len(scope['session_id'])<=256,'bounded original demo session required')
    records.sha(value['platform_owner_sha256'],'original platform capsule')
    window=value['window_binding'];fields(window,{'boot_id','start_monotonic_ns','end_monotonic_ns'},'original demo window')
    start=records.uint(window['start_monotonic_ns'],'window start',positive=True)
    end=records.uint(window['end_monotonic_ns'],'window end',positive=True)
    begin=records.uint(value['qualification_started_monotonic_ns'],'qualification start',positive=True)
    deadline=records.uint(value['qualification_deadline_monotonic_ns'],'qualification end',positive=True)
    need(end-start==clocks.platform.isolation.contract.CAP_NS and start<=begin<deadline<=end
         and deadline-begin<=clocks.QUALIFICATION_NS,'original four-day/qualification bounds required')
    same(start,scope['window_start_monotonic_ns'],'original scope start');same(end,scope['window_end_monotonic_ns'],'original scope end')
    root=value['evidence_root_binding'];fields(root,{'absolute_path','device','inode','owner_uid','mode'},'Q15 output root')
    same(root['absolute_path'],str(ROOT),'fixed demo Q15 namespace');same(root['owner_uid'],0,'root Q15 owner');same(root['mode'],'0700','private Q15 root')
    for name in ('device','inode'):records.uint(root[name],'Q15 output '+name,positive=True)
    runtime=value['runtime_binding'];fields(runtime,{'role','profile','sha256','size_bytes'},'Q15 runtime')
    same(runtime,dict(role=ROLE,profile=PROFILE,sha256=qualified_image.sha256,size_bytes=qualified_image.size_bytes),'qualified current Q15 image')
    release=value['release_binding'];fields(release,{'source_resolution_id','source_resolution_sha256','artifact_role','runtime_profile',
        'worker_size_bytes','worker_sha256','source_revision'},'separate demo Q15 release')
    same(release,dict(source_resolution_id=RELEASE_ID,source_resolution_sha256=operator_profile_sha256,
        artifact_role=ROLE,runtime_profile=PROFILE,worker_size_bytes=qualified_image.size_bytes,
        worker_sha256=qualified_image.sha256,source_revision=source_revision),'independently qualified current release')
    # Reuse only the accepted action-input grammar, not old 24h/image bindings.
    prior._inputs(value)
    return value


@dataclass(frozen=True)
class VerifiedQ15Request(prior.VerifiedQ15Request):
    def proof(self):
        auth=records.parse_json(self.authorization_bytes)
        return dict(schema_version='cpu-prefetch-stage18-demo-q15-signature-proof/1',
            binding_scope=auth['binding_scope'],platform_owner_sha256=auth['platform_owner_sha256'],
            authorization_sha256=pilot.sha(self.authorization_bytes),request_sha256=pilot.sha(self.request_bytes),
            signature_verified=True,qualified_parent_replay_performed=False,attempt_consumed=False,
            execution_authority=False,source_generation_authority=False,full_qualification=False,phase18_authority=False)


def verify_authorization(*,authorization_bytes,signature_path,qualification_context,base_validation,
                         qualified_image,source_revision,operator_profile_sha256):
    need(type(authorization_bytes) is bytes and 0<len(authorization_bytes)<=LIMIT,'bounded signed authorization required')
    context=_context(qualification_context,qualified_image=qualified_image,source_revision=source_revision,
                     operator_profile_sha256=operator_profile_sha256)
    value=records.parse_json(authorization_bytes);fields(value,AUTH_FIELDS,'signed demo Q15 authorization')
    need(next(_schema().iter_errors(value),None) is None,'strict signed demo Q15 grammar differs')
    need(value['schema_version']==SCHEMA and value['synthetic_test_only'] is False and value['phase18_authority'] is False,
         'separate current demo qualification authority required')
    for name in COMMON:same(value[name],context[name],'independently derived '+name)
    for name in ('authorization_id','request_id','attempt_id'):prior._opaque(value[name],name)
    if value['action_id']=='Q15-R':same(value['action_inputs']['attempt_id'],value['attempt_id'],'native read attempt')
    same(value['permission_scope'],PERMISSIONS,'qualification-only permissions')
    resolutions=base_validation.resolutions
    need(set(resolutions)=={f'S17-EXT-{i:03d}' for i in range(1,8)},'exact authenticated original seven required')
    expected=[pilot.binding(resolutions[f'S17-EXT-{i:03d}']) for i in range(1,8)]
    for i,row in enumerate(expected,1):
        same(row['input_id'],f'S17-EXT-{i:03d}','original input identity');records.sha(row['sha256'],'original resolution')
    same(value['base_resolutions'],expected,'original resolution lineage')
    same(value['stand_id'],resolutions['S17-EXT-002'].semantic_context['stand_id'],'original stand identity')
    same(value['trust_context'],dict(ext002_resolution=expected[1],ext003_resolution=expected[2]),'original trust')
    trust=resolutions['S17-EXT-003'].semantic_context['trust'];same(value['actor'],trust['measurements']['principal'],'admitted signer')
    scope=resolutions['S17-EXT-007'].semantic_context
    need(scope.get('data_provenance_accepted') is True and scope.get('legacy_statistical_freeze_satisfied') is False,
         'descriptive calibration lineage required')
    pilot.signatures._verify_signature(authorization_bytes,Path(signature_path),trust)
    issued=records.uint(value['issued_at_epoch_seconds'],'issue',positive=True)
    expires=records.uint(value['expires_at_epoch_seconds'],'expiry',positive=True)
    epoch=time.time_ns()//10**9;now=time.monotonic_ns();window=context['window_binding']
    need(window['boot_id']==clocks.platform.isolation._boot() and window['start_monotonic_ns']
         <=context['qualification_started_monotonic_ns']<=now<context['qualification_deadline_monotonic_ns']
         and issued<=epoch<expires,'original qualification boot/window/signature is not live')
    need((expires-epoch-1)*10**9>=context['qualification_deadline_monotonic_ns']-now,
         'authority does not conservatively cover original qualification deadline')
    request={key:value[key] for key in ('request_id','session_id','action_id','stand_id','authorization_id','attempt_id',
        'runtime_binding','evidence_root_binding','action_inputs','synthetic_test_only','phase18_authority')}
    request['schema_version']='cpu-prefetch-stage17-fixed-action-request/4'
    request['release_binding']={k:v for k,v in context['release_binding'].items() if k!='source_revision'}
    request['predecessor_resolutions']=expected
    return VerifiedQ15Request(authorization_bytes,carrier.canonical(request))
