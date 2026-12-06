"""Fixed demo package and prospective admission checks, before any Window.

Only the installed source package is accepted. The externally pinned profile
authenticates bytes; the actual original-seven replay authenticates signing trust.
No saved qualification report can create a live physical qualification owner.
"""
from contextlib import contextmanager
import base64
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time

PACKAGE=Path('/opt/cpu-prefetch-stage18-demo-14')
SOURCE=PACKAGE/'source'
NATIVE=PACKAGE/'native'
DATA=Path('/var/lib/cpu-prefetch-stage18')
CAMPAIGN=DATA/'stage18-demo-14'
PREDECESSOR=DATA/'stage18-demo-04'
STOPPED_ATTEMPT=DATA/'stage18-demo-05'
LAST_STOPPED_ATTEMPT=DATA/'stage18-demo-06'
PRESTART_STOPPED_ATTEMPT=DATA/'stage18-demo-07'
PRESTART_STOPPED_SOURCE_ADMISSION_SHA='8982dda33bd231b2821a2be9214c16aba469211f7ab601b689f839c7302e4dab'
PRESTART_STOPPED_FILES={'start.json': 'bbdfa42d978062f88a378b8764908adaaaf5e546915bc5b14ee2b37822d1a84c', 'sources/failure.json': 'f182c041a0989c3a62a98cb1fc2c67abe82ded8ae514e91eea7b5eb6c3c5c268', 'sources/verified-bank.json': 'dd1249e6eb8501a1d00c21cecf592392ce12e7ede3042020fe29e208c658a92c', 'clock-qualification/completion.json': 'eaf4ade3252ec4ad912bf0886e8dcddcfb392827c3e084e65e3550c5e6084724', 'clock-qualification/near/result.json': 'f16861c53aa1e25eebaa83585653ded206fd509462cd502ffb429f576f89b598', 'clock-qualification/far/result.json': 'bf3e35ace84d98e54536cb05ac5b944864febb1e97d175145a9198a451f5edf2', 'q15-qualification/terminal.json': 'e67b60559fdc867643477c8872ae90857914919c9033415c26037ce68a31f8fe', 'execution-admission.json': '7faf9c0c4c106d741e5d501c0038730782a8bd1b5d770b8ef2cab7afeb1bf761', 'platform/normal-restoration.json': '8ff10f25efd149330915e4016384d276c55fda5a50437835d2c8b6b5a70f2d0a', 'platform/normal-platform.json': '097a2b4de036e0338107e28ac72dff5da43511f1d94b97eda7083907b056f94f'}
RETENTION_STOPPED_ATTEMPT=DATA/'stage18-demo-12'
RETENTION_STOPPED_FILES={'clock-qualification/completion.json': 'b31f6d3a5bddf0f50716925981b4cf34e81c7adb3b491454c9f79bf16be8152a', 'clock-qualification/far/result.json': '2e71f157fe48a4f4d215542b01d8a373e4d40f302a195c0b5e57dc8cf347a8cf', 'clock-qualification/near/result.json': '0b9a700790e75855e6ff68835eb08b5c7ceb0a62a72ab18e9be02f83d62acf76', 'controller/attempt.json': '7acbda1432997f4f5ef4b3301495fddb37d967a932c4d09ab95a742873ef7e61', 'controller/completion-failure.json': '27e056086a6ef728a667ee37d8bc247ecb38bae83e6d5effe7d2620931cf3623', 'controller/grant-sent.json': '2fa4404b91f7d9da53277ef48e9851c3c523351a629db3f80ab842e64eee08d2', 'controller/terminal.json': 'a04a6917e8c056ac68579089955fcab841a118f89feb64a6037399702e550897', 'execution-admission.json': '81f377c4f48b84d4fd58e3bce33eba8b6d19a09570dfa4c228d40fc42dd2083f', 'exit/preparation.json': '91405514b1872993efc626c8b69fd906f7b158127b2550171e0744d02b45c32c', 'native/s18-e0-attempt.json': '93e000700a5f192ce100f1ba596675bec4832705903bc06d7c608c3ad2f0e9ef', 'native/s18-e0-checkpoint.json': '0eee0004875809697fd7adb54f5a7e91c071f899e5336b141fb844ee41a495e5', 'native/s18-e0-native-record.json': '0c1eafbc2b5049232c5c630ba801646af71f764421dd01410fa8a301193cd1da', 'native/s18-native-worker-entry.json': '88261c489f4fbaa8ed3a3299d50c7429c3f1852eecded723f35d66ebd3c2ded1', 'platform/normal-restoration.json': '60781cfd2998fe47ba882d2de6aad2d8912c338807c3533e44482d577dfaf411', 'q15-qualification/terminal.json': '385ac5e5cd5696e8814a3849fbff94be3da540364e9839123010677cbdcd3ebe', 'sources/author-complete.json': '779466caa998bbd77f191f5729c768ff3a8adda71d4bf9556a1e6ffdebbc8f88', 'sources/failure.json': '5d4151ae5acd769e6ec269db68583c2c18823b5640d375d2ff46e0b1b08e5f32', 'sources/verified-bank.json': 'b8812c59e034af040541886b7da749c3e80acdfdc11a368f9725d35aea93e8bf', 'start.json': '52cd8b4b3d0e2fdfd57af5d847fb5fa04414093e9c16b6be5750f3bf42c84fb7'}
RETENTION_STOPPED_RAW={'s18-e0-control.json': {'sha256': '1e263e2fb22d90caeb69c1518c9745f0968a9563419ce1a563debbdb79e267d0', 'size_bytes': 16799329}, 's18-e0-measurement-consumer.bin': {'sha256': '8471ccaa17605264a9623336524a089d3e9deddea9da87c94b5b183306660e48', 'size_bytes': 53485568}, 's18-e0-measurement-producer.bin': {'sha256': '3a9988c4ed64d3fd4dc55f806ece61e47ce44cbb39c85359d506a743fa83709f', 'size_bytes': 70199808}, 's18-e0-node-order.bin': {'sha256': '2193e0e0b923d4aa9a0d4e051a673be9936d8c9cfb5f3740b1e601142a652fac', 'size_bytes': 4104}, 's18-e0-warmup-consumer.bin': {'sha256': '8b34867b4320dba0290b7f0b37dde726372bbff8b204f5fcfd5e76261346c5a7', 'size_bytes': 267172224}, 's18-e0-warmup-producer.bin': {'sha256': 'f969a76009f180996bb92947515f8066b7fced83143664c564d11d693d5dda7c', 'size_bytes': 350663544}}
RETENTION_STOPPED_SOURCE_ADMISSION_SHA='f43ebb291db2848ca62abab3f90aca6642fd33a65f0d98434870458272a58db7'
NEXT_Q15_STOPPED_ATTEMPT=DATA/'stage18-demo-11'
NEXT_Q15_STOPPED_FILES={'clock-qualification/completion.json': '86970d081d1dc0543547d9a811f7870433d520f8dd9dfb6548d306eb4624bc53', 'clock-qualification/far/result.json': 'b18a759d1bc8f1fc37b7e3cbcf1a1467bd7f464e78ac1d34e44c0782824fc0d6', 'clock-qualification/near/result.json': 'ae33f65b738a5b529a811bddb8ea22e39e936f1cf7beaac592602347426bcbc5', 'platform/normal-restoration.json': '164ef43db9dff61b078d4c2738f501817c2f828ec4aceef619b91dc9dd78a147', 'q15-qualification/terminal.json': '0dddde5edbaf9acf84a0de017f1ae76b223c8748ec40355dde48c4cf9cf4dc5c', 'sources/author-complete.json': 'ceb3d945939e758cc003d7c4309c2c36f1036219636939192c874e0b968197fe', 'sources/failure.json': '3d1630831907a192ef741749499670fc04509f44b048fc9d6974149504173294', 'sources/verified-bank.json': '47ba68967f72752f0c9e701353f0ff8b19a32763125f37f63fa1c54ba165a58c', 'start.json': '573acde72daffc5c06f8740e9b656a210fda08e6a55aae08105d2a42daf11046'}
NEXT_Q15_STOPPED_SOURCE_ADMISSION_SHA='05ff0135b4b33055625205bb8e225fbee60e6a48d13bd506ddebdee88c77229c'
HANDOFF_STOPPED_ATTEMPT=DATA/'stage18-demo-10'
HANDOFF_STOPPED_FILES={'clock-qualification/completion.json': '91048c60040e0d2784a84b6402d3765eeeb4f1c5a45b618e611fde45f6f3c04c', 'clock-qualification/far/result.json': 'c36eabb2fa9a4a330e1ef9a0d30b259d6c2143db6d525058de2558003fc62a5f', 'clock-qualification/near/result.json': '109b86b7e66c4fc808be51e689445e44aa4dc57e951c10095db703e436772b88', 'controller/attempt.json': '15e21166ff33cc5692281f7376dd4219eb06a01dd4f9e9f760020dedf2e0e6ef', 'controller/completion-failure.json': 'ac657dc3cd4ad277fdda13acf6a7a23ca643fac6823144a00df002dcb026c694', 'controller/grant-sent.json': '3592b1738c003d207dc34c7875fd16f25b384e449ca72751cd269c71d0913ac3', 'controller/terminal.json': '38e3f258e5994b0877309d0619f6ef1d84597502a8cd50309a37904b98db1c60', 'execution-admission.json': 'f10e9a899ddfa40915ebcbc5b94a47704de489152cf2e5483b3ac7e39d69f512', 'exit/preparation.json': '76d2e487cdb29c72eb58533aaac39d244c8a965bbd2b76b4113702f147e6aadf', 'native/s18-e0-attempt.json': 'f99f68982e1b3346977e6a09df79009880f3c9c07ea59f097c24d9a91230d07b', 'native/s18-e0-checkpoint.json': '28cb0dfc74b3e66ef898ddebf47c69d50c214c601abb506113b521f25f6f548f', 'native/s18-e0-native-record.json': '73b1003a6b3a66a20d9fb6d1ab85bbd48f88971bf9dc6cbcefeb021d5494587d', 'native/s18-native-worker-entry.json': '5c278d60e665d8b81cd445bf26822e80b8bc3f499e7cb7433e5308cd89d6b8a1', 'platform/normal-restoration.json': 'aadc304edd06c29ffa6c3d82c79dbac735e40ab0644cc30c04ed010dae655c22', 'q15-qualification/terminal.json': '30d52e07896dc4be05f16c37f9cfcb62a5987c127a66241465ab691810cf254d', 'sources/author-complete.json': 'f444f39c10b481e4f308ac50837ca9f828ecec729291407a2c140c4c16470049', 'sources/failure.json': '088083c0e4eb074731177ff5c687a3754aa4cb4d26ff25757d6b381c7f9c42e6', 'sources/verified-bank.json': '054d6b4a7cd24143140eb640dc3076e876518470e46c7997ece144c8eb8c3c43', 'start.json': '527cb958d961324d688acfe8c2c2a2061037c1acb0105b13d1ef378be569b004'}
HANDOFF_STOPPED_RAW={'s18-e0-control.json': {'sha256': '198c6a709fb1cc17a58605823d4db00fec198f3de6d5565f01fe4b3283378ce8', 'size_bytes': 16799517}, 's18-e0-measurement-consumer.bin': {'sha256': '62e6216fff2ae27ddb020991a8a89b8bdf834616d83202d5d21159b32382310f', 'size_bytes': 53485568}, 's18-e0-measurement-producer.bin': {'sha256': '992fc23f9f3105d7dd280061a9822a2632e4590bf903d0e8f6e79e3d0bf0e935', 'size_bytes': 70199808}, 's18-e0-node-order.bin': {'sha256': '2193e0e0b923d4aa9a0d4e051a673be9936d8c9cfb5f3740b1e601142a652fac', 'size_bytes': 4104}, 's18-e0-warmup-consumer.bin': {'sha256': '7faab972499883bff397fb01bed09fefbbe80b028c58aa50569e94b726e0b71f', 'size_bytes': 267172224}, 's18-e0-warmup-producer.bin': {'sha256': '1b4da5bb09ba1a6b458898c85c3af2d38fc57c5ad77355f4c3a00b45537350f2', 'size_bytes': 350663544}}
HANDOFF_STOPPED_SOURCE_ADMISSION_SHA='22071f142f4c92d6a7a2d31ef5b31ac2d73ce20f5b93c2265444dbdcd4323a6f'
Q15_STOPPED_ATTEMPT=DATA/'stage18-demo-09'
Q15_STOPPED_SOURCE_ADMISSION_SHA='12071333a56cb8eeea76a66a16735469ffcdf901a6e2f2c7c9c9030f09487e36'
Q15_STOPPED_FILES={'start.json': 'dbcefcacd815a589702c04fab8fe71ed83744bb6af2cf4adec4b5ca26cd12eca', 'sources/author-complete.json': '91f2a96776b6284613c89b5f8188e496c9492192ac5794a40bb5dadfec0bb470', 'sources/failure.json': '3d1630831907a192ef741749499670fc04509f44b048fc9d6974149504173294', 'sources/verified-bank.json': 'ab9f045b5199db7bb78798a4ac7bacf73d0794e2a1eeddd2b0038121684a599e', 'clock-qualification/completion.json': 'b78868f7dc26ff7a1afa1f4228196b536dc4b7f7556c27872c85dee0e764f529', 'clock-qualification/near/result.json': '8e2698c6bc060b49c15862c186316d42607f10eac5039668e0c25d2449daef17', 'clock-qualification/far/result.json': '98138965497b64f6fd8ab81a789487c70c6587783e93e7ee23fd518f4dee209f', 'q15-qualification/terminal.json': '93ba6e4a0b694aabfbc1e30470c09184c59b0d5d07ff43fb35f34ebf41535cac', 'platform/normal-restoration.json': '7085603c1d2790615e7f6186ffe7581f168802891c07ff4f1102cb6a42f9f569'}
COLLECTION_STOPPED_ATTEMPT=DATA/'stage18-demo-08'
COLLECTION_STOPPED_SOURCE_ADMISSION_SHA='22345e84adb797e8d6febfcc2c7333667470f4486c93dcd0da4440d527b65e7d'
COLLECTION_STOPPED_FILES={'clock-qualification/completion.json': 'e1a1f197c518a629583109524e516d12174c5fd63ccfbc4e206ab84ab618fb85', 'clock-qualification/far/result.json': '52a739132290ac1f7005971fb1a233e318ed77d4c7ec3e614e474c8e4310cda7', 'clock-qualification/near/result.json': '3d765f407542fd80c2d985a61ccb8a46823b5799de2a7387a3959b43ea51a476', 'controller/attempt.json': 'd636b76c7e33ed6fc3846fdb178086ca77e767a7d3f0769a3867c14b0249aad1', 'controller/completion-failure.json': '2cbce918c179c86296bd65b276c2c58752bfe383a06c91ed34aed340c698f306', 'controller/grant-sent.json': 'b109f8b78e8d5501f2d536c39937a64b3642c70351baade485bbaa2c40467c85', 'controller/terminal.json': '79c7f943a381ed71529af2931693dc404020863898255abf81a8d531b0ac08d0', 'execution-admission.json': 'cc7375193cf0d7ae5ce67bae5e7ab1dc95a9f3f6d89da365e22f670363ed5ee3', 'exit/preparation.json': '92f019029db67e934e24ff9f73469101a0153153ddde71a9b36a09811e6692c5', 'native/s18-e0-attempt.json': 'c1b52c1216fd4e37901439129f1f99172bed9c584e613e0b37f705d198a8e7db', 'native/s18-e0-checkpoint.json': '0bb79e2bcd2576602e2140b1f5e8267bac733fbc5d9678e0d1812653f2a77afa', 'native/s18-e0-native-record.json': 'd2dbfba358d74d6dc9a44981e5dff755829250faf46e3eb0239cb264516ff402', 'native/s18-native-session-ledger.json': '7791af78eb7eefcf03fb2c243ae1ebbb5496599765933ceff11a2edb6b3d727f', 'native/s18-native-worker-entry.json': 'ef1b16c6e2361c350219dcdd9ece5eff84c5efb4f7fc6b6ea6d29ffa55f9fa34', 'platform/normal-restoration.json': '371913818e43582571aeab75aaeffb70f5cc6572a240441277ab845447aa1694', 'q15-qualification/terminal.json': '647160d6fb1bea3f61a870f2abac170ca72fbfd481c5c25e1d75dfd54f8b7189', 'sources/author-complete.json': 'b67e3a54376c89fb87839249e2c1b1b3f5611f4cc5d965fc07e51d8cd811e197', 'sources/failure.json': '86b19db65a7cb23ce324976e63bfaf8dc7c2152346e4930e17b663a4e3980344', 'sources/verified-bank.json': 'd4e6fd98c0aba775be42d5032fd27350bac3627b56b946a1a0269a0c7e96e069', 'start.json': 'c451cb21d2dee5f5bf70c9c2755fd4a09e3f1abdedeb3bc20ac7e2756ff93709'}
LAST_STOPPED_SOURCE_ADMISSION_SHA='48cefe72e6f27a041026ee40fd11b4b2e6bd1bf99a50ff74d81b0ae7f699fd9f'
LAST_STOPPED_FILES={'clock-qualification/failure.json': 'b6c0198790b4e0d7bc3a5789a2adff96ccac5d08de0baee6946ecaf68335d717', 'clock-qualification/near/result.json': '2f74d57e6865e8a608d143325e66cfb65c081e2de63651a5078df0b0ed17ad35', 'platform/normal-restoration.json': '797fb04ce4fe1b8e7790e2bb8d5cd933eb188e547a8f745c3c1f9606e2344551', 'sources/failure.json': 'ed5ec46de4d1065a793b783a92e9aa8974233f66c94ffefcf93c861d4b5c83b8', 'sources/verified-bank.json': 'e62346d8098ff344ad0490a7a2cfafa72df6c74e8dc44143815bad5a111da5f7', 'clock-qualification/near/clock-raw.json': '41f5f4c1a4d622a21b6fa763bf84071313c84e4894886f9a4db617dfc0993772'}
DIAGNOSTIC_FILES={'condition-1/isolation-01/restoration.json': '4fa64c6d5d05e92d0acf75e9923e61e36848304b42cafae34012cfd1cc50ee56', 'condition-0/isolation-01/restoration.json': '857a7dd01568a80ce25e88057ae0b74fe19c5e417389dbc792928d8e9f60e115', 'condition-0/compaction/restoration.json': '527f2a007f2b71ef5951f8f958d8f63c5f1b8feb8f629e9f52146f2b8eaf9179'}
STOPPED_SOURCE_ADMISSION_SHA='3bd5394b06ce3b5831fad1d8ec5428e827bf240f0fc452ec5f4eedfe4149a39c'
STOPPED_FILES={'sources/failure.json': 'a127df91aebb9c6a5508374cca2102cd509c71080be80a476a71b07b482fab96', 'clock-qualification/near/result.json': 'ede34d6c406e1321ef88353df208247aaf968189dec7b5cdcc167eb1961fc734', 'clock-qualification/far/result.json': '36001debcd972fa6c23babb6cc43d3d9171fa70a0e99ce2cb1b1591837c198fb', 'clock-qualification/completion.json': '2f4f75de07aaad430a3942a95eecb5061e7c9568bf1a9b5601cdc7f36de198c5', 'q15-qualification/terminal.json': 'ca7adc27f3f57be0993824f9e3b4090830cda543dc22e0cfc6dbdd7236829afc', 'platform/normal-restoration.json': 'b61c588b29eff7ed2b0b4d44a510ef5a5556f778e3491ce4d3d3cf737cffd249'}
PRIOR_AUTHOR_SHA='7f8e73334b36a5c9d44489c4fffe72ee8b37288ae436574f77d534a121860c23'
PRIOR_SOURCE_ADMISSION_SHA='6d174e701974d1bd46e2314654bad71ff1f2580e0d0c46f972dde2765a0abba4'
PRIOR_FILES={
    'start.json':'de21746deff576d4ca09e3e748444d8d7320c244f5ccc1d9816aeabf13ddf962',
    'sources/author-complete.json':PRIOR_AUTHOR_SHA,
    'sources/failure.json':'ed5ec46de4d1065a793b783a92e9aa8974233f66c94ffefcf93c861d4b5c83b8',
    'clock-qualification/attempt.json':'63ab6752e1dd1483b82eb343b474b2512278af383e30d2bc599655c09e3cdc89',
    'clock-qualification/failure.json':'b6c0198790b4e0d7bc3a5789a2adff96ccac5d08de0baee6946ecaf68335d717',
    'clock-qualification/near/result.json':'228f5696c3a57e9e63f0221422ab6e9485143f06253a360a4337f7f452e03392',
    'clock-qualification/near/clock-raw.json':'a02cecc776c43aef4969ef40cc1f6b6aac170e5117947fd0afa5341d6916632c',
    'clock-qualification/far/result.json':'469cc7a9befc51456f2fd6926691b992fb1e2296940a11448d74657a6961d490',
    'clock-qualification/far/clock-raw.json':'e9ec4e3d237f4ecfa9f54d4222329d59639fb27335a87eae48d756074694c3e3',
    'platform/normal-restoration.json':'d7c1314dccf395de21d0658a0226e3df46dd59cfd7d637262a22efe0e7a1da34',
}
PLAN='config/stage18/candidates/demo360-d532-20261205/service-plan.json'
LEGACY_DECLARATION='config/stage18/candidates/demo360-20261202-01/declaration.json'
DECLARATION='config/stage18/candidates/demo360-d532-20261205/declaration.json'
DECLARATION_SHA256='8baf0ec06696a36b116a92d42a1f12fbc0b76c2aacea7661499dd06005dc7d9b'
SOURCE_MODE='FRESH_BANK_D532'
SUCCESSOR='docs/evidence/stage18/SUCCESSOR-D532-20261205-01'
HISTORY_CATALOG=SUCCESSOR+'/history-catalog.json'
HISTORY_CATALOG_SHA256='a9eab1a2661aee2f817cf213c7bc7e7abe237989f9728716617bed0b68d23484'
FREEZE_SHA256='95cd8fa9422e619b482f2b0bd74eeac4ef66b32323a2b96f08fc0e65680769db'
AMENDMENT='docs/protocol-amendments/AMEND-2.0.0-pre.3-STAGE18-EXPLORATORY-DEMO-v8-D532.md'
AMENDMENT_SHA256='a69901dd6ac6280ac8cf6f3169a079fc40324137f2fcacbdbb26a3bcddb09756'
OWNER_SHA256='a39a35bba4eeca6a78aaf55ca4b1bd93f08c59c73d098b53335a3ad1e8720b02'
NATIVE_REVISION='aaac33b769c525698e450766a400c70fc6b21815'
CLOCK_REVISION='5f7b1e85ad48479f8b148b472c5920dda9db7e52'
CLOCK_IMAGE='cpu_prefetch_q15_clock_qualification_tool'
CLOCK_QUALIFIED='docs/evidence/stage18/CLOCK-D522-20261204-01/clock-image.json'
WORKER_REVISION='e203ea50b2b475f831911168fbb108dedf3e3bc5'
WORKER_IMAGE='cpu_prefetch_stage18_worker'
WORKER_QUALIFIED='docs/evidence/stage18/PUBLICATION-D526-20261204-01/worker-image.json'
RUNNER_REVISION='a466e07cadcb6d97fff33632ff6d464d3aef08db'
RUNNER_IMAGE='cpu_prefetch_runner'
RUNNER_QUALIFIED='docs/evidence/stage18/Q15-D529-20261205-01/runner-image.json'
QUALIFIED='docs/evidence/stage18/NATIVE-SOFTWARE-D500-20261202-01'
PYTHON=Path('/usr/bin/python3.14')
KEY=Path('/home/omaltsev/.ssh/id_ed25519')
SIGNATURE_NAMESPACE='stage17-owner-acceptance'
SIGNATURE_PRINCIPAL='maltsev.oiu@phystech.edu'
PROFILE_SCHEMA='cpu-prefetch-stage18-demo-service-profile/6'
PLAN_SCHEMA='cpu-prefetch-stage18-demo-service-plan/3'
MAX_PROFILE=8*1024**2
MAX_ENTRIES=20000
GIB=1024**3
NS=10**9


