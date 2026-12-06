"""Fixed D463/D464 demo transports; no dispatch or admission authority.

Counts and informational effective-count continuation come from the complete
strictly replayed and sealed demo declaration. Full public classes stay full.
"""
from weakref import WeakKeyDictionary
import select

import stage18_checkpoint_channel_v2 as checkpoints
import stage18_demo_store_v1 as custody
import stage18_source_channel_v1 as sources


_PLATFORM_BINDINGS=WeakKeyDictionary()
_LIFETIMES=WeakKeyDictionary()


class _Guarded:
    def bind_lifetime(self,waiting):
        """Use the already acquired child owner; never acquire a second lease."""
        import stage18_demo_native_process_v1 as native
        checkpoints.need(type(waiting) is native.WaitingWorker and waiting._worker is self._worker
            and self not in _LIFETIMES and self._ordinal==0 and not self.failed and not self.stopped,
            'fresh matching actual native lifetime required')
        waiting._lifetime._identity()
        checkpoints.need(not waiting._closed,'native lifetime already closed')
        _LIFETIMES[self]=waiting

    def _wait_owned(self,event,deadline):
        waiting=_LIFETIMES.get(self)
        if waiting is None:return False
        while True:
            checkpoints.need(waiting._worker is self._worker and not waiting._closed,
                             'original native wait ownership required')
            waiting._lifetime.drain()
            checkpoints.need(not waiting._lifetime.exited(),'native exited before channel completion')
            remaining=deadline-self._window(deadline)
            poll=select.poll();poll.register(self._channel,event)
            events=poll.poll(min(100,(remaining+999999)//1000000))
            self._window(deadline)
            if not events:continue
            checkpoints.need(len(events)==1 and events[0][0]==self._channel.fileno() and events[0][1]&event
                and not events[0][1]&(select.POLLERR|select.POLLHUP|select.POLLNVAL),
                'channel closed or interrupted')
            waiting._lifetime.drain()
            checkpoints.need(not waiting._lifetime.exited(),'native exited before channel completion')
            return True

    def bind_platform(self,platform_owner):
        """Qualified outer only; bind before the first transfer/ACK, no grant."""
        import stage18_demo_channel_guard_v1 as guard
        try:
            checkpoints.need(self not in _PLATFORM_BINDINGS and not self._platform_armed and self._ordinal==0 and not self.failed and not self.stopped,
                             'fresh once-only guarded channel binding required')
            self._platform_armed=True;self._platform_binding=guard.bind(self,platform_owner)
            _PLATFORM_BINDINGS[self]=self._platform_binding
            return self.check_platform(boundary='ADMISSION')
        except BaseException:self._stop();raise

    def check_platform(self,*,boundary):
        import stage18_demo_channel_guard_v1 as guard
        bound=_PLATFORM_BINDINGS.get(self)
        try:
            if bound is None:
                checkpoints.need(self._platform_armed is False and self._platform_binding is None,
                                 'guarded channel arming was altered')
                return None # existing software-only transport, never an issuer
            checkpoints.need(self._platform_armed is True and self._platform_binding is bound
                and type(bound) is guard.Binding,'original live platform binding required')
            return bound.check(scope=self._scope,worker=self._worker,boundary=boundary,ordinal=self._ordinal)
        except BaseException:
            if type(bound) is guard.Binding:
                bound._failed=True;bound.owner.failed=True;bound.owner.environment._failed=True
            self._stop();raise


class SourceParent(_Guarded,sources.SourceParent):
    _DEMO=True

    def __init__(self,*args,**kwargs):
        self._platform_armed=False;self._platform_binding=None
        super().__init__(*args,**kwargs)

    def _guard(self,deadline):
        super()._guard(deadline);self.check_platform(boundary='ADMISSION')

    def _wait(self,event,deadline):
        if not self._wait_owned(event,deadline):super()._wait(event,deadline)
        # The inherited send performs its actual sendmsg immediately afterward.
        self.check_platform(boundary='FAMILY_ENTRY');self._window(deadline)


class CheckpointParent(_Guarded,checkpoints.CheckpointParent):
    _DEMO=True

    def __init__(self,channel,*,store,**kwargs):
        self._joined_ack_workspace=None;self._platform_armed=False;self._platform_binding=None
        checkpoints.need(type(store) is custody.Store,'exact demo Store required')
        super().__init__(channel,store=store,**kwargs)

    def _guard(self,deadline,*,quiescent=True):
        super()._guard(deadline,quiescent=quiescent);self.check_platform(boundary='ADMISSION')

    def _wait(self,event,deadline):
        if not self._wait_owned(event,deadline):super()._wait(event,deadline)

    def _released(self,completed,deadline):
        facts=super()._released(completed,deadline)
        workspace=self._joined_ack_workspace
        if workspace is not None:
            proof=workspace.snapshot(admission=completed._admission,probe=completed._probe)
            checkpoints.need(workspace._capture is completed._capture and workspace._store is self._store
                and proof['checkpoint_binding']==facts['binding'] and proof['joined_scratch_retired'] is True,
                'actual joined scratch completion belongs to another pending capture')
        self.check_platform(boundary='BEFORE_ACK');self._window(deadline)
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
