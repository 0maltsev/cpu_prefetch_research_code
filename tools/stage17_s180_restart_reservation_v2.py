"""D384: preserve five empty originals and one recovered attempted family."""
from dataclasses import asdict
import os

import stage17_s180_restart_reservation_v1 as previous
import stage17_s180_runtime_restart_v2 as restart

archive = previous.archive
base = previous.base
reservation = previous.reservation
require = previous.require
SIXTH_FAMILY = restart.FAMILY


def verify_old_empty(store, *, before_new_family=True):
    """Historical API name; the sixth directory is explicitly NOT empty."""
    restart.approval(); store._check()
    rows = [(previous.OLD_FAMILY, previous.OLD_RECORD, previous.OLD_EXTENSION, previous.OLD_RESERVATION, None),
        (previous.SECOND_FAMILY, previous.SECOND_RECORD, previous.SECOND_EXTENSION, previous.SECOND_RESERVATION, None),
        (previous.THIRD_FAMILY, previous.THIRD_RECORD, previous.THIRD_EXTENSION, previous.THIRD_RESERVATION, None),
        (previous.FOURTH_FAMILY, previous.FOURTH_RECORD, previous.FOURTH_EXTENSION, previous.FOURTH_RESERVATION, None),
        (previous.FIFTH_FAMILY, previous.FIFTH_RECORD, previous.FIFTH_EXTENSION, previous.FIFTH_RESERVATION, previous.FIFTH_ADMISSION)]
    families = {r[0] for r in rows} | {SIXTH_FAMILY}
    extensions = {key for key, value in store._families.items() if value.get('storage_extension') is not None}
    require(len(families) == 6 and extensions == (families if before_new_family else families | {store.family_id}),
            'only six exact retained originals and the one fresh family may coexist')
    require(store.family_id not in families, 'old attempted/reserved family cannot be adopted')
    last = None
    for family, record, extension, bound, admitted in rows:
        current = previous._verify_empty(store, family, record, extension, bound, admitted)
        if last is not None:
            require(current['sequence'] == last[0]['sequence']+1 and current['previous_sha256'] == last[1].sha256,
                    'original retained ledger chain differs')
        last = current, record
    historical = restart._frozen(restart.HISTORY, restart.HISTORY_SHA)
    restart.verify_recovered_programme(historical, current_family=None if before_new_family else store.family_id)
    programme = historical['programme']
    name = f"{last[0]['sequence']+1:016d}.json"
    row = programme['ledger_records'][name]
    original = store.read_verified_record(base.BoundFile(name, row['size_bytes'], row['sha256']))
    require(original['kind'] == 'FAMILY' and original['previous_sha256'] == last[1].sha256
        and original['payload'] == store._families[SIXTH_FAMILY] == programme['family_record'],
        'exact sixth original FAMILY identity differs')
    require(not store._capture_pending and all(s['kind'] == 'RELEASED' for s in store._states.values()),
            'prior custody is incomplete')
    require({k: v for k, v in store._states.items() if k.startswith(SIXTH_FAMILY+':')}
            == programme['family_states'], 'sixth recovered artifact state differs')
    return dict(old_family_id=previous.OLD_FAMILY, old_family_ids=[r[0] for r in rows]+[SIXTH_FAMILY],
        original_reservation_preserved=True, old_directory_empty=False,
        old_empty_family_ids=[r[0] for r in rows], old_admission_absent=False,
        old_bound_admission_preserved=True, old_attempted_family_preserved=True,
        old_recovered_custody_preserved=True, old_family_adopted=False, execution_authority=False)


def reserve_family(store):
    verify_old_empty(store)
    require(store.ext009_resolution_sha256 is None and store.family_id not in store._families,
            'fresh pre-admission family required')
    require(not os.path.lexists(store.working), 'orphan working directory')
    for name in reservation._names(store):
        require(not os.path.lexists(store.root/'metadata'/name), 'orphan reservation/admission metadata')
    store._extension_binding = store.retain_metadata(reservation._names(store)[0],
        archive.canonical(reservation._extension(store)))
    store._reserving_directory = True
    try:
        base.ProgramStore.prepare_family(store, store.family_id)
    finally:
        store._reserving_directory = False
    document = dict(schema_version=reservation.RESERVATION_SCHEMA, family_id=store.family_id,
        program_scope_sha256=store.scope_sha256, storage_extension=asdict(store._extension_binding),
        family_record=asdict(store.ledger_binding()), evidence_root_binding=reservation._root(store),
        admission_bound=False, execution_authority=False, phase18_authority=False)
    binding = store.retain_metadata(reservation._names(store)[1], archive.canonical(document))
    verify_old_empty(store, before_new_family=False)
    return dict(document=document, binding=asdict(binding))
