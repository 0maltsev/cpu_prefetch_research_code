"""D383: retain four unadmitted and one bound, unattempted reservation, create one fresh directory.

The original broker, ledger, quota, reservation/admission formats and capture
checks are unchanged. This qualified parent-only helper grants no capture.
"""
from dataclasses import asdict
import os
import stat

import stage17_s180_archive_custody_v1 as stores
import stage17_s180_archive_reservation_v1 as reservation
import stage17_s180_runtime_restart_v1 as restart
import stage17_s180_parent_v1 as parent

archive=reservation.archive
base=reservation.base
OLD_FAMILY='217fcb12e771dbe44b9028c1158c99d993a6e7f2c868076b940f1bae45dd8122'
OLD_RECORD=base.BoundFile('0000000000079869.json',767,'3e7ee44667508a2f438954b01d6af07f8f3a9f5e71e98238c836dd85e51b202a')
OLD_EXTENSION=base.BoundFile('s180-extension-'+OLD_FAMILY+'.json',938,'d8526dc2c54a24e91ae108864c196d3dfdc19c1eb0a8b0fd169c8456681901e4')
OLD_RESERVATION=base.BoundFile('s180-reservation-'+OLD_FAMILY+'.json',923,'71ddb26ddd245d9aef0d9576c8adcdd70a25397e153d5f29adcf0dfcd83020be')

SECOND_FAMILY='8b6249918f9f7aed11463e40257f6e458a21b3f1eb50912e1c21f50067ecca48'
SECOND_RECORD=base.BoundFile('0000000000079870.json',767,'5e5db28f63d26d287e165a51aaddaca5b95b1a67eccad2032902bc76afeab1f4')
SECOND_EXTENSION=base.BoundFile('s180-extension-'+SECOND_FAMILY+'.json',938,'9309cb6967b0c176cafd1bf2c3a62f0f1b0dbad497d457eaa73e0d1b9825681d')
SECOND_RESERVATION=base.BoundFile('s180-reservation-'+SECOND_FAMILY+'.json',923,'8ff1718fa60565992d086d3c90c9c64fa76cb5d1ddb408f1ad4ca39b70d836f4')

THIRD_FAMILY='304e93292a56c275ec8bb3850337fc37d904a99fb742dca72702e44f09f1cf31'
THIRD_RECORD=base.BoundFile('0000000000079871.json',767,'b21d16df0733b33a221ca3cc1a2d5f0c46843f1b9e327f9c9872141138f2da20')
THIRD_EXTENSION=base.BoundFile('s180-extension-'+THIRD_FAMILY+'.json',938,'7b55e64be1f3c646b6e52af99e37c42c6d2146c90c554f8a1dff288fcacf8242')
THIRD_RESERVATION=base.BoundFile('s180-reservation-'+THIRD_FAMILY+'.json',923,'d6596a732386988ac100d04cbcf4a513f51e6ceacf8818dceebc3fd186671908')

FOURTH_FAMILY='5a63e96fae01f87bd7b5115e9b37fa6887e0d947bfaf715d688862eb0a63464d'
FOURTH_RECORD=base.BoundFile('0000000000079872.json',767,'d528b169d7a1408ed89d574350167f9c3ef5a80e4550e47e1132286b19f69102')
FOURTH_EXTENSION=base.BoundFile('s180-extension-5a63e96fae01f87bd7b5115e9b37fa6887e0d947bfaf715d688862eb0a63464d.json',938,'bf84c669d721eb3781f66e0a5fff97e8ceaa334e0209f4e796e0c932e0865651')
FOURTH_RESERVATION=base.BoundFile('s180-reservation-5a63e96fae01f87bd7b5115e9b37fa6887e0d947bfaf715d688862eb0a63464d.json',923,'865e3b0223e9bb25913b4716b7fbe05321e599dabde8c4f4f12a5788e1250a9a')

FIFTH_FAMILY='3b4caa40f0062a7556e778ef57ea3b4d39282c5f0d913813d2e17ea81a8470ae'
FIFTH_RECORD=base.BoundFile('0000000000079873.json',767,'9f1c87bccd10413b42c760c07e0c624b2a85331139778621e4313caa8b0fc84c')
FIFTH_EXTENSION=base.BoundFile('s180-extension-3b4caa40f0062a7556e778ef57ea3b4d39282c5f0d913813d2e17ea81a8470ae.json',938,'1542a1cc622e26e4303d0ce7081ea432c9e864022117735a6b2f8f68c8fff76f')
FIFTH_RESERVATION=base.BoundFile('s180-reservation-3b4caa40f0062a7556e778ef57ea3b4d39282c5f0d913813d2e17ea81a8470ae.json',923,'c9564e37eeaa6f74e60b24a2955b8c5733faeef4325af2735e2f75f3f6d74ea3')
FIFTH_ADMISSION=base.BoundFile('s180-admission-3b4caa40f0062a7556e778ef57ea3b4d39282c5f0d913813d2e17ea81a8470ae.json',601,'6cc40a6034040a0234e1eb6def35a76440d693bafe2e673f30de5a5fca73fca9')
FIFTH_EXT009_SHA='c62759b3075a116797c6338878deef061a4937394c1ac8fa258fc02c75b501b0'


