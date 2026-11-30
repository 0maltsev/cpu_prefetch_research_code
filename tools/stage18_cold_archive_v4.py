"""Explicit native-join profile over the unchanged v3 primary wire envelope."""
import stage18_cold_archive_v3 as previous
from stage18_join_native_v1 import NativeJoiner

PROFILE='CP18-CLOCKRESIDUAL-MODDELTA8192-ZIGZAG-BYTEPLANES8-ZSTD157-L3-W22-REFNATIVE-NATIVEJOIN-v4'


class Codec(previous.Codec):
    def __init__(self,*args,joiner,joined_implementation_sha256,**kwargs):
        super().__init__(*args,**kwargs)
        previous.need(type(joiner) is NativeJoiner,'explicit sealed native joiner required')
        self.joiner=joiner
        self.joined_implementation=previous.sha(joined_implementation_sha256)

    def profile(self):
        result=super().profile()
        result.update(codec_id=PROFILE.replace('-L3-',f'-L{self.compression_level}-'),
            joined_image_sha256=self.joiner.image_sha256,
            joined_implementation_sha256=self.joined_implementation,
            joined_reconstruction_profile=NativeJoiner.PROFILE)
        return result