class Error(ValueError):pass


def need(ok,message):
    if not ok:raise Error('Stage18 fixed admission: '+message)


def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(raw):return hashlib.sha256(raw).hexdigest()


def _pairs(rows):
    out={}
    for key,value in rows:
        need(key not in out,'duplicate JSON key');out[key]=value
    return out


def parse(raw):
    return json.loads(raw,object_pairs_hook=_pairs,parse_constant=lambda value:(_ for _ in ()).throw(Error('nonfinite JSON')))


def before(deadline):need(type(deadline) is int and time.monotonic_ns()<deadline,'original preparation deadline expired')
def epoch(info):return (info.st_dev,info.st_ino,info.st_mode,info.st_uid,info.st_gid,info.st_nlink,info.st_size,info.st_mtime_ns,info.st_ctime_ns)


def protected(path,*,directory=False):
    need(path.is_absolute() and path.resolve(strict=True)==path,'canonical protected path required')
    for parent in path.parents:
        info=parent.stat(follow_symlinks=False)
        need(stat.S_ISDIR(info.st_mode) and info.st_uid==0 and not info.st_mode&0o022,'unprotected software ancestor')
    info=path.stat(follow_symlinks=False)
    need(info.st_uid==0 and not info.st_mode&0o022,'unprotected file owner/mode')
    need(stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode) and info.st_nlink==1,
         'protected directory or singly-linked regular file required')
    return info


def read(path,maximum,deadline):
    before(deadline);info=protected(path);need(0<info.st_size<=maximum,'bounded software input required')
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK)
    try:
        need(epoch(os.fstat(fd))==epoch(info),'software open epoch differs')
        with os.fdopen(os.dup(fd),'rb') as stream:raw=stream.read(info.st_size+1)
        need(len(raw)==info.st_size and epoch(os.fstat(fd))==epoch(info)==epoch(path.stat(follow_symlinks=False)),
             'software changed during read')
    finally:os.close(fd)
    before(deadline);return raw


def _hash_file(path,maximum,deadline):
    before(deadline);info=protected(path);need(0<=info.st_size<=maximum,'bounded package member required')
    total=0;digest=hashlib.sha256()
    with path.open('rb') as stream:
        need(epoch(os.fstat(stream.fileno()))==epoch(info),'package member changed before read')
        while block:=stream.read(1024**2):
            before(deadline);total+=len(block);need(total<=info.st_size,'package member grew');digest.update(block)
        need(total==info.st_size and epoch(os.fstat(stream.fileno()))==epoch(info)==epoch(path.stat(follow_symlinks=False)),
             'package member changed during hash')
    return dict(size_bytes=total,sha256=digest.hexdigest())


def _leaf(name):
    entry_path=Path(name)
    need(type(name) is str and entry_path.as_posix()==name and not entry_path.is_absolute() and entry_path.parts
         and all(part not in ('.','..','') for part in entry_path.parts),'safe package-relative member required')
    return entry_path


def authenticate(expected,action):
    """Authenticate the entire fixed package before importing research controllers."""
    need(action in ('check','run','exit'),'fixed service action required')
    need(os.getresuid()==(0,0,0),'actual full root service required')
    need(type(expected) is str and re.fullmatch('[0-9a-f]{64}',expected),'externally pinned profile SHA256 required')
    need(Path(__file__).resolve(strict=True)==SOURCE/'tools/stage18_demo_service_admission_v1.py',
         'fixed installed admission source required')
    deadline=time.monotonic_ns()+600*NS
    raw=read(PACKAGE/'profile.json',MAX_PROFILE,deadline);need(sha(raw)==expected,'external profile binding differs')
    profile=parse(raw)
    need(type(profile) is dict and set(profile)=={'schema_version','operator_revision','native_revision','worker_revision','runner_revision','files','interpreter','plan_sha256',
         'clock_policy','clock_policy_sha256','source_mode','declaration_sha256'},
         'exact installed profile fields required')
    need(re.fullmatch('[0-9a-f]{40}',WORKER_REVISION) is not None
         and re.fullmatch('[0-9a-f]{40}',RUNNER_REVISION) is not None
         and profile['schema_version']==PROFILE_SCHEMA and profile['native_revision']==NATIVE_REVISION
         and profile['worker_revision']==WORKER_REVISION and profile['runner_revision']==RUNNER_REVISION
         and profile['source_mode']==SOURCE_MODE and profile['declaration_sha256']==DECLARATION_SHA256
         and re.fullmatch('[0-9a-f]{40}',profile['operator_revision']),'clean operator/native component identities required')
    need(type(profile['files']) is list and 0<len(profile['files'])<=MAX_ENTRIES,'bounded complete package manifest required')
    seen=set()
    for row in profile['files']:
        need(type(row) is dict and set(row)=={'path','size_bytes','sha256'},'exact package binding required')
        relative=_leaf(row['path']);need(row['path'] not in seen and row['path']!='profile.json','duplicate/self package binding')
        seen.add(row['path']);need(_hash_file(PACKAGE/relative,512*1024**2,deadline)=={key:row[key] for key in ('size_bytes','sha256')},
                                  'package bytes differ: '+row['path'])
    actual=set();count=0
    for current,dirs,names in os.walk(PACKAGE,followlinks=False):
        for name in (*dirs,*names):
            before(deadline);entry_path=Path(current)/name;count+=1;need(count<=MAX_ENTRIES,'package inventory bound exceeded')
            info=entry_path.stat(follow_symlinks=False);need(info.st_uid==0 and not info.st_mode&0o022,'unprotected package entry')
            need(stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode) and info.st_nlink==1,'unsupported package entry')
            if stat.S_ISREG(info.st_mode):actual.add(str(entry_path.relative_to(PACKAGE)))
    need(actual==seen|{'profile.json'},'complete installed package inventory differs')
    need({'source/tools/stage18_demo_clock_policy_v3.py','source/config/stage18/clock-policy-demo-v3.json'}<=seen,
         'protected policy module and config missing')
    need('stage18_demo_service_v1.py' in seen and 'source/tools/stage18_demo_service_v1.py' in seen,
         'fixed entry source missing')
    need(read(PACKAGE/'stage18_demo_service_v1.py',1024**2,deadline)==read(SOURCE/'tools/stage18_demo_service_v1.py',1024**2,deadline),
         'installed entry differs from qualified source')
    need(type(profile['interpreter']) is dict and set(profile['interpreter'])=={'size_bytes','sha256'},'actual interpreter binding required')
    need(_hash_file(PYTHON,32*1024**2,deadline)==profile['interpreter'],'actual interpreter differs')
    need(Path(sys.executable).resolve(strict=True)==PYTHON,'fixed interpreter required')
    plan_raw=read(SOURCE/PLAN,MAX_PROFILE,deadline);need(sha(plan_raw)==profile['plan_sha256'],'prospective plan binding differs')
    profile['_plan']=parse(plan_raw);profile['_profile_sha256']=expected;profile['_profile_epoch']=list(epoch((PACKAGE/'profile.json').stat()))
    _profile_policy(profile,deadline)
    profile['_action']=action
    return profile


