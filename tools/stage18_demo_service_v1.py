"""Fixed demo service composition; admission is verified before source imports.

The installed entry is an exact copy at PACKAGE/stage18_demo_service_v1.py.
Only the separately authenticated admission owner supplies engineering inputs
and permissions. This file provides no JSON-to-admission or retry interface.
``check`` never starts a Window. ``exit`` is the independent manager observer.
"""
import os
import sys

PACKAGE = '/opt/cpu-prefetch-stage18-demo-14'
SOURCE = PACKAGE + '/source'
NATIVE = PACKAGE + '/native'
SCHEMA = 'cpu-prefetch-stage18-demo-fixed-service/1'


class Error(ValueError):
    pass


def need(ok, message):
    if not ok:
        raise Error('Stage18 demo service: ' + message)


def _protected(path, *, directory=False):
    import stat
    need(os.path.isabs(path) and os.path.realpath(path) == path,
         'canonical protected bootstrap path required')
    current = path
    while True:
        info = os.stat(current, follow_symlinks=False)
        need(info.st_uid == 0 and not info.st_mode & 0o022,
             'foreign or writable bootstrap path: ' + current)
        need(stat.S_ISDIR(info.st_mode) if current != path or directory
             else stat.S_ISREG(info.st_mode), 'bootstrap object type differs')
        if current == '/':
            break
        current = os.path.dirname(current)


def _stdlib():
    need(sys.version_info[:2] == (3,14), 'qualified Python3.14 required')
    sys.path[:] = ['/usr/lib/python3.14','/usr/lib/python3.14/lib-dynload']
    sys.dont_write_bytecode = True


def _activate_source():
    candidates = [SOURCE+'/tools',PACKAGE+'/python']
    extra = os.environ.get('PYTHONPATH','')
    if extra:
        need(extra==PACKAGE+'/python', 'only the qualified private dependency path is allowed')
    for path in candidates:
        _protected(path,directory=True)
        if path not in sys.path:sys.path.append(path)


def _load_admission():
    need(os.getresuid() == (0, 0, 0), 'full root service required')
    need(os.path.realpath(__file__) == PACKAGE + '/stage18_demo_service_v1.py',
         'fixed installed service entry required')
    need(not any(key.startswith('PYTHON') and key not in
                 ('PYTHONPATH', 'PYTHONHOME', 'PYTHONDONTWRITEBYTECODE')
                 for key in os.environ), 'alternate interpreter hooks forbidden')
    _stdlib()
    _protected(PACKAGE + '/stage18_demo_service_v1.py')
    helper = SOURCE + '/tools/stage18_demo_service_admission_v1.py'
    _protected(helper)
    import importlib.util
    spec = importlib.util.spec_from_file_location('stage18_demo_service_admission_v1', helper)
    need(spec is not None and spec.loader is not None, 'fixed admission loader unavailable')
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _components():
    from types import SimpleNamespace
    import stage18_demo_operator_v1 as operator
    import stage18_pilot_exact_v1 as exact
    import stage18_pilot_arena_v1 as arena
    import stage18_pilot_tail_v1 as tail
    import stage18_demo_native_process_v1 as native
    import stage18_demo_store_v1 as store
    import stage18_demo_platform_v1 as platform
    import stage18_demo_clocks_v1 as clocks
    import stage18_demo_q15_session_v1 as q15
    import stage18_demo_channels_v1 as channels
    import stage18_demo_execution_v1 as driver
    import stage18_demo_finalization_v1 as final
    import stage18_demo_exit_v1 as exit_check
    import stage18_reconcile_native_v1 as reconcile
    import stage18_reference_join_v1 as reference_join
    import stage18_demo_retained_sources_v1
    for name, module in tuple(sys.modules.items()):
        if name.startswith(('stage17_', 'stage18_')):
            path = getattr(module, '__file__', None)
            need(path is not None and os.path.realpath(path).startswith(SOURCE + '/tools/'),
                 'source module loaded outside authenticated snapshot: ' + name)
    return SimpleNamespace(operator=operator, campaign=operator.campaign, exact=exact,
        arena=arena, tail=tail, native=native, store=store, platform=platform,
        isolation=platform.isolation, clocks=clocks, q15=q15, channels=channels,
        driver=driver, final=final, exit=exit_check, reconcile=reconcile, reference_join=reference_join)