def require(ok,message):
    if not ok:raise base.CustodyError('S180 restart reservation: '+message)


def _verify_empty(store,family,record,extension,reservation_binding,admitted=None):
    old=store._families[family]
    require(old['storage_extension']==asdict(extension),'old extension binding changed')
    original=store.read_verified_record(record)
    require(original['kind']=='FAMILY' and original['artifact_id'] is None
        and original['payload']==old,'old original FAMILY record differs')
    for bound in (extension,reservation_binding):
        store._read_bound(store.root/'metadata'/bound.file_name,bound.binding(),store.limits.max_record_bytes)
    prior=archive.parse_json(store._read_bound(store.root/'metadata'/reservation_binding.file_name,
        reservation_binding.binding(),store.limits.max_record_bytes))
    directory=store.root/'working'/family;st=directory.stat(follow_symlinks=False)
    require(stat.S_ISDIR(st.st_mode) and st.st_uid==os.geteuid() and not st.st_mode&0o022
        and (st.st_dev,st.st_ino)==(old['device'],old['inode']),'old directory identity/owner changed')
    require(prior['family_id']==family and prior['family_record']==asdict(record)
        and prior['evidence_root_binding']==dict(absolute_path=str(directory),device=st.st_dev,inode=st.st_ino)
        and prior['admission_bound'] is False,'original unadmitted reservation differs')
    require(not any(directory.iterdir()) and not any(key.startswith(family+':') for key in store._states),
        'old reservation is not empty/unadmitted')
    require(not os.path.lexists(store.root/'metadata'/parent._attempt_name(family)),
        'old family attempt was already consumed')
    path=store.root/'metadata'/('s180-admission-'+family+'.json')
    if admitted is None:
        require(not os.path.lexists(path),'old reservation is not empty/unadmitted')
    else:
        raw=store._read_bound(path,admitted.binding(),store.limits.max_record_bytes);doc=archive.parse_json(raw)
        require(doc['family_id']==FIFTH_FAMILY==family and doc['ext009_resolution_sha256']==FIFTH_EXT009_SHA
            and doc['reservation']==asdict(reservation_binding) and doc['execution_authority'] is False,
            'original bound but unattempted admission differs')
    return original


def verify_old_empty(store,*,before_new_family=True):
    restart.approval();store._check()
    old_families={OLD_FAMILY,SECOND_FAMILY,THIRD_FAMILY,FOURTH_FAMILY,FIFTH_FAMILY}
    extensions={key for key,row in store._families.items() if row.get('storage_extension') is not None}
    require(len(old_families)==5 and old_families<=extensions and (extensions==old_families if before_new_family else
        extensions<=old_families|{store.family_id}),'only the exact old empty reservations may coexist')
    require(store.family_id not in old_families,'failed directory cannot be adopted')
    first=_verify_empty(store,OLD_FAMILY,OLD_RECORD,OLD_EXTENSION,OLD_RESERVATION)
    second=_verify_empty(store,SECOND_FAMILY,SECOND_RECORD,SECOND_EXTENSION,SECOND_RESERVATION)
    require(second['sequence']==first['sequence']+1 and second['previous_sha256']==OLD_RECORD.sha256,
        'original retained ledger chain differs')
    third=_verify_empty(store,THIRD_FAMILY,THIRD_RECORD,THIRD_EXTENSION,THIRD_RESERVATION)
    require(third['sequence']==second['sequence']+1 and third['previous_sha256']==SECOND_RECORD.sha256,
        'original retained third ledger chain differs')
    fourth=_verify_empty(store,FOURTH_FAMILY,FOURTH_RECORD,FOURTH_EXTENSION,FOURTH_RESERVATION)
    require(fourth['sequence']==third['sequence']+1 and fourth['previous_sha256']==THIRD_RECORD.sha256,
        'original retained fourth ledger chain differs')
    fifth=_verify_empty(store,FIFTH_FAMILY,FIFTH_RECORD,FIFTH_EXTENSION,FIFTH_RESERVATION,FIFTH_ADMISSION)
    require(fifth['sequence']==fourth['sequence']+1 and fifth['previous_sha256']==FOURTH_RECORD.sha256,
        'original retained fifth ledger chain differs')
    if before_new_family:
        require(store._sequence==fifth['sequence']+1 and store._previous==FIFTH_RECORD.sha256,
            'later ledger activity forbids another reservation')
    require(not store._capture_pending and all(s['kind']=='RELEASED' for s in store._states.values()),
        'prior custody is incomplete')
    return dict(old_family_id=OLD_FAMILY,old_family_ids=[OLD_FAMILY,SECOND_FAMILY,THIRD_FAMILY,FOURTH_FAMILY,FIFTH_FAMILY],
        original_reservation_preserved=True,old_directory_empty=True,
        old_admission_absent=False,old_bound_admission_preserved=True,old_family_adopted=False,execution_authority=False)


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
