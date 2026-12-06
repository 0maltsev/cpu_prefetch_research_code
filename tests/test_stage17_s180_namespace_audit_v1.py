"""Bounded metadata-only tests; no namespace registration or source generation."""
from dataclasses import replace
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import stage17_s180_namespace_audit_v1 as audit

ROOT=Path(__file__).resolve().parents[1]


class NamespaceTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory(prefix='s180-namespace-software-')
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.local=self.root/'repo';self.local.mkdir()
        (self.local/'AGENTS.md').write_text('software fixture')
        self.metadata=self.local/'docs/evidence';self.metadata.mkdir(parents=True)
        self.stand=self.root/'stage17-owner-evidence';self.stand.mkdir()
        self.context=self.stand/'local-authoring-software-1';self.context.mkdir()
        self.receipts=self.context/'receipts';self.receipts.mkdir()
        self.bp=json.loads((ROOT/'config/stage17/d310-s180-blueprint-v1.json').read_bytes())
        self.identities=audit.planned_identities(self.bp)
        self.plan=dict(schema_version='cpu-prefetch-stage17-formal-software-plan/1',action_id='Q16c',captures=[])
        self.plan_sha=audit.sha(self.plan)
        self.save(self.metadata/'history.json',self.plan)
        self.save(self.receipts/'history.json',self.plan)
        # Only mandatory historical-plan pins are replaced for these isolated
        # software histories. The actual S180 blueprint pin is never patched.
        patch=mock.patch.object(audit,'REQUIRED_PLANS',(self.plan_sha,));patch.start();self.addCleanup(patch.stop)

    @staticmethod
    def save(path,value):path.write_bytes(audit.public.canonical(value))

    def run_audit(self,mode='local',**kw):
        return audit.audit(mode,self.local if mode=='local' else self.stand,self.bp,**kw)

    def matcher(self):return audit.Matcher(self.bp,audit.public.Limits())

    def test_exact_registry_covers_all_shared_streams_and360_distinct_phase_runs(self):
        d=self.identities
        self.assertEqual(len(d['sources']),36)
        groups=d['namespaces']
        self.assertEqual([len(groups[k]) for k in ('arena','node_order','schedule','ordering')],[6,6,36,3])
        self.assertEqual(len({n for values in groups.values() for n in values}),51)
        self.assertEqual(len({r[k] for r in d['runs'] for k in ('measurement_run_id','warmup_run_id')}),360)
        self.assertEqual(len({r[k] for r in d['sources'] for k in ('artifact_id','envelope_artifact_id','derivation_artifact_id')}),108)
        self.assertEqual({r['seed_id'] for r in d['sources']},{d['master_seed']['seed_id']})
        self.assertEqual(d['master_seed']['seed_hex'],self.bp['master_seed_hex'])
        for key in ('registration_performed','source_generation_performed','execution_authority','phase18_authority'):
            self.assertIs(d[key],False)

    def test_retained_plan_pins_match_the_existing_empty_reservation_boundary(self):
        from dataclasses import asdict
        import stage17_s180_restart_reservation_v1 as retired
        self.assertEqual(audit.RETAINED_PLAN_SHA,retired.OLD_FAMILY)
        self.assertEqual(audit.RETAINED_RECORD,asdict(retired.OLD_RECORD))
        self.assertEqual(audit.RETAINED_EXTENSION,asdict(retired.OLD_EXTENSION))
        self.assertEqual(audit.RETAINED_RESERVATION,asdict(retired.OLD_RESERVATION))

    def test_changed_blueprint_or_seed_cannot_select_different_audit_targets(self):
        for mutate in (lambda b:b.update(master_seed_hex='0'*64),
            lambda b:b['captures'][0].update(measurement_ns=1),lambda b:b.update(blueprint_id='different')):
            b=copy.deepcopy(self.bp);mutate(b)
            with self.assertRaisesRegex(ValueError,'exact frozen'):audit.planned_identities(b)

    def test_embedded_namespaces_run_ids_seed_ids_and_escaped_keys_are_collisions(self):
        tokens=[self.identities['namespace_root'],self.identities['runs'][0]['warmup_run_id'],
            self.identities['master_seed']['seed_id'],self.identities['sources'][0]['derivation_record_id']]
        for token in tokens:
            escaped=''.join('\\u%04x'%ord(c) for c in token)
            for raw in (json.dumps({'text':'prefix '+token+' suffix'}).encode(),
                ('{"'+escaped+'":true}').encode(),json.dumps({'nested':'{"value":"'+escaped+'"}'}).encode()):
                with self.subTest(token=token):self.assertTrue(self.matcher().inspect(raw)[0])

    def test_numeric_master_seed_in_all_supported_representations_is_a_collision(self):
        seed=self.bp['master_seed_hex'];number=int(seed,16)
        for value in (number,str(number),seed.upper(),'0x'+seed.upper(),{'nested':[number]}):
            found,_=self.matcher().inspect(json.dumps(dict(value=value)).encode())
            self.assertIn('numeric_seed:'+seed,found)
        self.assertFalse(self.matcher().inspect(b'{"boolean":true,"unrelated":1234}')[0])

    def test_local_and_all_stand_contexts_are_scanned_without_caller_exclusions(self):
        self.assertEqual(self.run_audit()['status'],'PASS_SCOPED_HISTORY_AUDIT')
        second=self.stand/'local-authoring-software-2';second.mkdir();(second/'actions').mkdir()
        self.save(second/'actions/consumed.json',dict(namespace=self.identities['namespace_root'],unused=True))
        result=self.run_audit('stand')
        self.assertEqual(result['status'],'FAIL');self.assertEqual(len(result['matches']),1)
        self.assertEqual(result['own_prospective_exclusions'],[])
        with self.assertRaises(TypeError):audit.audit('stand',self.stand,self.bp,exclusions=[str(second)])

    def test_jsonl_and_nested_preparation_history_are_included(self):
        prep=self.context/'q16c-configuration-software';prep.mkdir()
        (prep/'history.jsonl').write_text(json.dumps({'ok':True})+'\n'+json.dumps({'seed':self.bp['master_seed_hex']})+'\n')
        self.assertEqual(self.run_audit('stand')['status'],'FAIL')
        local=self.local/'build/stage17-q16c-software';local.mkdir(parents=True)
        self.save(local/'history.json',dict(namespace=self.identities['namespace_root']))
        self.assertEqual(self.run_audit()['status'],'FAIL')

    def test_raw_payload_trees_are_never_entered_or_read(self):
        for parent in (self.metadata,self.receipts):
            raw=parent/'raw';raw.mkdir();self.save(raw/'observations.json',dict(namespace=self.identities['namespace_root']))
        original=audit.public.read_metadata;paths=[]
        def read(path,maximum):paths.append(path);return original(path,maximum)
        with mock.patch.object(audit.public,'read_metadata',side_effect=read):
            for mode in ('local','stand'):
                result=self.run_audit(mode)
                self.assertEqual(result['status'],'PASS_SCOPED_HISTORY_AUDIT')
                self.assertTrue(any(e['reason']=='RAW_PAYLOAD_TREE_NOT_ENTERED' for e in result['excluded']))
        self.assertFalse(any('raw' in p.parts for p in paths))

    def test_every_observed_archive_family_requires_its_full_original_plan(self):
        other=dict(schema_version='cpu-prefetch-stage17-formal-software-plan/2',action_id='Q16a',captures=[])
        sha=audit.sha(other)
        self.save(self.metadata/'family.json',dict(schema_version=audit.LEDGER_SCHEMA,kind='FAMILY',payload=dict(family_id=sha)))
        result=self.run_audit();self.assertEqual(result['status'],'FAIL')
        self.assertIn(sha,result['required_history_plan_sha256'])
        self.save(self.metadata/'other-plan.json',other)
        self.assertEqual(self.run_audit()['status'],'PASS_SCOPED_HISTORY_AUDIT')

    def test_missing_required_history_malformed_json_and_symlinks_fail_closed(self):
        history=self.metadata/'history.json';raw=history.read_bytes();history.unlink()
        self.save(self.metadata/'not-a-plan.json',{'ok':True})
        self.assertEqual(self.run_audit()['status'],'FAIL');history.write_bytes(raw)
        bad=self.metadata/'bad.json';bad.write_bytes(b'{"duplicate":1,"duplicate":2}')
        self.assertEqual(self.run_audit()['status'],'FAIL');bad.unlink()
        bad.symlink_to(history)
        self.assertEqual(self.run_audit()['status'],'FAIL')

    def test_file_byte_node_depth_and_deadline_limits_are_hard_stops(self):
        self.save(self.metadata/'other.json',{'ok':True})
        for limits in (replace(audit.public.Limits(),max_files=1),replace(audit.public.Limits(),max_total_bytes=1),
            replace(audit.public.Limits(),max_json_nodes=1),replace(audit.public.Limits(),max_depth=0),
            replace(audit.public.Limits(),wall_seconds=0)):
            with self.subTest(limits=limits):self.assertEqual(self.run_audit(limits=limits)['status'],'FAIL')
        matcher=self.matcher();matcher.deadline=0
        with self.assertRaisesRegex(ValueError,'deadline'):matcher.inspect(b'{"ok":true}')

    def test_context_and_root_bounds_cannot_be_bypassed(self):
        with self.assertRaises(ValueError):self.run_audit('stand',limits=replace(audit.public.Limits(),max_contexts=0))
        extra=self.local/'build/stage17-q16c-history';extra.mkdir(parents=True)
        with self.assertRaises(ValueError):self.run_audit(limits=replace(audit.public.Limits(),max_roots=1))

    def test_changed_metadata_or_inventory_during_audit_is_rejected(self):
        original=audit.public.read_metadata
        for kind in ('file','directory'):
            extra=self.metadata/'new-file.json';extra.unlink(missing_ok=True)
            self.save(self.metadata/'history.json',self.plan)
            def read(path,maximum):
                raw=original(path,maximum)
                if path.name=='history.json':
                    if kind=='file':path.write_bytes(raw+b' ')
                    else:self.save(extra,{'ok':True})
                return raw
            with mock.patch.object(audit.public,'read_metadata',side_effect=read):
                with self.subTest(kind=kind):self.assertEqual(self.run_audit()['status'],'FAIL')

    def test_malformed_family_and_unknown_mode_cannot_report_success(self):
        self.save(self.metadata/'bad-family.json',dict(schema_version=audit.LEDGER_SCHEMA,kind='FAMILY',payload={}))
        self.assertEqual(self.run_audit()['status'],'FAIL')
        with self.assertRaises(ValueError):audit.audit('unrecognized',self.local,self.bp)

    def test_only_exact_legacy_stdout_wrapper_is_fully_inspected(self):
        path=self.metadata/'legacy-diagnostic.json'
        raw=(ROOT/'docs/evidence/stage17/PILOT-D325-NAMESPACES-20261122-01/legacy-prequalification-stdout.txt').read_bytes()
        path.write_bytes(raw)
        report=self.run_audit()
        self.assertEqual(report['status'],'PASS_SCOPED_HISTORY_AUDIT')
        self.assertEqual(report['accepted_legacy_stdout_wrappers'],[dict(path=str(path),sha256=audit.LEGACY_STDOUT_SHA256,
            format='EXACT-Q16C-PREQUALIFICATION-JSON-PLUS-SCRATCH-COUNT-v1',full_original_bytes_inspected=True)])
        for changed in (raw.replace(b'scratch_roots 10',b'scratch_roots 11'),
            raw+self.identities['namespace_root'].encode(),raw.replace(b'262144647168',b'262144647169')):
            path.write_bytes(changed)
            self.assertEqual(self.run_audit()['status'],'FAIL')


