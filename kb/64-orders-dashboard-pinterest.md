# Orders, dashboard, credit usage, billing, Pinterest and notifications

## Order List (sidebar > Order List)
Needs a linked marketplace. Shows orders for the shop selected in the top-bar shop box. Etsy orders are pulled in automatically about every hour.

- Columns: **Date & Time**, **Product** (with **View Listing**), **Grand Total**, **Qty**, **Buyer**, **Shipped** (Yes or No, with **Track Order** beside No), **Status**. A paid order shows **Order Received**. The buyer's country is in the expanded row.
- Click the row arrow to expand: **Amount Breakdown** (Subtotal, Shipping, Tax, Discount, Grand Total), **Order Details** (Receipt ID, Payment Method such as Credit Card, PayPal, Apple Pay, Google Pay, Klarna Pay in 4, Bank Transfer; Total Quantity; Order Created / Order Updated) and **Shipping Details** (Name, City, State, ZIP, Country).
- Use the search box to find an order.

### Adding tracking
1. On an order with Shipped = No click **Track Order**.
2. Fill **Tracking Code**, **Carrier Name** and optionally **Note to Buyer**.
3. Click **Submit**. You see "Tracking submitted successfully". The tracking is sent to Etsy and the order is marked shipped.

Problems: "Failed to submit tracking. Please try again." — check the code and carrier and retry. "Something went wrong" when loading — refresh. A new order not showing yet — wait up to an hour; check the right shop is selected.

