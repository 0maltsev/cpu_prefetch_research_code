"""Bounded deterministic shared-context replay and original node publication.

Recorded addresses/checksums do not establish physical mappings or immutability.
No scientific seed selection, native collection, publisher or admission is granted.
"""
import array
from contextlib import ExitStack
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import threading
import time

from jsonschema import Draft202012Validator
import stage17_discovery_validation_v3 as common
import stage18_pilot_publication_v1 as publication

phase=publication.phase
SCHEMA='cpu-prefetch-stage18-pilot-arena/1'
FAILURE='cpu-prefetch-stage18-pilot-arena-failure/1'
FALSE_FLAGS=publication.FALSE_FLAGS+('physical_geometry_verified','native_shared_mapping_identity_verified','randomization_provenance_verified')
SHARED_FIELDS=tuple('available stable_identity lifetime final_family_cleanup_observed placement working_set_class '
    'arena_namespace node_order_namespace arena_object ring_object linked_object node_bytes node_pattern'.split())


class Error(ValueError):
    def __init__(self,message):
        super().__init__('Stage18 arena: '+str(message))
        self.audit=dict(schema_version=FAILURE,status='FAILED_NO_PUBLICATION',reason=str(message)[:2048],
            partial_evidence_must_be_retained=True,**{k:False for k in FALSE_FLAGS})


def need(value,message):
    if not value:raise Error(message)


exact=common.exact
before=phase.tail.policy._before


@lru_cache(maxsize=1)
def _validator():
    with (phase.ROOT/'config/schemas/stage18-pilot-arena-v1.schema.json').open('rb') as f:raw=f.read(1024**2+1)
    need(len(raw)<=1024**2,'bounded arena schema required')
    schema=json.loads(raw);Draft202012Validator.check_schema(schema);return Draft202012Validator(schema)


def _requirements(n,line):return 32*n+12,n*line


