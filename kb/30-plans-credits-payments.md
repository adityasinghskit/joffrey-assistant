# Plans, credits and payments

## How plans work
- Every connected Etsy shop has its own plan and credit wallet. Connect an Etsy shop to start.
- A new shop (on sign-up, or when you connect another shop) starts with a **7-day free trial of the PREMIUM plan** with 2,500 credits, once per shop; it cannot be restarted.
- When the trial ends the shop moves to the **FREE plan**, which is permanent and never expires. Credits left over from the trial stay usable on FREE, but FREE gets no new credits, and PRO/PREMIUM features are locked.
- Plan status: **TRIAL**, **ACTIVE** (paid) or **FREE**. AI actions stop when the balance reaches zero, until you upgrade, add credits or the monthly credits refill.
- Monthly plans grant their credits each month, refilled on the next refill date. Yearly plans grant the whole year's credits (12 × the monthly credits) at once when the plan starts, with no monthly limit and no refill date. When a paid period ends without renewal, the shop goes back to any paused trial days, otherwise to FREE — leftover credits always stay usable, and buying a plan later adds its credits on top. Use the plan lookup for the user's own plan and balance.

## The plans
| Plan | Price | Credits | Includes |
|---|---|---|---|
| **FREE** | free, forever | 2,500 credits once, with the 7-day PREMIUM trial | Listing Manager, Listing Score, Sales & Shop Analytics, Manage Multiple Shops (AI text and alt text work while you have credits) |
| **PRO** | $14.99/month or $144/year | 10,000 credits per month (yearly: 120,000 at once) | Everything in FREE + Smart Listing (AI listing with generated images), AI Photo Studio, Image Generator, Image Upscaler, Templates, Compare vs Competitors, Media Library 1 GB |
| **PREMIUM** | $24.99/month or $240/year | 20,000 credits per month (yearly: 240,000 at once) | Everything in PRO + Bulk create, Listing Scheduler, Promote on Pinterest, Media Library 5 GB |
| **MAX** | $99.99/month or $960/year | 50,000 credits per month (yearly: 600,000 at once) | Everything in PREMIUM + 1-hour consultation, early access to new features, Media Library 25 GB |

- Media library storage is per shop and counts both uploaded photos and AI images (AI images expire after 30 days). When it is full, new uploads are refused with "Not enough media library storage"; delete some images or upgrade.
- Using a locked feature returns "This feature needs the <plan> plan or higher" — upgrade to that plan.

- Yearly plans carry a 20% discount compared with paying monthly for twelve months.
- Customers in India pay in rupees (Razorpay) where a rupee price is set, otherwise in US dollars; customers elsewhere pay in US dollars (Stripe). The Plans page shows each plan in your own currency, or "Coming soon" / "Pricing is not available in your region yet" where no price is set.
- Your free trial includes every PREMIUM feature. If you buy a paid plan during the trial, the paid plan starts at once, the trial is paused, and the PREMIUM trial days you had left are given back when the paid period ends (if you don't renew).
- Paid plans are **subscriptions that renew automatically** every month or year until cancelled. On the Plans page only higher plans have an **Upgrade to <plan>** button (your own shows a disabled **Current plan**; there is no downgrade button). On an upgrade you only pay the difference from your current plan.
- **Cancel**: Settings > **Billing & Plans** > **Cancel Subscription** (paid, active plans only). It asks "Cancel subscription?" — **Keep Subscription** / **Cancel Subscription**. The plan keeps working until the end of the current billing period; Status then shows **Cancelled** with "Your subscription won't renew. You keep your <plan> plan until <date>." A cancellation cannot be undone from the portal; to subscribe again after it ends, choose a plan on Plans.
- A payment that no longer matches your plan (for example a duplicate payment, or another upgrade landed first) is refunded automatically instead of applied.
- Yearly billing is chosen with the **Monthly / Yearly** switch at the top of Plans (it starts on Yearly; Monthly is hidden if you are already on a yearly plan, since a prepaid year can't move to monthly). The page shows the paid plans (PRO, PREMIUM, MAX), what each includes and a **Recommended** plan; FREE has no card.
- For the latest pricing, refer to the pricing page (Sidebar > **Plans**, or shop box > **View plans**). If it differs from the figures above, the pricing page is correct.

## What costs credits
- Title generation: 2 credits
- Description generation: 2 credits
- Tags generation: 2 credits
- Alt text: 2 credits per image
- Competitive analysis: 5 credits per listing (PRO plan or higher; run automatically by the platform, weekly and on publish; skipped without error if the shop is on FREE or has no credits; viewing the report is free)
- Image generation or regeneration: 50 credits per image
- Summary: 2 credits per text item (title, description, tags, alt text), 50 credits per image generated or regenerated, 5 credits per listing competitive analysis.
- A Smart Listing generates title + description + tags together (6 credits) plus 50 credits per AI-generated image.

If an AI action fails after credits were taken, the credits are refunded automatically; the refund shows in the credit history.

## Checking balance and history
On screen: the shop box in the top bar shows the credits left and plan tag; Settings > **Billing & Plans** shows the current plan, days left and credits added/used this cycle; Settings > **Credit Usage** (formerly Transaction History) shows the ledger (Date, Type CREDIT/DEBIT, Reason, Description, Credits, Balance, Reference). The plan lookup shows plan, status, balance, trial days left, next refill date and recent credit transactions (reasons such as listing created, plan upgrade, refund, monthly refill).

## Payments
- Plans are paid online: Plans page > **Upgrade to <plan>** (choose **Monthly** or **Yearly** first). In India the checkout is a Razorpay window and amounts are in rupees; outside India the browser goes to Stripe's checkout page and returns to the portal afterwards, with amounts in US dollars. If a customer cannot complete payment in the checkout window, raise a ticket.
- **Add credits** (top-bar shop box > Add credits) buys extra credits on top of your current plan: you get 666 credits per US dollar (rounded down) and the minimum top-up is $5 (rupee top-ups follow the rupee rate shown in the box); it works on every plan, including the free trial and FREE.
- Messages: "Payment received. Activating your <plan> plan…", "Your <plan> plan is active.", "Your <plan> plan is still activating. Check back in a few minutes.", "Payment received. Your plan will be active shortly.", "Payment cancelled." (you left Stripe without paying; nothing charged), "Payment failed. Please try again.", "Failed to load payment gateway. Please try again.", "Failed to upgrade your plan. Please try again later."
- After paying, the plan activates automatically once the payment gateway confirms the payment. This normally takes seconds; it can take a few minutes.
- **Payment taken but plan not active**: wait a few minutes and refresh. If the plan still shows not upgraded, raise a ticket with the payment reference/date — the support team will verify the payment and activate the plan.
- **Payment failed or declined**: nothing is charged for a failed payment. Try another card or method, or check with your bank. International cards may need to be enabled for online payments.
- Refunds and billing disputes are handled by the support team — raise a ticket; the assistant cannot issue refunds.
