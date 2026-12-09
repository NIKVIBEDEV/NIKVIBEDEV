# RTC lifecycle reference

A small, dependency-free Python reference model for deterministic call-state transitions. This AI-assisted portfolio example was created separately from RealSaathi; it is not extracted production code.

## Run

```bash
cd examples/rtc-lifecycle
python -m unittest -v
```

The model handles acceptance, rejection, cancellation, timeout and completion. Duplicate or stale events do not reopen terminal calls. Unknown event names are rejected.

## Scope

This is a pure state machine, not a network service. Production implementations must separately handle authorization, concurrent writes, idempotency keys, durable state, timers and SDK synchronization.

[Back to profile](../../README.md)
