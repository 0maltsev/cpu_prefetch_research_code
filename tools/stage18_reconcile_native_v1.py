"""Bounded cold native raw checks with the original Python audit/IO guards.

No source authentication, collection, scientific selection or publication. All
results remain provisional until complete original hashes/epochs and joined
readback succeed. Python's independent row implementation remains unchanged.
"""
import array
from contextlib import ExitStack
import ctypes
import hashlib
import os
import stat
import threading

import stage17_s180_raw_join_v1 as original
import stage18_join_native_v1 as joined


class _Batch(ctypes.Structure):
    _fields_=[('join',joined._Batch),('schedule',ctypes.c_void_p),('schedule_count',ctypes.c_size_t),
        ('order',ctypes.c_void_p),('payloads',ctypes.c_void_p),('record_count',ctypes.c_size_t),
        *[(n,ctypes.c_uint64) for n in ('origin_ns','start','duration','drain','source_origin',
            'previous_producer','previous_consumer','previous_due','full_count','checksum')],
        ('latencies',ctypes.c_void_p),('latency_bytes',ctypes.c_size_t),('measurement',ctypes.c_uint32)]


class NativeReconciler:
    PROFILE='STAGE18-PRIMARY-SOURCE-CLOCK-CHECKSUM-NATIVE-v1'

    def __init__(self,encoded,size_bytes,sha256,*,maximum_array_bytes):
        original.require(type(maximum_array_bytes) is int and 0<maximum_array_bytes<=256*1024**3,
                         'explicit packed-copy memory bound required')
        self._image=joined.NativeJoiner(encoded,size_bytes,sha256)
        try:
            lib=self._image.library;marker=lib.cpu_prefetch_stage18_reconcile_marker_v1
            marker.argtypes=();marker.restype=ctypes.c_uint64
            original.require(marker()==0x5331385241575631,'raw native marker differs')
            layout=lib.cpu_prefetch_stage18_reconcile_abi_v1
            layout.argtypes=(ctypes.c_size_t,);layout.restype=ctypes.c_size_t
            expected=[ctypes.sizeof(_Batch)]+[getattr(_Batch,n).offset for n,_ in _Batch._fields_]
            original.require(all(layout(i)==n for i,n in enumerate(expected)),'raw native ABI differs')
            fn=lib.cpu_prefetch_stage18_reconcile_v1;fn.argtypes=(ctypes.POINTER(_Batch),);fn.restype=ctypes.c_int
        except BaseException:
            import _ctypes
            _ctypes.dlclose(self._image.library._handle);os.close(self._image.descriptor);raise
        self._run=fn;self.image_sha256=self._image.image_sha256;self.maximum_array_bytes=maximum_array_bytes;self._candidate_guard=None

    def derive(self,root,contract,order,payloads,schedule,candidate,deadline_ns):
        try:return self._derive(root,contract,order,payloads,schedule,candidate,deadline_ns)
        except original.JoinError:raise
        except (OSError,ValueError,TypeError,KeyError,OverflowError,original.codec.DecodeError) as error:
            raise original.JoinError(str(error)) from error

    def _derive(self,root,contract,order,payloads,schedule,candidate,deadline_ns):
        """Same private-kernel contract as original._derive, with owned copies.

        The caller separately verifies the full record permutation and frozen
        source/declaration/arena provenance. Each referenced record is checked in
        bounds before payload access, even if a caller violates that precondition.
        """
        before=original.before;need=original.require;before(deadline_ns)
        need(threading.current_thread() is threading.main_thread() and threading.active_count()==1
             and len(os.listdir('/proc/self/task'))==1,'single-threaded raw reconciliation owner required')
        need(type(contract) is dict and set(contract)==set(original.FIELDS.split()),'exact generic raw contract required')
        c=dict(contract);run=c['run_id'];need(type(run) is str and 0<len(run.encode())<=512,'bounded raw run identity required')
        need(c['schema_version'] in (original.CONTRACT,'cpu-prefetch-stage18-primary-join-contract/1')
             and c['phase'] in ('WARMUP','MEASUREMENT'),'explicit raw method/phase required')
        for key in original.FIELDS.split()[3:-1]:original._uint(c[key],key)
        start=c['phase_origin_relative_picoseconds'];duration=c['duration_ticks'];end=start+duration;drain=c['drain_deadline_ticks']
        need(duration>0 and start%1000==0 and end<drain<=original.U64 and c['source_horizon_ticks']==c['source_origin_ticks']+duration<=original.U64
             and c['clock_origin_absolute_nanoseconds']+(drain+999)//1000<=original.U64,'raw original window/endpoints differ')
        for values in (order,payloads,schedule):
            need(type(values) is array.array and values.typecode=='Q' and values.itemsize==8,'packed uint64 inputs required')
        need(0<len(order)==len(payloads) and len(schedule)<=c['maximum_offered'],'raw packed extents differ')
        need(16*(len(order)+len(payloads)+len(schedule))<=self.maximum_array_bytes,'owned packed-copy peak exceeds bound')
        order,payloads,schedule=(array.array('Q',v) for v in (order,payloads,schedule));before(deadline_ns)
        _,pb,cb,jb=original.codec.row_layout(run)
        need(type(c['streams']) is dict and set(c['streams'])=={'producer','consumer'},'two original primaries required')
        bindings={role:dict(original.raw._binding(c['streams'][role],role,width)) for role,width in (('producer',pb),('consumer',cb))}
        offered=len(schedule);need(bindings['producer']['row_count']==offered and bindings['consumer']['row_count']<=offered,'complete source attempt count differs')
        need(bindings['producer']['path']!=bindings['consumer']['path'],'primary paths alias')
        need(candidate.seekable() and candidate.writable() and candidate.readable(),'read/write seekable candidate required')
        old=os.fstat(candidate.fileno())
        need(stat.S_ISREG(old.st_mode) and old.st_size==0 and old.st_nlink==1 and not old.st_mode&0o022 and candidate.tell()==0,'fresh private empty candidate required')
        prefix_bytes=jb-192;encoded=run.encode();prefix=original.struct.pack('<I',len(encoded))+encoded+bytes(prefix_bytes-4-len(encoded))
        prefix_owner=ctypes.c_char_p(prefix);out=ctypes.create_string_buffer(4096*jb);lat=ctypes.create_string_buffer(4096*8)
        batch=_Batch();batch.schedule=schedule.buffer_info()[0] if schedule else None;batch.schedule_count=offered
        batch.order=order.buffer_info()[0];batch.payloads=payloads.buffer_info()[0];batch.record_count=len(order)
        batch.origin_ns=c['clock_origin_absolute_nanoseconds'];batch.start=start;batch.duration=duration;batch.drain=drain;batch.source_origin=c['source_origin_ticks']
        batch.previous_producer=batch.previous_consumer=batch.previous_due=start;batch.full_count=0;batch.checksum=c['initial_checksum']
        batch.latencies=ctypes.addressof(lat);batch.latency_bytes=ctypes.sizeof(lat);batch.measurement=int(c['phase']=='MEASUREMENT')
        digest=hashlib.sha256();latencies=array.array('Q');accepted=0
        def blocks(stream,width):
            left=stream.binding['row_count']
            while left:
                before(deadline_ns);count=min(left,8192);data=stream.read(count*width)
                need(len(data)==count*width,'short primary block');left-=count;yield data
        with ExitStack() as stack:
            fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC);stack.callback(os.close,fd);root_old=os.fstat(fd)
            streams={role:original.raw._open_stream(stack,fd,binding,role) for role,binding in bindings.items()}
            ids={(s.before.st_dev,s.before.st_ino) for s in streams.values()}
            need(len(ids)==2 and (old.st_dev,old.st_ino) not in ids,'physical input/output alias')
            p=joined._Cursor(blocks(streams['producer'],pb),pb,offered)
            q=joined._Cursor(blocks(streams['consumer'],cb),cb,bindings['consumer']['row_count'])
            while p.ensure(deadline_ns):
                q.ensure(deadline_ns)
                batch.join=joined._Batch(p.address(),p.size(),q.address(),q.size(),ctypes.cast(prefix_owner,ctypes.c_void_p).value,
                    prefix_bytes,ctypes.addressof(out),ctypes.sizeof(out),p.consumed,q.consumed,0,0,0)
                before(deadline_ns);status=self._run(ctypes.byref(batch));before(deadline_ns)
                need(status==0,'native original source/record/clock/checksum reconciliation failed')
                j=batch.join;need(j.used_producer>0 and j.used_consumer==j.written and j.written<=4096,'native raw progress differs')
                p.advance(j.used_producer);q.advance(j.used_consumer);accepted+=j.written
                if j.written:
                    data=ctypes.string_at(out,j.written*jb);need(candidate.write(data)==len(data),'short joined candidate write');digest.update(data)
                    if batch.measurement:latencies.frombytes(ctypes.string_at(lat,j.written*8))
            need(not q.ensure(deadline_ns) and p.consumed==offered and q.consumed==accepted==bindings['consumer']['row_count'], 'unmatched original consumer observations')
            for stream in streams.values():stream.finish()
            need(batch.checksum==c['expected_checksum'],'full-drain payload checksum differs')
            current=os.stat(root,follow_symlinks=False);need((current.st_dev,current.st_ino)==(root_old.st_dev,root_old.st_ino),'original raw root replaced')
        before(deadline_ns);candidate.flush();os.fsync(candidate.fileno());finished=os.fstat(candidate.fileno())
        need((finished.st_dev,finished.st_ino)==(old.st_dev,old.st_ino) and finished.st_nlink==1 and not finished.st_mode&0o022
             and finished.st_size==accepted*jb,'candidate identity/extent differs')
        candidate.seek(0);readback=hashlib.sha256();left=finished.st_size
        while left:
            before(deadline_ns);data=candidate.read(min(1024**2,left));need(data,'short joined readback');readback.update(data);left-=len(data)
        need(not candidate.read(1) and readback.digest()==digest.digest(),'complete joined readback differs')
        final=os.fstat(candidate.fileno());need((finished.st_dev,finished.st_ino,finished.st_size,finished.st_mtime_ns,finished.st_ctime_ns)==
            (final.st_dev,final.st_ino,final.st_size,final.st_mtime_ns,final.st_ctime_ns),'candidate changed during verification');before(deadline_ns)
        audit=dict(schema_version=original.SCHEMA,join_status='PASSED',run_id=run,phase=c['phase'],physical_format=original.codec.FORMAT_ID,
            time_unit=original.raw.TIME_UNIT,endianness='LITTLE',offered_count=offered,attempted_count=offered,accepted_count=accepted,
            full_count=batch.full_count,consumed_count=accepted,zero_loss_status='PASS' if not batch.full_count else 'FAIL',payload_checksum=batch.checksum,
            producer_last_completion_ticks=batch.previous_producer,consumer_last_action_ticks=batch.previous_consumer,primary_streams=bindings,
            joined_row_count=accepted,joined_row_bytes=jb,joined_size_bytes=finished.st_size,joined_sha256=digest.hexdigest(),
            measurement_latencies_including_normal_drain=len(latencies),record_index_is_event_identity=False,successful_joined_dataset_published=False,
            raw_reconciliation_performed=True,source_provenance_verified=False,full_controls_verified=False,family_lifetime_verified=False,
            run_validity_assessed=False,effective_tail_status='NOT_EVALUATED',execution_authority=False,phase18_authority=False)
        if self._candidate_guard is not None:
            from stage18_candidate_proofs_v1 import CandidateGuard
            original.require(type(self._candidate_guard) is CandidateGuard and self._candidate_guard.backend is self,
                             'actual owned candidate proof guard required')
            self._candidate_guard.remember(candidate,audit,
                (final.st_dev,final.st_ino,final.st_mode,final.st_uid,final.st_nlink,final.st_size,final.st_mtime_ns,final.st_ctime_ns),deadline_ns)
        return audit,latencies
