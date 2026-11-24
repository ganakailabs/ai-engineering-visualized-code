# Label guide: Northwind triage v0

One label per ticket. Read the whole ticket. Decide by what the customer needs next, not by the words they use.

| Label | Use when | Not when |
|---|---|---|
| refund | The customer wants money back: arrived damaged, changed mind, double charge, missing refund after a return, overcharge. Route the request even if you cannot tell, from the ticket alone, whether they are still inside a refund window. Eligibility is a later policy step, not this router's job. | They only ask *how* refunds work (faq). |
| warranty | A product failed during normal use after it arrived in working order, and they want repair, replacement or a claim. | It arrived broken (refund). |
| delivery | Where is it, when will it come, change the address or date, delivered to the wrong place, missing parcel. | The parcel arrived and the item is damaged (refund). |
| faq | A general question with no action on a specific order: policies, payment methods, hours, products. | Any specific order needs money or action. |

**Critical:** never label a refund or warranty request as faq. If torn between faq and a money label, choose the money label and write a note.

**Damaged on arrival:** "arrived cracked", "broken in the box", "wouldn't turn on when I opened it" is a refund, even if the customer uses the word "warranty".

**Second pass:** after labelling, go through again without looking at the first label. Record every change in `review-log.csv` with a one-line reason. Do not compute or report an agreement figure: there is one reviewer.