def _binding(declaration,ordinal,geometry):
    phase.tail.inputs._u(ordinal,'shared context ordinal',maximum=len(declaration['shared_contexts'])-1)
    phase.kernel.raw._object(geometry,'capacity cache_line_bytes base_page_bytes','explicit replay geometry')
    n=phase.tail.inputs._u(geometry['capacity'],'replay capacity',minimum=8,maximum=2**32-2)
    need(not n&(n-1),'native power-of-two capacity required')
    line=phase.tail.inputs._u(geometry['cache_line_bytes'],'declared cache line',minimum=64,maximum=1024**2)
    page=phase.tail.inputs._u(geometry['base_page_bytes'],'declared base page',minimum=line)
    need(not line&(line-1) and not page&(page-1),'explicit power-of-two line/page geometry required')
    phase.tail.inputs._u(n*line,'logical replay record extent',maximum=phase.tail.inputs.MAX_BYTES)
    return dict(declaration_sha256=phase.tail._sha(declaration),shared_context_ordinal=ordinal,
        context=declaration['shared_contexts'][ordinal],block_seed_hex=declaration['block_inputs'][ordinal//6]['seed_hex'],geometry=geometry)


def _shuffle(n,seed,namespace,purpose,deadline):
    values=array.array('Q',[0])*n;need(values.itemsize==8,'uint64 packed replay width unsupported')
    for i in range(n):
        if i%256==0:before(deadline)
        values[i]=i
    draws=common.draws(common.key(seed,namespace,purpose))
    for remaining in range(n,1,-1):
        if remaining%256==0:before(deadline)
        threshold=((-remaining)&phase.kernel.U64)%remaining
        while True:
            before(deadline);value=next(draws)
            if value>=threshold:break
        selected=value%remaining;values[remaining-1],values[selected]=values[selected],values[remaining-1]
    before(deadline);return values


def _pattern(nodes,line,page,deadline):
    n=len(nodes);counts=array.array('I',[0]);need(counts.itemsize==4,'uint32 pattern histogram unsupported')
    counts*=2*n-1;adjacent=0
    for i,left in enumerate(nodes):
        if i%256==0:before(deadline)
        delta=nodes[(i+1)%n]-left;counts[delta+n-1]+=1;adjacent+=abs(delta)==1
    best=0;modal=None
    for i,count in enumerate(counts):
        if i%256==0:before(deadline)
        if i!=n-1 and count>best:best=count;modal=(i-n+1)*line
    before(deadline)
    return dict(transition_count=n,distinct_line_count=n,distinct_page_count=(n*line+page-1)//page,shortest_period=n,
        adjacent_line_transition_count=adjacent,modal_nonzero_delta_count=best,modal_nonzero_delta=modal,
        adjacent_fraction_at_most_one_percent=adjacent<=n//100,modal_fraction_at_most_one_percent=best<=n//100)


def _values(seed,arena_namespace,node_namespace,geometry,deadline):
    n=geometry['capacity'];line=geometry['cache_line_bytes'];page=geometry['base_page_bytes']
    order=_shuffle(n,seed,arena_namespace,'event-order',deadline)
    payload=array.array('Q',[0])*n;need(payload.itemsize==8,'uint64 packed replay width unsupported')
    content,ordered,delta=(hashlib.sha256() for _ in range(3))
    content.update(common.field(b'cpu-prefetch/event-record-content-sha256/v1'))
    ordered.update(common.field(b'cpu-prefetch/ordered-index-sha256/v1'))
    delta.update(common.field(b'cpu-prefetch/address-delta-sha256/v1'))
    def number(h,value):h.update(common.field(struct.pack('>Q',value&phase.kernel.U64)))
    number(content,line)
    for h in (content,ordered,delta):number(h,n)
    draws=common.draws(common.key(seed,arena_namespace,'event-payload'));zeros=bytes(min(65536,line-16))
    for i in range(n):
        if i%256==0:before(deadline)
        payload[i]=next(draws);number(content,i);number(content,payload[i]);number(content,line-16)
        content.update(struct.pack('>Q',line-16));remaining=line-16
        while remaining:
            before(deadline);size=min(len(zeros),remaining);content.update(zeros[:size]);remaining-=size
        number(ordered,order[i]);number(delta,(order[(i+1)%n]-order[i])*line)
    nodes=_shuffle(n+1,seed,node_namespace,'node-order',deadline);pattern=_pattern(nodes,line,page,deadline)
    raw=hashlib.sha256()
    for i,value in enumerate(nodes):
        if i%256==0:before(deadline)
        raw.update(struct.pack('<Q',value))
    before(deadline);return order,payload,nodes,tuple(h.hexdigest() for h in (content,ordered,delta)),pattern,raw.hexdigest()


class _Replay:
    def require_node_pattern(self):
        pattern = self._meta['node_pattern']
        if not (pattern['adjacent_fraction_at_most_one_percent'] and pattern['modal_fraction_at_most_one_percent']):
            raise Error(f"native node-pattern gate failed for context {self._meta['shared_context_ordinal']}: "
                        f"{pattern['adjacent_line_transition_count']} adjacent and "
                        f"{pattern['modal_nonzero_delta_count']} modal transitions in {pattern['transition_count']}; "
                        "no reseeding permitted")

    def _integrity(self,deadline):
        phase.tail._preencode('run',self._meta,deadline)
        sealed=dict(metadata=self._meta,valid_until_ns=self._until,pid=self._pid,thread=self._thread)
        h=hashlib.sha256(json.dumps(sealed,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode())
        for a in (self._order,self._payload,self._nodes):h.update(memoryview(a).cast('B'))
        return h.digest()

    def check(self,deadline):
        try:
            before(deadline);need(not self._failed and os.getpid()==self._pid and threading.get_ident()==self._thread,'replay failed or creator changed')
            need(type(deadline) is int and deadline<=self._until,'replay lifetime exceeded')
            need(self._integrity(deadline)==self._seal,'owned deterministic replay altered');before(deadline)
        except Error:self._failed=True;raise
        except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError) as error:
            self._failed=True;raise Error(str(error)) from error
        except BaseException:self._failed=True;raise


def compile_context(declaration,*,shared_context_ordinal,geometry,maximum_record_count,maximum_replay_payload_bytes,
                    maximum_record_bytes,deadline_ns,valid_until_ns):
    try:
        before(deadline_ns);verified=phase.tail.inputs.verify(declaration,deadline_ns=deadline_ns)
        geometry=phase.tail._snapshot_report(geometry,deadline_ns);meta=_binding(verified,shared_context_ordinal,geometry)
        n=geometry['capacity'];payload_bytes,record_bytes=_requirements(n,geometry['cache_line_bytes'])
        for value,label in ((maximum_record_count,'explicit record-count limit'),(maximum_replay_payload_bytes,'explicit packed replay limit'),(maximum_record_bytes,'explicit logical record limit')):
            phase.tail.inputs._u(value,label,minimum=1,maximum=phase.tail.inputs.MAX_BYTES)
        need(n<=maximum_record_count and payload_bytes<=maximum_replay_payload_bytes and record_bytes<=maximum_record_bytes,'explicit replay count/packed/logical-record limit exceeded')
        until=phase.tail.inputs._u(valid_until_ns,'finite replay lifetime',minimum=1)
        need(deadline_ns<=until and until-time.monotonic_ns()<=verified['operational_cap_ns'],'finite replay lifetime must fit prospective cap')
        context=meta['context'];values=_values(meta['block_seed_hex'],context['arena_namespace'],context['node_order_namespace'],geometry,deadline_ns)
        result=_Replay();result._order,result._payload,result._nodes,hashes,pattern,node_sha=values
        result._meta=dict(meta,arena_hashes=list(hashes),node_pattern=pattern,original_node_sha256=node_sha,
            packed_peak_payload_bytes=payload_bytes,logical_record_bytes_hashed=record_bytes)
        result._pid=os.getpid();result._thread=threading.get_ident();result._until=until;result._failed=False
        result._seal=result._integrity(deadline_ns);result.check(deadline_ns);return result
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError) as error:raise Error(str(error)) from error


def _metadata(replay,arena,shared,regions):
    g=replay._meta['geometry'];n=g['capacity'];line=g['cache_line_bytes'];page=g['base_page_bytes'];context=replay._meta['context']
    need(type(regions) is list and len(regions)==2,'two declared shared regions required')
    for region in regions:
        phase.kernel.raw._object(region,'address bytes expected_node','declared shared region')
        for k in region:phase.tail.inputs._u(region[k],'declared region '+k,minimum=0 if k=='expected_node' else 1)
        need(region['address']%page==region['bytes']%page==0 and region['address']+region['bytes']<=phase.kernel.U64,'declared shared page extent differs')
    records,queues=regions
    need(records['address']+records['bytes']<=queues['address'] or queues['address']+queues['bytes']<=records['address'],'declared shared regions overlap')
    need(records['bytes']>=n*(line+8),'declared records/order region too short')
    h=replay._meta['arena_hashes']
    expected=dict(capacity=n,cache_line_bytes=line,base_page_bytes=page,allocated_bytes=n*line,distinct_cache_lines=n,
        distinct_pages=(n*line+page-1)//page,base_page_aligned=True,every_record_line_aligned=True,padding_initialized=True,
        storage_address=records['address'],content_unchanged=True,prepared_content_sha256=h[0],publication_content_sha256=h[0],
        ordered_index_sha256=h[1],address_delta_sha256=h[2],ordered_index_error=None,address_delta_error=None)
    exact(arena,expected,'native arena/deterministic replay')
    for k,v in dict(available=True,stable_identity=True,lifetime='ENTIRE_FAMILY_NOT_PER_CAPTURE',final_family_cleanup_observed=False).items():exact(shared[k],v,'recorded shared '+k)
    for k in ('placement','working_set_class','arena_namespace','node_order_namespace'):exact(shared[k],context[k],'declared shared context '+k)
    objects=[]
    for k in ('arena_object','ring_object','linked_object','node_bytes'):
        value=phase.tail.inputs._u(shared[k],'declared shared '+k,minimum=1)
        need(value%line==0 and queues['address']<=value<queues['address']+queues['bytes'],'declared shared object escapes queues')
        objects.append(value)
    need(len(set(objects))==4,'declared shared objects alias')
    need(shared['node_bytes']%page==0 and shared['node_bytes']+(n+1)*line<=queues['address']+queues['bytes'],'declared node-address extent/alignment differs')
    exact(shared['node_pattern'],replay._meta['node_pattern'],'native node pattern/deterministic replay')
    replay.require_node_pattern()


def validate_capture(root,*,declaration,population,owner,pair,execution_ordinal,replay,native_before,native_final,
                     phase_bounds,phase_publications,phase_capacities,capacity_policy,initial_consumer_state,
                     arena_publication,shared_publication,declared_shared_regions,node_order_artifact,node_order_count,
                     maximum_schedule_payload_bytes,candidates,deadline_ns,primary_root_fd=None,raw_backend=None):
    try:
        before(deadline_ns);need(type(replay) is _Replay,'owned deterministic replay required');replay.check(deadline_ns)
        verified=phase.tail.inputs.verify(declaration,deadline_ns=deadline_ns);ordinal=phase.tail.inputs._u(execution_ordinal,'capture ordinal',maximum=len(verified['captures'])-1)
        capture=verified['captures'][ordinal]
        exact(replay._meta['declaration_sha256'],phase.tail._sha(verified),'full replay/capture declaration')
        exact(replay._meta['shared_context_ordinal'],capture['shared_context_ordinal'],'exact shared replay context')
        need(type(owner) is phase.sources._Owner and type(pair) is phase.sources._Pair and pair._owner is owner,'same live original source owner/pair required')
        pair._check();need(deadline_ns<=pair.deadline_ns,'fixed source pair deadline exceeded')
        pre=publication.lifecycle._projection(native_before,deadline_ns);final=publication.lifecycle._projection(native_final,deadline_ns)
        pubs=phase.tail._snapshot_report(phase_publications,deadline_ns);caps=phase.tail._snapshot_report(phase_capacities,deadline_ns);bounds=phase.tail._snapshot_report(phase_bounds,deadline_ns)
        arena=phase.tail._snapshot_report(arena_publication,deadline_ns)
        need(type(shared_publication) is dict,'native shared object required')
        shared=phase.tail._snapshot_report({k:shared_publication[k] for k in SHARED_FIELDS},deadline_ns)
        regions=phase.tail._snapshot_report(declared_shared_regions,deadline_ns);_metadata(replay,arena,shared,regions)
        node=phase.tail._snapshot_report(node_order_artifact,deadline_ns);n=len(replay._nodes)
        exact(node_order_count,n,'native node-order count')
        binding=publication.native._binding(node,'STAGE18_NODE_ORDER','NODEORDER-U64LE-v1',n,8)
        request,_=pair.native_input(deadline_ns=deadline_ns)
        _,_,raw_bindings=publication._prepare(capture,pre,pubs,caps,bounds,request['sources'],capacity_policy,initial_consumer_state)
        root=Path(root);need(root.is_absolute() and root.resolve(strict=True)==root,'canonical raw root required')
        info=root.stat(follow_symlinks=False);need(stat.S_ISDIR(info.st_mode) and info.st_uid==os.geteuid() and not info.st_mode&0o022,'private owned raw root required')
        need(type(candidates) is list and len(candidates)==2,'two private output candidates required')
        with ExitStack() as stack:
            if primary_root_fd is None:fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
            else:
                need(type(primary_root_fd) is int and primary_root_fd>=0,'explicit original primary-root descriptor required')
                fd=os.dup(primary_root_fd)
            stack.callback(os.close,fd);pinned=os.fstat(fd)
            need(stat.S_ISDIR(pinned.st_mode) and (pinned.st_dev,pinned.st_ino)==(info.st_dev,info.st_ino),'primary root descriptor identity differs')
            streams=[phase.kernel.raw._open_stream(stack,fd,b,'arena original') for b in [*raw_bindings,binding]]
            epochs=[phase._stamp(s.file) for s in streams];directories=publication.lifecycle._directories(stack,fd,streams)
            ids={e[:2] for e in epochs};need(len(ids)==5,'five original artifact identities must be distinct')
            reserved=ids|{e[:2] for e in owner._originals.values()}|{e[:2] for e in pair._identities}
            outputs=[phase._stamp(c) for c in candidates]
            need(len({e[:2] for e in outputs})==2 and not any(e[:2] in reserved for e in outputs),'output aliases an original/source/other output')
            for c,e in zip(candidates,outputs,strict=True):need(stat.S_ISREG(e[2]) and e[3]==os.geteuid() and e[4]==1 and e[5]==0 and not e[2]&0o022 and c.tell()==0,'fresh private empty candidate required')
            source=streams[-1];offset=0
            while offset<n:
                before(deadline_ns);count=min(8192,n-offset);data=source.read(count*8)
                need(len(data)==count*8,'short original node file')
                for i,(value,) in enumerate(struct.iter_unpack('<Q',data)):exact(value,replay._nodes[offset+i],'original deterministic node word')
                offset+=count
            source.finish();exact(binding['sha256'],replay._meta['original_node_sha256'],'complete original node bytes hash')
            report=publication.validate_capture(root,declaration=verified,population=population,owner=owner,pair=pair,execution_ordinal=ordinal,
                native_before=pre,native_final=final,phase_bounds=bounds,phase_publications=pubs,phase_capacities=caps,capacity_policy=capacity_policy,
                initial_consumer_state=initial_consumer_state,record_order=replay._order,payloads=replay._payload,
                maximum_record_count=replay._meta['geometry']['capacity'],maximum_schedule_payload_bytes=maximum_schedule_payload_bytes,
                candidates=candidates,deadline_ns=deadline_ns,primary_root_fd=fd,raw_backend=raw_backend)
            joined=[phase._stamp(c) for c in candidates]
            result=dict(schema_version=SCHEMA,execution_ordinal=ordinal,run_id=capture['run_id'],shared_context_ordinal=capture['shared_context_ordinal'],
                declaration_sha256=replay._meta['declaration_sha256'],replay_binding_sha256=phase.tail._sha(replay._meta),
                arena_publication_sha256=phase.tail._sha(arena),shared_publication_projection_sha256=phase.tail._sha(shared),
                declared_shared_regions_sha256=phase.tail._sha(regions),original_node_artifact=node,
                packed_peak_payload_bytes=replay._meta['packed_peak_payload_bytes'],logical_record_bytes_hashed=replay._meta['logical_record_bytes_hashed'],
                geometry_scope='CALLER_AUTHENTICATES_PROSPECTIVE_CONTEXT_GEOMETRY',deterministic_arena_replayed=True,
                original_node_order_bytes_verified=True,native_node_pattern_reconciled=True,declared_shared_address_bounds_checked=True,
                publication_report=report,measurement_estimability_gate=report['measurement_estimability_gate'],**{k:False for k in FALSE_FLAGS})
            phase.tail._preencode('candidate',result,deadline_ns);need(next(_validator().iter_errors(result),None) is None,'arena output schema differs')
            replay.check(deadline_ns);pair._check();population._check(deadline_ns)
            for i,c in enumerate(candidates):phase._verified_candidate_epoch(c,report['lifecycle_report']['phase_reports'][i]['reconciliation'],joined[i],deadline_ns,raw_backend=raw_backend)
            need([phase._stamp(c) for c in candidates]==joined,'joined candidate changed through arena validation')
            publication.lifecycle._originals_unchanged(root,fd,directories,streams,epochs,deadline_ns)
            need([phase._stamp(c) for c in candidates]==joined and [phase._stamp(s.file) for s in streams]==epochs,'original/output epoch changed through final verification')
            before(deadline_ns);return result
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError,IndexError) as error:raise Error(str(error)) from error