class RetainedPlanTests(unittest.TestCase):
    def setUp(self):
        self.f=NamespaceTests();self.f.setUp();self.addCleanup(self.f.doCleanups)
        self.plan=dict(schema_version='cpu-prefetch-stage17-s180-session-plan/1',blueprint=self.f.bp,
            captures=[dict(run_id=r['run_id']) for r in self.f.bp['captures']])
        self.family=audit.sha(self.plan)
        self.program=self.f.stand/'local-authoring-cpuprefetchv5-23/formal-archive-program-1'
        self.working=self.program/'working'/self.family;self.working.mkdir(parents=True)
        (self.program/'metadata').mkdir();(self.program/'ledger').mkdir()
        self.f.save(self.program/'scope.json',dict(software_fixture_only=True))
        self.path=self.f.stand/'local-authoring-cpuprefetchv5-32/s180-d369-1/source-author/plan.json'
        self.path.parent.mkdir(parents=True);self.f.save(self.path,self.plan)
        self.extension=dict(schema_version='cpu-prefetch-stage17-s180-storage-extension/2',family_id=self.family)
        ext=self.write('metadata/extension.json',self.extension)
        st=self.working.stat();payload=dict(family_id=self.family,device=st.st_dev,inode=st.st_ino,storage_extension=ext)
        self.record=dict(schema_version=audit.LEDGER_SCHEMA,kind='FAMILY',artifact_id=None,sequence=0,payload=payload)
        rec=self.write('ledger/0000000000000000.json',self.record)
        self.reservation=dict(family_id=self.family,family_record=rec,storage_extension=ext,admission_bound=False,
            evidence_root_binding=dict(absolute_path=str(self.working),device=st.st_dev,inode=st.st_ino))
        res=self.write('metadata/reservation.json',self.reservation)
        changes={'RETAINED_PLAN_SHA':self.family,'RETAINED_PLAN_SIZE':self.path.stat().st_size,
            'RETAINED_RECORD':rec,'RETAINED_EXTENSION':ext,'RETAINED_RESERVATION':res,
            'RETAINED_OWNER':os.getuid()}
        for key,value in changes.items():
            patch=mock.patch.object(audit,key,value,create=True);patch.start();self.addCleanup(patch.stop)

    def write(self,name,value):
        path=self.program/name;self.f.save(path,value)
        return dict(file_name=path.name,size_bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())

    def run_audit(self,**changes):return self.f.run_audit('stand',**changes)

    def test_exact_approved_empty_reservation_has_recognized_original_plan(self):
        before={p:p.read_bytes() for p in self.program.rglob('*') if p.is_file()}
        report=self.run_audit()
        self.assertEqual(report['status'],'PASS_SCOPED_HISTORY_AUDIT',report['errors'])
        self.assertEqual(report['schema_version'],audit.STAND_AUDIT_SCHEMA)
        self.assertEqual(report['matches'],[]);self.assertIn(self.family,report['historical_plan_sha256'])
        review=report['retained_s180_history_review']
        self.assertTrue(review['old_directory_empty']);self.assertFalse(review['global_unused_claim'])
        self.assertTrue(review['original_identity_matches']);self.assertFalse(review['execution_authority'])
        self.assertIn(str(self.path),{r['path'] for r in report['checked_inventory']})
        self.assertEqual(before,{p:p.read_bytes() for p in before})

    def test_changed_or_missing_original_plan_still_fails(self):
        raw=self.path.read_bytes();self.path.write_bytes(raw+b' ')
        self.assertEqual(self.run_audit()['status'],'FAIL')
        self.path.unlink();self.assertEqual(self.run_audit()['status'],'FAIL')

    def test_old_capture_or_admission_cannot_be_reviewed_as_empty(self):
        p=self.working/'old-attempt.json';p.write_bytes(b'{"do_not_read_raw":true}')
        self.assertEqual(self.run_audit()['status'],'FAIL');p.unlink()
        p=self.program/'metadata'/('s180-admission-'+self.family+'.json');p.write_bytes(b'{}')
        self.assertEqual(self.run_audit()['status'],'FAIL')

    def test_other_namespace_collision_is_not_cleared_by_approved_history(self):
        self.f.save(self.f.receipts/'collision.json',dict(seed=self.f.bp['master_seed_hex']))
        report=self.run_audit();self.assertEqual(report['status'],'FAIL');self.assertEqual(len(report['matches']),1)

    def test_other_registered_family_or_later_ledger_activity_is_not_ignored(self):
        self.f.save(self.program/'ledger/0000000000000001.json',dict(schema_version=audit.LEDGER_SCHEMA,
            kind='FAMILY',payload=dict(family_id='f'*64)))
        report=self.run_audit();self.assertEqual(report['status'],'FAIL')
        self.assertTrue(any('f'*64 in e.get('missing',[]) for e in report['errors']))

    def test_changed_old_reservation_and_duplicate_plan_are_not_whitelisted(self):
        p=self.program/'metadata/reservation.json';raw=p.read_bytes();p.write_bytes(raw+b' ')
        self.assertEqual(self.run_audit()['status'],'FAIL');p.write_bytes(raw)
        self.f.save(self.f.receipts/'duplicate-plan.json',self.plan)
        report=self.run_audit();self.assertEqual(report['status'],'FAIL');self.assertTrue(report['matches'])

    def test_supplemental_original_respects_metadata_limits(self):
        ordinary=self.run_audit();limit=ordinary['checked_bytes']-1
        report=self.run_audit(limits=replace(audit.public.Limits(),max_total_bytes=limit))
        self.assertEqual(report['status'],'FAIL')

    def test_missing_approval_or_changed_empty_directory_during_review_fails(self):
        with mock.patch.object(audit,'RETAINED_APPROVAL_SHA','0'*64):
            self.assertEqual(self.run_audit()['status'],'FAIL')
        original=audit.public.read_metadata
        def read(path,maximum):
            raw=original(path,maximum)
            if path==self.path:(self.working/'late').write_bytes(b'RETAIN')
            return raw
        with mock.patch.object(audit.public,'read_metadata',side_effect=read):
            report=self.run_audit()
        self.assertEqual(report['status'],'FAIL');self.assertTrue(report['errors'])


