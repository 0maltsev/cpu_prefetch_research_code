"""Actual SSHSIG and native carriers with explicitly synthetic platform facts.

No image, hardware, clocks, journal or stand inode is qualified by these contexts.
Ephemeral software keys are unrelated to the actual research owner credentials.
"""
import copy
from dataclasses import FrozenInstanceError
import json
from pathlib import Path
import sys
import time
import unittest

from jsonschema import Draft202012Validator

R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tools'),str(R/'tests')]
import stage18_demo_q15_authority_v1 as q15
import test_stage17_s180_q15_authority_v1 as legacy


class AuthorityTests(unittest.TestCase):
    def setUp(self):
        self.old=legacy.AuthorityTests('runTest');self.old.setUp();self.addCleanup(self.old.doCleanups)
        self.base=self.old.base;self.original=copy.deepcopy(self.base.resolutions)
        self.image=q15.clocks.runtime.ImageBinding(Path('/SOFTWARE/new/q15-worker'),12345,'c'*64)
        self.revision='b'*40;self.profile='e'*64
        self.context=copy.deepcopy(self.old.context);del self.context['plan_sha256']
        self.context['schema_version']=q15.CONTEXT
        start=self.context['window_binding']['start_monotonic_ns'];end=start+345600*10**9
        self.context['window_binding']['end_monotonic_ns']=end
        self.context['binding_scope']=dict(session_id='SOFTWARE-DEMO',declaration_sha256='1'*64,exact_request_sha256='2'*64,
            program_scope_sha256='3'*64,source_bank_report_sha256='4'*64,window_start_monotonic_ns=start,window_end_monotonic_ns=end)
        self.context['platform_owner_sha256']='5'*64
        self.context['evidence_root_binding']['absolute_path']=str(q15.ROOT)
        self.context['runtime_binding']=dict(role=q15.ROLE,profile=q15.PROFILE,sha256=self.image.sha256,size_bytes=self.image.size_bytes)
        self.context['release_binding']=dict(source_resolution_id=q15.RELEASE_ID,source_resolution_sha256=self.profile,
            artifact_role=q15.ROLE,runtime_profile=q15.PROFILE,worker_size_bytes=self.image.size_bytes,
            worker_sha256=self.image.sha256,source_revision=self.revision)

    def document(self,context=None):
        ctx=self.context if context is None else context
        rows=[q15.pilot.binding(self.base.resolutions[f'S17-EXT-{i:03d}']) for i in range(1,8)]
        return dict(**{k:copy.deepcopy(ctx[k]) for k in q15.COMMON},schema_version=q15.SCHEMA,
            authorization_id='software-'+ctx['action_id']+'-auth',request_id='software-'+ctx['action_id']+'-request',
            attempt_id='software-'+ctx['action_id']+'-attempt',actor='research-owner',
            trust_context=dict(ext002_resolution=rows[1],ext003_resolution=rows[2]),base_resolutions=rows,
            issued_at_epoch_seconds=time.time_ns()//10**9-1,expires_at_epoch_seconds=time.time_ns()//10**9+400,
            permission_scope=copy.deepcopy(q15.PERMISSIONS),synthetic_test_only=False,phase18_authority=False)

    def verify(self,document=None,context=None,**changes):
        ctx=self.context if context is None else context
        raw,sig=self.old.sign(self.document(ctx) if document is None else document,**changes)
        return q15.verify_authorization(authorization_bytes=raw,signature_path=sig,qualification_context=ctx,
            base_validation=self.base,qualified_image=self.image,source_revision=self.revision,operator_profile_sha256=self.profile)

    def write_context(self):
        ctx=copy.deepcopy(self.context);ctx['action_id']='Q15-W'
        ctx['action_inputs']=dict(q15_r_attempt_sha256='6'*64,q15_r_result_sha256='7'*64,session_id=ctx['session_id'],
            prestate=[dict(cpu=cpu,complete_value_hex='0000010000000000') for cpu in (0,1,8)])
        return ctx

    def test_signed_read_uses_current_demo_image_and_preserves_original_lineage(self):
        verified=self.verify();request=verified.request()
        self.assertEqual(request['runtime_binding']['sha256'],self.image.sha256)
        self.assertEqual(request['release_binding']['source_resolution_id'],q15.RELEASE_ID)
        self.assertNotEqual(request['runtime_binding']['sha256'],q15.prior.resources.NATIVE_SHA)
        self.assertNotIn('source_revision',request['release_binding'])
        self.assertEqual({k:vars(v) for k,v in self.base.resolutions.items()},{k:vars(v) for k,v in self.original.items()})
        proof=verified.proof();self.assertEqual(proof['binding_scope'],self.context['binding_scope'])
        for flag in ('execution_authority','attempt_consumed','qualified_parent_replay_performed','full_qualification','phase18_authority'):
            self.assertFalse(proof[flag])

    def test_both_signed_requests_and_contexts_match_existing_native_v4_grammar(self):
        req=Draft202012Validator(json.loads((R/'config/schemas/stage17-fixed-action-request-v4.schema.json').read_bytes()))
        ctx=Draft202012Validator(json.loads((R/'config/schemas/stage17-fixed-action-context-v4.schema.json').read_bytes()))
        for context in (self.context,self.write_context()):
            verified=self.verify(context=context);req.validate(verified.request())
            ctx.validate(verified.native_context(fixed_action_definition_sha256='f'*64))
            self.assertEqual(verified.request_bytes,q15.carrier.canonical(verified.request()))

    def test_new_signed_grammar_rejects_added_authority_and_legacy_image_aliases(self):
        validator=q15._schema()
        for context in (self.context,self.write_context()):
            doc=self.document(context);validator.validate(doc)
            for change in (lambda d:d.update(phase18_authority=True),lambda d:d.update(argv=['arbitrary']),
                lambda d:d['permission_scope'].update(automatic_retry=True),
                lambda d:d['release_binding'].update(source_resolution_id=q15.prior.RELEASE_ID)):
                wrong=copy.deepcopy(doc);change(wrong);self.assertFalse(validator.is_valid(wrong))

    def test_signed_write_binds_same_buffer_read_attempt_result_and_complete_values(self):
        context=self.write_context();self.assertEqual(self.verify(context=context).request()['action_inputs'],context['action_inputs'])
        wrong=self.document(context);wrong['action_inputs']['q15_r_result_sha256']='8'*64
        with self.assertRaises(q15.Error):self.verify(wrong,context=context)

    def test_authorization_cannot_select_independent_scope_platform_or_profile(self):
        for field,value in [('binding_scope',dict(self.context['binding_scope'],program_scope_sha256='f'*64)),
            ('platform_owner_sha256','f'*64),('session_id','other'),('actor','foreign'),('trust_context',{})]:
            doc=self.document();doc[field]=value
            with self.subTest(field=field),self.assertRaises(q15.Error):self.verify(doc)

    def test_changed_context_image_source_or_operator_leaf_cannot_match_expected_release(self):
        for section,key,value in [('runtime_binding','sha256','d'*64),('runtime_binding','size_bytes',99),
            ('release_binding','source_revision','a'*40),('release_binding','source_resolution_sha256','a'*64),
            ('release_binding','source_resolution_id',q15.prior.RELEASE_ID)]:
            ctx=copy.deepcopy(self.context);ctx[section][key]=value
            with self.subTest(section=section,key=key),self.assertRaises(q15.Error):self.verify(context=ctx)

    def test_old_s180_context_is_not_accepted_under_demo_authority(self):
        raw,sig=self.old.sign(self.old.document())
        with self.assertRaises(q15.Error):q15.verify_authorization(authorization_bytes=raw,signature_path=sig,
            qualification_context=self.old.context,base_validation=self.base,qualified_image=self.image,
            source_revision=self.revision,operator_profile_sha256=self.profile)

    def test_invalid_key_namespace_and_modified_signed_bytes_reject(self):
        with self.assertRaises(q15.pilot.signatures.ControllerError):self.verify(namespace='foreign')
        value=self.document();raw,sig=self.old.sign(value);value['authorization_id']='changed'
        with self.assertRaises(q15.pilot.signatures.ControllerError):q15.verify_authorization(
            authorization_bytes=q15.records.canonical(value),signature_path=sig,qualification_context=self.context,
            base_validation=self.base,qualified_image=self.image,source_revision=self.revision,operator_profile_sha256=self.profile)

    def test_permissions_actions_and_extra_signed_fields_cannot_expand_scope(self):
        for key in q15.PERMISSIONS:
            doc=self.document();doc['permission_scope'][key]=2 if type(q15.PERMISSIONS[key]) is int else not q15.PERMISSIONS[key]
            with self.subTest(key=key),self.assertRaises(q15.Error):self.verify(doc)
        doc=self.document();doc['argv']=['arbitrary']
        with self.assertRaises(q15.Error):self.verify(doc)
        ctx=copy.deepcopy(self.context);ctx['action_id']='Q16a'
        with self.assertRaises(q15.prior.pilot.AuthorityError):self.verify(context=ctx)

    def test_original_four_day_window_and_qualification_deadline_cannot_reset(self):
        changes=[lambda c:c['window_binding'].update(end_monotonic_ns=c['window_binding']['end_monotonic_ns']+1),
            lambda c:c['binding_scope'].update(window_start_monotonic_ns=c['binding_scope']['window_start_monotonic_ns']+1),
            lambda c:c.update(qualification_deadline_monotonic_ns=c['qualification_started_monotonic_ns']+1801*10**9),
            lambda c:c.update(qualification_started_monotonic_ns=time.monotonic_ns()+100*10**9),
            lambda c:c['window_binding'].update(boot_id='foreign')]
        for change in changes:
            ctx=copy.deepcopy(self.context);change(ctx)
            with self.assertRaises(q15.Error):self.verify(context=ctx)

    def test_short_epoch_authority_cannot_cover_remaining_qualification(self):
        doc=self.document();doc['expires_at_epoch_seconds']=time.time_ns()//10**9+2
        with self.assertRaisesRegex(q15.Error,'conservatively cover'):self.verify(doc)

    def test_unknown_cpu_page_or_llc_gets_no_default(self):
        for key,value in [('cpu',26),('cpu',False),('numa_node',1),('verified_base_page_bytes',65536),('verified_local_llc_bytes',0),('verified_local_llc_bytes',4097)]:
            ctx=copy.deepcopy(self.context);ctx['action_inputs']['probe_platform_binding'][key]=value
            with self.assertRaises((q15.prior.pilot.AuthorityError,q15.records.ArchiveError)):self.verify(context=ctx)

    def test_wrong_prestate_cpu_order_and_disable_bits_never_get_default_values(self):
        for change in (lambda c:c['action_inputs']['prestate'][2].update(cpu=26),
            lambda c:c['action_inputs']['prestate'][0].update(complete_value_hex='0000010000000001'),
            lambda c:c['action_inputs']['prestate'].pop()):
            ctx=self.write_context();change(ctx)
            with self.assertRaises(q15.prior.pilot.AuthorityError):self.verify(context=ctx)

    def test_unprotected_or_foreign_root_cannot_be_chosen_by_signed_context(self):
        for key,value in [('absolute_path','/tmp/foreign'),('owner_uid',1000),('mode','0777')]:
            ctx=copy.deepcopy(self.context);ctx['evidence_root_binding'][key]=value
            with self.assertRaises(q15.Error):self.verify(context=ctx)

    def test_original_seven_stand_and_descriptive_calibration_scope_are_required(self):
        for change in (lambda:self.base.resolutions.pop('S17-EXT-006'),
            lambda:self.base.resolutions['S17-EXT-002'].semantic_context.update(stand_id='foreign'),
            lambda:self.base.resolutions['S17-EXT-007'].semantic_context.update(legacy_statistical_freeze_satisfied=True)):
            original=copy.deepcopy(self.base.resolutions);doc=self.document();change()
            with self.assertRaises(q15.Error):self.verify(doc)
            self.base.resolutions=original

    def test_returned_bytes_and_proof_do_not_alias_caller_dictionaries(self):
        doc=self.document();verified=self.verify(doc);before=verified.request_bytes
        doc['action_inputs']['probe_platform_binding']['verified_local_llc_bytes']=4096
        self.assertEqual(before,verified.request_bytes)
        proof=verified.proof();proof['binding_scope']['program_scope_sha256']='f'*64
        self.assertNotEqual(verified.proof()['binding_scope']['program_scope_sha256'],'f'*64)
        with self.assertRaises(FrozenInstanceError):verified.request_bytes=b'{}'


if __name__=='__main__':unittest.main()
