"""D384 private cold acceleration with the original S180 accounting wrapper.

The diamond is deliberate: super() in the unchanged S180 subclass dispatches
to the private accelerated formal base. Original modules/globals stay intact;
every original S180 native entry/result/attempt charge is still added afterward.
"""
import stage17_s180_archive_custody_v1 as original
import stage17_archive_inventory_native_v1 as inventory

base = original.base
archive = original.archive
contract = original.contract
reservation = original.reservation
_FastFormal = inventory.make_store_class(base=original.base.ProgramStore)


class ProgramStore(original.ProgramStore, _FastFormal):
    """Same custody contract, fresh native inventory and complete fast replay."""