def _uint(value, label):
    need(type(value) is int and 0 < value < 1 << 63, 'positive bounded ' + label + ' required')
    return value


def _arguments(value, deadline, *, field='deadline_ns'):
    need(type(value) is dict and field not in value, 'original deadlines belong to Window')
    return dict(value, **{field: deadline})


def _runtime(components, plan):
    budgets = plan['native_budgets'];runtime = plan['runtime']
    return budgets['setup_ns'] + 4 * (components.driver.RECOVERY_NS + runtime['plot_control_ns']) + runtime['native_exit_ns'] + 360 * sum(
        budgets[key] for key in ('source_loading_ns', 'worker_ns', 'checkpoint_ns', 'feedback_ns'))


def _control_request(row, exact, geometry, observed_base_page_bytes):
    """Requested values in the retained validator's historical field grammar.

    The page value comes from the actual service OS readback and must equal the
    requested base-page size. Allocated native mappings still require their own
    independent retained checks; this supplies no mapping qualification claim.
    The input family remains immutable and retains the native request grammar.
    """
    import copy
    need(type(observed_base_page_bytes) is int and observed_base_page_bytes>0,
         'actual service base-page readback required')
    resources=copy.deepcopy(row['resources'])
    for stack in (resources['controller_stack'],*resources['workers'].values()):
        need(stack.pop('requested_base_page_bytes')==observed_base_page_bytes,
             'requested stack page size differs from actual OS readback')
        stack['verified_base_page_bytes']=observed_base_page_bytes
    resources['phase_capacity']=copy.deepcopy(exact['phase_capacity'])
    hardware=copy.deepcopy(row['hardware'])
    hardware['prestate']=hardware.pop('declared_prestate')
    return dict(requested_geometry=copy.deepcopy(geometry),resources=resources,
        monitoring=copy.deepcopy(row['monitoring']),hardware_control=hardware,
        expected_layout=copy.deepcopy(exact['expected_layout']),
        expected_hardware_cpus=[entry['cpu'] for entry in hardware['prestate']])


def _admitted(components, admitted, profile, digest, deadline_ns):
    import stage18_demo_clock_policy_v3 as clock_policy
    clock_policy.verify_binding(profile['clock_policy'],profile['clock_policy_sha256'])
    need(profile['clock_policy']==admitted.plan['clock_policy']
         and profile['clock_policy_sha256']==admitted.plan['clock_policy_sha256'],'same protected plan clock policy required')
    required=('profile','plan','base','declaration','images','codec','reference_joiner','codec_owners','budget',
              'namespace_admission_sha256','profile_sha256','operator_revision','native_revision','worker_revision','runner_revision',
              'source_revision_sha256','original_seven_sha256','raw_backend','close','admit_execution','sign','q15_deadline_ns',
              'observed_resources','retained_bank')
    need(all(hasattr(admitted,key) for key in required), 'complete actual admission owner required')
    need(profile.get('source_mode') == 'FRESH_BANK_D532' and admitted.retained_bank is None,
         'D532 separately admitted fresh source generation required; retained source bank forbidden')
    need(admitted.profile == profile and admitted.profile_sha256 == digest,
         'same authenticated profile owner required')
    need(callable(admitted.close) and callable(admitted.admit_execution) and callable(admitted.sign),
         'actual admission lifetime and execution verifier required')
    need(type(admitted.budget) is components.campaign.Budget
         and type(admitted.raw_backend) is components.reconcile.NativeReconciler,
         'actual frozen Budget and qualified native reconciler required; no fallback')
    for value in (digest, admitted.namespace_admission_sha256, admitted.source_revision_sha256,
                  admitted.original_seven_sha256):
        components.operator.archive.sha(value,'fixed service admission binding')
    budget = admitted.budget.snapshot();bindings = budget['bindings']
    need(bindings['profile_sha256'] == digest
         and bindings['source_revision_sha256'] == admitted.source_revision_sha256
         and bindings['original_seven_sha256'] == admitted.original_seven_sha256,
         'original budget trust/source/profile bindings differ')
    admitted.base.view()
    need(type(admitted.codec_owners) is tuple and admitted.codec_owners,
         'actual codec owners must remain held')
    declaration = components.operator.inputs.verify(admitted.declaration, deadline_ns=deadline_ns)
    need(profile.get('declaration_sha256') == components.native.sha(declaration) == bindings['declaration_sha256']
         and len(declaration['captures']) == 360
         and len(declaration['block_inputs']) == 2, 'whole original demo declaration required')
    plan = admitted.plan
    need(plan['capacity_policy'] == 'TIGHT_EXACT_COUNTS_V1'
         and plan['allowances_ns'] == budget['allowances_ns'], 'frozen whole budget/capacity policy differs')
    need('resident_nodes' in plan['reader_limits'], 'explicit resident-node admission required')
    runtime = _uint(_runtime(components, plan), 'complete native runtime')
    _uint(plan['startup_ns'], 'startup allowance')
    need(plan['allowances_ns']['collection'] >= plan['startup_ns'] + runtime,
         'collection budget omits original startup or complete native work')
    finalization = plan['finalization'];external_exit_ns = plan['runtime']['external_exit_ns']
    need(plan['allowances_ns']['child_platform_cleanup'] + plan['allowances_ns']['collection_sealing']
         >= components.driver.EXIT_RESERVE_NS, 'original cleanup/sealing reserve insufficient')
    need(plan['allowances_ns']['finalization'] >= finalization['setup_ns'] + 360*finalization['per_capture_ns'] + finalization['finish_ns']
         and plan['allowances_ns']['external_exit_publication'] >= external_exit_ns,
         'complete finalization/external exit not reserved')
    retention_ns=sum(plan['native_budgets'][key] for key in ('worker_ns','checkpoint_ns','feedback_ns'))
    need(max(finalization['per_capture_ns'],retention_ns) <= plan['source_limits']['maximum_pair_loading_ns'],
         'source-pair lifetime cannot cover final capture work')


