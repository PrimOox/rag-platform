# Acme on-call rotation

Each engineering team runs a weekly on-call rotation, from Monday 10:00 to the next Monday 10:00 US Eastern time.

## Compensation

On-call engineers receive one extra day off for each week on call, to be used within 60 days. Being paged outside working hours is also paid as overtime, counted in blocks of 30 minutes.

## Response times

Severity 1 incidents (customer-facing outage): acknowledge within 5 minutes and start an incident channel. Severity 2 (degraded service): acknowledge within 15 minutes. Severity 3: next business day.

## Handover

At the end of the rotation, the outgoing engineer writes a handover note with open incidents, alerts that fired more than twice, and anything that needs follow-up. Alerts that fire often without needing action must be tuned or deleted within two weeks.

## Escalation

If the primary on-call does not acknowledge in time, the page goes to the secondary, then to the engineering manager.
