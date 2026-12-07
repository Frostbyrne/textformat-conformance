# arrow.get: sub-microsecond digits rounded, carrying into the next second or year (documented rounding; related PR open)

- **Version:** arrow 1.4.0 (the latest on PyPI).
- **Harness impl:** `arrow-get`, 384 serious DT_PRECISION_LOSS.
```
arrow.get('2024-12-31T23:59:59.9999996Z') -> 2025-01-01T00:00:00+00:00     (fromisoformat: 2024-12-31T23:59:59.999999)
```
- **Design:** arrow's parser deliberately rounds the 7th digit to microseconds. PR arrow-py/arrow#1385 (open) refines the tie rule and states that the carry into the next second is existing behaviour.
- **Classification:** class a (documented rounding). The consequence is still serious for users, and the year can change.
- **Also class a:** lowercase `t`/`z` are rejected, and offset-less input gets UTC (documented `tzinfo` default).
