# Task card: Northwind ticket triage (v0)

**Job:** Route each incoming Northwind Goods support ticket to one queue before any reply is written.
**Input:** the customer's ticket text, as received (no order lookup, no history).
**Labels:** delivery, refund, warranty, faq
**Success rule:** on the sealed test, accuracy at least 5 points above the untuned control, with 0 critical errors.
**Critical errors:** a ticket whose correct label is refund or warranty, routed to faq (a money problem gets a canned answer). General policy questions such as T044 and T048 stay faq.
**Control:** the same base model, untuned, same prompt template, same decoding, same machine.
**Stays out:** refund windows, prices and policies. Those change, so they stay in retrieval (Vol 3), not in weights.
