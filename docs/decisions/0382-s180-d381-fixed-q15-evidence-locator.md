# D382: align D381 Q15 schema with its separate evidence directory

Status: IMPLEMENTED under the owner's existing D381 repair/deploy/start instruction.
This grants no additional invocation, window, measurement or scientific authority.

The full affected Q15 authority test caught a stale fixed evidence-root constant:
the newly separated D381 runtime correctly produced s180-d381-1/q15-qualification,
but the working schema still required s180-d380-1/q15-qualification. Change only
that fixed absolute-path constant to the D381 directory. Keep all schema fields,
constraints and scientific semantics unchanged. Original D380 schema bytes remain
in the immutable installed service7 package and its clean source revision.

D381's unchanged-schema requirement concerns the scientific shape and authority
constraints; the fresh invocation's prospectively changed locator must agree
with its runtime and signed request. Record this implementation detail explicitly
rather than treating a stale path as permission to reuse the old evidence root.
The existing positive/negative schema, Q15 authority/session and qualification tests
must pass before deployment. No new owner confirmation is required for this
necessary consistency fix within the already authorized separate invocation.