def _profile_policy(profile,deadline):
    import importlib.util
    spec=importlib.util.spec_from_file_location('protected_stage18_demo_clock_policy_v3',SOURCE/'tools/stage18_demo_clock_policy_v3.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    policy_raw=read(SOURCE/module.CONFIG,65536,deadline)
    accepted=parse(policy_raw)
    try:module.verify_binding(profile['clock_policy'],profile['clock_policy_sha256'])
    except ValueError as error:raise Error('protected clock policy differs') from error
    need(canonical(accepted)==canonical(profile['clock_policy'])
         and sha(canonical(accepted))==profile['clock_policy_sha256'],'protected policy config differs')
    need(canonical(profile['_plan']['clock_policy'])==canonical(accepted)
         and profile['_plan']['clock_policy_sha256']==profile['clock_policy_sha256'],'plan policy differs')


@contextmanager
def _hard_preflight_deadline(deadline):
    """Before any Window/hardware change, a stuck legacy reader must stop service.

    The historical reader owns descendants using its unchanged validator. Its
    fail-stop cleanup can outlive its deadline. This outer hard stop exits the
    still-unqualified controller; parent-death and systemd control-group cleanup
    then apply. It cannot publish a successful replay or proceed to a Window.
    """
    need(threading.current_thread() is threading.main_thread() and threading.active_count()==1,
         'single-threaded preflight required')
    need(signal.getsignal(signal.SIGALRM)==signal.SIG_DFL and signal.getitimer(signal.ITIMER_REAL)==(0.0,0.0),
         'unowned alarm state required')
    before(deadline)
    def expired(number,frame):
        os.write(2,b'Stage18 preflight deadline expired; no Window/source/qualification admitted\n')
        os._exit(124)
    old=signal.signal(signal.SIGALRM,expired)
    signal.setitimer(signal.ITIMER_REAL,max(.001,(deadline-time.monotonic_ns())/NS))
    try:yield
    finally:
        signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)


def _save(path,value):
    raw=canonical(value);need(0<len(raw)<=MAX_PROFILE,'bounded admission record required')
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_CLOEXEC|os.O_NOFOLLOW,0o400)
    try:
        view=memoryview(raw)
        while view:
            written=os.write(fd,view);need(written>0,'short admission record');view=view[written:]
        os.fsync(fd)
    finally:os.close(fd)
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
    try:os.fsync(fd)
    finally:os.close(fd)
    return sha(raw)


