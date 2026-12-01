"""Fixed D463/D464 demo transports; no dispatch or admission authority.

Counts and informational effective-count continuation come from the complete
strictly replayed and sealed demo declaration. Full public classes stay full.
"""
import stage18_checkpoint_channel_v2 as checkpoints
import stage18_demo_store_v1 as custody
import stage18_source_channel_v1 as sources


class SourceParent(sources.SourceParent):
    _DEMO=True


class CheckpointParent(checkpoints.CheckpointParent):
    _DEMO=True

    def __init__(self,channel,*,store,**kwargs):
        self._joined_ack_workspace=None
        checkpoints.need(type(store) is custody.Store,'exact demo Store required')
        super().__init__(channel,store=store,**kwargs)

    def _released(self,completed,deadline):
        facts=super()._released(completed,deadline)
        workspace=self._joined_ack_workspace
        if workspace is not None:
            proof=workspace.snapshot(admission=completed._admission,probe=completed._probe)
            checkpoints.need(workspace._capture is completed._capture and workspace._store is self._store
                and proof['checkpoint_binding']==facts['binding'] and proof['joined_scratch_retired'] is True,
                'actual joined scratch completion belongs to another pending capture')
        return facts

    def acknowledge_after_workspace(self,completed,*,workspace,deadline_ns):
        """Fixed supervisor entry; both v2 pre-send checks consume the live owner."""
        import stage18_demo_joined_workspace_v1 as joined
        try:
            checkpoints.need(self._joined_ack_workspace is None and type(workspace) is joined.Workspace
                and type(completed) is checkpoints.release.ReleasedCapture,
                'actual completed workspace and release required without reentry')
            self._joined_ack_workspace=workspace
            return super().acknowledge(completed,deadline_ns=deadline_ns)
        except BaseException:
            self._stop();raise
        finally:self._joined_ack_workspace=None
