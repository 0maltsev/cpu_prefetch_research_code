"""Accepted D464/D466 demo custody; byte verification supplies no admission.

One authoritative lossless stand copy under a distinct four-day scope. Existing
full stores remain seven-day scopes with their original policy/governance.
"""
import stage18_pilot_store_v2 as prior


class Store(prior.Store):
    SCOPE='cpu-prefetch-stage18-demo-store/1'
    POLICY=('config/stage18/approved-demo-custody-d464-v2.json',
        '7e221cd4b3c588eac0bbfbef3040ca30b4ae1f38b3c313b3a7156b4c5dae0f4f')
    GOVERNANCE=('config/stage18/approved-demo-d463-d464-v2.json',
        'e207aeea5826bab47edacd5168edd5195a7a5c3fe858d28445ef0956659212e7')
    OPERATIONAL_CAP_NS=345600000000000
    CAPTURE_COUNT=360
