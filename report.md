# Postfiatd ticket create, sequence, and authorization assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.

## Source inventory [source]
- `src/xrpld/app/tx/detail/CreateTicket.cpp#L39-L41` ticket count below `minValidCount` or above `maxValidCount` returns `temINVALID_COUNT`.
- `src/xrpld/app/tx/detail/CreateTicket.h#L33` `minValidCount = 1`; `#L55` `maxValidCount = 250`; `#L63` `maxTicketThreshold = 250`.
- `CreateTicket.cpp#L56-L69` preclaim: current + added - consumed (1 if the create itself uses a ticket) above threshold returns `tecDIR_FULL`.
- `CreateTicket.cpp#L84-L90` insufficient reserve for new tickets returns `tecINSUFFICIENT_RESERVE`.
- `CreateTicket.cpp#L132-L135` account ticket count increased by created count.
- Tickets have no expiration field in CreateTicket; a ticket remains until consumed by a transaction using its sequence [source: absence in CreateTicket preflight/preclaim above; modelled as no-expiry].

## Harness cases [modelled]
Deterministic model in `harness/ticket.py`, unedited output in `evidence/harness.log`:
valid-create ACCEPT, zero-count REJECT temINVALID_COUNT, over-max-count (251) REJECT temINVALID_COUNT, threshold-exceeded REJECT tecDIR_FULL, insufficient-reserve REJECT tecINSUFFICIENT_RESERVE, use-ticket ACCEPT, reuse-ticket REJECT tecNO_TICKET, unknown-ticket REJECT tecNO_TICKET, create-consuming-ticket-at-threshold ACCEPT, shrunk-manifest ABORT, manifest-tamper ABORT with full SHA-256 digests.

## Findings
1. **MEDIUM** [modelled] Tickets never expire: a leaked pre-signed ticket transaction remains valid until the ticket is consumed. Remediation: consume/cancel exposure by using the ticket, monitor outstanding tickets, avoid long-lived pre-signed transactions.
2. **LOW** [source] Count (1-250) and account threshold (250) bound ticket creation; reserve is charged per ticket. Remediation: none; keep bounds.
3. **LOW** [modelled] Creating tickets while consuming one at the threshold succeeds (net count unchanged), a subtle accounting case clients may misjudge. Remediation: document net-count rule.

## Claim-to-evidence index
- Count bounds: [source] CreateTicket.cpp#L39-L41, CreateTicket.h#L33/#L55; harness cases zero-count, over-max-count.
- Threshold: [source] CreateTicket.cpp#L56-L69, CreateTicket.h#L63; harness cases threshold-exceeded, create-consuming-ticket-at-threshold.
- Reserve: [source] CreateTicket.cpp#L84-L90; harness case=insufficient-reserve.
- Single-use sequence: [modelled] harness cases use-ticket, reuse-ticket, unknown-ticket.
- No expiry: [source-absence/modelled] CreateTicket fields above; finding 1.
- Manifest guards: harness cases shrunk-manifest and manifest-tamper, full digests in evidence/harness.log.

## Reproduction
`bash run_all.sh` — verifies committed `evidence/SHA256SUMS` before regeneration, runs harness, regenerates and re-verifies manifest. Exit 0, `harness=PASS`.