def _cleanup(errors, operations):
    for label, operation in operations:
        try:operation()
        except BaseException as error:
            if errors[0] is None:errors[0] = error
            else:errors[0].add_note(label + ': ' + str(error))


def _run(components, admitted):
    from pathlib import Path
    import signal
    import time
    import stage18_demo_service_admission_v1 as admission_checks
    plan = admitted.plan;errors = [None];result = None;cleaning = False;handlers = {}
    window = source_phase = source_context = source_owner = preparation = store = environment = platform = waiting = source = checkpoint = None
    def interrupted(number, frame):
        nonlocal cleaning
        error = Error('interrupted by signal ' + str(number))
        if not cleaning:
            cleaning = True
            if errors[0] is None:errors[0] = error
            raise errors[0]
        if errors[0] is None:errors[0] = error
        else:errors[0].add_note('signal during mandatory cleanup: ' + str(number))
    try:
        for number in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            handlers[number] = signal.signal(number, interrupted)
        admission_checks._window_coverage(plan,time.time_ns(),0)
        window = components.campaign.Window(root=components.isolation.EVIDENCE.parent, budget=admitted.budget)
        snapshot = window.snapshot();stage_deadlines_ns = snapshot['stage_deadlines_ns'];campaign_deadline_ns = snapshot['campaign_deadline_monotonic_ns']
        admission_checks._window_coverage(plan,snapshot['started_realtime_ns'],0)
        def fresh(name):
            path = window.root/name;path.mkdir(mode=0o700);return path
        def resources(stage):
            values = dict(plan['source_pool']);cpus = tuple(values.pop('cpus'))
            return components.operator.parallel.Resources(cpus, components.operator.pool.Limits(**_arguments(values, stage_deadlines_ns[stage])))
        source_phase = components.operator._SourcePhase(components.operator._TOKEN, window=window, declaration=admitted.declaration,
            author_resources=resources('source_author'), verification_resources=resources('source_verify'),
            source_limits=components.operator.SourceLimits(**plan['source_limits']), namespace_admission_sha256=admitted.namespace_admission_sha256,
            retained_bank=admitted.retained_bank)
        source_context = source_phase.open();source_owner = source_context.__enter__()
        window.deadline('exact_layout')
        contexts, captures = components.operator.compile_requests(admitted.declaration,
            declared_prestate=plan['declared_prestate'], deadline_ns=stage_deadlines_ns['exact_layout'])
        family = components.exact.prepare(owner=source_owner, declaration=admitted.declaration, context_requests=contexts,
            capture_requests=captures, capacity_policy=plan['capacity_policy'], deadline_ns=stage_deadlines_ns['exact_layout'])
        need(components.platform.monitored_family(family) == family, 'D482 monitor must precede exact hashing')
        layout_proof = components.exact.describe(owner=source_owner, declaration=admitted.declaration, context_requests=contexts,
            capture_requests=captures, capacity_policy=plan['capacity_policy'], image=admitted.images['cpu_prefetch_stage18_pilot_exact_tool'],
            deadline_ns=stage_deadlines_ns['exact_layout'])
        population = components.tail.compile_population(admitted.declaration, deadline_ns=stage_deadlines_ns['exact_layout'])
        replays = []
        for context in contexts:
            geometry = {key:context['requested_geometry'][key] for key in ('capacity','cache_line_bytes','base_page_bytes')}
            replay = components.arena.compile_context(admitted.declaration, shared_context_ordinal=context['shared_context_ordinal'],
                geometry=geometry, maximum_record_count=plan['analysis']['maximum_record_count'],
                maximum_replay_payload_bytes=32*geometry['capacity']+12, maximum_record_bytes=geometry['capacity']*geometry['cache_line_bytes'],
                deadline_ns=stage_deadlines_ns['exact_layout'], valid_until_ns=campaign_deadline_ns)
            replay.require_node_pattern()
            replays.append(replay)
        window.deadline('exact_layout')
        startup_deadline_ns = stage_deadlines_ns['q15'] + plan['startup_ns']
        preparation = components.native.Preparation(image=admitted.images['cpu_prefetch_stage18_worker'], source_revision=admitted.worker_revision,
            declaration=admitted.declaration, family_input=family,
            window=dict(session_id=plan['identity']['session_id'], declaration_sha256=components.native.sha(admitted.declaration),
                exact_request_sha256=components.native.sha(family), start_monotonic_ns=snapshot['started_monotonic_ns'],
                end_monotonic_ns=snapshot['end_monotonic_ns'], prospective_runtime_ns=_runtime(components,plan)),
            budgets=plan['native_budgets'], sink_limits=_arguments(plan['sink_limits'],campaign_deadline_ns,field='deadline_monotonic_ns'),
            family_id=plan['identity']['family_id'], namespace_id=plan['identity']['namespace_id'],
            output_root=fresh('native'), library_path=NATIVE+'/runtime', deadline_ns=startup_deadline_ns)
        store_root = window.root/'store';limits = components.store.prior.base.Limits(**_arguments(plan['store_limits'],campaign_deadline_ns))
        store_sha = components.store.Store.initialize(store_root, store_id=plan['identity']['session_id'], binding_scope=preparation.scope,
            codec=admitted.codec, reference_joiner=admitted.reference_joiner, limits=limits)
        store = components.store.Store(store_root, scope_sha256=store_sha, codec=admitted.codec, reference_joiner=admitted.reference_joiner, limits=limits)
        # Construction is closed: enter once to verify scope and hold the lease.
        # Keep the owner assigned before entry so partial entry is also closed.
        store.__enter__()
        window.deadline('platform_prepare')
        script = components.platform.runtime.ImageBinding(components.platform.RECOVERY_SCRIPT,len(components.platform.stop_post_script()),
            components.platform.hashlib.sha256(components.platform.stop_post_script()).hexdigest())
        supervision = components.platform.verify_supervision(recovery_script=script, deadline_ns=campaign_deadline_ns)
        environment = components.isolation.prepare(scope=preparation.scope, operator_revision=admitted.operator_revision,
            remaining_work_ns=stage_deadlines_ns['collection']-time.monotonic_ns(),
            cleanup_ns=plan['allowances_ns']['child_platform_cleanup']+plan['allowances_ns']['collection_sealing'])
        platform = components.platform.prepare(environment_owner=environment, supervision=supervision, family_input=family,
            images=dict(near=admitted.images['cpu_prefetch_q15_clock_qualification_tool'],far=admitted.images['cpu_prefetch_q15_clock_qualification_tool'],
                        q15=admitted.images['cpu_prefetch_runner'],native=admitted.images['cpu_prefetch_stage18_worker']))
        window.deadline('platform_prepare')
        qualification_deadline_ns = min(stage_deadlines_ns['q15'],time.monotonic_ns()+components.clocks.QUALIFICATION_NS)
        far_deadline_ns = min(stage_deadlines_ns['clock_far'],qualification_deadline_ns-plan['allowances_ns']['q15'])
        near_deadline_ns = min(stage_deadlines_ns['clock_near'],far_deadline_ns-plan['allowances_ns']['clock_far'])
        need(admitted.q15_deadline_ns is None, 'qualification deadline already consumed')
        admitted.q15_deadline_ns = qualification_deadline_ns
        clocks = components.clocks.qualify_clocks(platform_owner=platform,deadline_ns=qualification_deadline_ns,
            near_deadline_ns=near_deadline_ns,far_deadline_ns=far_deadline_ns)
        window.deadline('q15')
        q15_prepared = components.q15.prepare(platform_owner=platform,clock_owner=clocks,base_validation=admitted.base.view(),
            source_revision=admitted.runner_revision,operator_profile_sha256=admitted.profile_sha256)
        q15_prepared.execute(signer=admitted.sign)
        q15 = q15_prepared.completed()
        window.deadline('q15')
        admission_sha = admitted.admit_execution(preparation,store,q15)
        components.operator.archive.sha(admission_sha,'exact execution admission')
        waiting = preparation.spawn_waiting(store=store,execution_admission_sha256=admission_sha,**plan['authorization'])
        environment.place_waiting(waiting);platform.register_worker(waiting._worker,role='native')
        source = components.channels.SourceParent(waiting._channels[0][0],worker=waiting._worker,owner=source_owner,declaration=admitted.declaration,
            scope=preparation.scope,maximum_loading_ns=plan['native_budgets']['source_loading_ns'])
        # D528: the unchanged feedback end is anchored at the source deadline;
        # early completion may leave its admitted loading allowance unspent.
        checkpoint = components.channels.CheckpointParent(waiting._channels[1][0],store=store,execution_admission_sha256=admission_sha,
            worker=waiting._worker,original_root=preparation._root,directory_fd=preparation._output_fd,scope=preparation.scope,
            declaration=admitted.declaration,maximum_checkpoint_bytes=plan['analysis']['maximum_checkpoint_bytes'],
            maximum_retention_ns=sum(plan['native_budgets'][key] for key in ('source_loading_ns','worker_ns','checkpoint_ns','feedback_ns')))
        for parent in (source,checkpoint):parent.bind_platform(platform);parent.bind_lifetime(waiting)
        scratch = fresh('scratch');reader_limits = components.driver.cycle.joined.encoded.live.reader.Limits(**_arguments(plan['reader_limits'],stage_deadlines_ns['collection']))
        analysis_by_capture=[];controls_by_capture=[]
        for row, exact in zip(family['ceiling_request']['captures'],layout_proof['report']['captures'],strict=True):
            context_ordinal=row['shared_context_ordinal'];geometry=contexts[context_ordinal]['requested_geometry']
            phase_bounds=[dict(phase_request,producer_attempt_limit=exact['producer_attempt_limits'][phase_ordinal])
                    for phase_ordinal,phase_request in enumerate(captures[row['execution_ordinal']]['phases'])]
            analysis_by_capture.append(dict(plan['analysis'],population=population,replay=replays[context_ordinal],phase_bounds=phase_bounds,
                capacity_policy=plan['capacity_policy'],reader_limits=reader_limits,scratch_parent=scratch))
            controls_by_capture.append(_control_request(row,exact,geometry,admitted.observed_resources['page_bytes']))
        session = components.driver.Session(components.driver._TOKEN,waiting=waiting,source_parent=source,checkpoint_parent=checkpoint,q15=q15,
            root=fresh('controller'),completion_deadline_ns=stage_deadlines_ns['collection'],plot_control_ns=plan['runtime']['plot_control_ns'],
            native_exit_ns=plan['runtime']['native_exit_ns'],analysis_by_capture=tuple(analysis_by_capture),
            workspace_limits=components.driver.cycle.joined.Limits(**_arguments(plan['workspace_limits'],stage_deadlines_ns['collection'])),
            raw_backend=admitted.raw_backend,**plan['retention_limits'])
        finalizer = components.final.Preparation(session=session,root=fresh('final'),controls_by_capture=tuple(controls_by_capture),
            limits=components.final.capture.Limits(**_arguments(plan['final_limits'],stage_deadlines_ns['finalization'])),**plan['finalization'])
        exit_owner = components.exit.Preparation(finalizer=finalizer,operator_profile_sha256=admitted.profile_sha256,
            external_exit_ns=plan['runtime']['external_exit_ns'])
        session.run()
        window.deadline('collection_sealing')
        result = exit_owner.execute()
    except BaseException as error:
        if errors[0] is None:errors[0]=error
        elif errors[0] is not error:errors[0].add_note('body failure also observed: '+str(error))
    finally:
        cleaning=True
        operations=[]
        for label,resource_owner in (('source channel',source),('checkpoint channel',checkpoint),('native child',waiting)):
            if resource_owner is not None:operations.append((label,resource_owner.close))
        if platform is not None and not platform.closed:operations.append(('platform restoration',platform.restore))
        elif platform is None and environment is not None:operations.append(('environment restoration',environment.restore))
        if store is not None:operations.append(('Store close',store.close))
        if preparation is not None:operations.append(('native preparation close',preparation.close))
        _cleanup(errors,operations)
        if source_owner is not None:
            def close_source():
                error=errors[0]
                source_context.__exit__(None if error is None else type(error),error,
                                   None if error is None else error.__traceback__)
            _cleanup(errors,[('source owner close',close_source)])
        elif source_phase is not None:_cleanup(errors,[('source preparation close',source_phase.close)])
        if window is not None:_cleanup(errors,[('original Window close',window.close)])
        _cleanup(errors,[('signal handler restore',lambda signal_number=signal_number,previous_handler=previous_handler:
                         signal.signal(signal_number,previous_handler))
                         for signal_number,previous_handler in handlers.items()])
    if errors[0] is not None:raise errors[0]
    return result


