"""Bounded source candidate encoding using the unchanged accepted generator.

No namespace, source-author, readiness or experiment authority is created. The
caller owns the private candidate, finite budget and later durable publication.
Partial candidates remain on every failure, with no clipping, redraw or retry.
"""
from dataclasses import dataclass
import decimal
import hashlib
import os
import stat
import struct
import time

import generate_schedule as generator


class Error(ValueError):pass


def need(value,message):
    if not value:raise Error('streamed schedule: '+message)


def stamp(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)


@dataclass(frozen=True)
class StreamedSchedule:
    offered_count:int
    artifact_size_bytes:int
    artifact_sha256:str
    decoded_deadlines_sha256:str
    envelope_bytes:bytes
    derivation_record_bytes:bytes
    schedule_sha256:str
    derivation_record_sha256:str
    candidate_epoch:tuple


def generate(spec,candidate,*,maximum_count,deadline_ns):
    """Return metadata only after the terminal draw and a full byte readback."""
    last=0
    def before():
        nonlocal last
        now=time.monotonic_ns();need(last<=now<deadline_ns,'fixed clock/deadline exceeded');last=now
    try:
        need(type(spec) is generator.ScheduleSpec,'exact accepted schedule specification required')
        need(type(maximum_count) is int and 0<=maximum_count<=generator.UINT64_MAX//8,'explicit uint64 byte/count ceiling required')
        need(type(deadline_ns) is int and deadline_ns>0,'finite original deadline required');before()
        generator._require_python_runtime();generator.validate_spec(spec)
        need(candidate.readable() and candidate.writable() and candidate.seekable(),'read/write seekable candidate required')
        original=stamp(os.fstat(candidate.fileno()))
        need(stat.S_ISREG(original[2]) and original[3]==os.geteuid() and original[4]==1 and original[5]==0
             and not original[2]&0o022 and candidate.tell()==0,'fresh private owned singly-linked candidate required')
        key=generator._derive_key(spec.master_seed,spec.namespace_id);end=spec.origin_ticks+spec.horizon_ticks
        total=decimal.Decimal(0);count=0;buffer=bytearray();digest=hashlib.sha256()
        def write(raw):
            before();need(candidate.write(raw)==len(raw),'short source candidate write');digest.update(raw)
        with decimal.localcontext(generator._decimal_context(decimal)) as active:
            while True:
                if count%256==0:before()
                draw=generator._philox_draw(key,count)
                need(type(draw) is int and 0<=draw<=generator.UINT64_MAX,'accepted uint64 RNG draw required')
                advanced=generator._advance_cumulative(active,decimal,total,draw,spec.numerator_events,spec.denominator_ticks)
                need(advanced.is_finite() and advanced>total,'accepted Decimal80 generator made no progress');total=advanced
                offset=int(total.to_integral_value(rounding=decimal.ROUND_FLOOR,context=active))
                need(0<=offset<=generator.UINT64_MAX-spec.origin_ticks,'absolute deadline exceeds uint64')
                deadline=spec.origin_ticks+offset
                if deadline>=end:break
                need(count<maximum_count,'source count ceiling exceeded; no clipping or retry')
                buffer.extend(struct.pack('>Q',deadline));count+=1
                need(count<=generator.UINT64_MAX,'draw ordinal exhausted')
                if len(buffer)==65536:write(buffer);buffer.clear()
        if buffer:write(buffer)
        before();candidate.flush();os.fsync(candidate.fileno());finished=stamp(os.fstat(candidate.fileno()))
        need(finished[:5]==original[:5] and finished[5]==8*count,'source candidate identity/extent changed')
        # The decoded hash includes count before the deadline sequence, so use a
        # bounded second pass, also verifying the complete actual candidate.
        decoded=hashlib.sha256()
        def field(value):decoded.update(struct.pack('>Q',len(value)));decoded.update(value)
        for value in (b'cpu-prefetch/decoded-deadlines-sha256/v1',generator.DERIVATION_DOMAIN_PROTOCOL_VERSION.encode(),
                generator.SCHEDULE_SUITE.encode(),generator.TIME_UNIT.encode(),*(struct.pack('>Q',v) for v in
                (spec.origin_ticks,spec.horizon_ticks,spec.numerator_events,spec.denominator_ticks,count))):field(value)
        reread=hashlib.sha256();candidate.seek(0);remaining=count*8
        while remaining:
            before();data=candidate.read(min(65536,remaining));need(0<len(data)<=remaining and len(data)%8==0,'short/partial source readback')
            reread.update(data);remaining-=len(data)
            for i in range(0,len(data),8):field(data[i:i+8])
        need(not candidate.read(1) and reread.digest()==digest.digest(),'complete source candidate hash differs')
        need(stamp(os.fstat(candidate.fileno()))==finished,'source candidate changed during readback');before()
        envelope,derivation,schedule_sha,derivation_sha=generator._schedule_metadata(spec,key,count,digest.hexdigest(),decoded.hexdigest())
        need(stamp(os.fstat(candidate.fileno()))==finished,'source candidate changed during metadata encoding');before()
        return StreamedSchedule(count,count*8,digest.hexdigest(),decoded.hexdigest(),envelope,derivation,schedule_sha,derivation_sha,finished)
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError) as error:
        raise Error('streamed schedule: '+str(error)) from error
