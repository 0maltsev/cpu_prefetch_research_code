"""Fixed cold demo checkpoint sequence, no dispatch or admission issuer.

The qualified outer owns readiness, live native/start supervision, recovery and
final family/exit evidence. This function consumes an already authenticated pending
checkpoint and an actual exact release admission; JSON cannot substitute either.
"""
import stage18_demo_channels_v1 as channels
import stage18_demo_joined_workspace_v1 as joined

release=joined.release
FLAGS=dict(execution_authority=False,phase18_authority=False,source_generation_authority=False,
           final_custody_verified=False,native_process_exit_verified=False)
CONTROLLED=frozenset(('declaration','owner','pair','execution_ordinal','checkpoint_artifact','deadline_ns','candidates'))


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 fixed demo checkpoint: '+message)


def finish_pending(parent,*,owner,admission,workspace_root,workspace_limits,feedback_root,
                   analysis_arguments,maximum_metadata_bytes,maximum_metadata_nodes,
                   metadata_quota_bytes,reserve_bytes):
    """Retain -> retire derived scratch -> release primaries -> close -> ACK once."""
    store=None
    try:
        need(type(parent) is channels.CheckpointParent,'actual fixed demo checkpoint parent required')
        store=parent._store
        need(not parent.stopped and not parent.failed and parent._pending is not None,
             'one authenticated live pending checkpoint required')
        pending=parent.pending;deadline=pending.deadline_ns
        need(type(admission) is release.ExactReleaseAdmission,'actual exact release admission required')
        admission._check();parent._guard(deadline)
        need(parent._seal_pending()==parent._pending_seal and admission._binding==pending.binding
             and admission._store is store and admission._worker is parent._worker
             and admission._root==parent._original_root and admission._root_identity==parent._root_identity
             and admission._admission_sha256==parent._execution_admission_sha256
             and admission._deadline==deadline,'exact admission/pending native binding differs')
        need(type(owner) is joined.encoded.live.phase.sources._Owner,'actual live source owner required')
        owner._check()
        need(owner._demo and owner._active is None and owner._declaration_sha==parent._scope['declaration_sha256']
             and owner._report_sha==parent._scope['source_bank_report_sha256'],
             'matching idle source owner required after native loading')
        need(type(analysis_arguments) is dict and not CONTROLLED.intersection(analysis_arguments),
             'caller cannot override owned declaration/pair/checkpoint/order/deadline/candidates')
        need(type(workspace_limits) is joined.Limits and workspace_limits.deadline_ns==deadline,
             'scratch must preserve the original pending deadline')
        args=dict(analysis_arguments)
        with joined.Workspace(workspace_root,limits=workspace_limits) as workspace:
            with store.bounded_operation(deadline):
                with owner.pair_for_capture(pending.ordinal,deadline_ns=deadline) as pair:
                    args.update(declaration=parent._declaration,owner=owner,pair=pair,execution_ordinal=pending.ordinal,
                                checkpoint_artifact=dict(pending.checkpoint,role='STAGE18_CAPTURE_CHECKPOINT',
                                    schema_identity=joined.encoded.live.checkpoint.CHECKPOINT,media_type='application/json'),
                                deadline_ns=deadline)
                    capture=workspace.retain(parent._original_root,store=store,feedback_root=feedback_root,
                        scope=parent._scope,analysis_arguments=args,maximum_metadata_bytes=maximum_metadata_bytes,
                        maximum_metadata_nodes=maximum_metadata_nodes,metadata_quota_bytes=metadata_quota_bytes,reserve_bytes=reserve_bytes)
                    probe=release.aliases.RetirementProbe(capture,worker=parent._worker,
                        limits=release.aliases.Limits(workspace_limits.maximum_fd_entries,workspace_limits.maximum_maps_bytes,deadline))
                    scratch=workspace.retire(admission=admission,probe=probe)
                    parent.check_platform(boundary='BEFORE_RELEASE')
                    completed=release.release_capture(capture,admission=admission,probe=probe)
                need(owner._active is None,'analysis source pair still active before ACK')
            need(store._operation_limits is None,'bounded Store work still active before ACK')
            ack=parent.acknowledge_after_workspace(completed,workspace=workspace,deadline_ns=deadline)
            return dict(transaction_id=ack['transaction_id'],execution_ordinal=pending.ordinal,
                        scratch_receipt=scratch['receipt'],ack=ack,**FLAGS)
    except BaseException as error:
        if type(parent) is channels.CheckpointParent:parent._stop()
        if store is not None:store.failed=True
        if type(admission) is release.ExactReleaseAdmission:admission._failed=True
        if isinstance(error,(KeyboardInterrupt,SystemExit,Error)):raise
        raise Error('Stage18 fixed demo checkpoint: '+str(error)) from error
