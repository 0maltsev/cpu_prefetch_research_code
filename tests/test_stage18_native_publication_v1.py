"""Cross-language checks of a test-linked native publisher; no native dispatch/MSRs."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage17_formal_service_capture_validation_v1 as native
import stage17_raw_stream_decoder_v1 as codec
import stage17_s180_capture_validation_v1 as replay
import stage17_s180_raw_join_v1 as kernel
import stage18_join_reconstruction_v1 as join


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--native',type=Path,required=True);args=parser.parse_args()
    image=args.native.resolve(strict=True);fixture=json.loads((ROOT/'tests/fixtures/stage18-native-publication-v1.json').read_bytes())
    deadline=time.monotonic_ns()+60*10**9
    with tempfile.TemporaryDirectory(prefix='stage18-d426-software-publication-') as temp:
        target=Path(temp)/'original';env=os.environ.copy();env['CPU_PREFETCH_STAGE18_SOFTWARE_PUBLICATION_DIR']=str(target)
        result=subprocess.run([str(image),'--gtest_filter=Stage18Publication.OriginalSnapshotsAndHeadersUseDistinctStage18Bindings'],env=env,capture_output=True,timeout=30)
        if result.returncode:raise ValueError('native SOFTWARE fixture failed: '+result.stderr.decode(errors='replace')[:1024]+result.stdout.decode(errors='replace')[-2048:])
        files=sorted(target.iterdir());assert len(files)==6 and all(p.is_file() and not p.is_symlink() for p in files)
        control_path=target/'s18-e0-control.json';raw=control_path.read_bytes();doc=json.loads(raw)
        assert doc['schema_version']=='cpu-prefetch-stage18-pilot-capture-control/1' and doc['method_id']=='D402-QHCB8-RETAINED-CONTROLS-v1'
        assert doc['declaration_sha256']==fixture['declaration_sha256'] and doc['prospective_capture']==fixture['captures'][0]
        assert doc['prospective_capture']['verified_geometry'] is None and doc['prospective_capture']['verified_hardware_state'] is None
        assert doc['execution_authority'] is doc['phase18_authority'] is doc['inferential_validity_established'] is False
        assert 'schedules' not in doc and doc['hardware_preparation']['attempted'] is False and doc['hardware_preparation']['observed_identity'] is None
        assert doc['native_result_before_publication_returns']['clock_origin'] is None
        row=doc['prospective_capture'];g=doc['requested_geometry'];arena,nodes,pattern=replay.ReplayCache().get(dict(row,requested_geometry=g),fixture['seed_hex'],deadline)
        hashes=arena.hashes
        assert [doc['arena'][k] for k in ('prepared_content_sha256','ordered_index_sha256','address_delta_sha256')]==list(hashes)
        assert doc['arena']['prepared_content_sha256']==doc['arena']['publication_content_sha256'] and doc['shared_data']['node_pattern']==pattern
        node_binding=doc['node_order'];node=(target/node_binding['file_name']).read_bytes()
        native._binding(node_binding,'STAGE18_NODE_ORDER','NODEORDER-U64LE-v1',len(nodes),8)
        assert node==b''.join(struct.pack('<Q',v) for v in nodes) and hashlib.sha256(node).hexdigest()==node_binding['sha256']
        phase_reports=[];names={node_binding['file_name'],control_path.name}
        for i,p in enumerate(doc['phases']):
            run=row['warmup_run_id' if i==0 else 'run_id'];bindings=native._primary_bindings(p,dict(warmup=dict(run_id=row['warmup_run_id']),measurement=dict(run_id=row['run_id'])),dict(phase_capacity=[dict(producer_primary_rows=4,consumer_primary_rows=4)]*2),i,'STAGE18')
            blobs={role:(target/b['path']).read_bytes() for role,b in bindings.items()};_,pb,cb,_=codec.row_layout(run)
            producers=[]
            for role,width,words in [('producer',pb,15),('consumer',cb,10)]:
                binding=bindings[role];body=blobs[role];names.add(binding['path']);assert len(body)==binding['size_bytes'] and hashlib.sha256(body).hexdigest()==binding['sha256']
                stream=io.BytesIO(body);rows=[codec._row(stream,width,run,words,role) for _ in range(binding['row_count'])];assert stream.read()==b''
                if role=='producer':producers=rows
            checksum=p['initial_checksum']
            for j,pwords in enumerate(producers):
                assert pwords[0]==j and pwords[1]==arena.order[j%len(arena.order)] and pwords[14]==15
                checksum=kernel.mix(checksum,pwords[1],arena.payload[pwords[1]])
            assert checksum==p['checksum'] and p['requests']==p['accepted']==p['retained_consumed_including_drain']==4 and p['full']==0
            joined=b''.join(join.reconstruct([blobs['producer']],[blobs['consumer']],run_id=run,offered_count=4,accepted_count=4,deadline_ns=deadline))
            phase_reports.append(dict(phase='WARMUP' if i==0 else 'MEASUREMENT',rows=4,joined_size_bytes=len(joined),joined_sha256=hashlib.sha256(joined).hexdigest()))
        assert names=={p.name for p in files}
        artifacts=[dict(file_name=p.name,size_bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files]
        proof=dict(schema_version='cpu-prefetch-stage18-native-publication-software-proof/1',data_kind='TEST_LINKED_NATIVE_PUBLICATION_BYTES_ONLY',
            native_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),native_image_size_bytes=image.stat().st_size,
            original_artifact_count=6,artifacts=artifacts,control_sha256=hashlib.sha256(raw).hexdigest(),control_header_and_prospective_row_verified=True,
            accepted_deterministic_arena_and_nodes_matched=True,raw_rows_and_checksums_checked=True,joined_phases=phase_reports,
            original_sources_republished=False,hardware_observed=False,native_envelope_executed=False,native_publisher_qualified=False,
            live_controller_admitted=False,whole_process_memory_qualified=False,research_measurements=0,stand_commands=0,
            operational_window_started=False,execution_authority=False,phase18_authority=False)
    print(json.dumps(proof,indent=2,sort_keys=True))


if __name__=='__main__':main()
