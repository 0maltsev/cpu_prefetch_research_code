"""Planning-only bounds for the unchanged nine-region residency representation.

Geometry and capacities are explicit caller inputs, never observed hardware.
Bounds cover JSON page arrays and the legacy packed parser, not whole-control
or capture memory. No limit is raised, observation omitted or run authorized.
"""

U64 = (1 << 64)-1
I64_MIN = -(1 << 63)
MAX_BUDGET = (1 << 63)-1
BLOCK_ITEMS = 8192
PACKED_WORD_BYTES = 8  # JsonReader explicitly requires this representation.


class BudgetError(ValueError):
    pass


def need(value, message):
    if not value:
        raise BudgetError('control budget: '+message)


def integer(value, label, *, low=0, high=MAX_BUDGET):
    need(type(value) is int and low <= value <= high, label+' requires a bounded integer')
    return value


def checked(value):
    return integer(value, 'computed budget')


def _page(value):
    integer(value, 'explicit page bytes', low=1)
    need(value & (value-1) == 0, 'page bytes must be a power of two')


def uniform_bytes(value, count):
    integer(value, 'status', low=I64_MIN);integer(count, 'array count')
    return 2 if count == 0 else checked(count*(len(str(value))+1)+1)


def progression_bytes(start, step, count):
    integer(start, 'address', high=U64);integer(step, 'address stride', low=1, high=U64)
    integer(count, 'array count')
    if count == 0:
        return 2
    need(start+(count-1)*step <= U64, 'address progression exceeds uint64')
    digits = 0
    for width in range(1,21):
        low = 0 if width == 1 else 10**(width-1)
        high = 10**width-1
        first = max(0,-(-(low-start)//step))
        last = min(count-1,(high-start)//step)
        if first <= last:
            digits += (last-first+1)*width
    return checked(digits+count+1)  # Two brackets and count-1 commas.


def residency_bounds(region_bytes, page_bytes, during_page_counts):
    _page(page_bytes)
    need(type(region_bytes) is list and type(during_page_counts) is list
         and len(region_bytes) == len(during_page_counts) == 9, 'nine explicit region/count pairs required')
    pages = []
    for size,during in zip(region_bytes,during_page_counts,strict=True):
        integer(size,'region size',low=1);integer(during,'during page count',low=1)
        need(size % page_bytes == 0 and during <= size//page_bytes, 'whole nonempty page region/query required')
        pages.append(size//page_bytes)
    counts = [n for _ in range(2) for moment in range(3)
              for n in (during_page_counts if moment == 1 else pages)]
    pairs = checked(sum(counts))
    # uint64 addresses and signed64 statuses each take at most20 decimal bytes.
    lower = checked(sum(4*n+2 for n in counts))
    upper = checked(sum(42*n+2 for n in counts))
    packed = checked(sum(2*((n+BLOCK_ITEMS-1)//BLOCK_ITEMS)*BLOCK_ITEMS*PACKED_WORD_BYTES for n in counts))
    return dict(observations=54,queried_page_pairs=pairs,
                array_json_lower_bound_bytes=lower,array_json_upper_bound_bytes=upper,
                packed_heap_bytes_required=packed,total_control_upper_bound_bytes=None,
                hardware_verified_by_this_tool=False,execution_authority=False)


def raw_buffer_floor(phases, page_bytes, *, control_limit_bytes, packed_limit_bytes):
    _page(page_bytes);integer(control_limit_bytes,'explicit control byte limit',low=1)
    integer(packed_limit_bytes,'explicit packed byte limit',low=1)
    need(type(phases) is list and len(phases) == 2, 'two explicit raw-capacity phases required')
    producer = consumer = 0
    for row in phases:
        need(type(row) is dict and set(row) == {'producer_rows','consumer_rows',
             'producer_row_bytes','consumer_row_bytes'}, 'raw-capacity fields')
        for worker in ('producer','consumer'):
            integer(row[worker+'_rows'],'row capacity')
            width = integer(row[worker+'_row_bytes'],'wire row bytes',low=8)
            need(width % 8 == 0, 'whole uint64 wire row required')
        producer = checked(producer+row['producer_rows']*row['producer_row_bytes'])
        consumer = checked(consumer+row['consumer_rows']*row['consumer_row_bytes'])
    pages = checked((producer+page_bytes-1)//page_bytes+(consumer+page_bytes-1)//page_bytes)
    # Two owner mappings, both full BEFORE/AFTER observations in each of two
    # phases. Layout objects, alignment, other regions and DURING add more.
    pairs = checked(4*pages)
    json_floor = checked(4*pairs)
    packed_floor = checked(2*PACKED_WORD_BYTES*pairs)
    return dict(raw_buffer_bytes=checked(producer+consumer),raw_mapping_pages_lower_bound=pages,
                array_json_lower_bound_bytes=json_floor,packed_heap_lower_bound_bytes=packed_floor,
                control_extent_provably_exceeds_limit=json_floor > control_limit_bytes,
                packed_heap_provably_exceeds_limit=packed_floor > packed_limit_bytes,
                total_capture_memory_upper_bound_bytes=None,hardware_verified_by_this_tool=False,
                complete_existing_success_schema_only=True,execution_authority=False)