class TwoRetainedPlanTests(RetainedPlanTests):
    def setUp(self):
        super().setUp()
        plan=dict(self.plan,software_monitor='second retained empty reservation')
        self.second=audit.sha(plan);directory=self.program/'working'/self.second;directory.mkdir()
        self.second_path=self.f.stand/audit.SECOND_PLAN;self.second_path.parent.mkdir(parents=True);self.f.save(self.second_path,plan)
        ext=self.write('metadata/second-extension.json',dict(schema_version='cpu-prefetch-stage17-s180-storage-extension/2',family_id=self.second))
        st=directory.stat();record=dict(schema_version=audit.LEDGER_SCHEMA,kind='FAMILY',artifact_id=None,sequence=1,
            previous_sha256=audit.RETAINED_RECORD['sha256'],payload=dict(family_id=self.second,device=st.st_dev,inode=st.st_ino,storage_extension=ext))
        rec=self.write('ledger/0000000000000001.json',record)
        res=self.write('metadata/second-reservation.json',dict(family_id=self.second,family_record=rec,storage_extension=ext,admission_bound=False,
            evidence_root_binding=dict(absolute_path=str(directory),device=st.st_dev,inode=st.st_ino)))
        for key,value in dict(SECOND_PLAN_SHA=self.second,SECOND_PLAN_SIZE=self.second_path.stat().st_size,
                SECOND_RECORD=rec,SECOND_EXTENSION=ext,SECOND_RESERVATION=res).items():
            patch=mock.patch.object(audit,key,value);patch.start();self.addCleanup(patch.stop)

    def test_both_exact_originals_are_reviewed_and_preserved(self):
        before={p:p.read_bytes() for p in self.program.rglob('*') if p.is_file()}
        result=self.run_audit();self.assertEqual(result['status'],'PASS_SCOPED_HISTORY_AUDIT',result['errors'])
        self.assertEqual(len(result['retained_s180_history_reviews']),2)
        self.assertTrue({self.family,self.second}<=set(result['historical_plan_sha256']))
        self.assertEqual(before,{p:p.read_bytes() for p in before})

    def test_second_plan_receipt_or_used_data_stays_blocking(self):
        for path in (self.second_path,self.program/'metadata/second-reservation.json'):
            raw=path.read_bytes();path.write_bytes(raw+b' ')
            self.assertEqual(self.run_audit()['status'],'FAIL');path.write_bytes(raw)
        directory=self.program/'working'/self.second;p=directory/'old-data';p.write_bytes(b'SOFTWARE')
        self.assertEqual(self.run_audit()['status'],'FAIL');p.unlink()
        (self.program/'metadata'/('s180-admission-'+self.second+'.json')).write_bytes(b'{}')
        self.assertEqual(self.run_audit()['status'],'FAIL')

    def test_even_a_rebound_wrong_chain_is_not_a_valid_second_original(self):
        p=self.program/'ledger/0000000000000001.json';record=json.loads(p.read_bytes());record['previous_sha256']='f'*64
        self.f.save(p,record)
        changed=dict(audit.SECOND_RECORD,size_bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        with mock.patch.object(audit,'SECOND_RECORD',changed):self.assertEqual(self.run_audit()['status'],'FAIL')


class ThreeRetainedPlanTests(TwoRetainedPlanTests):
    def setUp(self):
        super().setUp()
        plan=dict(self.plan,software_monitor='third preserved empty reservation');self.third=audit.sha(plan)
        directory=self.program/'working'/self.third;directory.mkdir()
        self.third_path=self.f.stand/audit.THIRD_PLAN;self.third_path.parent.mkdir(parents=True);self.f.save(self.third_path,plan)
        ext=self.write('metadata/third-extension.json',dict(schema_version='cpu-prefetch-stage17-s180-storage-extension/2',family_id=self.third))
        st=directory.stat();rec=self.write('ledger/0000000000000002.json',dict(schema_version=audit.LEDGER_SCHEMA,kind='FAMILY',artifact_id=None,sequence=2,
            previous_sha256=audit.SECOND_RECORD['sha256'],payload=dict(family_id=self.third,device=st.st_dev,inode=st.st_ino,storage_extension=ext)))
        res=self.write('metadata/third-reservation.json',dict(family_id=self.third,family_record=rec,storage_extension=ext,admission_bound=False,
            evidence_root_binding=dict(absolute_path=str(directory),device=st.st_dev,inode=st.st_ino)))
        for key,value in dict(THIRD_PLAN_SHA=self.third,THIRD_PLAN_SIZE=self.third_path.stat().st_size,
                THIRD_RECORD=rec,THIRD_EXTENSION=ext,THIRD_RESERVATION=res).items():
            patch=mock.patch.object(audit,key,value);patch.start();self.addCleanup(patch.stop)

    def test_both_exact_originals_are_reviewed_and_preserved(self):
        result=self.run_audit();self.assertEqual(result['status'],'PASS_SCOPED_HISTORY_AUDIT',result['errors'])
        self.assertEqual(len(result['retained_s180_history_reviews']),3)
        self.assertTrue({self.family,self.second,self.third}<=set(result['historical_plan_sha256']))

    def test_third_original_data_receipts_and_admission_are_never_ignored(self):
        for p in (self.third_path,self.program/'metadata/third-reservation.json'):
            raw=p.read_bytes();p.write_bytes(raw+b' ');self.assertEqual(self.run_audit()['status'],'FAIL');p.write_bytes(raw)
        p=self.program/'working'/self.third/'old-data';p.write_bytes(b'SOFTWARE')
        self.assertEqual(self.run_audit()['status'],'FAIL');p.unlink()
        (self.program/'metadata'/('s180-admission-'+self.third+'.json')).write_bytes(b'{}')
        self.assertEqual(self.run_audit()['status'],'FAIL')


class FourRetainedPlanTests(ThreeRetainedPlanTests):
    def setUp(self):
        super().setUp()
        plan=dict(self.plan,software_monitor='fourth preserved empty reservation');self.fourth=audit.sha(plan)
        directory=self.program/'working'/self.fourth;directory.mkdir()
        self.fourth_path=self.f.stand/audit.FOURTH_PLAN;self.fourth_path.parent.mkdir(parents=True);self.f.save(self.fourth_path,plan)
        ext=self.write('metadata/fourth-extension.json',dict(schema_version='cpu-prefetch-stage17-s180-storage-extension/2',family_id=self.fourth))
        st=directory.stat();rec=self.write('ledger/0000000000000003.json',dict(schema_version=audit.LEDGER_SCHEMA,kind='FAMILY',artifact_id=None,sequence=3,
            previous_sha256=audit.THIRD_RECORD['sha256'],payload=dict(family_id=self.fourth,device=st.st_dev,inode=st.st_ino,storage_extension=ext)))
        res=self.write('metadata/fourth-reservation.json',dict(family_id=self.fourth,family_record=rec,storage_extension=ext,admission_bound=False,
            evidence_root_binding=dict(absolute_path=str(directory),device=st.st_dev,inode=st.st_ino)))
        for key,value in dict(FOURTH_PLAN_SHA=self.fourth,FOURTH_PLAN_SIZE=self.fourth_path.stat().st_size,
                FOURTH_RECORD=rec,FOURTH_EXTENSION=ext,FOURTH_RESERVATION=res).items():
            patch=mock.patch.object(audit,key,value);patch.start();self.addCleanup(patch.stop)

    def test_both_exact_originals_are_reviewed_and_preserved(self):
        result=self.run_audit();self.assertEqual(result['status'],'PASS_SCOPED_HISTORY_AUDIT',result['errors'])
        self.assertEqual(len(result['retained_s180_history_reviews']),4)
        self.assertTrue({self.family,self.second,self.third,self.fourth}<=set(result['historical_plan_sha256']))

    def test_fourth_original_data_receipts_and_admission_are_never_ignored(self):
        for p in (self.fourth_path,self.program/'metadata/fourth-reservation.json'):
            raw=p.read_bytes();p.write_bytes(raw+b' ');self.assertEqual(self.run_audit()['status'],'FAIL');p.write_bytes(raw)
        p=self.program/'working'/self.fourth/'old-data';p.write_bytes(b'SOFTWARE')
        self.assertEqual(self.run_audit()['status'],'FAIL');p.unlink()
        (self.program/'metadata'/('s180-admission-'+self.fourth+'.json')).write_bytes(b'{}')
        self.assertEqual(self.run_audit()['status'],'FAIL')


class FiveRetainedPlanTests(FourRetainedPlanTests):
    def setUp(self):
        super().setUp()
        plan=dict(self.plan,software_monitor='fifth preserved empty reservation');self.fifth=audit.sha(plan)
        directory=self.program/'working'/self.fifth;directory.mkdir()
        self.fifth_path=self.f.stand/audit.FIFTH_PLAN;self.fifth_path.parent.mkdir(parents=True);self.f.save(self.fifth_path,plan)
        ext=self.write('metadata/fifth-extension.json',dict(schema_version='cpu-prefetch-stage17-s180-storage-extension/2',family_id=self.fifth))
        st=directory.stat();rec=self.write('ledger/0000000000000004.json',dict(schema_version=audit.LEDGER_SCHEMA,kind='FAMILY',artifact_id=None,sequence=4,
            previous_sha256=audit.FOURTH_RECORD['sha256'],payload=dict(family_id=self.fifth,device=st.st_dev,inode=st.st_ino,storage_extension=ext)))
        res=self.write('metadata/fifth-reservation.json',dict(family_id=self.fifth,family_record=rec,storage_extension=ext,admission_bound=False,
            evidence_root_binding=dict(absolute_path=str(directory),device=st.st_dev,inode=st.st_ino)))
        admission=self.write('metadata/s180-admission-'+self.fifth+'.json',dict(family_id=self.fifth,
            ext009_resolution_sha256='4'*64,reservation=res,execution_authority=False))
        for name,value in dict(FIFTH_ADMISSION=admission,FIFTH_EXT009_SHA='4'*64).items():
            patch=mock.patch.object(audit,name,value);patch.start();self.addCleanup(patch.stop)
        for key,value in dict(FIFTH_PLAN_SHA=self.fifth,FIFTH_PLAN_SIZE=self.fifth_path.stat().st_size,
                FIFTH_RECORD=rec,FIFTH_EXTENSION=ext,FIFTH_RESERVATION=res).items():
            patch=mock.patch.object(audit,key,value);patch.start();self.addCleanup(patch.stop)

    def test_both_exact_originals_are_reviewed_and_preserved(self):
        result=self.run_audit();self.assertEqual(result['status'],'PASS_SCOPED_HISTORY_AUDIT',result['errors'])
        self.assertEqual(len(result['retained_s180_history_reviews']),5)
        self.assertTrue({self.family,self.second,self.third,self.fourth,self.fifth}<=set(result['historical_plan_sha256']))

    def test_fifth_original_data_receipts_and_admission_are_never_ignored(self):
        for p in (self.fifth_path,self.program/'metadata/fifth-reservation.json'):
            raw=p.read_bytes();p.write_bytes(raw+b' ');self.assertEqual(self.run_audit()['status'],'FAIL');p.write_bytes(raw)
        p=self.program/'working'/self.fifth/'old-data';p.write_bytes(b'SOFTWARE')
        self.assertEqual(self.run_audit()['status'],'FAIL');p.unlink()
        (self.program/'metadata'/('s180-admission-'+self.fifth+'.json')).write_bytes(b'{}')
        self.assertEqual(self.run_audit()['status'],'FAIL')
    def test_bound_fifth_native_attempt_marker_blocks_history_reuse(self):
        from stage17_s180_parent_v1 import _attempt_name
        p=self.program/'metadata'/_attempt_name(self.fifth);p.write_bytes(b'RETAINED')
        self.assertEqual(self.run_audit()['status'],'FAIL')
        self.assertEqual(p.read_bytes(),b'RETAINED')



if __name__=='__main__':unittest.main()
