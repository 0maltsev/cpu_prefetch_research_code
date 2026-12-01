"""Prospective compact opaque row IDs with a complete full-identity manifest.

Same D402 matrix, roles, source namespaces/rates, seeds, orders and horizons.
Only opaque row-ID encoding changes. The unchanged physical format still carries
the exact run ID in every producer/consumer/joined row. No source or run starts.
"""
import base64
import copy
import hashlib

import stage18_pilot_input_v1 as prior

SCHEMA='cpu-prefetch-stage18-pilot-input-declaration/2'
METHOD='D402-QHCB8-PROSPECTIVE-COMPACT-ROW-IDS-v2'
ENCODING='SHA256-FULL-IDENTITY-BASE64URL44-v1'
DOMAIN=b'cpu-prefetch/stage18/run-id-alias/SHA256/v1\0'


def alias(full):
    prior.need(type(full) is str and 0<len(full.encode())<=256,'bounded full run identity required')
    return 'R'+base64.urlsafe_b64encode(hashlib.sha256(DOMAIN+full.encode()).digest()).decode('ascii').rstrip('=')


def build(**arguments):
    full=prior.build(**arguments);deadline=arguments['deadline_ns'];prior.policy._before(deadline)
    result=copy.deepcopy(full);aliases=[];seen=set()
    for row in result['captures']:
        prior.policy._before(deadline)
        for field,phase in (('warmup_run_id','warmup'),('run_id','measurement')):
            original=row[field];compact=alias(original)
            prior.need(len(compact)==44 and compact not in seen,'opaque ID collision; stop without selection/retry')
            seen.add(compact);row[field]=compact
            aliases.append(dict(execution_ordinal=row['execution_ordinal'],phase=phase,run_id=compact,full_run_id=original))
    prior.need(len(seen)==len(aliases)==2880,'complete warmup/measurement identity manifest required')
    result.update(schema_version=SCHEMA,method_id=METHOD,run_id_encoding=dict(encoding_id=ENCODING,
        full_identity_declaration_sha256=hashlib.sha256(prior.archive.canonical(full)).hexdigest(),aliases=aliases))
    prior._strict_controls(result,deadline,maximum_nodes=500000)
    prior.need(len(prior.archive.canonical(result))<=prior.DECLARATION_LIMIT,'compact declaration exceeds metadata limit')
    prior.policy._before(deadline);return result


def verify(document,*,deadline_ns):
    try:
        prior.policy._before(deadline_ns)
        prior.need(type(document) is dict and document.get('schema_version')==SCHEMA,'distinct compact declaration required')
        prior._strict_controls(document,deadline_ns,maximum_nodes=500000)
        raw=prior.archive.canonical(document);prior.need(len(raw)<=prior.DECLARATION_LIMIT,'bounded compact declaration required')
        expected=build(**{k:document[k] for k in ('declaration_id','platform_id','build_id','block_inputs','source_limits')},deadline_ns=deadline_ns)
        prior.need(raw==prior.archive.canonical(expected),'complete compact declaration/identity drift; no runnable plan')
        prior.policy._before(deadline_ns);return expected
    except prior.Error:raise
    except (prior.policy.Error,ValueError,TypeError,KeyError,OSError,ArithmeticError) as error:
        raise prior.Error('Stage18 compact input: '+str(error)) from error


def full_identity_declaration(document,*,deadline_ns):
    """Reconstruct all original full labels and every original scientific field."""
    compact=verify(document,deadline_ns=deadline_ns)
    full=prior.build(**{k:compact[k] for k in ('declaration_id','platform_id','build_id','block_inputs','source_limits')},deadline_ns=deadline_ns)
    prior.need(hashlib.sha256(prior.archive.canonical(full)).hexdigest()==compact['run_id_encoding']['full_identity_declaration_sha256'],
               'full identity reconstruction differs')
    return full