def _signed(path,trust,deadline):
    before(deadline)
    measurements=trust.get('measurements',{})
    need(measurements.get('principal')==SIGNATURE_PRINCIPAL
         and measurements.get('sshsig_namespace')==SIGNATURE_NAMESPACE,
         'original admitted signer principal/namespace differs')
    signature=Path(str(path)+'.sig')
    need(not os.path.lexists(signature),'existing signature cannot be adopted or overwritten')
    result=subprocess.run(['/usr/bin/ssh-keygen','-Y','sign','-f',str(KEY),'-n',SIGNATURE_NAMESPACE,str(path)],
        stdin=subprocess.DEVNULL,capture_output=True,timeout=max(.001,min(30,(deadline-time.monotonic_ns())/NS)),
        env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
    need(result.returncode==0 and len(result.stdout)<=16384 and len(result.stderr)<=16384,'fixed offline signer failed')
    signature.chmod(0o400)
    read(signature,16384,deadline)
    import stage17_s180_q15_authority_v1 as authority
    authority.pilot.signatures._verify_signature(read(path,MAX_PROFILE,deadline),signature,trust)
    descriptor=os.open(signature,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:os.fsync(descriptor)
    finally:os.close(descriptor)
    descriptor=os.open(signature.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
    try:os.fsync(descriptor)
    finally:os.close(descriptor)
    before(deadline)
    return signature


class Prepared:
    """Actual preflight owner, retaining its exclusive namespace lease."""
    def _state(self):
        return canonical(dict(plan=self.plan,trust=self.trust,profile=self.profile,predecessor=self.prior_epochs,
            retained_owner=id(self.retained_bank),directories=getattr(self,'prior_directories',{}),
            diagnostics=getattr(self,'prior_diagnostics',{})))

    def _guard(self):
        need(self.pid==os.getpid() and self.thread==threading.get_ident() and not self.closed,'same live admission owner required')
        need(self._state()==self._state_raw,'original plan/trust/profile binding changed')
        need(epoch(os.fstat(self.lock))==self.lock_epoch==epoch((DATA/'admission.lock').stat(follow_symlinks=False)),
             'original namespace lease changed')
        need(list(epoch((PACKAGE/'profile.json').stat(follow_symlinks=False)))==self.profile['_profile_epoch'],
             'original installed profile changed')
        if self.permit_epoch is not None:
            need(epoch((DATA/'source-admission-14.json').stat(follow_symlinks=False))==self.permit_epoch,
                 'original prospective source permission changed')
        self.base.view()
        if self.retained_bank is not None:
            self.retained_bank.check(time.monotonic_ns()+30*NS)
        for name,binding in self.prior_epochs.items():
            if name.startswith('history/'):path=DATA/_leaf(name.removeprefix('history/'))
            elif name=='original-source-admission':path=DATA/'source-admission-04.json'
            elif name=='stopped05-reservation':path=DATA/'source-admission-05.json'
            elif name=='stopped06-reservation':path=DATA/'source-admission-06.json'
            elif name=='retention12-reservation':path=DATA/'source-admission-12.json'
            elif name.startswith('retention12-raw/'):path=RETENTION_STOPPED_ATTEMPT/'native'/name.removeprefix('retention12-raw/')
            elif name.startswith('retention12/'):path=RETENTION_STOPPED_ATTEMPT/name.removeprefix('retention12/')
            elif name=='q15stopped11-reservation':path=DATA/'source-admission-11.json'
            elif name.startswith('q15stopped11/'):path=NEXT_Q15_STOPPED_ATTEMPT/name.removeprefix('q15stopped11/')
            elif name=='handoff10-reservation':path=DATA/'source-admission-10.json'
            elif name.startswith('handoff10-raw/'):path=HANDOFF_STOPPED_ATTEMPT/'native'/name.removeprefix('handoff10-raw/')
            elif name.startswith('handoff10/'):path=HANDOFF_STOPPED_ATTEMPT/name.removeprefix('handoff10/')
            elif name=='q15stopped09-reservation':path=DATA/'source-admission-09.json'
            elif name.startswith('q15stopped09/'):path=Q15_STOPPED_ATTEMPT/name.removeprefix('q15stopped09/')
            elif name=='collection08-reservation':path=DATA/'source-admission-08.json'
            elif name.startswith('collection08/'):path=COLLECTION_STOPPED_ATTEMPT/name.removeprefix('collection08/')
            elif name=='prestart07-reservation':path=DATA/'source-admission-07.json'
            elif name.startswith('prestart07/'):path=PRESTART_STOPPED_ATTEMPT/name.removeprefix('prestart07/')
            elif name.startswith('stopped06/'):path=LAST_STOPPED_ATTEMPT/name.removeprefix('stopped06/')
            elif name.startswith('d521/'):path=DATA/'diagnostics-d521'/name.removeprefix('d521/')
            elif name.startswith('stopped05/'):path=STOPPED_ATTEMPT/name.removeprefix('stopped05/')
            else:path=PREDECESSOR/name
            need(list(epoch(protected(path)))==binding,'preserved predecessor metadata changed')

        for name,binding in getattr(self,'prior_directories',{}).items():
            path=DATA/_leaf(name)
            need(list(epoch(protected(path,directory=True)))==binding['epoch']
                 and sorted(os.listdir(path))==binding['names'],'preserved predecessor directory changed')
        for name,binding in getattr(self,'prior_diagnostics',{}).items():
            path=DATA/_leaf(name);protected(path.parent,directory=True)
            need(list(epoch(path.stat(follow_symlinks=False)))==binding,'preserved legacy diagnostic changed')

    def sign(self,path):
        self._guard();need(path.parent==CAMPAIGN/'q15-qualification' and path.name in
            ('q15-r-authorization.json','q15-w-authorization.json'),'fixed demo Q15 signing path required')
        return _signed(path,self.trust,self.q15_deadline_ns)

    def admit_execution(self,preparation,store,q15):
        self._guard();need(not self.execution_used,'execution admission consumed; no retry');self.execution_used=True
        import stage18_demo_native_process_v1 as native
        import stage18_demo_store_v1 as custody
        import stage18_demo_q15_session_v1 as physical
        need(type(preparation) is native.Preparation and type(store) is custody.Store and type(q15) is physical.CompletedQ15,
             'actual native, Store and successful physical owners required')
        store._guard()
        need(store.scope['binding_scope']==preparation.scope==q15.prepared.owner.owner['binding_scope'],
             'same exact qualified program scope required')
        proof=q15.proof();need(proof['q15_verified'] is True,'successful actual Q15 required')
        need(canonical(proof['clock_proof']['clock_policy'])==canonical(self.profile['clock_policy']),
             'physical clock policy differs from protected admission')
        path=CAMPAIGN/'execution-admission.json'
        digest=_save(path,dict(schema_version='cpu-prefetch-stage18-demo-exact-execution-admission/5',
            operator_profile_sha256=self.profile_sha256,native_revision=self.native_revision,worker_revision=self.worker_revision,runner_revision=self.runner_revision,
            clock_policy=self.profile['clock_policy'],clock_policy_sha256=self.profile['clock_policy_sha256'],
            namespace_admission_sha256=self.namespace_admission_sha256,program_scope=preparation._program,
            binding_scope=preparation.scope,store_scope_sha256=store.scope_sha256,q15=proof,
            automatic_retry_allowed=False,formal_d402_credit=False))
        _signed(path,self.trust,min(preparation._until,preparation.scope['window_end_monotonic_ns']))
        return digest

    def close(self):
        if self.closed:return
        need(self.pid==os.getpid(),'original admission owner required');self.closed=True
        if self.lock is not None:
            fd=self.lock;self.lock=None
            try:fcntl.flock(fd,fcntl.LOCK_UN)
            finally:os.close(fd)


def preflight(profile,deadline_ns):
    """Qualified outer preflight; never called by the separate exit observer."""
    before(deadline_ns)
    need(os.getresuid()==(0,0,0) and deadline_ns<=time.monotonic_ns()+600*NS,'bounded root preflight required')
    result=Prepared();result.pid=os.getpid();result.thread=threading.get_ident();result.closed=False
    result.lock=None;result.execution_used=False;result.permit_epoch=None
    result.retained_bank=None;result.prior_epochs={}
    result.profile=profile;result.profile_sha256=profile['_profile_sha256'];result.plan=profile['_plan']
    result.operator_revision=profile['operator_revision'];result.native_revision=NATIVE_REVISION
    result.worker_revision=WORKER_REVISION;result.runner_revision=RUNNER_REVISION
    try:
        with _hard_preflight_deadline(deadline_ns):
            _preflight(result,deadline_ns)
        return result
    except BaseException:
        result.close();raise


def _preflight(result,deadline):
    result.python_dependencies=_python_dependencies()
    import stage18_demo_service_plan_v1 as plans
    import stage18_demo_campaign_budget_v1 as campaign
    import stage18_demo_input_v1 as inputs
    import stage17_s180_owner_replay_v1 as original
    import stage18_pilot_layout_v1 as layouts
    plan=plans.validate(result.plan)
    import stage18_demo_clock_policy_v3 as clock_policy
    clock_policy.verify_binding(result.profile['clock_policy'],result.profile['clock_policy_sha256'])
    need(canonical(result.profile['clock_policy'])==canonical(plan['clock_policy'])
         and result.profile['clock_policy_sha256']==plan['clock_policy_sha256'],'authenticated plan policy differs')
    result.measured_budget=plans.verify_evidence(plan,SOURCE,deadline)
    raw=read(SOURCE/DECLARATION,2*1024**2,deadline)
    result.declaration=_fresh_declaration(result.profile,deadline)
    data_info=protected(DATA,directory=True);need(stat.S_IMODE(data_info.st_mode)==0o700,'private data parent required')
    need(not os.path.lexists(CAMPAIGN),'campaign already attempted; no adoption or reset')
    result.lock=os.open(DATA/'admission.lock',os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
    info=os.fstat(result.lock);need(stat.S_ISREG(info.st_mode) and info.st_uid==0 and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o600,
                               'protected namespace lease required')
    fcntl.flock(result.lock,fcntl.LOCK_EX|fcntl.LOCK_NB);result.lock_epoch=epoch(info)
    need(set(os.listdir(DATA))=={'admission.lock','source-admission-01.json','source-admission-01.json.sig','stage18-demo-01',
         'source-admission-02.json','source-admission-02.json.sig','stage18-demo-02',
         'source-admission-03.json','source-admission-03.json.sig','stage18-demo-03','diagnostics-d513',
         'source-admission-04.json','source-admission-04.json.sig','stage18-demo-04',
         'source-admission-05.json','source-admission-05.json.sig','stage18-demo-05',
         'source-admission-06.json','source-admission-06.json.sig','stage18-demo-06','diagnostics-d521',
         'source-admission-07.json','source-admission-07.json.sig','stage18-demo-07',
         'source-admission-08.json','source-admission-08.json.sig','stage18-demo-08',
         'source-admission-09.json','source-admission-09.json.sig','stage18-demo-09',
         'source-admission-10.json','source-admission-10.json.sig','stage18-demo-10',
         'source-admission-11.json','source-admission-11.json.sig','stage18-demo-11',
         'source-admission-12.json','source-admission-12.json.sig','stage18-demo-12',
         'source-admission-13.json','source-admission-13.json.sig','stage18-demo-13'},
         'only the exact preserved predecessor and fresh replacement namespace are admissible')
    diagnostics=DATA/'diagnostics-d513'
    need(stat.S_IMODE(protected(diagnostics,directory=True).st_mode)==0o700 and
         not Path('/sys/fs/cgroup/cpu-prefetch-recovery-stage18-clock-diag-d513.service').exists(),
         'retained private diagnostics and completed diagnostic restoration required')
    _fresh_predecessors(result,deadline)
    import stage18_demo_platform_v1 as platform
    script=platform.stop_post_script()
    result.preflight_supervision=platform.verify_supervision(recovery_script=layouts.runtime.ImageBinding(
        platform.RECOVERY_SCRIPT,len(script),sha(script)),deadline_ns=deadline)
    evidence_root=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32')
    name='cpu-prefetch-pilot-candidate-2.0.0-7b7c263-clean-5e100e05e49b.tar.gz'
    result.base=original.verify_original(base_replay_arguments=dict(repository_root=evidence_root/'admission-root',evidence_root=evidence_root,
        latest_journal=evidence_root/'journal/stage17-state-journal-000010.json',journal_directory=evidence_root/'journal',
        pilot_archive=evidence_root.parent/name,pilot_sidecar=evidence_root.parent/(name+'.sha256')),deadline_ns=deadline)
    result.trust=result.base.view().resolutions['S17-EXT-003'].semantic_context['trust']
    with tempfile.TemporaryDirectory(prefix='stage18-signer-readiness-',dir='/run') as temporary:
        challenge=Path(temporary)/'challenge';challenge.write_bytes(b'SOFTWARE SIGNER READINESS; NO EXECUTION AUTHORITY\n'+os.urandom(32));challenge.chmod(0o600)
        _signed(challenge,result.trust,deadline)
    result.original_seven_sha256=sha(canonical(result.base.proof()))
    result.source_revision_sha256=sha(canonical(dict(operator=result.operator_revision,native=result.native_revision,worker=result.worker_revision,
        clock=CLOCK_REVISION,runner=result.runner_revision)))
    resources=plans.observe_resources(plan)
    resources['python_dependencies']=result.python_dependencies
    resources['clock_policy']=clock_policy.contract();resources['clock_policy_sha256']=clock_policy.CONTRACT_SHA256
    result.observed_resources=resources
    qualified=_qualified_images(deadline)
    actual=parse(read(NATIVE/'manifest/package-images.json',MAX_PROFILE,deadline))
    need(set(actual)==set(qualified),'complete qualified image family required')
    result.images={}
    for name,row in qualified.items():
        need(actual[name]['sha256']==row['sha256'] and actual[name]['size_bytes']==row['size_bytes'],'qualified native image differs')
        bound=_hash_file(NATIVE/'bin'/name,256*1024**2,deadline)
        need(bound=={key:row[key] for key in bound},'native executable differs')
        result.images[name]=layouts.runtime.ImageBinding(NATIVE/'bin'/name,row['size_bytes'],row['sha256'])
    _codecs(result,deadline)
    bindings=dict(profile_sha256=result.profile_sha256,declaration_sha256=sha(raw),
        source_revision_sha256=result.source_revision_sha256,original_seven_sha256=result.original_seven_sha256,
        measured_budget_sha256=plan['measured_budget_sha256'])
    result.budget=campaign.prepare(bindings=bindings,allowances_ns=plan['allowances_ns'])
    need(time.time_ns()+result.budget.total_ns<campaign.TARGET_REALTIME_NS,'complete admitted runtime misses named article target')
    result.preflight_supervision.check()
    _window_coverage(plan,time.time_ns(),600*NS)
    _source_permission(result,data_info,deadline)
    result._state_raw=result._state()
    result.q15_deadline_ns=None
    before(deadline)


def _qualified_images(deadline):
    qualified=parse(read(SOURCE/QUALIFIED/'package-images.json',MAX_PROFILE,deadline))
    supplement=parse(read(SOURCE/'docs/evidence/stage18/NATIVE-BACKEND-D502-20261202-01/reconciler-image.json',MAX_PROFILE,deadline))
    need(set(supplement)=={'libcpu_prefetch_stage18_reconcile_native.so'} and not set(qualified).intersection(supplement),
         'separate qualified cold reconciler component required')
    qualified.update(supplement)
    corrected=parse(read(SOURCE/CLOCK_QUALIFIED,MAX_PROFILE,deadline))
    need(set(corrected)=={CLOCK_IMAGE} and CLOCK_IMAGE in qualified,'only the corrected clock component may replace its legacy image')
    qualified[CLOCK_IMAGE]=corrected[CLOCK_IMAGE]
    worker=parse(read(SOURCE/WORKER_QUALIFIED,MAX_PROFILE,deadline))
    need(set(worker)=={WORKER_IMAGE} and WORKER_IMAGE in qualified,'only the qualified native worker may replace its legacy image')
    qualified[WORKER_IMAGE]=worker[WORKER_IMAGE]
    runner=parse(read(SOURCE/RUNNER_QUALIFIED,MAX_PROFILE,deadline))
    need(re.fullmatch('[0-9a-f]{40}',RUNNER_REVISION) is not None,'sealed runner revision required')
    need(set(runner)=={RUNNER_IMAGE} and RUNNER_IMAGE in qualified,'only the qualified Q15 runner may replace its legacy image')
    qualified[RUNNER_IMAGE]=runner[RUNNER_IMAGE]
    for name,row in qualified.items():
        revision=CLOCK_REVISION if name==CLOCK_IMAGE else WORKER_REVISION if name==WORKER_IMAGE else RUNNER_REVISION if name==RUNNER_IMAGE else NATIVE_REVISION
        need(row['qualification_source_revision']==revision and row['source_clean'] is True,
             'actual clean qualified native component required')
        need(type(row['size_bytes']) is int and row['size_bytes']>0 and
             type(row['sha256']) is str and re.fullmatch('[0-9a-f]{64}',row['sha256']),
             'exact qualified native image bytes required')
    return qualified


def _window_coverage(plan,now_ns,start_delay_ns):
    interval=plan['authorization']
    need(interval['issued_at_epoch_seconds']*NS<=now_ns
         and now_ns+start_delay_ns+345600*NS+2*NS<interval['expires_at_epoch_seconds']*NS,
         'authorization cannot cover the original four-day window and bounded remaining preflight')


def _retained_predecessor(result,deadline):
    import stage18_demo_platform_v1 as platform
    from stage18_demo_retained_sources_v1 import RetainedBank
    acceptance=read(SOURCE/'docs/evidence/stage18/RESTART-D523-REQUESTED-20261204-07/owner-instruction.json',65536,deadline)
    need(sha(acceptance)=='58197010927337ecf76b00d7cc5fff1836a274abe29d4ff1a3facd51f852a1ce',
         'exact D523 newly approved v3 attempt required')
    prior={}
    for name,digest in PRIOR_FILES.items():
        raw=read(PREDECESSOR/name,2*1024**2,deadline)
        need(sha(raw)==digest,'preserved predecessor bytes differ: '+name)
        prior[name]=parse(raw)
        result.prior_epochs[name]=list(epoch(protected(PREDECESSOR/name)))
    admission=read(DATA/'source-admission-04.json',2*1024**2,deadline)
    need(sha(admission)==PRIOR_SOURCE_ADMISSION_SHA,
         'original source reservation differs')
    original=parse(admission)
    result.prior_epochs['original-source-admission']=list(epoch(protected(DATA/'source-admission-04.json')))
    need(original['declaration_sha256']==sha(canonical(result.declaration)), 'retained declaration differs')
    need(not os.path.lexists(PREDECESSOR/'execution-admission.json'), 'predecessor already admitted execution')
    native=PREDECESSOR/'native'
    need(native.is_dir() and not any(native.iterdir()), 'predecessor native namespace is not empty')
    for role,expected_status,expected_code in (('near','CLOCK_PAIR_QUALIFIED',0),('far','STOPPED',1)):
        measured=prior['clock-qualification/'+role+'/result.json'];cleanup=measured['cleanup']
        need(measured['pair']==role and measured['status']==expected_status and cleanup['returncode']==expected_code
             and cleanup['leader_reaped'] is True and cleanup['process_group_gone'] is True
             and cleanup['cleanup_deadline_overrun'] is False and cleanup['leader_wait_timed_out'] is False
             and cleanup['descendants_detected_after_leader_exit'] is False
             and (measured['failure'] is None if role=='near' else type(measured['failure']) is str),
             'exact near-pass far-stopped predecessor required')
    need(not os.path.lexists(PREDECESSOR/'q15-qualification')
         and not os.path.lexists(PREDECESSOR/'clock-qualification/completion.json'),'unexpected predecessor continuation')
    restored=prior['platform/normal-restoration.json']
    need(sha(canonical(restored['isolation']))=='9b4c9bd7e5318c209e97a0bfca5dd23d93e19bcf30cfa2621b3c8089cf4427a1',
         'exact root-published isolation restoration proof required')
    need(not restored['errors'] and restored['compaction_restoration_verified'] is True
         and all(row['verified'] and row['observed_value']==row['expected_value'] for row in restored['hardware'])
         and restored['isolation']['cpu_isolation_restoration_verified'] is True
         and restored['isolation']['native_start_grant_sent'] is False, 'predecessor restoration or no-grant proof differs')
    raw=platform._systemctl('show','cpu-prefetch-stage18-demo-operator-04.service',
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus',deadline=deadline)
    fields=dict(line.split('=',1) for line in raw.splitlines())
    need(fields==dict(ActiveState='failed',MainPID='0',ControlPID='0',
         InvocationID='24e8c0dc63a14b4695ddfef4d9edf325',ExecMainStatus='1'), 'predecessor service is not the stopped original invocation')
    result.retained_bank=RetainedBank(PREDECESSOR/'sources',declaration=result.declaration,
        expected_author_sha256=PRIOR_AUTHOR_SHA,deadline_ns=deadline)


def _stopped_attempt(result,deadline):
    """Verify stopped runtime05 only; saved successes create no live authority."""
    import stage18_demo_platform_v1 as platform
    prior={}
    for name,digest in STOPPED_FILES.items():
        raw=read(STOPPED_ATTEMPT/name,2*1024**2,deadline)
        need(sha(raw)==digest,'stopped runtime05 bytes differ: '+name)
        prior[name]=parse(raw)
        result.prior_epochs['stopped05/'+name]=list(epoch(protected(STOPPED_ATTEMPT/name)))
    reservation=DATA/'source-admission-05.json'
    raw=read(reservation,2*1024**2,deadline)
    need(sha(raw)==STOPPED_SOURCE_ADMISSION_SHA,'stopped runtime05 reservation differs')
    need(parse(raw)['declaration_sha256']==sha(canonical(result.declaration)),
         'stopped runtime05 declaration differs')
    result.prior_epochs['stopped05-reservation']=list(epoch(protected(reservation)))
    need(not os.path.lexists(STOPPED_ATTEMPT/'execution-admission.json')
         and not os.path.lexists(STOPPED_ATTEMPT/'controller')
         and not os.path.lexists(STOPPED_ATTEMPT/'final'), 'runtime05 already admitted native execution')
    native=STOPPED_ATTEMPT/'native'
    need(native.is_dir() and not any(native.iterdir()),'runtime05 native namespace is not empty')
    need(prior['sources/failure.json']['failure']=="'Store' object has no attribute 'scope'",
         'exact runtime05 Store lifecycle failure required')
    clock=prior['clock-qualification/completion.json']
    q15=prior['q15-qualification/terminal.json']
    need(clock['clock_pairs_qualified'] is True and clock['execution_authority'] is False
         and q15['status']=='Q15_RW_VERIFIED' and q15['clock_and_q15_evidence_complete'] is True
         and q15['failure'] is None and q15['execution_authority'] is False,
         'runtime05 historical clock/Q15 evidence differs')
    for measured in (prior['clock-qualification/near/result.json'],prior['clock-qualification/far/result.json'],q15):
        cleanup=measured['cleanup']
        need(cleanup['returncode']==0 and cleanup['leader_reaped'] is True
             and cleanup['process_group_gone'] is True and cleanup['cleanup_deadline_overrun'] is False
             and cleanup['leader_wait_timed_out'] is False
             and cleanup['descendants_detected_after_leader_exit'] is False,
             'runtime05 qualification workers not reaped')
    restored=prior['platform/normal-restoration.json']
    need(not restored['errors'] and restored['compaction_restoration_verified'] is True
         and len(restored['hardware'])==3 and {row['cpu'] for row in restored['hardware']}=={0,1,8}
         and all(row['verified'] and row['observed_value']==row['expected_value']==0 for row in restored['hardware'])
         and restored['isolation']['cpu_isolation_restoration_verified'] is True
         and restored['isolation']['native_start_grant_sent'] is False,
         'runtime05 restoration/no-grant proof differs')
    raw=platform._systemctl('show','cpu-prefetch-stage18-demo-operator-05.service',
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus',deadline=deadline)
    fields=dict(line.split('=',1) for line in raw.splitlines())
    need(fields==dict(ActiveState='failed',MainPID='0',ControlPID='0',
         InvocationID='d8465fe54c6a4849be305ce384a5e048',ExecMainStatus='1'),
         'runtime05 is not the stopped original invocation')


def _last_stopped_attempt(result,deadline):
    """Preserve runtime06 and both completed D521 conditions; no live adoption."""
    import stage18_demo_platform_v1 as platform
    prior={}
    for name,digest in LAST_STOPPED_FILES.items():
        raw=read(LAST_STOPPED_ATTEMPT/name,2*1024**2,deadline)
        need(sha(raw)==digest,'stopped runtime06 bytes differ: '+name)
        prior[name]=parse(raw);result.prior_epochs['stopped06/'+name]=list(epoch(protected(LAST_STOPPED_ATTEMPT/name)))
    reservation=DATA/'source-admission-06.json';raw=read(reservation,2*1024**2,deadline)
    need(sha(raw)==LAST_STOPPED_SOURCE_ADMISSION_SHA,'stopped runtime06 reservation differs')
    need(parse(raw)['declaration_sha256']==sha(canonical(result.declaration)),'runtime06 declaration differs')
    result.prior_epochs['stopped06-reservation']=list(epoch(protected(reservation)))
    need(not os.path.lexists(LAST_STOPPED_ATTEMPT/'execution-admission.json')
         and not os.path.lexists(LAST_STOPPED_ATTEMPT/'q15-qualification')
         and not os.path.lexists(LAST_STOPPED_ATTEMPT/'controller')
         and not os.path.lexists(LAST_STOPPED_ATTEMPT/'final'),'runtime06 continued beyond failed near clock')
    native=LAST_STOPPED_ATTEMPT/'native'
    need(native.is_dir() and not any(native.iterdir()),'runtime06 native namespace is not empty')
    near=prior['clock-qualification/near/result.json'];cleanup=near['cleanup']
    need(near['status']=='STOPPED' and cleanup['returncode']==1 and cleanup['leader_reaped'] is True
         and cleanup['process_group_gone'] is True and cleanup['cleanup_deadline_overrun'] is False
         and cleanup['leader_wait_timed_out'] is False and near['outcomes']['strict_cross_core_passed'] is True
         and near['outcomes']['selected_pair_passed'] is False,'original runtime06 near rejection differs')
    restored=prior['platform/normal-restoration.json']
    need(not restored['errors'] and restored['compaction_restoration_verified'] is True
         and len(restored['hardware'])==3 and {row['cpu'] for row in restored['hardware']}=={0,1,8}
         and all(row['verified'] and row['observed_value']==row['expected_value']==0 for row in restored['hardware'])
         and restored['isolation']['cpu_isolation_restoration_verified'] is True
         and restored['isolation']['native_start_grant_sent'] is False,'runtime06 restoration/no-grant differs')
    for name,digest in DIAGNOSTIC_FILES.items():
        path=DATA/'diagnostics-d521'/name;raw=read(path,2*1024**2,deadline)
        need(sha(raw)==digest,'D521 restoration bytes differ: '+name)
        value=parse(raw);need(value['verified'] is True,'D521 restoration unverified')
        if '/compaction/' in name:
            need(value['requested_value']==value['observed_value']==1,'D521 compaction restoration differs')
        else:
            need(not value['errors'] and value['partition_absent'] is True
                 and value['maintenance_restoration_verified'] is True,'D521 isolation restoration differs')
        result.prior_epochs['d521/'+name]=list(epoch(protected(path)))
    for unit in ('cpu-prefetch-recovery-stage18-clock-diag-d521-1.service',
                 'cpu-prefetch-recovery-stage18-clock-diag-d521-0.service'):
        need(not Path('/sys/fs/cgroup',unit).exists(),'D521 diagnostic cgroup remains')
    raw=platform._systemctl('show','cpu-prefetch-stage18-demo-operator-06.service',
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus',deadline=deadline)
    need(dict(line.split('=',1) for line in raw.splitlines())==dict(ActiveState='failed',MainPID='0',ControlPID='0',
         InvocationID='509a7293fa2946f28037928b2ef1ae2d',ExecMainStatus='1'),
         'runtime06 is not the stopped original invocation')


def _prestart_stopped_attempt(result,deadline):
    """Preserve runtime07's pre-grant failure; never adopt its qualified owners."""
    import stage18_demo_platform_v1 as platform
    import stage18_demo_clock_policy_v3 as policy
    prior={}
    for name,digest in PRESTART_STOPPED_FILES.items():
        path=PRESTART_STOPPED_ATTEMPT/name;raw=read(path,2*1024**2,deadline)
        need(sha(raw)==digest,'stopped runtime07 bytes differ: '+name)
        prior[name]=parse(raw);result.prior_epochs['prestart07/'+name]=list(epoch(protected(path)))
    reservation=DATA/'source-admission-07.json';raw=read(reservation,2*1024**2,deadline)
    need(sha(raw)==PRESTART_STOPPED_SOURCE_ADMISSION_SHA,'stopped runtime07 reservation differs')
    need(parse(raw)['declaration_sha256']==sha(canonical(result.declaration)),'runtime07 declaration differs')
    result.prior_epochs['prestart07-reservation']=list(epoch(protected(reservation)))
    need(not os.path.lexists(PRESTART_STOPPED_ATTEMPT/'controller')
         and not os.path.lexists(PRESTART_STOPPED_ATTEMPT/'final'),'runtime07 continued beyond prestart rejection')
    native=PRESTART_STOPPED_ATTEMPT/'native';protected(native,directory=True)
    need(not any(native.iterdir()),'runtime07 native namespace is not empty')
    for name in ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'):
        path=PRESTART_STOPPED_ATTEMPT/'store'/name;protected(path,directory=True)
        need(not any(path.iterdir()),'runtime07 Store transactions exist')
    need(prior['sources/failure.json']['failure']=='Stage18 demo prestart: native worker rejected before waiting entry',
         'runtime07 prestart rejection differs')
    source=prior['sources/verified-bank.json']['actual_verification_process_observation']
    need(source['source_count']==72 and source['actual_workers_reaped'] is True,'runtime07 source replay incomplete')
    scope=prior['execution-admission.json']['binding_scope']
    need(prior['execution-admission.json']['clock_policy_sha256']==policy.CONTRACT_SHA256
         and prior['execution-admission.json']['automatic_retry_allowed'] is False,
         'runtime07 original policy or no-retry binding differs')
    for name in ('clock-qualification/near/result.json','clock-qualification/far/result.json','q15-qualification/terminal.json'):
        value=prior[name];cleanup=value['cleanup']
        need(value['binding_scope']==scope and cleanup['returncode']==0 and cleanup['leader_reaped'] is True
             and cleanup['process_group_gone'] is True and cleanup['cleanup_deadline_overrun'] is False,
             'runtime07 qualifier scope or worker cleanup differs')
        if name.startswith('clock-'):
            need(value['status']=='CLOCK_PAIR_QUALIFIED' and value['outcomes']['selected_pair_passed'] is True,
                 'runtime07 selected clock qualification differs')
        else:need(value['status']=='Q15_RW_VERIFIED' and value['failure'] is None,'runtime07 Q15 result differs')
    restored=prior['platform/normal-restoration.json']
    need(not restored['errors'] and restored['compaction_restoration_verified'] is True
         and len(restored['hardware'])==3 and {row['cpu'] for row in restored['hardware']}=={0,1,8}
         and all(row['verified'] and row['observed_value']==row['expected_value']==0 for row in restored['hardware'])
         and restored['isolation']['binding_scope']==scope
         and all(restored['isolation'][key] is True for key in ('cpu_isolation_restoration_verified',
             'controller_affinity_restoration_verified','maintenance_restoration_verified'))
         and restored['isolation']['native_start_grant_sent'] is False,'runtime07 restoration/no-grant differs')
    raw=platform._systemctl('show','cpu-prefetch-stage18-demo-operator-07.service',
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus',deadline=deadline)
    need(dict(line.split('=',1) for line in raw.splitlines())==dict(ActiveState='failed',MainPID='0',ControlPID='0',
         InvocationID='e8a4814b2cf8492cb02ec1e11511d34a',ExecMainStatus='1'),
         'runtime07 is not the stopped original invocation')


def _collection_stopped_attempt(result,deadline):
    """Preserve runtime08's granted, failed publication without reusing owners."""
    import stage18_demo_platform_v1 as platform
    import stage18_demo_clock_policy_v3 as policy
    prior={}
    for name,digest in COLLECTION_STOPPED_FILES.items():
        path=COLLECTION_STOPPED_ATTEMPT/name;raw=read(path,2*1024**2,deadline)
        need(sha(raw)==digest,'stopped runtime08 bytes differ: '+name)
        prior[name]=parse(raw);result.prior_epochs['collection08/'+name]=list(epoch(protected(path)))
    reservation=DATA/'source-admission-08.json';raw=read(reservation,2*1024**2,deadline)
    need(sha(raw)==COLLECTION_STOPPED_SOURCE_ADMISSION_SHA,'stopped runtime08 reservation differs')
    need(parse(raw)['declaration_sha256']==sha(canonical(result.declaration)),'runtime08 declaration differs')
    result.prior_epochs['collection08-reservation']=list(epoch(protected(reservation)))
    native=COLLECTION_STOPPED_ATTEMPT/'native';protected(native,directory=True)
    need(set(os.listdir(native))=={Path(name).name for name in COLLECTION_STOPPED_FILES if name.startswith('native/')},
         'runtime08 retained native inventory differs')
    for name in ('objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'):
        path=COLLECTION_STOPPED_ATTEMPT/'store'/name;protected(path,directory=True)
        need(not any(path.iterdir()),'runtime08 Store transactions exist')
    final=COLLECTION_STOPPED_ATTEMPT/'final';protected(final,directory=True)
    need(not any(final.iterdir()),'runtime08 final custody publication exists')
    source=prior['sources/verified-bank.json']['actual_verification_process_observation']
    need(source['source_count']==72 and source['actual_workers_reaped'] is True,'runtime08 source replay incomplete')
    admission=prior['execution-admission.json'];scope=admission['binding_scope']
    need(admission['clock_policy_sha256']==policy.CONTRACT_SHA256 and admission['automatic_retry_allowed'] is False,
         'runtime08 original policy or no-retry binding differs')
    for name in ('clock-qualification/near/result.json','clock-qualification/far/result.json','q15-qualification/terminal.json'):
        value=prior[name];cleanup=value['cleanup']
        need(value['binding_scope']==scope and cleanup['returncode']==0 and cleanup['leader_reaped'] is True
             and cleanup['process_group_gone'] is True and cleanup['cleanup_deadline_overrun'] is False,
             'runtime08 qualifier scope or worker cleanup differs')
        if name.startswith('clock-'):
            need(value['status']=='CLOCK_PAIR_QUALIFIED' and value['outcomes']['selected_pair_passed'] is True,
                 'runtime08 selected clock qualification differs')
        else:need(value['status']=='Q15_RW_VERIFIED' and value['failure'] is None,'runtime08 Q15 result differs')
    terminal=prior['controller/terminal.json'];process=terminal['native_process'];cleanup=process['cleanup']
    need(terminal['scope']==scope and terminal['status']=='FAILED_STOPPED' and terminal['captures_acknowledged']==0
         and terminal['failure']=='Stage18 checkpoint channel: native exited before channel completion'
         and prior['controller/grant-sent.json']['native_start_grant_sent'] is True
         and process['native_start_grant_sent'] is True and process['returncode']==1
         and process['supervisor_released'] is True and cleanup['leader_reaped'] is True
         and cleanup['process_group_gone'] is True and cleanup['cleanup_deadline_overrun'] is False,
         'runtime08 original grant/failure/native cleanup differs')
    summary=parse(process['stdout'])
    need(summary['attempted']==1 and summary['completed']==summary['retained']==summary['analyzed']==0
         and summary['stop']==6,'runtime08 capture-failed outcome differs')
    checkpoint=prior['native/s18-e0-checkpoint.json']
    need(checkpoint['native_returned'] is True and checkpoint['native_complete'] is False
         and checkpoint['callback_succeeded'] is False
         and checkpoint['callback_invocations']==checkpoint['publication_write_attempts']==1
         and checkpoint['unconfirmed_capture_write_may_exist'] is True
         and checkpoint['verified_capture_artifacts']==[],'runtime08 first-publication failure differs')
    restored=prior['platform/normal-restoration.json']
    need(not restored['errors'] and restored['compaction_restoration_verified'] is True
         and len(restored['hardware'])==3 and {row['cpu'] for row in restored['hardware']}=={0,1,8}
         and all(row['verified'] and row['observed_value']==row['expected_value']==0 for row in restored['hardware'])
         and restored['isolation']['binding_scope']==scope
         and all(restored['isolation'][key] is True for key in ('cpu_isolation_restoration_verified',
             'controller_affinity_restoration_verified','maintenance_restoration_verified')),
         'runtime08 normal restoration differs')
    raw=platform._systemctl('show','cpu-prefetch-stage18-demo-operator-08.service',
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus',deadline=deadline)
    need(dict(line.split('=',1) for line in raw.splitlines())==dict(ActiveState='failed',MainPID='0',ControlPID='0',
         InvocationID='138e3e09454a455ca91498803a82ade1',ExecMainStatus='1'),
         'runtime08 is not the stopped original invocation')


def _q15_stopped_attempt(result,deadline):
    """Preserve runtime09's failed Q15 without adopting any old live owner."""
    import stage18_demo_platform_v1 as platform
    import stage18_demo_clock_policy_v3 as policy
    prior={}
    for name,digest in Q15_STOPPED_FILES.items():
        path=Q15_STOPPED_ATTEMPT/name;raw=read(path,2*1024**2,deadline)
        need(sha(raw)==digest,'stopped runtime09 bytes differ: '+name)
        prior[name]=parse(raw);result.prior_epochs['q15stopped09/'+name]=list(epoch(protected(path)))
    reservation=DATA/'source-admission-09.json';raw=read(reservation,2*1024**2,deadline)
    need(sha(raw)==Q15_STOPPED_SOURCE_ADMISSION_SHA,'stopped runtime09 reservation differs')
    need(parse(raw)['declaration_sha256']==sha(canonical(result.declaration)),'runtime09 declaration differs')
    result.prior_epochs['q15stopped09-reservation']=list(epoch(protected(reservation)))
    need(all(not os.path.lexists(Q15_STOPPED_ATTEMPT/name) for name in ('controller','execution-admission.json','final')),
         'runtime09 already admitted native execution')
    native=Q15_STOPPED_ATTEMPT/'native';protected(native,directory=True)
    need(not any(native.iterdir()),'runtime09 native namespace is not empty')
    transactions={'objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'}
    store=Q15_STOPPED_ATTEMPT/'store';protected(store,directory=True)
    need(transactions<=set(os.listdir(store))<=transactions|{'scope.json','owner.lock'},'runtime09 Store inventory differs')
    for name in transactions:
        path=store/name;protected(path,directory=True)
        need(not any(path.iterdir()),'runtime09 Store transactions exist')
    for name in set(os.listdir(store))-transactions:protected(store/name)
    source=prior['sources/verified-bank.json']['actual_verification_process_observation']
    need(source['source_count']==72 and source['actual_workers_reaped'] is True
         and source['operation']=='VERIFY_SCHEDULES'
         and prior['sources/verified-bank.json']['report']['generation_replay_performed'] is True
         and prior['sources/author-complete.json']['source_generation_performed_here'] is False,
         'runtime09 source replay incomplete')
    clock=prior['clock-qualification/completion.json'];scope=clock['binding_scope']
    need(scope['declaration_sha256']==sha(canonical(result.declaration))
         and clock['clock_pairs_qualified'] is True and clock['execution_authority'] is False
         and canonical(clock['clock_policy'])==canonical(policy.contract()),'runtime09 clock completion differs')
    qualifiers=[(source['observed_cleanup'],0)]
    for role in ('near','far'):
        value=prior['clock-qualification/'+role+'/result.json']
        need(value['binding_scope']==scope and value['pair']==role and value['status']=='CLOCK_PAIR_QUALIFIED'
             and value['outcomes']['selected_pair_passed'] is True,'runtime09 selected clock qualification differs')
        qualifiers.append((value['cleanup'],0))
    q15=prior['q15-qualification/terminal.json']
    need(q15['binding_scope']==scope and q15['status']=='STOPPED' and q15['failure']=='worker exited or pidfd is invalid'
         and q15['clock_and_q15_evidence_complete'] is False and q15['execution_authority'] is False
         and q15['automatic_retries']==0 and q15['read_result'] is q15['write_result'] is None
         and prior['sources/failure.json']['failure']==q15['failure'],'runtime09 Q15 stopped result differs')
    expected_console=(
        'S17-Q15R-CPU-DIAG identity_present=1 family=6 model=0x3e mapping_registered=1 cpu_set_accepted=1\n'
        'runner: FAIL: Q15-R evidence publication failed: S17-Q15R-PROBE-EVIDENCE: H0 probe evidence rejected; '
        'expected_cpu=0 expected_node=0 expected_pages=12800; '
        'regular_stream minor_faults=1 major_faults=0 singleton_affinity=1 entry_cpu=0 exit_cpu=0 '
        'residency_passed=1 content_unchanged=1 pointer_cycle_passed=1; '
        'pointer_dependent minor_faults=0 major_faults=0 singleton_affinity=1 entry_cpu=0 exit_cpu=0 '
        'residency_passed=1 content_unchanged=1 pointer_cycle_passed=1\n')
    need(q15['console_hex']==expected_console.encode().hex(),'runtime09 Q15 exact CPU0 minor-fault console differs')
    qualifiers.append((q15['cleanup'],1))
    for cleanup,returncode in qualifiers:
        need(cleanup['returncode']==returncode and cleanup['leader_reaped'] is True
             and cleanup['process_group_gone'] is True and cleanup['cleanup_deadline_overrun'] is False
             and cleanup['leader_wait_timed_out'] is False and cleanup['descendants_detected_after_leader_exit'] is False,
             'runtime09 qualifier/source worker cleanup differs')
    restored=prior['platform/normal-restoration.json']
    need(not restored['errors'] and restored['compaction_restoration_verified'] is True
         and len(restored['hardware'])==3 and {row['cpu'] for row in restored['hardware']}=={0,1,8}
         and all(row['verified'] and row['observed_value']==row['expected_value']==0 for row in restored['hardware'])
         and restored['compaction']['verified'] is True
         and restored['compaction']['observed_value']==restored['compaction']['requested_value']==1
         and restored['isolation']['binding_scope']==scope and not restored['isolation']['errors']
         and all(restored['isolation'][key] is True for key in ('cpu_isolation_restoration_verified',
             'controller_affinity_restoration_verified','maintenance_restoration_verified'))
         and restored['isolation']['native_start_grant_sent'] is False,'runtime09 restoration/no-grant differs')
    raw=platform._systemctl('show','cpu-prefetch-stage18-demo-operator-09.service',
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus',deadline=deadline)
    need(dict(line.split('=',1) for line in raw.splitlines())==dict(ActiveState='failed',MainPID='0',ControlPID='0',
         InvocationID='dfa043625ff440cfa1c514e9583aa275',ExecMainStatus='1'),
         'runtime09 is not the stopped original invocation')


def _handoff_stopped_attempt(result,deadline):
    """Retain runtime10's published but unacknowledged first checkpoint as history.

    Stream the six original artifacts once under this admission deadline. Later
    guards check their protected epochs, without rehashing the failed capture or
    constructing any old qualification, source, or custody owner.
    """
    import stage18_demo_platform_v1 as platform
    import stage18_demo_clock_policy_v3 as policy
    prior={}
    for name,digest in HANDOFF_STOPPED_FILES.items():
        path=HANDOFF_STOPPED_ATTEMPT/name;raw=read(path,2*1024**2,deadline)
        need(sha(raw)==digest,'stopped runtime10 bytes differ: '+name)
        prior[name]=parse(raw);result.prior_epochs['handoff10/'+name]=list(epoch(protected(path)))
    reservation=DATA/'source-admission-10.json';raw=read(reservation,2*1024**2,deadline)
    need(sha(raw)==HANDOFF_STOPPED_SOURCE_ADMISSION_SHA,'stopped runtime10 reservation differs')
    need(parse(raw)['declaration_sha256']==sha(canonical(result.declaration)),'runtime10 declaration differs')
    result.prior_epochs['handoff10-reservation']=list(epoch(protected(reservation)))
    native=HANDOFF_STOPPED_ATTEMPT/'native';protected(native,directory=True)
    metadata={Path(name).name for name in HANDOFF_STOPPED_FILES if name.startswith('native/')}
    need(len(metadata)==4 and len(HANDOFF_STOPPED_RAW)==6
         and set(os.listdir(native))==metadata|set(HANDOFF_STOPPED_RAW),'runtime10 native inventory differs')
    final=HANDOFF_STOPPED_ATTEMPT/'final';protected(final,directory=True)
    need(not any(final.iterdir()),'runtime10 final custody publication exists')
    exit_root=HANDOFF_STOPPED_ATTEMPT/'exit';protected(exit_root,directory=True)
    need(set(os.listdir(exit_root))=={'preparation.json'},'runtime10 exit inventory differs')
    transactions={'objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'}
    store=HANDOFF_STOPPED_ATTEMPT/'store';protected(store,directory=True)
    need(transactions<=set(os.listdir(store))<=transactions|{'scope.json','owner.lock'},'runtime10 Store inventory differs')
    for name in transactions:
        path=store/name;protected(path,directory=True)
        need(not any(path.iterdir()),'runtime10 Store transactions exist')
    for name in set(os.listdir(store))-transactions:protected(store/name)
    source=prior['sources/verified-bank.json']['actual_verification_process_observation']
    report=prior['sources/verified-bank.json']['report']
    need(type(source['source_count']) is int and source['source_count']==72
         and source['actual_workers_reaped'] is True and source['operation']=='VERIFY_SCHEDULES'
         and report['source_count']==72 and report['generation_replay_performed'] is True
         and report['original_bytes_verified'] is True and report['source_generation_performed'] is False
         and prior['sources/author-complete.json']['source_generation_performed_here'] is False,
         'runtime10 source replay incomplete or redrawn')
    admission=prior['execution-admission.json'];scope=admission['binding_scope']
    need(scope['declaration_sha256']==sha(canonical(result.declaration))
         and admission['namespace_admission_sha256']==HANDOFF_STOPPED_SOURCE_ADMISSION_SHA
         and admission['clock_policy_sha256']==policy.CONTRACT_SHA256
         and canonical(admission['clock_policy'])==canonical(policy.contract())
         and admission['automatic_retry_allowed'] is False and admission['formal_d402_credit'] is False,
         'runtime10 original execution admission differs')
    clock=prior['clock-qualification/completion.json']
    need(clock['binding_scope']==scope and clock['clock_pairs_qualified'] is True
         and clock['execution_authority'] is False,'runtime10 clock completion differs')
    qualifiers=[(source['observed_cleanup'],0)]
    for role in ('near','far'):
        value=prior['clock-qualification/'+role+'/result.json']
        need(value['binding_scope']==scope and value['pair']==role and value['status']=='CLOCK_PAIR_QUALIFIED'
             and value['outcomes']['selected_pair_passed'] is True,'runtime10 selected clock qualification differs')
        qualifiers.append((value['cleanup'],0))
    q15=prior['q15-qualification/terminal.json'];proof=admission['q15']
    need(q15['binding_scope']==scope==proof['binding_scope'] and q15['status']=='Q15_RW_VERIFIED'
         and q15['failure'] is None and q15['clock_and_q15_evidence_complete'] is True
         and q15['execution_authority'] is False and proof['q15_verified'] is True
         and proof['execution_authority'] is False
         and proof['files']['terminal.json']['sha256']==HANDOFF_STOPPED_FILES['q15-qualification/terminal.json']
         and all(type(q15[key]) is dict and q15[key]==proof['files'][Path(q15[key]['path']).name]
                 for key in ('read_result','write_result')),
         'runtime10 successful historical Q15 proof differs')
    qualifiers.append((q15['cleanup'],0))
    terminal=prior['controller/terminal.json'];process=terminal['native_process']
    failure='Stage18 checkpoint channel: requested retention budget exceeds parent limit'
    need(terminal['scope']==scope and terminal['status']=='FAILED_STOPPED'
         and type(terminal['captures_acknowledged']) is int and terminal['captures_acknowledged']==0
         and terminal['failure']==failure==prior['sources/failure.json']['failure']
         and prior['controller/completion-failure.json']['failure']==failure
         and prior['controller/grant-sent.json']['native_start_grant_sent'] is True
         and process['native_start_grant_sent'] is True and process['native_start_grant_attempted'] is True
         and process['returncode']==-15 and process['supervisor_released'] is True
         and terminal['final_custody_verified'] is False and terminal['formal_d402_credit'] is False
         and terminal['execution_authority'] is False,'runtime10 actual grant/failure/cleanup differs')
    qualifiers.append((process['cleanup'],-15))
    for cleanup,returncode in qualifiers:
        need(type(cleanup['returncode']) is int and cleanup['returncode']==returncode
             and cleanup['leader_reaped'] is True and cleanup['process_group_gone'] is True
             and cleanup['cleanup_deadline_overrun'] is False and cleanup['leader_wait_timed_out'] is False
             and cleanup['descendants_detected_after_leader_exit'] is False,'runtime10 worker cleanup differs')
    checkpoint=prior['native/s18-e0-checkpoint.json'];capture=prior['native/s18-e0-native-record.json']
    need(checkpoint['native_returned'] is True and checkpoint['native_complete'] is True
         and checkpoint['callback_succeeded'] is True and checkpoint['native_exception'] is False
         and type(checkpoint['callback_invocations']) is int and checkpoint['callback_invocations']==1
         and type(checkpoint['publication_write_attempts']) is int and checkpoint['publication_write_attempts']==6
         and checkpoint['unconfirmed_capture_write_may_exist'] is False
         and checkpoint['archive_custody_verified'] is False and checkpoint['inferential_validity_established'] is False
         and checkpoint['execution_authority'] is False and capture['final_custody_verified'] is False
         and capture['storage_release_authority'] is False and capture['measurement_authority'] is False
         and capture['checkpoint']['sha256']==HANDOFF_STOPPED_FILES['native/s18-e0-checkpoint.json'],
         'runtime10 first checkpoint publication/custody differs')
    artifacts=checkpoint['verified_capture_artifacts']
    need(type(artifacts) is list and len(artifacts)==6
         and {row['file_name'] for row in artifacts}==set(HANDOFF_STOPPED_RAW),
         'runtime10 verified artifact inventory differs')
    descriptors={row['file_name']:row for row in artifacts}
    for name,row in HANDOFF_STOPPED_RAW.items():
        descriptor=descriptors[name]
        if name=='s18-e0-control.json':
            expected=('STAGE18_CAPTURE_CONTROL','cpu-prefetch-stage18-pilot-capture-control/1','application/json')
        elif name=='s18-e0-node-order.bin':expected=('STAGE18_NODE_ORDER','NODEORDER-U64LE-v1','application/octet-stream')
        else:expected=('STAGE18_PRIMARY_RAW','RAW-OBS-U64LE-LP-RUNID-v1','application/octet-stream')
        need({key:descriptor[key] for key in ('size_bytes','sha256')}==row
             and (descriptor['role'],descriptor['schema_identity'],descriptor['media_type'])==expected,
             'runtime10 raw checkpoint binding differs')
    restored=prior['platform/normal-restoration.json']
    need(not restored['errors'] and restored['compaction_restoration_verified'] is True
         and len(restored['hardware'])==3 and {row['cpu'] for row in restored['hardware']}=={0,1,8}
         and all(row['verified'] is True and row['observed_value']==row['expected_value']==0 for row in restored['hardware'])
         and restored['compaction']['verified'] is True
         and restored['compaction']['observed_value']==restored['compaction']['requested_value']==1
         and restored['isolation']['binding_scope']==scope and not restored['isolation']['errors']
         and all(restored['isolation'][key] is True for key in ('cpu_isolation_restoration_verified',
             'controller_affinity_restoration_verified','maintenance_restoration_verified')),
         'runtime10 normal restoration differs')
    # The isolation component did not send the global controller grant. Its false
    # component-local flag cannot negate the actual controller/process grant above.
    need(restored['isolation']['native_start_grant_sent'] is False,'runtime10 isolation component grant differs')
    preparation=prior['exit/preparation.json']
    need(preparation['scope']==scope
         and preparation['unit']['invocation_id']=='38b55c5737ea42e989a9a5caee40daec',
         'runtime10 cold exit preparation differs')
    raw=platform._systemctl('show','cpu-prefetch-stage18-demo-operator-10.service',
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus',deadline=deadline)
    need(dict(line.split('=',1) for line in raw.splitlines())==dict(ActiveState='failed',MainPID='0',ControlPID='0',
         InvocationID='38b55c5737ea42e989a9a5caee40daec',ExecMainStatus='1'),
         'runtime10 is not the stopped original invocation')
    for name,row in HANDOFF_STOPPED_RAW.items():
        path=native/name;info=protected(path)
        need(stat.S_IMODE(info.st_mode)==0o400,'runtime10 raw protected mode differs')
        need(_hash_file(path,row['size_bytes'],deadline)==row,'runtime10 raw bytes differ: '+name)
        need(epoch(protected(path))==epoch(info),'runtime10 raw epoch changed during admission')
        result.prior_epochs['handoff10-raw/'+name]=list(epoch(info))
    before(deadline)


def _next_q15_stopped_attempt(result,deadline):
    """Preserve runtime11's failed Q15 without adopting any old live owner."""
    import stage18_demo_platform_v1 as platform
    import stage18_demo_clock_policy_v3 as policy
    prior={}
    for name,digest in NEXT_Q15_STOPPED_FILES.items():
        path=NEXT_Q15_STOPPED_ATTEMPT/name;raw=read(path,2*1024**2,deadline)
        need(sha(raw)==digest,'stopped runtime11 bytes differ: '+name)
        prior[name]=parse(raw);result.prior_epochs['q15stopped11/'+name]=list(epoch(protected(path)))
    reservation=DATA/'source-admission-11.json';raw=read(reservation,2*1024**2,deadline)
    need(sha(raw)==NEXT_Q15_STOPPED_SOURCE_ADMISSION_SHA,'stopped runtime11 reservation differs')
    need(parse(raw)['declaration_sha256']==sha(canonical(result.declaration)),'runtime11 declaration differs')
    result.prior_epochs['q15stopped11-reservation']=list(epoch(protected(reservation)))
    need(all(not os.path.lexists(NEXT_Q15_STOPPED_ATTEMPT/name) for name in ('controller','execution-admission.json','final','exit')),
         'runtime11 already admitted native execution')
    native=NEXT_Q15_STOPPED_ATTEMPT/'native';protected(native,directory=True)
    need(not any(native.iterdir()),'runtime11 native namespace is not empty')
    transactions={'objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'}
    store=NEXT_Q15_STOPPED_ATTEMPT/'store';protected(store,directory=True)
    need(transactions<=set(os.listdir(store))<=transactions|{'scope.json','owner.lock'},'runtime11 Store inventory differs')
    for name in transactions:
        path=store/name;protected(path,directory=True)
        need(not any(path.iterdir()),'runtime11 Store transactions exist')
    for name in set(os.listdir(store))-transactions:protected(store/name)
    source=prior['sources/verified-bank.json']['actual_verification_process_observation']
    need(source['source_count']==72 and source['actual_workers_reaped'] is True
         and source['operation']=='VERIFY_SCHEDULES'
         and prior['sources/verified-bank.json']['report']['generation_replay_performed'] is True
         and prior['sources/verified-bank.json']['report']['source_count']==72
         and prior['sources/verified-bank.json']['report']['source_generation_performed'] is False
         and prior['sources/verified-bank.json']['report']['original_bytes_verified'] is True
         and prior['sources/author-complete.json']['source_generation_performed_here'] is False,
         'runtime11 source replay incomplete')
    clock=prior['clock-qualification/completion.json'];scope=clock['binding_scope']
    need(scope['declaration_sha256']==sha(canonical(result.declaration))
         and clock['clock_pairs_qualified'] is True and clock['execution_authority'] is False
         and canonical(clock['clock_policy'])==canonical(policy.contract()),'runtime11 clock completion differs')
    qualifiers=[(source['observed_cleanup'],0)]
    for role in ('near','far'):
        value=prior['clock-qualification/'+role+'/result.json']
        need(value['binding_scope']==scope and value['pair']==role and value['status']=='CLOCK_PAIR_QUALIFIED'
             and value['outcomes']['selected_pair_passed'] is True,'runtime11 selected clock qualification differs')
        qualifiers.append((value['cleanup'],0))
    q15=prior['q15-qualification/terminal.json']
    need(q15['binding_scope']==scope and q15['status']=='STOPPED' and q15['failure']=='worker exited or pidfd is invalid'
         and q15['clock_and_q15_evidence_complete'] is False and q15['execution_authority'] is False
         and q15['automatic_retries']==0 and q15['read_result'] is q15['write_result'] is None
         and prior['sources/failure.json']['failure']==q15['failure'],'runtime11 Q15 stopped result differs')
    expected_console=(
        'S17-Q15R-CPU-DIAG identity_present=1 family=6 model=0x3e mapping_registered=1 cpu_set_accepted=1\n'
        'runner: FAIL: Q15-R evidence publication failed: S17-Q15R-PROBE-EVIDENCE: H0 probe evidence rejected; '
        'expected_cpu=0 expected_node=0 expected_pages=12800; '
        'regular_stream minor_faults=1 major_faults=0 singleton_affinity=1 entry_cpu=0 exit_cpu=0 '
        'residency_passed=1 content_unchanged=1 pointer_cycle_passed=1; '
        'pointer_dependent minor_faults=0 major_faults=0 singleton_affinity=1 entry_cpu=0 exit_cpu=0 '
        'residency_passed=1 content_unchanged=1 pointer_cycle_passed=1\n')
    need(q15['console_hex']==expected_console.encode().hex(),'runtime11 Q15 exact CPU0 minor-fault console differs')
    qualifiers.append((q15['cleanup'],1))
    for cleanup,returncode in qualifiers:
        need(cleanup['returncode']==returncode and cleanup['leader_reaped'] is True
             and cleanup['process_group_gone'] is True and cleanup['cleanup_deadline_overrun'] is False
             and cleanup['leader_wait_timed_out'] is False and cleanup['descendants_detected_after_leader_exit'] is False,
             'runtime11 qualifier/source worker cleanup differs')
    restored=prior['platform/normal-restoration.json']
    need(not restored['errors'] and restored['compaction_restoration_verified'] is True
         and len(restored['hardware'])==3 and {row['cpu'] for row in restored['hardware']}=={0,1,8}
         and all(row['verified'] and row['observed_value']==row['expected_value']==0 for row in restored['hardware'])
         and restored['compaction']['verified'] is True
         and restored['compaction']['observed_value']==restored['compaction']['requested_value']==1
         and restored['isolation']['binding_scope']==scope and not restored['isolation']['errors']
         and all(restored['isolation'][key] is True for key in ('cpu_isolation_restoration_verified',
             'controller_affinity_restoration_verified','maintenance_restoration_verified'))
         and restored['isolation']['native_start_grant_sent'] is False,'runtime11 restoration/no-grant differs')
    raw=platform._systemctl('show','cpu-prefetch-stage18-demo-operator-11.service',
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus',deadline=deadline)
    need(dict(line.split('=',1) for line in raw.splitlines())==dict(ActiveState='failed',MainPID='0',ControlPID='0',
         InvocationID='61ef33ece33f48899d8cc17b22374b17',ExecMainStatus='1'),
         'runtime11 is not the stopped original invocation')


def _retention_stopped_attempt(result,deadline):
    """Retain runtime12's published but unacknowledged first checkpoint as history.

    Stream the six original artifacts once under this admission deadline. Later
    guards check their protected epochs, without rehashing the failed capture or
    constructing any old qualification, source, or custody owner.
    """
    import stage18_demo_platform_v1 as platform
    import stage18_demo_clock_policy_v3 as policy
    prior={}
    for name,digest in RETENTION_STOPPED_FILES.items():
        path=RETENTION_STOPPED_ATTEMPT/name;raw=read(path,2*1024**2,deadline)
        need(sha(raw)==digest,'stopped runtime12 bytes differ: '+name)
        prior[name]=parse(raw);result.prior_epochs['retention12/'+name]=list(epoch(protected(path)))
    reservation=DATA/'source-admission-12.json';raw=read(reservation,2*1024**2,deadline)
    need(sha(raw)==RETENTION_STOPPED_SOURCE_ADMISSION_SHA,'stopped runtime12 reservation differs')
    need(parse(raw)['declaration_sha256']==sha(canonical(result.declaration)),'runtime12 declaration differs')
    result.prior_epochs['retention12-reservation']=list(epoch(protected(reservation)))
    native=RETENTION_STOPPED_ATTEMPT/'native';protected(native,directory=True)
    metadata={Path(name).name for name in RETENTION_STOPPED_FILES if name.startswith('native/')}
    need(len(metadata)==4 and len(RETENTION_STOPPED_RAW)==6
         and set(os.listdir(native))==metadata|set(RETENTION_STOPPED_RAW),'runtime12 native inventory differs')
    final=RETENTION_STOPPED_ATTEMPT/'final';protected(final,directory=True)
    need(not any(final.iterdir()),'runtime12 final custody publication exists')
    exit_root=RETENTION_STOPPED_ATTEMPT/'exit';protected(exit_root,directory=True)
    need(set(os.listdir(exit_root))=={'preparation.json'},'runtime12 exit inventory differs')
    transactions={'objects','intents','manifests','receipts','release-hold','release-intents','release-receipts'}
    store=RETENTION_STOPPED_ATTEMPT/'store';protected(store,directory=True)
    need(transactions<=set(os.listdir(store))<=transactions|{'scope.json','owner.lock'},'runtime12 Store inventory differs')
    for name in transactions:
        path=store/name;protected(path,directory=True)
        need(not any(path.iterdir()),'runtime12 Store transactions exist')
    for name in set(os.listdir(store))-transactions:protected(store/name)
    source=prior['sources/verified-bank.json']['actual_verification_process_observation']
    report=prior['sources/verified-bank.json']['report']
    need(type(source['source_count']) is int and source['source_count']==72
         and source['actual_workers_reaped'] is True and source['operation']=='VERIFY_SCHEDULES'
         and report['source_count']==72 and report['generation_replay_performed'] is True
         and report['original_bytes_verified'] is True and report['source_generation_performed'] is False
         and prior['sources/author-complete.json']['source_generation_performed_here'] is False,
         'runtime12 source replay incomplete or redrawn')
    admission=prior['execution-admission.json'];scope=admission['binding_scope']
    need(scope['declaration_sha256']==sha(canonical(result.declaration))
         and admission['namespace_admission_sha256']==RETENTION_STOPPED_SOURCE_ADMISSION_SHA
         and admission['clock_policy_sha256']==policy.CONTRACT_SHA256
         and canonical(admission['clock_policy'])==canonical(policy.contract())
         and admission['automatic_retry_allowed'] is False and admission['formal_d402_credit'] is False,
         'runtime12 original execution admission differs')
    clock=prior['clock-qualification/completion.json']
    need(clock['binding_scope']==scope and clock['clock_pairs_qualified'] is True
         and clock['execution_authority'] is False,'runtime12 clock completion differs')
    qualifiers=[(source['observed_cleanup'],0)]
    for role in ('near','far'):
        value=prior['clock-qualification/'+role+'/result.json']
        need(value['binding_scope']==scope and value['pair']==role and value['status']=='CLOCK_PAIR_QUALIFIED'
             and value['outcomes']['selected_pair_passed'] is True,'runtime12 selected clock qualification differs')
        qualifiers.append((value['cleanup'],0))
    q15=prior['q15-qualification/terminal.json'];proof=admission['q15']
    need(q15['binding_scope']==scope==proof['binding_scope'] and q15['status']=='Q15_RW_VERIFIED'
         and q15['failure'] is None and q15['clock_and_q15_evidence_complete'] is True
         and q15['execution_authority'] is False and proof['q15_verified'] is True
         and proof['execution_authority'] is False
         and proof['files']['terminal.json']['sha256']==RETENTION_STOPPED_FILES['q15-qualification/terminal.json']
         and all(type(q15[key]) is dict and q15[key]==proof['files'][Path(q15[key]['path']).name]
                 for key in ('read_result','write_result')),
         'runtime12 successful historical Q15 proof differs')
    qualifiers.append((q15['cleanup'],0))
    terminal=prior['controller/terminal.json'];process=terminal['native_process']
    failure=('Stage18 fixed demo checkpoint: Stage18 demo joined workspace: '
             'Stage18 encoded retention: Stage18 live analysis: checkpoint byte quota exceeded')
    need(terminal['scope']==scope and terminal['status']=='FAILED_STOPPED'
         and type(terminal['captures_acknowledged']) is int and terminal['captures_acknowledged']==0
         and terminal['failure']==failure==prior['sources/failure.json']['failure']
         and prior['controller/completion-failure.json']['failure']==failure
         and prior['controller/grant-sent.json']['native_start_grant_sent'] is True
         and process['native_start_grant_sent'] is True and process['native_start_grant_attempted'] is True
         and process['returncode']==-15 and process['supervisor_released'] is True
         and terminal['final_custody_verified'] is False and terminal['formal_d402_credit'] is False
         and terminal['execution_authority'] is False,'runtime12 actual grant/failure/cleanup differs')
    qualifiers.append((process['cleanup'],-15))
    for cleanup,returncode in qualifiers:
        need(type(cleanup['returncode']) is int and cleanup['returncode']==returncode
             and cleanup['leader_reaped'] is True and cleanup['process_group_gone'] is True
             and cleanup['cleanup_deadline_overrun'] is False and cleanup['leader_wait_timed_out'] is False
             and cleanup['descendants_detected_after_leader_exit'] is False,'runtime12 worker cleanup differs')
    checkpoint=prior['native/s18-e0-checkpoint.json'];capture=prior['native/s18-e0-native-record.json']
    need(checkpoint['native_returned'] is True and checkpoint['native_complete'] is True
         and checkpoint['callback_succeeded'] is True and checkpoint['native_exception'] is False
         and type(checkpoint['callback_invocations']) is int and checkpoint['callback_invocations']==1
         and type(checkpoint['publication_write_attempts']) is int and checkpoint['publication_write_attempts']==6
         and checkpoint['unconfirmed_capture_write_may_exist'] is False
         and checkpoint['archive_custody_verified'] is False and checkpoint['inferential_validity_established'] is False
         and checkpoint['execution_authority'] is False and capture['final_custody_verified'] is False
         and capture['storage_release_authority'] is False and capture['measurement_authority'] is False
         and capture['checkpoint']['sha256']==RETENTION_STOPPED_FILES['native/s18-e0-checkpoint.json'],
         'runtime12 first checkpoint publication/custody differs')
    artifacts=checkpoint['verified_capture_artifacts']
    need(type(artifacts) is list and len(artifacts)==6
         and {row['file_name'] for row in artifacts}==set(RETENTION_STOPPED_RAW),
         'runtime12 verified artifact inventory differs')
    descriptors={row['file_name']:row for row in artifacts}
    for name,row in RETENTION_STOPPED_RAW.items():
        descriptor=descriptors[name]
        if name=='s18-e0-control.json':
            expected=('STAGE18_CAPTURE_CONTROL','cpu-prefetch-stage18-pilot-capture-control/1','application/json')
        elif name=='s18-e0-node-order.bin':expected=('STAGE18_NODE_ORDER','NODEORDER-U64LE-v1','application/octet-stream')
        else:expected=('STAGE18_PRIMARY_RAW','RAW-OBS-U64LE-LP-RUNID-v1','application/octet-stream')
        need({key:descriptor[key] for key in ('size_bytes','sha256')}==row
             and (descriptor['role'],descriptor['schema_identity'],descriptor['media_type'])==expected,
             'runtime12 raw checkpoint binding differs')
    restored=prior['platform/normal-restoration.json']
    need(not restored['errors'] and restored['compaction_restoration_verified'] is True
         and len(restored['hardware'])==3 and {row['cpu'] for row in restored['hardware']}=={0,1,8}
         and all(row['verified'] is True and row['observed_value']==row['expected_value']==0 for row in restored['hardware'])
         and restored['compaction']['verified'] is True
         and restored['compaction']['observed_value']==restored['compaction']['requested_value']==1
         and restored['isolation']['binding_scope']==scope and not restored['isolation']['errors']
         and all(restored['isolation'][key] is True for key in ('cpu_isolation_restoration_verified',
             'controller_affinity_restoration_verified','maintenance_restoration_verified')),
         'runtime12 normal restoration differs')
    # The isolation component did not send the global controller grant. Its false
    # component-local flag cannot negate the actual controller/process grant above.
    need(restored['isolation']['native_start_grant_sent'] is False,'runtime12 isolation component grant differs')
    preparation=prior['exit/preparation.json']
    need(preparation['scope']==scope
         and preparation['unit']['invocation_id']=='1bf088adddde4a46b369cc3661d576fe',
         'runtime12 cold exit preparation differs')
    raw=platform._systemctl('show','cpu-prefetch-stage18-demo-operator-12.service',
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus',deadline=deadline)
    need(dict(line.split('=',1) for line in raw.splitlines())==dict(ActiveState='failed',MainPID='0',ControlPID='0',
         InvocationID='1bf088adddde4a46b369cc3661d576fe',ExecMainStatus='1'),
         'runtime12 is not the stopped original invocation')
    for name,row in RETENTION_STOPPED_RAW.items():
        path=native/name;info=protected(path)
        need(stat.S_IMODE(info.st_mode)==0o400,'runtime12 raw protected mode differs')
        need(_hash_file(path,row['size_bytes'],deadline)==row,'runtime12 raw bytes differ: '+name)
        need(epoch(protected(path))==epoch(info),'runtime12 raw epoch changed during admission')
        result.prior_epochs['retention12-raw/'+name]=list(epoch(info))
    before(deadline)


def _fresh_declaration(profile,deadline):
    """Authenticate the approved frozen successor; never select seeds or author schedules."""
    need(profile.get('source_mode')==SOURCE_MODE and profile.get('declaration_sha256')==DECLARATION_SHA256,
         'explicit frozen fresh-bank profile required')
    need(sha(read(SOURCE/AMENDMENT,65536,deadline))==AMENDMENT_SHA256
         and sha(read(SOURCE/SUCCESSOR/'owner-instruction.json',65536,deadline))==OWNER_SHA256,
         'exact prospective D532 approval required')
    raw=read(SOURCE/SUCCESSOR/'freeze.json',2*1024**2,deadline)
    need(sha(raw)==FREEZE_SHA256,'exact D532 freeze required');freeze=parse(raw)
    need(freeze['status']=='FROZEN_NEW_EXPLORATORY_DECLARATION' and freeze['previous_captures_in_new_dataset']==0
         and freeze['selected_candidate']==0 and freeze['all_contexts']==12 and freeze['all_captures']==360,
         'complete distinct frozen successor required')
    seen=set()
    for row in freeze['files']:
        name=str(_leaf(row['path']));need(name not in seen,'duplicate successor freeze member');seen.add(name)
        content=read(SOURCE/name,2*1024**2,deadline)
        need(len(content)==row['size_bytes'] and sha(content)==row['sha256'],'frozen successor evidence differs: '+name)
    need({DECLARATION,AMENDMENT,SUCCESSOR+'/owner-instruction.json',SUCCESSOR+'/candidate-0.json',
          'config/stage18/candidates/demo360-d532-20261205/entropy.json',
          'config/stage18/candidates/demo360-d532-20261205/source-envelope.json'}<=seen,
         'complete successor freeze closure required')
    raw=read(SOURCE/DECLARATION,2*1024**2,deadline)
    need(len(raw)==925510 and sha(raw)==DECLARATION_SHA256,'frozen successor declaration differs')
    import stage18_demo_input_v1 as inputs
    declaration=inputs.verify(parse(raw),deadline_ns=deadline)
    need((declaration['declaration_id'],declaration['build_id'],declaration['platform_id'])==
         ('DEMO360-D532-20261205-01','DEMO-D532-01','CPU-PREFETCH-V5'),'separate D532 identities required')
    legacy_raw=read(SOURCE/LEGACY_DECLARATION,2*1024**2,deadline)
    need(sha(legacy_raw)=='60ab5fd45823df29ff18baa288642585287ea1aea2ed98398098a450b993df97','legacy declaration differs')
    legacy=parse(legacy_raw)
    def namespaces(value):
        return set(value['randomization']['namespaces'])|{r['namespace_id'] for r in value['schedules']}|{
            r[k] for r in value['shared_contexts'] for k in ('arena_namespace','node_order_namespace')}
    need(not namespaces(declaration)&namespaces(legacy)
         and not {r['seed_hex'] for r in declaration['block_inputs']}&{r['seed_hex'] for r in legacy['block_inputs']}
         and not {r[k] for r in declaration['captures'] for k in ('run_id','warmup_run_id')}&{
             r[k] for r in legacy['captures'] for k in ('run_id','warmup_run_id')},'successor identities/seeds overlap old study')
    identity=profile['_plan']['identity'];session='STAGE18-DEMO360-D532-20261205-01'
    need(identity==dict(session_id=session,family_id=session+'/FAMILY',namespace_id=
         '2.0.0-pre.3/STAGE18/DEMO/CPU-PREFETCH-V5/DEMO-D532-01/DEMO360-D532-20261205-01'),
         'successor plan identity differs')
    need(profile['_plan']['allowances_ns']['source_author']==profile['_plan']['allowances_ns']['source_verify']==5400*NS,
         'original stand-only fresh source allowances required')
    return declaration


def _fresh_predecessors(result,deadline):
    """Verify historical custody independently; never create or adopt a retained source owner."""
    need(result.retained_bank is None,'fresh-bank successor cannot adopt a retained source owner')
    raw=read(SOURCE/HISTORY_CATALOG,2*1024**2,deadline)
    need(sha(raw)==HISTORY_CATALOG_SHA256,'exact historical custody catalog required');catalog=parse(raw)
    need(catalog['schema_version']=='cpu-prefetch-stage18-d532-historical-custody/1'
         and len(catalog['files'])==706 and len(catalog['directories'])==30 and len(catalog['diagnostics'])==7,
         'complete historical file/directory catalog required')
    result.prior_epochs={};result.prior_directories={};result.prior_diagnostics={}
    for name,row in catalog['files'].items():
        before(deadline);path=DATA/_leaf(row['path']);info=protected(path)
        if 'mode' in row:need(stat.S_IMODE(info.st_mode)==row['mode'],'historical protected mode differs')
        binding=_hash_file(path,row['maximum_bytes'],deadline)
        need(binding['sha256']==row['sha256'] and ('size_bytes' not in row or binding['size_bytes']==row['size_bytes']),
             'historical bytes differ: '+row['path'])
        need(epoch(protected(path))==epoch(info),'historical file changed during admission')
        result.prior_epochs[name]=list(epoch(info))
    for name,names in catalog['directories'].items():
        before(deadline);path=DATA/_leaf(name);info=protected(path,directory=True)
        need(sorted(os.listdir(path))==names,'historical directory inventory differs: '+name)
        result.prior_directories[name]=dict(epoch=list(epoch(info)),names=names)
    for name,row in catalog['diagnostics'].items():
        before(deadline);path=DATA/_leaf(name);protected(path.parent,directory=True);info=path.stat(follow_symlinks=False)
        need(stat.S_ISREG(info.st_mode) and info.st_uid==row['uid'] and info.st_nlink==row['links']==1
             and stat.S_IMODE(info.st_mode)==row['mode'] and info.st_size==row['size_bytes'],
             'legacy diagnostic stat differs')
        result.prior_diagnostics[name]=list(epoch(info))
    root=DATA/'stage18-demo-13'
    def document(name):return parse(read(root/name,2*1024**2,deadline))
    terminal=document('controller/terminal.json');scope=terminal['scope'];process=terminal['native_process']
    need(scope['declaration_sha256']=='60ab5fd45823df29ff18baa288642585287ea1aea2ed98398098a450b993df97'
         and terminal['status']=='FAILED_STOPPED' and terminal['captures_acknowledged']==4
         and terminal['failure']=='Stage18 checkpoint channel: channel closed or interrupted'
         and terminal['final_custody_verified'] is False and terminal['formal_d402_credit'] is False
         and process['native_start_grant_sent'] is True and process['supervisor_released'] is True
         and process['returncode']==1 and process['cleanup']['leader_reaped'] is True
         and process['cleanup']['process_group_gone'] is True and process['cleanup']['cleanup_deadline_overrun'] is False,
         'exact incomplete stopped predecessor13 required')
    restored=document('platform/normal-restoration.json')
    need(not restored['errors'] and restored['compaction_restoration_verified'] is True
         and {r['cpu'] for r in restored['hardware']}=={0,1,8}
         and all(r['verified'] is True and r['observed_value']==r['expected_value']==0 for r in restored['hardware'])
         and all(restored['isolation'][k] is True for k in ('cpu_isolation_restoration_verified',
             'controller_affinity_restoration_verified','maintenance_restoration_verified')),
         'predecessor13 restoration differs')
    ordinals=set();objects=set()
    for name,expected in catalog['archives'].items():
        manifest=document(name);ordinal=manifest['binding']['execution_ordinal'];ordinals.add(ordinal)
        need(ordinal==expected['execution_ordinal'] and manifest['capture_validity_verified'] is False
             and manifest['execution_authority'] is False and len(manifest['objects'])==8,
             'historical archive manifest differs')
        need(all(manifest['binding'][k]==scope[k] for k in scope),'historical archive scope differs')
        for obj in manifest['objects']:
            path='store/objects/'+str(_leaf(obj['file_name']));objects.add(path)
            pin=catalog['files']['history/stage18-demo-13/'+path]
            need(obj['physical']=={k:pin[k] for k in ('sha256','size_bytes')} and path in expected['objects'],
                 'historical archive object binding differs')
        tx=manifest['transaction_id'];receipt=document('store/receipts/'+tx+'.json')
        released=document('store/release-receipts/'+tx+'.json')
        need(receipt['status']=='VERIFIED_BYTES_ONLY' and receipt['manifest']['sha256']==
             catalog['files']['history/stage18-demo-13/'+name]['sha256']
             and released['release_completed'] is True and receipt['capture_validity_verified'] is False
             and released['execution_authority'] is False,'historical archive receipt differs')
        need(document('controller/capture-'+str(ordinal)+'.json')['final_custody_verified'] is False,
             'old capture cannot establish successor custody')
    need(ordinals=={0,1,2,3} and len(objects)==32,'all four historical archives required')
    import stage18_demo_platform_v1 as platform
    observed=platform._systemctl('show','cpu-prefetch-stage18-demo-operator-13.service',
        '--property=ActiveState,MainPID,ControlPID,InvocationID,ExecMainStatus',deadline=deadline)
    need(dict(line.split('=',1) for line in observed.splitlines())==catalog['unit'],
         'predecessor13 is not the stopped original invocation')
    need(result.retained_bank is None,'historical custody cannot become successor source ownership')
    before(deadline)


def _source_permission(result,data_info,deadline):
    before(deadline)
    need(result.profile['source_mode']==SOURCE_MODE and result.profile['declaration_sha256']==DECLARATION_SHA256,
         'explicit frozen fresh-bank source permission required')
    declaration_sha=sha(canonical(result.declaration))
    need(declaration_sha==result.budget.snapshot()['bindings']['declaration_sha256'],
         'source permission must bind the actual approved declaration')
    names=result.declaration['randomization']['namespaces']+[row['namespace_id'] for row in result.declaration['schedules']]+[
        row[key] for row in result.declaration['shared_contexts'] for key in ('arena_namespace','node_order_namespace')]
    need(len(names)==len(set(names))==101,'all prospective source and arena namespaces required')
    permission=dict(schema_version='cpu-prefetch-stage18-demo-prospective-source-admission/14',
        profile_sha256=result.profile_sha256,
        clock_policy=result.profile['clock_policy'],clock_policy_sha256=result.profile['clock_policy_sha256'],
        declaration_sha256=declaration_sha,original_seven_sha256=result.original_seven_sha256,
        budget_sha256=result.budget.sha256,data_parent_identity=[data_info.st_dev,data_info.st_ino],
        prospective_namespace_ids=names,
        history_scope='D532_SEPARATE_EXPLORATORY_FRESH_BANK_OLD_CAPTURES_EXCLUDED',source_permission='DEMO360_ONLY_ONCE',
        source_mode=SOURCE_MODE,declaration_id=result.declaration['declaration_id'],build_id=result.declaration['build_id'],
        automatic_retry_allowed=False,observed_resources=result.observed_resources)
    result.namespace_admission_sha256=sha(canonical(permission))
    if result.profile['_action']=='run':
        path=DATA/'source-admission-14.json'
        need(_save(path,permission)==result.namespace_admission_sha256,'prospective admission bytes differ')
        _signed(path,result.trust,deadline)
        result.permit_epoch=epoch(path.stat(follow_symlinks=False))
    else:need(result.profile['_action']=='check','only run or software check may preflight')
    before(deadline)


def _codecs(result,deadline):
    from stage17_archive_inverse_native_v1 import NativeInverse
    from stage18_archive_predictor_native_v1 import NativePredictor
    from stage18_zigzag_byteplanes_v1 import NativeZigzagByteplanes
    from stage18_reference_decoder_v1 import ReferenceDecoder
    from stage18_join_native_v1 import NativeJoiner
    from stage18_reference_join_v1 import ReferenceJoiner
    from stage18_reconcile_native_v1 import NativeReconciler
    import stage18_cold_archive_v1 as archive
    import stage18_cold_archive_v4 as wire
    owners=[]
    def image(name,kind):
        image_binding=result.images[name];raw=read(image_binding.path,1024**2,deadline)
        value=kind(base64.b85encode(raw),image_binding.size_bytes,image_binding.sha256);owners.append(value);return value
    native=NativePredictor(image('libcpu_prefetch_stage18_predictor_native.so',NativeInverse))
    zigzag=NativeZigzagByteplanes(image('libcpu_prefetch_stage18_zigzag_native.so',NativeInverse))
    reference=image('libcpu_prefetch_stage18_reference_native.so',ReferenceDecoder)
    joined=image('libcpu_prefetch_stage18_join_native.so',NativeJoiner)
    result.reference_joiner=image('libcpu_prefetch_stage18_reference_join_native.so',ReferenceJoiner)
    zraw=read(Path('/usr/lib/x86_64-linux-gnu/libzstd.so.1.5.7'),16*1024**2,deadline)
    need(sha(zraw)=='060eeb79531d435306665fd78329d8a9dd579f95876c5960bb67937825362a80','accepted actual Zstd differs')
    zstd=archive.PinnedZstd(zraw,sha(zraw));closure=result.profile_sha256
    result.codec=wire.Codec(native,zstd,closure,zigzag=zigzag,zigzag_implementation_sha256=closure,
        independent=reference,independent_implementation_sha256=closure,joiner=joined,joined_implementation_sha256=closure)
    name='libcpu_prefetch_stage18_reconcile_native.so';image_binding=result.images[name];raw=read(image_binding.path,1024**2,deadline)
    result.raw_backend=NativeReconciler(base64.b85encode(raw),len(raw),sha(raw),maximum_array_bytes=result.plan['raw_maximum_array_bytes'])
    owners.extend([native,zigzag,zstd,result.raw_backend]);result.codec_owners=tuple(owners)


def _python_dependencies():
    import importlib
    import importlib.metadata
    versions={'jsonschema':'4.26.0','attrs':'26.1.0','rpds-py':'2026.5.1',
              'referencing':'0.37.0','jsonschema-specifications':'2025.9.1'}
    dependencies=PACKAGE/'python';observed={}
    for name,expected in versions.items():
        actual=importlib.metadata.version(name)
        need(actual==expected,'qualified Python dependency version differs: '+name)
        observed[name]=actual
    modules={}
    for name in ('jsonschema','attr','attrs','referencing','rpds','rpds.rpds','jsonschema_specifications'):
        module=importlib.import_module(name);path=Path(module.__file__).resolve(strict=True)
        need(path.is_relative_to(dependencies),'Python module escaped qualified private package: '+name)
        modules[name]=str(path)
    return dict(versions=observed,module_paths=modules,system_packages_modified=False)
