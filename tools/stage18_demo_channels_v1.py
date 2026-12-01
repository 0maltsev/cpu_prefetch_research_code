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
        checkpoints.need(type(store) is custody.Store,'exact demo Store required')
        super().__init__(channel,store=store,**kwargs)
