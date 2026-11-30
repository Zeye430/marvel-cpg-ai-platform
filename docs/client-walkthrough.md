# Try the workspace: a guided walkthrough

About 20 minutes. Each step names what to do, what you should see, and the question we would like your feedback
on. You do not need to follow every step; the numbered questions at the end are the ones that help us most.

## Before you start

- Open the workspace link you were sent and choose one of the three **demo identities**. Sign-in is for the demo
  only, so there is no password.

  | Identity | Role | Sees |
  | --- | --- | --- |
  | Elena Rostova | Regional manager | All 221 stores |
  | Alex Mercer | Field sales rep | Only the stores assigned to Alex |
  | Beatrice Vance | Field sales rep | Only the stores assigned to Beatrice |

- Switch modules in the sidebar on the left: **Business Performance**, **Stockout Risk**, **Negotiation
  Simulator** and **Commercial Copilot**. To change identity, use **Sign out** at the bottom of the sidebar.
- The data is the synthetic Marvel dataset, through 30 June 2026. The first page can take up to a minute to load
  the first time.

## As Elena, the regional manager (about 8 minutes)

1. **Business Performance → Overview.** Read the five KPIs and how each moved against the previous period.
   Then scroll to the store ranking and switch to **Needs attention**.
   *Feedback: are these the five measures you would look at first?*
2. **Open the weakest store** from the ranking. The store card shows each KPI over 13 weeks, how the store compares
   with similar stores, and its field rep.
   *Feedback: would this card tell a manager enough to decide on a visit?*
3. **Geography & flow.** Find a region where sell-in runs ahead of sell-out (stock building up at the store).
4. **Stockout Risk → Overview.** See how many stores need action this week and the sales at risk, then open
   **Store ranking** and one store's products.
   *Feedback: is "Act urgently / Prevent stockouts / Verify data" the right way to sort the work?*

## As Alex, a field sales rep (about 8 minutes)

5. **Stockout Risk.** "Your visit plan" lists Alex's stores to visit first. Only Alex's stores appear, in every
   module.
6. **Negotiation Simulator → Deal simulator.** For the selected store and product, compare the three offers:
   the standard discount only, an additional discount with the required commitment, and a larger discount.
   Change an offer's commitment to *None offered* and watch the result change.
   *Feedback: do the five results (Approved, Approved with conditions, Manager review, Rejected, Cannot assess)
   match how your team decides?*
7. **Negotiation Simulator → Price change.** Try a 5% list-price increase on a category and read the volume,
   revenue and profit response.
8. **Commercial Copilot.** Ask a question about the data, for example:
   - *Which are the 5 SKUs with the highest out-of-stock rate in Traditional Trade this week?*
   - *Which Modern Trade stores have sell-in above sell-out over the last 4 weeks?*

   Each answer shows a written summary, a chart, the table and the SQL it ran. Open **SQL** to see exactly what
   was queried. Then ask a follow-up such as *And in Modern Trade?*: the Copilot remembers the conversation and
   shows the full question it answered under yours.
   *Feedback: did the follow-ups you tried pick up what you meant?*

## As Beatrice, the second rep (about 4 minutes)

9. **Commercial Copilot.** Ask a policy or product question, for example:
   - *Which SKU can I substitute for Marvel Power Clean Lemon 1L if it's out of stock?*
   - *What is the biggest discount I can give a Traditional Trade store on Laundry without extra approval?*

   Each answer cites the document, section and page it comes from.
10. Ask for the manager's guide: *Show me the Regional Manager Guide on escalation.* A rep is refused, because
    that guide is for managers. Sign in as Elena and ask again to see the difference.

## Feedback we would value most

1. Which page would your team use most, and which one least?
2. Is anything shown that your team would read differently, or that is missing?
3. Did any Copilot answer look wrong? If so, please send the question; the SQL or the citation under the answer
   helps us trace it.
4. Are the discount results in the Negotiation Simulator what a manager would expect for the same offer?
5. What would need to change before field reps used this every day?

## Good to know

- **Unknown is not zero.** When a store did not report on a day, its stock is shown as unknown, never as zero
  or in stock. The *Estimated data view* in Business Performance fills short gaps with clearly labelled estimates.
- **Copilot answers go through OpenAI.** On this site the Copilot uses a hosted model: each question and the rows
  behind its answer are sent to OpenAI to write the reply.
- **Nothing is sent or saved for real.** Results in the Negotiation Simulator are checks against the guardrails;
  no offer, approval or message is sent to anyone.
