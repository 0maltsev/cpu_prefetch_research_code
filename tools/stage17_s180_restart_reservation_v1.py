"""D372: retain the exact empty failed reservation, create one fresh directory.

The original broker, ledger, quota, reservation/admission formats and capture
checks are unchanged. This qualified parent-only helper grants no capture.
"""
from dataclasses import asdict
import os
import stat

import stage17_s180_archive_custody_v1 as stores
import stage17_s180_archive_reservation_v1 as reservation
import stage17_s180_history_restart_v1 as restart

archive=reservation.archive
base=reservation.base
OLD_FAMILY='217fcb12e771dbe44b9028c1158c99d993a6e7f2c868076b940f1bae45dd8122'
OLD_RECORD=base.BoundFile('0000000000079869.json',767,'3e7ee44667508a2f438954b01d6af07f8f3a9f5e71e98238c836dd85e51b202a')
OLD_EXTENSION=base.BoundFile('s180-extension-'+OLD_FAMILY+'.json',938,'d8526dc2c54a24e91ae108864c196d3dfdc19c1eb0a8b0fd169c8456681901e4')
OLD_RESERVATION=base.BoundFile('s180-reservation-'+OLD_FAMILY+'.json',923,'71ddb26ddd245d9aef0d9576c8adcdd70a25397e153d5f29adcf0dfcd83020be')


def require(ok,message):
    if not ok:raise base.CustodyError('S180 restart reservation: '+message)


def verify_old_empty(store,*,before_new_family=True):
    restart.approval();store._check()
    extensions={key for key,row in store._families.items() if row.get('storage_extension') is not None}
    require(OLD_FAMILY in extensions and (extensions=={OLD_FAMILY} if before_new_family else
        extensions<={OLD_FAMILY,store.family_id}),'only the exact old empty reservation may coexist')
    require(store.family_id!=OLD_FAMILY,'failed directory cannot be adopted')
    old=store._families[OLD_FAMILY]
    require(old['storage_extension']==asdict(OLD_EXTENSION),'old extension binding changed')
    original=store.read_verified_record(OLD_RECORD)
    require(original['kind']=='FAMILY' and original['artifact_id'] is None
        and original['payload']==old,'old original FAMILY record differs')
    if before_new_family:
        require(store._sequence==original['sequence']+1 and store._previous==OLD_RECORD.sha256,
            'later ledger activity forbids another reservation')
    for bound in (OLD_EXTENSION,OLD_RESERVATION):
        store._read_bound(store.root/'metadata'/bound.file_name,bound.binding(),store.limits.max_record_bytes)
    prior=archive.parse_json(store._read_bound(store.root/'metadata'/OLD_RESERVATION.file_name,
        OLD_RESERVATION.binding(),store.limits.max_record_bytes))
    directory=store.root/'working'/OLD_FAMILY;st=directory.stat(follow_symlinks=False)
    require(stat.S_ISDIR(st.st_mode) and st.st_uid==os.geteuid() and not st.st_mode&0o022
        and (st.st_dev,st.st_ino)==(old['device'],old['inode']),'old directory identity/owner changed')
    require(prior['family_id']==OLD_FAMILY and prior['family_record']==asdict(OLD_RECORD)
        and prior['evidence_root_binding']==dict(absolute_path=str(directory),device=st.st_dev,inode=st.st_ino)
        and prior['admission_bound'] is False,'original unadmitted reservation differs')
    require(not any(directory.iterdir()) and not os.path.lexists(store.root/'metadata'/('s180-admission-'+OLD_FAMILY+'.json'))
        and not any(key.startswith(OLD_FAMILY+':') for key in store._states),'old reservation is not empty/unadmitted')
    require(not store._capture_pending and all(s['kind']=='RELEASED' for s in store._states.values()),
        'prior custody is incomplete')
    return dict(old_family_id=OLD_FAMILY,original_reservation_preserved=True,old_directory_empty=True,
        old_admission_absent=True,old_family_adopted=False,execution_authority=False)


def reserve_family(store):
    """Original reservation primitives with one exact empty historical exception."""
    verify_old_empty(store)
    require(store.ext009_resolution_sha256 is None and store.family_id not in store._families,
        'fresh pre-admission family required')
    require(not store.working.exists() and not store.working.is_symlink(),'orphan working directory')
    for name in reservation._names(store):
        require(not os.path.lexists(store.root/'metadata'/name),'orphan reservation/admission metadata')
    store._extension_binding=store.retain_metadata(reservation._names(store)[0],archive.canonical(reservation._extension(store)))
    store._reserving_directory=True
    try:base.ProgramStore.prepare_family(store,store.family_id)
    finally:store._reserving_directory=False
    document=dict(schema_version=reservation.RESERVATION_SCHEMA,family_id=store.family_id,
        program_scope_sha256=store.scope_sha256,storage_extension=asdict(store._extension_binding),
        family_record=asdict(store.ledger_binding()),evidence_root_binding=reservation._root(store),
        admission_bound=False,execution_authority=False,phase18_authority=False)
    binding=store.retain_metadata(reservation._names(store)[1],archive.canonical(document))
    verify_old_empty(store,before_new_family=False)
    return dict(document=document,binding=asdict(binding))
