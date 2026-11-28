"""Bounded read-only S180 identity/history audit; no registration or authority."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import stat
import time
import types

import stage17_public_namespace_audit_v1 as public

BLUEPRINT_SHA256 = "e95183365023a06b9da0d6cdff042bce556b9eb60c701dfb0f9e6df6ca22685c"
SCHEMA = "cpu-prefetch-stage17-s180-prospective-identities/1"
AUDIT_SCHEMA = "cpu-prefetch-stage17-s180-namespace-audit/1"
STAND_AUDIT_SCHEMA = "cpu-prefetch-stage17-s180-namespace-audit/9"
LEDGER_SCHEMA = "cpu-prefetch-stage17-formal-representation-ledger/1"
REQUIRED_PLANS = (*public.FAMILIES, public.PLAN_SHA,
    "4a0eb6531c93141b1215a5aa5c18bae0831a0d6f4d6e80f949856c77d9b9fda8",
    "36c15f402c7f20240da6b36472b9d0c56bcade8c1024604d0b1bd3deaef19a44")
EXTRA_PREPARATION_PREFIXES = ("q16c-configuration", "q16c-preparation", "d260-collection-preparation")
LOCAL_HISTORY_PREFIXES = ("stage17-q16c-", "stage17-d260-")
LEGACY_STDOUT_SHA256 = "37d26cfb0208d17f521f57ac7a208304b792c8c0062911d6c517a542fb764f30"
RETAINED_PLAN_SHA = '217fcb12e771dbe44b9028c1158c99d993a6e7f2c868076b940f1bae45dd8122'
RETAINED_PLAN_SIZE = 3285609
RETAINED_PROGRAM = 'local-authoring-cpuprefetchv5-23/formal-archive-program-1'
RETAINED_PLAN = 'local-authoring-cpuprefetchv5-32/s180-d369-1/source-author/plan.json'
RETAINED_OWNER = 0
RETAINED_RECORD = dict(file_name='0000000000079869.json',size_bytes=767,
    sha256='3e7ee44667508a2f438954b01d6af07f8f3a9f5e71e98238c836dd85e51b202a')
RETAINED_EXTENSION = dict(file_name='s180-extension-'+RETAINED_PLAN_SHA+'.json',size_bytes=938,
    sha256='d8526dc2c54a24e91ae108864c196d3dfdc19c1eb0a8b0fd169c8456681901e4')
RETAINED_RESERVATION = dict(file_name='s180-reservation-'+RETAINED_PLAN_SHA+'.json',size_bytes=923,
    sha256='71ddb26ddd245d9aef0d9576c8adcdd70a25397e153d5f29adcf0dfcd83020be')
RETAINED_APPROVAL = 'docs/evidence/stage17/PILOT-D372-ACCEPTED-20261125-01/owner-acceptance.json'
RETAINED_APPROVAL_SHA = 'ee5dd1db6088583ca539c355049594a37a9c4257242266b1ab9bbeb9e1561367'

SECOND_PLAN_SHA = '8b6249918f9f7aed11463e40257f6e458a21b3f1eb50912e1c21f50067ecca48'
SECOND_PLAN_SIZE = 3285609
SECOND_PLAN = 'local-authoring-cpuprefetchv5-32/s180-d375-1/source-author/plan.json'
SECOND_RECORD = dict(file_name='0000000000079870.json',size_bytes=767,
    sha256='5e5db28f63d26d287e165a51aaddaca5b95b1a67eccad2032902bc76afeab1f4')
SECOND_EXTENSION = dict(file_name='s180-extension-'+SECOND_PLAN_SHA+'.json',size_bytes=938,
    sha256='9309cb6967b0c176cafd1bf2c3a62f0f1b0dbad497d457eaa73e0d1b9825681d')
SECOND_RESERVATION = dict(file_name='s180-reservation-'+SECOND_PLAN_SHA+'.json',size_bytes=923,
    sha256='8ff1718fa60565992d086d3c90c9c64fa76cb5d1ddb408f1ad4ca39b70d836f4')
SECOND_APPROVAL = 'docs/evidence/stage17/PILOT-D375-ACCEPTED-20261125-01/owner-acceptance.json'
SECOND_APPROVAL_SHA = 'f5ece6d42bbee8e38e9a1e872ec645ceeeea6fb2c48eef737633ebe8828a0259'

THIRD_PLAN_SHA = '304e93292a56c275ec8bb3850337fc37d904a99fb742dca72702e44f09f1cf31'
THIRD_PLAN_SIZE = 3285609
THIRD_PLAN = 'local-authoring-cpuprefetchv5-32/s180-d378-1/source-author/plan.json'
THIRD_RECORD = dict(file_name='0000000000079871.json',size_bytes=767,
    sha256='b21d16df0733b33a221ca3cc1a2d5f0c46843f1b9e327f9c9872141138f2da20')
THIRD_EXTENSION = dict(file_name='s180-extension-'+THIRD_PLAN_SHA+'.json',size_bytes=938,
    sha256='7b55e64be1f3c646b6e52af99e37c42c6d2146c90c554f8a1dff288fcacf8242')
THIRD_RESERVATION = dict(file_name='s180-reservation-'+THIRD_PLAN_SHA+'.json',size_bytes=923,
    sha256='d6596a732386988ac100d04cbcf4a513f51e6ceacf8818dceebc3fd186671908')
THIRD_APPROVAL = 'docs/evidence/stage17/PILOT-D378-ACCEPTED-20261125-01/owner-acceptance.json'
THIRD_APPROVAL_SHA = '26c0b2c7c655769bc48730bb8acc95ae54966913052a5888d6477a21dc1b561d'

FOURTH_PLAN_SHA='5a63e96fae01f87bd7b5115e9b37fa6887e0d947bfaf715d688862eb0a63464d'
FOURTH_PLAN_SIZE=3285609
FOURTH_PLAN='local-authoring-cpuprefetchv5-32/s180-d380-1/source-author/plan.json'
FOURTH_RECORD={'file_name': '0000000000079872.json', 'size_bytes': 767, 'sha256': 'd528b169d7a1408ed89d574350167f9c3ef5a80e4550e47e1132286b19f69102'}
FOURTH_EXTENSION={'file_name': 's180-extension-5a63e96fae01f87bd7b5115e9b37fa6887e0d947bfaf715d688862eb0a63464d.json', 'size_bytes': 938, 'sha256': 'bf84c669d721eb3781f66e0a5fff97e8ceaa334e0209f4e796e0c932e0865651'}
FOURTH_RESERVATION={'file_name': 's180-reservation-5a63e96fae01f87bd7b5115e9b37fa6887e0d947bfaf715d688862eb0a63464d.json', 'size_bytes': 923, 'sha256': '865e3b0223e9bb25913b4716b7fbe05321e599dabde8c4f4f12a5788e1250a9a'}
FOURTH_APPROVAL='docs/evidence/stage17/PILOT-D380-ACCEPTED-20261126-01/owner-acceptance.json'
FOURTH_APPROVAL_SHA='c9b94d6e9e51e7e02f047588aed1c442f7b18d6e237ff050e3c0552138cd1313'

FIFTH_PLAN_SHA='3b4caa40f0062a7556e778ef57ea3b4d39282c5f0d913813d2e17ea81a8470ae'
FIFTH_PLAN_SIZE=3285609
FIFTH_PLAN='local-authoring-cpuprefetchv5-32/s180-d381-1/source-author/plan.json'
FIFTH_RECORD={'file_name': '0000000000079873.json', 'size_bytes': 767, 'sha256': '9f1c87bccd10413b42c760c07e0c624b2a85331139778621e4313caa8b0fc84c'}
FIFTH_EXTENSION={'file_name': 's180-extension-3b4caa40f0062a7556e778ef57ea3b4d39282c5f0d913813d2e17ea81a8470ae.json', 'size_bytes': 938, 'sha256': '1542a1cc622e26e4303d0ce7081ea432c9e864022117735a6b2f8f68c8fff76f'}
FIFTH_RESERVATION={'file_name': 's180-reservation-3b4caa40f0062a7556e778ef57ea3b4d39282c5f0d913813d2e17ea81a8470ae.json', 'size_bytes': 923, 'sha256': 'c9564e37eeaa6f74e60b24a2955b8c5733faeef4325af2735e2f75f3f6d74ea3'}
FIFTH_ADMISSION={'file_name': 's180-admission-3b4caa40f0062a7556e778ef57ea3b4d39282c5f0d913813d2e17ea81a8470ae.json', 'size_bytes': 601, 'sha256': '6cc40a6034040a0234e1eb6def35a76440d693bafe2e673f30de5a5fca73fca9'}
FIFTH_APPROVAL='docs/evidence/stage17/PILOT-D381-ACCEPTED-20261126-01/owner-acceptance.json'
FIFTH_APPROVAL_SHA='8976af58f9f8daae12744fb31ff0f861a1d48cf2b90e5c639feeda480cc807c4'
FIFTH_EXT009_SHA='c62759b3075a116797c6338878deef061a4937394c1ac8fa258fc02c75b501b0'


SIXTH_PLAN_SHA='8bd837444c061e43b75ccd0dfa6ba2e93fa7d222d7288f3ded58c204c6af956d'
SIXTH_PLAN_SIZE=3285609
SIXTH_PLAN='local-authoring-cpuprefetchv5-32/s180-d383-1/source-author/plan.json'
SIXTH_RECORD={'file_name': '0000000000079874.json', 'size_bytes': 767, 'sha256': '2c3882e702e7efc13995e0c5bd1f722633b1a9d372deeca40ade73057f4d1be4'}
SIXTH_EXTENSION={'size_bytes': 938, 'sha256': 'a4939d0a36aed7df1809830de6ddc5d0648be427509c339e697876ce3171c4b6', 'file_name': 's180-extension-8bd837444c061e43b75ccd0dfa6ba2e93fa7d222d7288f3ded58c204c6af956d.json'}
SIXTH_RESERVATION={'size_bytes': 923, 'sha256': '34dc16ca38b2d3cf2373252d38547334c2b1cc3b6d893e339ac7309a7a2b1c8a', 'file_name': 's180-reservation-8bd837444c061e43b75ccd0dfa6ba2e93fa7d222d7288f3ded58c204c6af956d.json'}
SIXTH_ADMISSION={'size_bytes': 601, 'sha256': '6b606818c2a5ac1e5ea8132fe6dac6a4430773176daf988ba8119310334ab93a', 'file_name': 's180-admission-8bd837444c061e43b75ccd0dfa6ba2e93fa7d222d7288f3ded58c204c6af956d.json'}
SIXTH_EXT009_SHA='d15e9e28615174dbd5960448192275c1b11d85455b509347463e39a9c5969c26'
SIXTH_APPROVAL='docs/evidence/stage17/PILOT-D383-ACCEPTED-20261126-01/owner-acceptance.json'
SIXTH_APPROVAL_SHA='30c22e39e90b13fefb1b4ba0e8a44f0f5da6aaefcec1ca558067e15438ed37be'
RECOVERED_TIP={'file_name': '0000000000079949.json', 'sha256': '01a2413cdb2b7387a213bbc468badd6b875c34ec6dac50cbccb9d549804c5fc6', 'size_bytes': 667}
RECOVERED_HISTORY='docs/evidence/stage17/PILOT-D384-PREPARATION-20261126-01/recovered-originals.json'
RECOVERED_HISTORY_SHA='72aedaed90d5a01974a3b531c24c11d0e315ea983cf67d39682b90ef5719db98'

SEVENTH_PLAN_SHA='0dad8f966ef90c272d49371bfc059a2bab8cf79a44b99751015f426da4067387'
SEVENTH_PLAN_SIZE=3286509
SEVENTH_PLAN='local-authoring-cpuprefetchv5-32/s180-d384-1/source-author/plan.json'
SEVENTH_RECORD={'file_name': '0000000000079950.json', 'size_bytes': 767, 'sha256': '38ee270105afb4da18d99f398361d18535a5d1fad7820aff529b42be0e651163'}
SEVENTH_EXTENSION={'file_name': 's180-extension-0dad8f966ef90c272d49371bfc059a2bab8cf79a44b99751015f426da4067387.json', 'size_bytes': 938, 'sha256': '62f04df39ca5579a0bff3ff654476546600950c63bd0e37f44db0f9426bc3320'}
SEVENTH_RESERVATION={'file_name': 's180-reservation-0dad8f966ef90c272d49371bfc059a2bab8cf79a44b99751015f426da4067387.json', 'size_bytes': 923, 'sha256': 'fb91f146558f05891e5ee974eaa55b2497025c4da3776f16bd5a04e7530e03de'}
SEVENTH_APPROVAL='docs/evidence/stage17/PILOT-D384-ACCEPTED-20261126-01/owner-acceptance.json'
SEVENTH_APPROVAL_SHA='57915d3362ec16c01a2715014e74b9e53b0f5a83a5d4c928ecc251ef86fa054e'


EIGHTH_PLAN_SHA='bbaaa8b5201f27221361566929bd6e89ad792706fe2fbd94f2d92bd435df1ef6'
EIGHTH_PLAN_SIZE=3286509
EIGHTH_PLAN='local-authoring-cpuprefetchv5-32/s180-d385-1/source-author/plan.json'
EIGHTH_RECORD={'file_name': '0000000000079951.json', 'sha256': '27c2279b6c5cad78992c0d0b2c7b07d08c5fdb5534fda7e3531fc5dd1eec77d8', 'size_bytes': 767}
EIGHTH_APPROVAL='docs/evidence/stage17/PILOT-D385-ACCEPTED-20261127-01/owner-acceptance.json'
EIGHTH_APPROVAL_SHA='e4bafca2029639e3c941671e046824ae5b4d803b97ea0a15f38c77f8b4163e99'
EIGHTH_HISTORY='docs/evidence/stage17/PILOT-D386-PREPARATION-20261128-01/failed-originals.json'
EIGHTH_HISTORY_SHA='f4f9e58d1131cf25a92dbef678a8f03b2e592259e7f175f55db15f3c3efaf3ba'
EIGHTH_TIP={'file_name': '0000000000093197.json', 'sha256': '2e30989b9f17da40cac164bc9888d5e741122dec03a7ae42af2606ab13d5ec9e', 'size_bytes': 669}
EIGHTH_EXT009_SHA='a5196118e38b82704832392ec27cb4fddd07fb5c4966cf05ade7d6d1dccd2b0f'
EIGHTH_EXTENSION={'file_name': 's180-extension-bbaaa8b5201f27221361566929bd6e89ad792706fe2fbd94f2d92bd435df1ef6.json', 'size_bytes': 938, 'sha256': '690de3bab8f1e6a3b0ec7e82c5d2e1527292dcef45270da88c23321497e64068'}
EIGHTH_RESERVATION={'file_name': 's180-reservation-bbaaa8b5201f27221361566929bd6e89ad792706fe2fbd94f2d92bd435df1ef6.json', 'size_bytes': 923, 'sha256': '08b06f381ee8ee3b0260f09ed0d1d2ccb958e68f9996a6be16188edbb7bc99d4'}
EIGHTH_ADMISSION={'file_name': 's180-admission-bbaaa8b5201f27221361566929bd6e89ad792706fe2fbd94f2d92bd435df1ef6.json', 'size_bytes': 601, 'sha256': 'e9ea73f3939d9b4438e23509c24d4148acec98cc0fa1b9e13517ae1208fbcce7'}

def sha(value):
    return hashlib.sha256(public.canonical(value)).hexdigest()


def planned_identities(blueprint):
    public.require(sha(blueprint) == BLUEPRINT_SHA256, "exact frozen S180 blueprint required")
    root = blueprint["blueprint_id"] + "/PILOT"
    master = blueprint["blueprint_id"] + ":MASTER"
    rows = sorted(blueprint["captures"], key=lambda r:r["execution_ordinal"])
    arena, node, schedules, source_rows, seen = set(), set(), set(), [], set()
    runs = []
    for row in rows:
        arena.add(row["arena_namespace"]);node.add(row["node_order_namespace"])
        runs.append(dict(cell_ordinal=row["cell_ordinal"],execution_ordinal=row["execution_ordinal"],
            measurement_run_id=row["run_id"],warmup_run_id=row["warmup_run_id"]))
        key = row["placement"],row["working_set_class"],row["load_level"]
        if key in seen:
            continue
        seen.add(key)
        for phase in ("warmup","measurement"):
            namespace = row[phase+"_schedule_namespace"]
            schedules.add(namespace)
            source_rows.append(dict(placement=key[0],working_set_class=key[1],load_level=key[2],phase=phase,
                namespace_id=namespace,parent_namespace_id=root,seed_id=master,schedule_id=namespace,
                artifact_id=namespace+"/ORIGINAL-U64BE",envelope_artifact_id=namespace+"/ENVELOPE",
                derivation_artifact_id=namespace+"/DERIVATION",derivation_record_id=namespace+"/DERIVATION-RECORD"))
    ordering = [root+"/repetition-0/hardware-order",root+"/repetition-0/H0/cell-order",root+"/repetition-0/H1/cell-order"]
    public.require(len(arena) == len(node) == 6 and len(schedules) == 36 and len(runs) == 180,
                   "complete S180 identities required")
    return dict(schema_version=SCHEMA,blueprint_sha256=BLUEPRINT_SHA256,stand_id=blueprint["stand_id"],
        namespace_root=root,master_seed=dict(seed_id=master,seed_hex=blueprint["master_seed_hex"]),
        namespaces=dict(arena=sorted(arena),node_order=sorted(node),schedule=sorted(schedules),ordering=ordering),
        runs=runs,sources=source_rows,registration_performed=False,source_generation_performed=False,
        execution_authority=False,phase18_authority=False)


class Matcher:
    def __init__(self, blueprint, limits):
        self.identities = planned_identities(blueprint)
        self.prefix = blueprint["blueprint_id"]
        self.seed = blueprint["master_seed_hex"]
        self.number = int(self.seed,16)
        self.numbers = re.compile(r"(?<![A-Za-z0-9_])(?:0[xX][0-9a-fA-F]{1,64}|[0-9a-fA-F]{64}|[0-9]{1,78})(?![A-Za-z0-9_])")
        self.registered_plans = set()
        self.legacy_wrapped_stdout = set()
        self.deadline = time.monotonic()+limits.wall_seconds

    def _before(self):
        public.require(time.monotonic() < self.deadline, "namespace matcher wall deadline")

    def text(self,value):
        self._before()
        found = {"identity_family:"+self.prefix} if self.prefix in value else set()
        for i, match in enumerate(self.numbers.finditer(value)):
            if i % 256 == 0:self._before()
            token = match.group()
            bases = (16,) if token.lower().startswith("0x") or re.search("[a-fA-F]",token) else (10,16)
            if any(int(token,base) == self.number for base in bases):found.add("numeric_seed:"+self.seed)
        return found

    def inspect(self,raw,lines=False,limits=public.Limits()):
        trailer_matches=set()
        if hashlib.sha256(raw).hexdigest() == LEGACY_STDOUT_SHA256:
            # One exact historical diagnostic stdout artifact, not permission
            # to ignore trailing data in JSON or hide an unrecognized wrapper.
            parts=raw.splitlines()
            public.require(not lines and len(parts)==2 and parts[1]==b"scratch_roots 10",
                           "legacy diagnostic stdout framing differs")
            trailer_matches=self.text(parts[1].decode("ascii"))
            raw=parts[0]
            self.legacy_wrapped_stdout.add(LEGACY_STDOUT_SHA256)
        text = raw.decode("utf-8",errors="strict")
        records = (line for line in text.splitlines() if line.strip()) if lines else (text,)
        found, plans, nodes, count = set(trailer_matches), set(), 0, 0
        for record in records:
            self._before();count += 1
            pending = [(public.parse(record),0)]
            while pending:
                value, depth = pending.pop();nodes += 1
                if nodes % 256 == 0:self._before()
                public.require(nodes <= limits.max_json_nodes and depth <= limits.max_depth,"JSON node/depth bound")
                if type(value) is str:
                    found.update(self.text(value))
                    # Decode an embedded JSON document too; escaped keys/values
                    # in serialized originals cannot hide an identity or seed.
                    if value.lstrip().startswith(("{","[")):
                        try:embedded = public.parse(value)
                        except (ValueError,RecursionError):continue
                        pending.append((embedded,depth+1))
                elif type(value) is int and value == self.number:
                    found.add("numeric_seed:"+self.seed)
                elif type(value) is dict:
                    version = value.get("schema_version","")
                    if (value.get("action_id") in ("Q16a","Q16b","Q16c","Q17")
                            and type(value.get("captures")) is list and type(version) is str
                            and version.startswith("cpu-prefetch-stage17-formal-")):
                        plans.add(sha(value))
                    if version == LEDGER_SCHEMA and value.get("kind") == "FAMILY":
                        payload=value.get("payload")
                        public.require(type(payload) is dict and type(payload.get("family_id")) is str
                            and re.fullmatch("[0-9a-f]{64}",payload["family_id"]),"malformed archive FAMILY metadata")
                        self.registered_plans.add(payload["family_id"])
                    pending.extend((v,depth+1) for pair in value.items() for v in pair)
                elif type(value) is list:
                    pending.extend((v,depth+1) for v in value)
        public.require(count > 0,"empty JSONL")
        return sorted(found),sorted(plans)


def _clone(function,scope):
    result=types.FunctionType(function.__code__,scope,function.__name__,function.__defaults__,function.__closure__)
    result.__kwdefaults__=function.__kwdefaults__
    return result


def _retained_history(base,blueprint,matcher,read,children,snapshot,limits,*,second=False,third=False,fourth=False,fifth=False,sixth=False,seventh=False,eighth=False,tip=None):
    """Recognize one member of the exact retained chain; keep public collisions.

    Require exact protected bytes, an empty unadmitted directory and known tip.
    Identity matches in this original remain visible in the separate review.
    The original collision scanner and every other missing-plan gate stay intact.
    """
    family,plan_path,plan_size=(SECOND_PLAN_SHA,SECOND_PLAN,SECOND_PLAN_SIZE) if second else (RETAINED_PLAN_SHA,RETAINED_PLAN,RETAINED_PLAN_SIZE)
    record_ref,extension_ref,reservation_ref=(SECOND_RECORD,SECOND_EXTENSION,SECOND_RESERVATION) if second else (RETAINED_RECORD,RETAINED_EXTENSION,RETAINED_RESERVATION)
    approval_ref,approval_sha,decision=(SECOND_APPROVAL,SECOND_APPROVAL_SHA,'D375') if second else (RETAINED_APPROVAL,RETAINED_APPROVAL_SHA,'D372')
    if third:
        family,plan_path,plan_size=THIRD_PLAN_SHA,THIRD_PLAN,THIRD_PLAN_SIZE
        record_ref,extension_ref,reservation_ref=THIRD_RECORD,THIRD_EXTENSION,THIRD_RESERVATION
        approval_ref,approval_sha,decision=THIRD_APPROVAL,THIRD_APPROVAL_SHA,'D378'
    if fourth:
        family,plan_path,plan_size=FOURTH_PLAN_SHA,FOURTH_PLAN,FOURTH_PLAN_SIZE
        record_ref,extension_ref,reservation_ref=FOURTH_RECORD,FOURTH_EXTENSION,FOURTH_RESERVATION
        approval_ref,approval_sha,decision=FOURTH_APPROVAL,FOURTH_APPROVAL_SHA,'D380'
    if fifth:
        family,plan_path,plan_size=FIFTH_PLAN_SHA,FIFTH_PLAN,FIFTH_PLAN_SIZE
        record_ref,extension_ref,reservation_ref=FIFTH_RECORD,FIFTH_EXTENSION,FIFTH_RESERVATION
        approval_ref,approval_sha,decision=FIFTH_APPROVAL,FIFTH_APPROVAL_SHA,'D381'
    if sixth:
        family,plan_path,plan_size=SIXTH_PLAN_SHA,SIXTH_PLAN,SIXTH_PLAN_SIZE
        record_ref,extension_ref,reservation_ref=SIXTH_RECORD,SIXTH_EXTENSION,SIXTH_RESERVATION
        approval_ref,approval_sha,decision=SIXTH_APPROVAL,SIXTH_APPROVAL_SHA,'D383'
    if seventh:
        family,plan_path,plan_size=SEVENTH_PLAN_SHA,SEVENTH_PLAN,SEVENTH_PLAN_SIZE
        record_ref,extension_ref,reservation_ref=SEVENTH_RECORD,SEVENTH_EXTENSION,SEVENTH_RESERVATION
        approval_ref,approval_sha,decision=SEVENTH_APPROVAL,SEVENTH_APPROVAL_SHA,'D384'
    tip=record_ref if tip is None else tip
    if eighth:
        family,plan_path,plan_size=EIGHTH_PLAN_SHA,EIGHTH_PLAN,EIGHTH_PLAN_SIZE
        record_ref,extension_ref,reservation_ref=EIGHTH_RECORD,EIGHTH_EXTENSION,EIGHTH_RESERVATION
        approval_ref,approval_sha,decision=EIGHTH_APPROVAL,EIGHTH_APPROVAL_SHA,'D385'
    approval_path=Path(__file__).resolve().parents[1]/approval_ref
    approval_raw=read(approval_path)
    public.require(hashlib.sha256(approval_raw).hexdigest()==approval_sha,'exact retained-plan approval required')
    approval=public.parse(approval_raw)
    public.require(approval['approved'] is True and approval['decision']==decision
        and approval['source_generation_authorized'] is False and approval['measurement_captures']==180,
        'retained-plan approval scope differs')
    program=Path(base)/RETAINED_PROGRAM
    def original(path,expected):
        raw=read(path);st=path.stat(follow_symlinks=False)
        public.require(st.st_uid==RETAINED_OWNER and st.st_nlink==1 and not st.st_mode&0o022,
            'retained historical original protection differs')
        public.require(len(raw)==expected['size_bytes'] and hashlib.sha256(raw).hexdigest()==expected['sha256'],
            'retained historical original bytes differ: '+str(path))
        return public.parse(raw)
    record=original(program/'ledger'/record_ref['file_name'],record_ref)
    original(program/'metadata'/extension_ref['file_name'],extension_ref)
    reservation=original(program/'metadata'/reservation_ref['file_name'],reservation_ref)
    public.require(record['kind']=='FAMILY' and record['artifact_id'] is None
        and record['payload']['family_id']==family
        and record['payload']['storage_extension']==extension_ref,'exact original retained FAMILY required')
    ledger=children(program/'ledger',limits.max_entries)
    public.require(record['sequence']==int(Path(record_ref['file_name']).stem) and len(ledger)==int(Path(tip['file_name']).stem)+1
        and max(p.name for p in ledger)==tip['file_name'],'later ledger activity forbids retained-plan review')
    if second:
        public.require(record['sequence']==int(Path(RETAINED_RECORD['file_name']).stem)+1
            and record['previous_sha256']==RETAINED_RECORD['sha256'],'original retained ledger chain differs')
    if third:
        public.require(record['sequence']==int(Path(SECOND_RECORD['file_name']).stem)+1
            and record['previous_sha256']==SECOND_RECORD['sha256'],'original retained third ledger chain differs')
    if fourth:
        public.require(record['sequence']==int(Path(THIRD_RECORD['file_name']).stem)+1
            and record['previous_sha256']==THIRD_RECORD['sha256'],'original retained fourth ledger chain differs')
    if fifth:
        public.require(record['sequence']==int(Path(FOURTH_RECORD['file_name']).stem)+1
            and record['previous_sha256']==FOURTH_RECORD['sha256'],'original retained fifth ledger chain differs')
    if sixth:
        public.require(record['sequence']==int(Path(FIFTH_RECORD['file_name']).stem)+1
            and record['previous_sha256']==FIFTH_RECORD['sha256'],'original recovered sixth ledger link differs')
    if seventh:
        public.require(record['sequence']==int(Path(RECOVERED_TIP['file_name']).stem)+1
            and record['previous_sha256']==RECOVERED_TIP['sha256'],'original seventh ledger link differs')
    if eighth:
        public.require(record['sequence']==int(Path(SEVENTH_RECORD['file_name']).stem)+1
            and record['previous_sha256']==SEVENTH_RECORD['sha256'],'original eighth ledger link differs')
    directory=program/'working'/family;snapshot(directory);st=directory.stat(follow_symlinks=False)
    public.require(stat.S_ISDIR(st.st_mode) and st.st_uid==RETAINED_OWNER and not st.st_mode&0o022
        and (st.st_dev,st.st_ino)==(record['payload']['device'],record['payload']['inode']),
        'original retained directory identity differs')
    consumption=[]
    if sixth or eighth:
        history_path=EIGHTH_HISTORY if eighth else RECOVERED_HISTORY
        history_sha=EIGHTH_HISTORY_SHA if eighth else RECOVERED_HISTORY_SHA
        frozen=(Path(__file__).resolve().parents[1]/history_path).read_bytes()
        public.require(len(frozen)<=(16*1024**2 if eighth else 1024**2) and hashlib.sha256(frozen).hexdigest()==history_sha,
            'exact recovered original binding required')
        history=public.parse(frozen);prior=history['programme']
        public.require({p.name for p in children(directory,limits.max_entries)}==set(prior['working_files']),
            'recovered original output inventory differs')
        for name,row in prior['working_files'].items():original(directory/name,row)
        for folder,key in (('ledger','ledger_records'),('metadata','metadata')):
            for name,row in prior[key].items():
                path=program/folder/name;original(path,row)
                consumption.append(dict(path=str(path),size_bytes=row['size_bytes'],sha256=row['sha256']))
        for row in prior['archive_epochs']:
            path=Path(row['path']);public.require(path.parent==program/'archives','recovered archive namespace differs')
            snapshot(path);current=path.stat(follow_symlinks=False)
            observed=dict(device=current.st_dev,inode=current.st_ino,size_bytes=current.st_size,
                mtime_ns=current.st_mtime_ns,ctime_ns=current.st_ctime_ns,nlink=current.st_nlink,
                uid=current.st_uid,gid=current.st_gid,mode=current.st_mode&0o777)
            public.require(observed=={key:row[key] for key in observed},'recovered archive identity changed')
        public.require(prior['no_pending_custody'] is True and prior['all_states_released'] is True
            and ((prior['family_states_count']==179*8 and len(prior['archive_epochs'])==179*8) if eighth
                else (len(prior['family_states'])==8 and all(r['kind']=='RELEASED' for r in prior['family_states'].values()))),
            'exact failed capture is not fully retained')
    else:
        public.require(not children(directory,limits.max_entries),'retained directory is not empty and unadmitted')
    admission_path=program/'metadata'/('s180-admission-'+family+'.json')
    if fifth or sixth or eighth:
        bound=original(admission_path,EIGHTH_ADMISSION if eighth else SIXTH_ADMISSION if sixth else FIFTH_ADMISSION)
        public.require(bound['family_id']==family and bound['ext009_resolution_sha256']==(EIGHTH_EXT009_SHA if eighth else SIXTH_EXT009_SHA if sixth else FIFTH_EXT009_SHA)
            and bound['reservation']==reservation_ref and bound['execution_authority'] is False,
            'exact original bound but unattempted admission required')
        from stage17_s180_parent_v1 import _attempt_name
        if not (sixth or eighth):
            public.require(not os.path.lexists(program/'metadata'/_attempt_name(family)),
                'retained fifth native attempt was already consumed')
        else:
            public.require(os.path.lexists(program/'metadata'/_attempt_name(family)),
                'recovered attempted family lost its original attempt')
    else:public.require(not os.path.lexists(admission_path),'retained directory is not empty and unadmitted')
    public.require(reservation['family_id']==family and reservation['admission_bound'] is False
        and reservation['family_record']==record_ref and reservation['storage_extension']==extension_ref
        and reservation['evidence_root_binding']==dict(absolute_path=str(directory),device=st.st_dev,inode=st.st_ino),
        'original retained reservation differs')
    path=Path(base)/plan_path
    raw=read(path)
    st=path.stat(follow_symlinks=False)
    public.require(st.st_uid==RETAINED_OWNER and st.st_nlink==1 and not st.st_mode&0o022,
        'retained original plan protection differs')
    public.require(len(raw)==plan_size and hashlib.sha256(raw).hexdigest()==family,
        'exact original retained S180 plan bytes required')
    plan=public.parse(raw)
    public.require(public.canonical(plan)==raw and plan['schema_version']=='cpu-prefetch-stage17-s180-session-plan/1'
        and sha(plan['blueprint'])==sha(blueprint) and len(plan['captures'])==180,'retained original plan scope differs')
    original_matches,_=matcher.inspect(raw,limits=limits)
    return dict(plan_binding=public.binding(path,raw),approval_binding=public.binding(approval_path,approval_raw),
        original_identity_matches=original_matches,old_directory_empty=not (sixth or eighth),old_admission_absent=not (fifth or sixth or eighth),old_bound_admission_preserved=fifth or sixth or eighth,
        old_attempted_family_preserved=sixth or eighth,reviewed_consumption_bindings=consumption,
        historical_plan_accepted=True,global_unused_claim=False,execution_authority=False,phase18_authority=False)


def classify_recovered_matches(result,reviews):
    """Keep exact failed consumption visible; unknown collisions still block."""
    allowed={(row['path'],row['size_bytes'],row['sha256']) for review in reviews
        if review.get('old_attempted_family_preserved') is True
        for row in review.get('reviewed_consumption_bindings',[])}
    accepted=[];remaining=[]
    for item in result['matches']:
        key=(item['path'],item['size_bytes'],item['sha256'])
        if key in allowed:
            accepted.append(dict(item,reason='EXACT_RECOVERED_FAILED_S180_CONSUMPTION_NOT_ADOPTED',
                scientific_credit=0,global_unused_claim=False))
        else:remaining.append(item)
    result['matches']=remaining
    result['retained_failed_consumption_matches']=accepted


def audit(mode,base,blueprint,*,limits=public.Limits()):
    """All selected public history, no caller exclusions or unused assertions.

    This is a bounded history observation, not namespace registration, a global
    no-collision proof or a substitute for the qualified producer/profile.
    """
    matcher=Matcher(blueprint,limits)
    snapshots={}
    def snapshot(path):
        public.absolute(path)
        st=path.lstat()
        value=(*public.stamp(st),st.st_mode,st.st_uid)
        public.require(snapshots.setdefault(path,value) == value,"public metadata changed between references")
    def children(path,maximum):
        snapshot(path)
        result=public.bounded_children(path,maximum)
        snapshot(path)
        return result
    def read_metadata(path,maximum):
        snapshot(path)
        result=public.read_metadata(path,maximum)
        snapshot(path)
        return result
    scope={**vars(public),"FAMILIES":REQUIRED_PLANS,"LOCAL_EXCLUSIONS":(),"STAND_EXCLUSIONS":(),
        "PREPARATION_PREFIXES":(*public.PREPARATION_PREFIXES,*EXTRA_PREPARATION_PREFIXES),
        "bounded_children":children,"read_metadata":read_metadata}
    original_roots=_clone(public.selected_roots,scope)
    def selected_roots(selected_mode,selected_base,selected_limits):
        roots=original_roots(selected_mode,selected_base,selected_limits)
        if selected_mode == "local":
            build=Path(selected_base)/"build"
            if build.exists():
                roots.extend(p for p in children(build,selected_limits.max_entries)
                    if p.name.startswith(LOCAL_HISTORY_PREFIXES))
        public.require(0 < len(set(roots)) <= selected_limits.max_roots,"metadata root bound")
        return sorted(set(roots))
    scope["selected_roots"]=selected_roots
    scope["exclusions"]=_clone(public.exclusions,scope)
    result=_clone(public.audit,scope)(mode,Path(base),matcher,limits)
    review=None;extra=dict(reads=0,bytes=0);original_checked_bytes=result['checked_bytes']
    def read_extra(path):
        matcher._before()
        public.require(result['attempted_file_reads']+extra['reads']<limits.max_files,'supplemental metadata file count bound')
        public.require(result['visited_entries']+extra['reads']<limits.max_entries,'supplemental metadata entry bound')
        extra['reads']+=1
        remaining=limits.max_total_bytes-result['checked_bytes']-extra['bytes']
        raw=read_metadata(path,min(limits.max_file_bytes,remaining));extra['bytes']+=len(raw)
        return raw
    reviews=[]
    if mode=='stand' and RETAINED_PLAN_SHA in matcher.registered_plans:
        try:
            has_second=SECOND_PLAN_SHA in matcher.registered_plans
            has_third=THIRD_PLAN_SHA in matcher.registered_plans
            has_fourth=FOURTH_PLAN_SHA in matcher.registered_plans
            has_fifth=FIFTH_PLAN_SHA in matcher.registered_plans
            has_eighth=EIGHTH_PLAN_SHA in matcher.registered_plans
            has_seventh=SEVENTH_PLAN_SHA in matcher.registered_plans
            has_sixth=SIXTH_PLAN_SHA in matcher.registered_plans
            public.require(not has_eighth or has_seventh,'eighth original omits preceding seventh family')
            public.require(not has_seventh or has_sixth,'seventh original omits recovered sixth family')
            public.require(not has_sixth or has_fifth,'sixth original omits preceding retained family')
            public.require(not has_fifth or has_fourth,'fifth original omits preceding retained family')
            public.require(not has_fourth or has_third,'fourth original omits preceding retained family')
            public.require(not has_third or has_second,'third original omits preceding retained family')
            tip=EIGHTH_TIP if has_eighth else SEVENTH_RECORD if has_seventh else RECOVERED_TIP if has_sixth else FIFTH_RECORD if has_fifth else FOURTH_RECORD if has_fourth else THIRD_RECORD if has_third else SECOND_RECORD if has_second else RETAINED_RECORD
            review=_retained_history(base,blueprint,matcher,read_extra,children,snapshot,limits,
                tip=tip)
            reviews=[review]
            if has_second:reviews.append(_retained_history(base,blueprint,matcher,read_extra,children,snapshot,limits,second=True,tip=tip))
            if has_third:reviews.append(_retained_history(base,blueprint,matcher,read_extra,children,snapshot,limits,third=True,tip=tip))
            if has_fourth:reviews.append(_retained_history(base,blueprint,matcher,read_extra,children,snapshot,limits,fourth=True,tip=tip))
            if has_fifth:reviews.append(_retained_history(base,blueprint,matcher,read_extra,children,snapshot,limits,fifth=True,tip=tip))
            if has_sixth:reviews.append(_retained_history(base,blueprint,matcher,read_extra,children,snapshot,limits,sixth=True,tip=tip))
            if has_seventh:reviews.append(_retained_history(base,blueprint,matcher,read_extra,children,snapshot,limits,seventh=True,tip=tip))
            if has_eighth:reviews.append(_retained_history(base,blueprint,matcher,read_extra,children,snapshot,limits,eighth=True,tip=tip))
            for item in reviews:
                result['historical_plan_sha256']=sorted(set(result['historical_plan_sha256'])|{item['plan_binding']['sha256']})
                result['checked_inventory'].append(dict(item['plan_binding'],metadata_status='EXACT_APPROVED_RETAINED_S180_PLAN'))
                result['checked_bytes']+=item['plan_binding']['size_bytes']
            public.require(len(result['checked_inventory'])<=limits.max_files,'metadata file count bound')
        except (OSError,ValueError,KeyError,TypeError) as error:
            result['errors'].append(dict(path='<retained-s180-plan-review>',reason=str(error)))
    classify_recovered_matches(result,reviews)
    result['checked_files']=len(result['checked_inventory'])
    result['checked_inventory_sha256']=public.sha(public.canonical(result['checked_inventory']))
    result['supplemental_metadata_reads']=extra['reads'];result['supplemental_metadata_bytes']=extra['bytes']
    result['attempted_file_reads']+=extra['reads']
    result['total_metadata_bytes_read']=original_checked_bytes+extra['bytes']
    result['retained_s180_history_review']=review
    result['retained_s180_history_reviews']=reviews
    try:
        for i,path in enumerate(tuple(snapshots)):
            if i % 256 == 0:matcher._before()
            snapshot(path)
    except (ValueError,OSError) as error:
        result["errors"].append(dict(path="<final-public-metadata-snapshot>",reason=str(error)))
    required=set(REQUIRED_PLANS)|matcher.registered_plans
    missing=sorted(required-set(result["historical_plan_sha256"]))
    if missing and not any(e.get("missing") == missing for e in result["errors"]):
        result["errors"].append(dict(path="<all-observed-archive-families>",reason="missing original registered plans",missing=missing))
    result.update(schema_version=STAND_AUDIT_SCHEMA if mode=='stand' else AUDIT_SCHEMA,blueprint_sha256=BLUEPRINT_SHA256,
        prospective_identities_sha256=sha(matcher.identities),plan_sha256=None,
        final_snapshot_objects=len(snapshots),
        accepted_legacy_stdout_wrappers=[dict(path=r["path"],sha256=r["sha256"],
            format="EXACT-Q16C-PREQUALIFICATION-JSON-PLUS-SCRATCH-COUNT-v1",full_original_bytes_inspected=True)
            for r in result["checked_inventory"] if r["sha256"] in matcher.legacy_wrapped_stdout],
        required_history_plan_sha256=sorted(required),observed_archive_family_sha256=sorted(matcher.registered_plans),
        planned_phase_identities=360,planned_source_identities=36,planned_numeric_seeds=1,
        planned_namespaces_including_root=52,planned_linked_order_identities=6,
        scope="Finite selected public JSON/JSONL history; all-E stand contexts; no raw reads or whole-disk proof",
        namespace_registration_performed=False,source_generation_performed=False,
        resource_admission_performed=False,execution_authority=False,phase18_authority=False)
    result["status"]="PASS_SCOPED_HISTORY_AUDIT" if not result["errors"] and not result["matches"] else "FAIL"
    return result
