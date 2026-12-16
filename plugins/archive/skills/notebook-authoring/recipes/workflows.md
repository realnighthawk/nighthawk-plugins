# Practical recipes

These are decision patterns, not preinstalled templates. Start with the user's
existing records. Create only the missing surfaces. If real data isn't available,
create an empty structure when requested and explain how to populate it.

| Request | Source of truth | First useful surface | Verify |
|---|---|---|---|
| Which services need attention? | Service health: region, state, latency in ms | Degraded count, maximum latency and status matrix | Filter one region and match the drill-down to the affected services; keep the unit in the label |
| What needs doing today? | Work items: due, priority, owner, done | Open items ordered by due date and a checkbox-enabled queue; link the full backlog | Completed item leaves the open view; unscheduled items still have a home |
| Which clusters lack coverage? | Clusters: environment, region, coverage, window, stage | Dashboard with production count, coverage breakdown, missing approvals and timeline | Unknown coverage is separate from explicit “no”; changing a filter never edits a classification |
| Is a project on track? | Milestones and dated updates | Progress, blocked list, next deadlines, link to decision log | Count milestones once, not once per update; define completion |
| What did we spend? | Transactions: amount, currency, category, day | Sum by category and date; one currency per chart | Reconcile signed amounts including refunds; do not sum mixed currencies |
| What is next on a trip? | Bookings: departure, local zone, confirmation, cost | Timeline, countdown, itinerary Doc, map image | Confirm time zones and private reference handling |
| Which evidence supports a claim? | Sources: citation, topic, review state and notes | Doc linking evidence, Canvas for competing hypotheses, review queue | Trace claims to originals; separate facts from hypotheses |
| How is a system connected? | Component pages and dependency records | Mermaid overview, SVG for exact geometry, status pins for changing values | Verify IDs, edge direction, legend, empty states and label collisions |
| What needs a decision this week? | Existing project milestones, rollout records and project brief | Deck with a live exception count and a link to supporting detail | Verify the denominator, drill down during presentation and keep speaker notes private |

## Example: operating a rollout

1. Read the cluster schema. Check whether `cpc` means requested, approved or
   currently active. Don't derive authorization from a ticket's existence.
2. If the question is one-off, inspect rows with local filters. For a recurring
   workspace, create saved views only when requested. For an operational page,
   bind the [dashboard](../reference/dashboards.md) directly to the table.
3. Use separate `env` and `cpc` status fields, not compound values. Display a
   production-only exception count with two `is` rules, and a separate
   `is_empty` count. For a coverage percentage explicitly define the denominator.
4. Add a link to the runbook. Allow simple task completion only when requested;
   changes to approvals belong in their authoritative system. Keep remote panels
   read-only. Never imply a checkbox ran an external operation.
5. Compare each summary with the underlying record IDs. Test partial coverage,
   no matching records, and missing data. Deliver the entry point and source links.
