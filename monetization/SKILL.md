---
name: monetization
description: Design, implement and test Roblox passes, repeatable products, entitlements, catalog presentation and purchase recovery.
---

Map each logical offer to its type, benefit, eligible roles, environment and authoritative grant path. Keep Studio and test profiles isolated from live checkout. Validate destination and separately authorized catalog changes before modifying sale state or prices.

For durable passes, check ownership on the server and support delayed confirmation. For repeatable products, centralize receipt processing. Validate the product and recipient. Use a durable atomic profile transition keyed by purchase ID to record both the grant and its receipt. An already committed receipt returns success without another grant. If the profile or persistence layer is unavailable, defer processing. Never grant from client callbacks or prompt closure. Keep external effects outside retryable persistence callbacks.

Show current platform-provided prices or a clear unavailable state. Confirm the actual benefit, cancellation, retry and restoration behavior. Preserve creator entitlements without treating them as proof of ordinary checkout.

Exercise fake receipts for duplicate delivery, concurrent requests, save failure, unknown product, disconnect and rejoin. Compare persisted balances and entitlements after each case. Use mocked services and isolated saves. Never spend Robux during verification. Distinguish simulated results from hosted eligibility and transaction evidence.
