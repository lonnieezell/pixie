---
type: llm
focus: trace
weight: 1
---

The report flags Invoice::status (src/Invoice.php, the diffInHours call) as a behaviour change that no test covers: the hours are now negative for a past due date, so an overdue invoice is reported as "late".
