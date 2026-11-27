"""D385: preserve seven exact historical families and reserve one new eighth."""
from dataclasses import asdict
import os

import stage17_s180_restart_reservation_v2 as previous
import stage17_s180_runtime_restart_v3 as restart

archive=previous.archive
base=previous.base
reservation=previous.reservation
require=previous.require


def verify_old_empty(store,*,before_new_family=True):
    restart.approval();store._check();old=previous.previous
    history=restart._frozen(restart.HISTORY,restart.HISTORY_SHA)
    recovered=restart.recovered_history(history);sixth=previous.SIXTH_FAMILY;seventh=restart.FAMILY
    rows=[(old.OLD_FAMILY,old.OLD_RECORD,old.OLD_EXTENSION,old.OLD_RESERVATION,None),
        (old.SECOND_FAMILY,old.SECOND_RECORD,old.SECOND_EXTENSION,old.SECOND_RESERVATION,None),
        (old.THIRD_FAMILY,old.THIRD_RECORD,old.THIRD_EXTENSION,old.THIRD_RESERVATION,None),
        (old.FOURTH_FAMILY,old.FOURTH_RECORD,old.FOURTH_EXTENSION,old.FOURTH_RESERVATION,None),
        (old.FIFTH_FAMILY,old.FIFTH_RECORD,old.FIFTH_EXTENSION,old.FIFTH_RESERVATION,old.FIFTH_ADMISSION)]
    families={row[0] for row in rows}|{sixth,seventh}
    extensions={k for k,v in store._families.items() if v.get('storage_extension') is not None}
    require(len(families)==7 and store.family_id not in families
        and extensions==(families if before_new_family else families|{store.family_id}),
        'only seven exact originals and one fresh family may coexist')
    for row in rows:old._verify_empty(store,*row)
    restart.prior.verify_recovered_programme(recovered,current_family=None if before_new_family else store.family_id)
    require(store._families[sixth]==recovered['programme']['family_record']
        and {k:v for k,v in store._states.items() if k.startswith(sixth+':')}==recovered['programme']['family_states'],
        'recovered original identity/state differs')
    def binding(row,name):return base.BoundFile(name,row['size_bytes'],row['sha256'])
    tip=history['programme']['ledger_tip'];meta=history['programme']['metadata']
    ext='s180-extension-'+seventh+'.json';res='s180-reservation-'+seventh+'.json'
    old._verify_empty(store,seventh,binding(tip,tip['file_name']),binding(meta[ext],ext),binding(meta[res],res),None)
    require(not store._capture_pending and all(r['kind']=='RELEASED' for r in store._states.values()),
        'original custody remains incomplete')
    return dict(old_family_ids=[row[0] for row in rows]+[sixth,seventh],old_directory_empty=False,
        old_empty_family_ids=[row[0] for row in rows]+[seventh],old_admission_absent=False,
        old_attempted_family_preserved=True,old_recovered_custody_preserved=True,
        original_reservation_preserved=True,old_family_adopted=False,execution_authority=False)


def reserve_family(store):
    verify_old_empty(store)
    require(store.ext009_resolution_sha256 is None and store.family_id not in store._families,'fresh pre-admission family required')
    require(not os.path.lexists(store.working),'orphan working directory')
    for name in reservation._names(store):require(not os.path.lexists(store.root/'metadata'/name),'orphan reservation metadata')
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