def execute(action, profile_sha256):
    import time
    need(action in ('run','exit','check'), 'fixed action required')
    need(type(profile_sha256) is str and len(profile_sha256)==64
         and all(character in '0123456789abcdef' for character in profile_sha256), 'external profile SHA256 required')
    admission=_load_admission()
    profile=admission.authenticate(profile_sha256,action)
    if action=='exit':
        _activate_source()
        return _components().exit.observe(operator_profile_sha256=profile_sha256)
    _activate_source()
    preflight_deadline_ns=time.monotonic_ns()+_uint(profile['_plan']['allowances_ns']['preflight'],'preflight allowance')
    admitted=None;errors=[None];result=None
    try:
        components=_components()
        admitted=admission.preflight(profile,deadline_ns=preflight_deadline_ns)
        need(time.monotonic_ns()<preflight_deadline_ns,'admission preflight exceeded original deadline')
        _admitted(components,admitted,profile,profile_sha256,preflight_deadline_ns)
        if action=='check':
            result=dict(schema_version=SCHEMA,status='CHECKED_NO_WINDOW',profile_sha256=profile_sha256,
                budget_sha256=admitted.budget.sha256,operational_window_started=False,execution_authority=False,
                clock_policy=profile['clock_policy'],clock_policy_sha256=profile['clock_policy_sha256'])
        else:result=_run(components,admitted)
    except BaseException as error:errors[0]=error
    finally:
        if admitted is not None:_cleanup(errors,[('admission owner close',lambda:admitted.close())])
    if errors[0] is not None:raise errors[0]
    return result


def main(argv=None):
    _stdlib()
    import argparse
    import json
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=('run','exit','check'))
    parser.add_argument('--profile-sha256',required=True);arguments=parser.parse_args(argv)
    print(json.dumps(execute(arguments.action,arguments.profile_sha256),sort_keys=True))


if __name__=='__main__':main()