## Dashboard (sidebar > Dashboard)
The report is now titled **Shop Performance** (it used to be "Account Report") for the shop selected in the top bar.
- **Choose the period** with the range buttons: **1 day**, **2 days**, **3 days**, **1 week**, or **Custom range…** (pick a start and end date on the calendar; dates before your shop's data starts cannot be picked). The previous/next arrows move the window back or forward.
- The Export (CSV/PDF) button has been removed from this report.
- **Summary**: shop name and age, Active Listings, Total Sales, Revenue, Conversion Rate, Admirers, Reviews, Shop Views, Listing Favorites, Completion Score.
- **Sales Summary**: Orders Placed, Gross Revenue, Avg Order Value, Net Revenue, Ad Spend.
- **Sales Dashboard**: **Daily orders** and **Daily revenue** charts for the chosen period.
- **Order-wise Revenue Breakdown**: per order gross, fees, taxes and net, with a **Total (N orders)** row.
- **Product Performance**: Top performing products and Low performing products.
- **Competitive Pricing Report**: pricing position, category drill-down and suggestions.
- A **Work Report** (time worked per day and per listing, management details by listing) only appears for accounts that our operations team onboarded and manages.
Messages: "No data for this time period." (pick another period), "Generating your account report — this may take a moment…" (wait), "No report data available for this period."

## Credit Usage (credit ledger; was "Transaction History")
Where: **Settings (sidebar avatar) > Credit Usage** — "Every credit added to and spent from your account." A chip shows "Current balance: N credits". Columns: **Date**, **Type** (CREDIT adds credits, DEBIT uses them), **Reason**, **Description**, **Credits**, **Balance**, **Reference**. Click a **Reference** to copy the full reference ID ("Reference ID copied."; useful when raising a ticket). There is no date-range picker; "Showing the first N of M transactions." means only the newest are listed — ask Joffrey for credit usage or a CSV export for a date range. "No transactions yet." is normal for a new shop; "We couldn't load this transaction history." — click **Retry**. Typical reasons: listing created, plan upgrade, refund, monthly refill, credit top-up. The current balance also shows in the top-bar shop box ("N credits left").

## Billing & Plans (Settings > Billing & Plans)
"Your current plan, credit balance and available plans."
- **Current Billing**: **Plan**, **Status** (Active, Inactive or Cancelled), **Date of purchase**, **Days left**. If you have no active paid plan, a **Subscribe Now** button takes you to the plan cards below. A paid, active plan has a red **Cancel Subscription** button (see Plans, credits and payments). "You're not on a plan yet. Subscribe to start using credits." if there is no plan.
- **Credit Overview**: **Added** (received this billing cycle), **Used** (spent this billing cycle), **Current** (available to use).
- The plan cards (same as the Plans page) are shown underneath.
- Messages: "Loading your billing details…", "We couldn't load your billing details." (click **Retry**), "No shop linked yet."

## Adding credits
Top-bar shop box > **Add credits**. The **Add Credits** box asks for an **Amount (USD)**; click **Proceed to Pay** and complete the payment (a Razorpay window in India; elsewhere you go to Stripe's checkout page and come back). On success: "N credits added successfully!" (with Stripe first "Payment received. Adding N credits…"; if it takes longer, "Your N credits are still being added. Check back in a few minutes."). "Payment cancelled." means you left the checkout without paying. The minimum top-up the platform accepts is **$5**, even though the box hint may say a lower minimum; a smaller amount fails with "Failed to initiate payment. Please try again." Other messages: "Payment failed. Please try again.", "Failed to load payment gateway. Please try again."

## Plans page
Sidebar > **Plans** (crown icon) or shop box > **View plans**. You can now **click anywhere on a plan card** to start upgrading to it (not just its button). During Stripe checkout the amount is shown. See Plans, credits and payments for prices.

## Pinterest (sidebar > Pinterest; PREMIUM plan)
"Auto-pin your listings on Pinterest": a pin (from your photos, title and description) links shoppers to your Etsy listing. On a lower plan the page says "Upgrade to PREMIUM to promote on Pinterest" with **Upgrade to PREMIUM**.
1. Click **Connect Pinterest**. Pinterest opens in the same tab; sign in (a business account works best) and approve access.
2. You come back to "Pinterest connected" — "One more step: go to your dashboard to choose the listings you want to pin." Click **Go to dashboard** (or wait 5 seconds).
3. The Pinterest page now shows "Pinterest is connected", "N out of M listings pinned", an **Auto-pin new listings** checkbox (tick it to pin new listings automatically) and the pin table.
4. **Pin table**: columns **Image**, **Listing**, **Status** (Pinned / Not pinned), **Action**; search and a Status filter (All / Not pinned / Pinned). Only Active and Scheduled listings appear ("No active or scheduled listings to pin yet."). Click **Create pin** on a row, or tick several rows and click **Create N pins** / **Unpin N**. Pinned rows have **View on Pinterest** and **Unpin** ("Unpin listing?" — **Cancel** / **Unpin**). Messages: "Listing pinned." / "N listings pinned.", "Listing unpinned.", "Could not pin the listing. Please try again later.", "X of N listings pinned. Please try the rest again later."
5. You can also pin or unpin one listing from Listings > ⋮ (see the Listings guide).
6. **Disconnect**: ⋮ (More options, which also shows "Connected as @username") > **Disconnect account** > "Disconnect Pinterest?" — **Stay connected** / **Disconnect** ("Pinterest disconnected"). Or Settings > Social media > ⋯ > Unlink.
Messages: "Checking your Pinterest connection…", "We couldn't check your Pinterest connection." (click **Retry**), "Failed to start connecting Pinterest. Please try again later.", "Failed to update auto-pinning. Please try again later.", "Auto-pinning is unavailable right now." If the plan drops below PREMIUM, existing pins can still be viewed and unpinned but new pins cannot be created.

## Connecting marketplaces
- Only **Etsy** can be linked at the moment (eBay is no longer offered).
- First-time: the **Link your marketplaces** page shows Etsy as **Linked** or **Not linked**. Click **Link Etsy**, sign in to Etsy and approve; "You'll return here once you're done." The page moves on to Listings by itself once the link is confirmed. A linked card shows the Shop and Email. "Sell from more than one Etsy shop? Sign in to the other shop to link it." If the page says "Your marketplaces to link will appear here.", none are available for your account yet; raise a ticket.
- Later: the **+** (Add shop) button next to the top-bar shop box. To disconnect use Settings > Marketplaces > ⋯ > **Unlink**.
- After you approve, a result page "Connecting Etsy" (or Pinterest) shows Success ("Etsy Credentials linked successfully.") or Error with a message. Fixes are in the Etsy connection guide.

## Notifications and activity
- **Bell icon** (top bar): short messages such as "Smart Listing generation started", listing created or optimized, listing published, sync complete, marketplace connected, "Photos ready" / "Photo generation failed" (Photo Studio; opens Media library), "Slack connected" / "Slack connection failed", or failures. Click one to open the related item.
- **Notification History** (bell > **View notification history**): "Listing and marketplace activity, newest first."
  - **In progress** shows running work from today with a count.
  - **History** groups past items by day, 20 per page.
  - Status labels: Listing Created, Listing Optimized, Sync Complete, Listing Published, Marketplace Connected, Photos Ready (AI Photo Studio), Slack Connected (Joffrey for Slack), Completed, or the matching failure: Creation Failed, Optimization Failed, Sync Failed, Publish Failed, Connection Failed, Generation Failed, Failed; also Escalated (our team is looking at it).
  - Click a sync or scheduled-publish row to expand its details.
  - Messages: "No activity yet.", "We couldn't load your notification history." (click **Retry**).
- There is also an internal Agent Tasks monitor used by our operations team; it is not part of the seller menu.

## Cost Calculator (public page)
Enter **Cost of Goods**, pick currency (INR or USD) and marketplace, then fill Shipping Charges, Listing Fee, Advertising Charges, Profit Margin, Tax, Platform Fee and Payment Processing Fee; use the plus/minus buttons or type. It shows a **Cost Calculation** breakdown and a final selling price: the price you can list at on Etsy, which covers all the charges you entered plus your desired profit margin. **Reset All** clears it. Inside a listing it opens as a side panel with **Apply Price to Listing**.

## Help & Support
Sidebar > **Help and support** (question-mark icon) opens a menu of three pages (also as cards in Settings > Help & Support):
- **FAQs** — questions grouped by topic tabs (Getting started; Plans, credits & billing; Creating & managing listings; AI tools; Scheduling; Pinterest; Connecting Etsy shops; Troubleshooting & support; and more). **Search all questions** searches every topic; with no match it offers **Raise a ticket** with your search as the subject.
- **Support tickets** — **New ticket**, **Ask Joffrey** and your ticket list (see the Photo editor, Joffrey and tickets guide).
- **Contact us** — contacts depend on your country, each with a copy button and **Send an email** / **Call us** / **Chat on WhatsApp**:
  - **India**: Email **support-in@example.com**, Phone and WhatsApp **+91 00000 00000**.
  - **Everywhere else**: Email **support@example.com**, Phone and WhatsApp **+1 555 010 0000**.
  Reply within 1-2 business days; include your registered email and the listing title or Etsy link.

## Common problems and fixes
- **Orders page asks me to link a marketplace** — link Etsy first.
- **Order missing** — right shop selected in the top bar? Orders sync hourly.
- **Dashboard empty** — new shops need data; try a longer range such as 1 week or a custom range; wait for "Generating your account report".
- **"Where is Export on the dashboard?"** — it has been removed from the Shop Performance report.
- **"Where is Transaction History?"** — Settings > **Credit Usage**.
- **Pinterest connected but nothing is pinned** — choose listings in the pin table and click **Create pin** (or select several), and tick **Auto-pin new listings** for future ones.
- **Pinterest still not connected after approving** — refresh the Pinterest page; reconnect; raise a ticket if it repeats.
- **A notification shows a failure** — open it, read the reason, fix (credits, missing category, shipping profile) and retry; otherwise raise a ticket with the text.
