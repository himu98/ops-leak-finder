# Ops Leak Report

Source: `sample_tasks.csv`, 243 tasks over about 3.0 months. Hourly cost used: $15.

**9 repeated jobs look automatable. Together they take about 33 hours a month, roughly $500 of time.**

| # | Repeated job | Times / month | Min each | Hours / month | Cost / month | Cadence | Suggested automation |
|---|---|---|---|---|---|---|---|
| 1 | Send weekly report to Acme (07/09) | 17.4 | 39.0 | 11.3 | $169 | weekly | Build and send a recurring report |
| 2 | Copy new Shopify orders into fulfilment sheet Sep 01 | 21.7 | 24.0 | 8.7 | $130 | daily | Move data from one tool to another |
| 3 | Onboard new wholesale customer Pim & Co | 4.0 | 45.0 | 3.0 | $45 | weekly | Onboard a new customer or hire |
| 4 | Reset password for customer #3028 | 15.0 | 8.0 | 2.0 | $30 | daily | Handle a self-service request |
| 5 | Follow up with suppliers who have not confirmed stock, week 36 | 4.3 | 28.0 | 2.0 | $30 | weekly | Chase people who have not replied |
| 6 | Reconcile Stripe payouts with bank statement September | 1.0 | 106.0 | 1.8 | $27 | monthly | Reconcile two records |
| 7 | Refund request order #80239 - damaged item | 8.0 | 12.0 | 1.6 | $24 | weekly | Process a standard refund |
| 8 | Check ad spend vs budget in Meta and Google | 4.3 | 22.0 | 1.6 | $24 | weekly | Run a routine check |
| 9 | Create invoice for Acme - September | 4.0 | 20.0 | 1.3 | $20 | monthly | Create and send invoices |

\* minutes assumed, not logged in the export.

## Top 5 to automate first

### 1. Build and send a recurring report: "Send weekly report to Acme (07/09)"
- Happens 52 times in the export (weekly), done by: Tomas.
- Takes about 11.3 hours a month ($169).
- Draft workflow: Schedule trigger, then pull the numbers; format the summary; send to the recipients.

### 2. Move data from one tool to another: "Copy new Shopify orders into fulfilment sheet Sep 01"
- Happens 65 times in the export (daily), done by: Rina.
- Takes about 8.7 hours a month ($130).
- Draft workflow: Schedule trigger, then read the source; transform the rows; write to the destination.

### 3. Onboard a new customer or hire: "Onboard new wholesale customer Pim & Co"
- Happens 12 times in the export (weekly), done by: Rina.
- Takes about 3.0 hours a month ($45).
- Draft workflow: Webhook trigger, then receive the signup; create accounts and folders; send the welcome pack.

### 4. Handle a self-service request: "Reset password for customer #3028"
- Happens 45 times in the export (daily), done by: Ken.
- Takes about 2.0 hours a month ($30).
- Draft workflow: Webhook trigger, then receive the request; verify the requester; do the reset and reply.

### 5. Chase people who have not replied: "Follow up with suppliers who have not confirmed stock, week 36"
- Happens 13 times in the export (weekly), done by: Aisha.
- Takes about 2.0 hours a month ($30).
- Draft workflow: Schedule trigger, then find open items past due; send a follow-up; escalate after two tries.

## Read this before building
- Numbers come from the export only. A task logged once a week but done daily will be undercounted.
- Check each top item with the person who does it. Some repeated work needs a judgement call and should stay manual.
- The n8n drafts are outlines with TODO steps. They need credentials and real logic before they run.
