# Supervision investigation

On 20 December 2026 local time, challenge 242 appeared at 02:41:03.907 and challenge 243 at 03:34:48.736. The interval was 3224.829 seconds. The supervisor reported a 360 second wait with no new challenge. The two publication times do not establish when the supervisor was scheduled.

Windows System events from Microsoft-Windows-Kernel-Power (506 and 507) recorded Modern Standby entry and exit with a lid reason at 02:41:28 and another pair at 03:34:44. Suspension is plausible. The paired records alone cannot establish a continuous standby interval or identify a stalled process. Application events 1000, 1001 and 1002 for 02:41-03:36 showed a Store update report and no matching browser or Python crash. No continuous process or browser heartbeat exists for that interval. The worker exit record disables dispatch and supervision. The previous process was absent at handoff.

The final recorded browser action was Registry. The next challenge lacked an acknowledgement and the worker sealed the prefix before issuing the second grant. TargetClosedError was recorded at exit. Its timing relative to the pause is unresolved.

## Change

The foreground supervisor polls a worker heartbeat independently of challenge frequency. The worker checks supervisor freshness while waiting, at readiness, before grant consumption and immediately before transmission. A worker heartbeat older than ten seconds blocks the observer. A supervisor heartbeat older than twenty seconds or a wall to monotonic clock divergence above two seconds closes the worker gate. There is no inference inactivity deadline. A sampling gap over five seconds invalidates prior readiness. With a healthy peer, a gap before readiness still requires fresh metadata, intact browser state and a new request-specific acknowledgement. A gap after readiness blocks that request. No expired approval can be extended. A heartbeat grants no permission.

Offline tests use isolated ledgers. See HEALTH_TESTS.json, CANCELLATION.json and REGRESSION_RESULTS.json. The time-gap tests use simulated clock samples. They do not certify Windows power-state behavior.
