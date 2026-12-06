"""D475 exploratory demo recorded consistency; no formal D402 qualification.

Only the accepted two-block demo reaches these public wrappers. Shared mechanics
retain strict raw/frame, chronology, context, source, loss and restoration checks.
"""
import stage18_pilot_family_v1 as full
import stage18_native_family_projection_v1 as projection

NATIVE='cpu-prefetch-stage18-demo-family-observations/1'
SCHEMA='cpu-prefetch-stage18-demo-family/1'


class Error(full.Error):
    def __init__(self,message):
        super().__init__(message)
        self.audit.update(schema_version='cpu-prefetch-stage18-demo-family-failure/1',
                          exploratory_only=True,formal_d402_credit=False)


def project(*,declaration,ledger,expected_scope,observation_binding,hardware_control,
            store_scope_sha256,execution_admission_sha256,retained_ordinals,
            maximum_metadata_bytes,maximum_metadata_nodes,deadline_ns):
    return projection._project(declaration=declaration,ledger=ledger,expected_scope=expected_scope,
        observation_binding=observation_binding,hardware_control=hardware_control,
        store_scope_sha256=store_scope_sha256,execution_admission_sha256=execution_admission_sha256,
        retained_ordinals=retained_ordinals,maximum_metadata_bytes=maximum_metadata_bytes,
        maximum_metadata_nodes=maximum_metadata_nodes,deadline_ns=deadline_ns,_demo=True)


def validate_family(*,declaration,frames,native_result,hardware_control,maximum_frame_bytes,maximum_metadata_bytes,
                    maximum_metadata_nodes,maximum_total_frame_bytes,deadline_ns):
    try:return full._validate_family(declaration=declaration,frames=frames,native_result=native_result,
        hardware_control=hardware_control,maximum_frame_bytes=maximum_frame_bytes,
        maximum_metadata_bytes=maximum_metadata_bytes,maximum_metadata_nodes=maximum_metadata_nodes,
        maximum_total_frame_bytes=maximum_total_frame_bytes,deadline_ns=deadline_ns,_demo=True)

    except full.Error as error:raise Error(str(error)) from error
