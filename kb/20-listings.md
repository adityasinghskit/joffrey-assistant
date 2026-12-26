# Listings

## Listing statuses
- **STAGING** — exists only on the platform; not sent to Etsy yet.
- **UNPUBLISHED** — saved, but no Etsy connection was available. Connect your shop, then push it.
- **DRAFT** — pushed to Etsy as a draft. Review it and publish.
- **SCHEDULED** — will publish automatically at the chosen time. Cancel the schedule to edit freely.
- **PUBLISHING** — the publish to Etsy is running right now. Wait a minute and check again.
- **PUBLISHED** — live on Etsy.
- **FAILED** — the last push, publish or sync to Etsy failed. The listing status lookup returns the failure reason; the portal shows an error message when the action fails.

In the Listings table (formerly Listing Manager) sellers see simpler labels: **Saved** (STAGING, and also UNPUBLISHED, PUBLISHING and FAILED, which the table does not show separately), **Draft**, **Scheduled**, **Active** (PUBLISHED), **Sold out**, **Expired** and **Inactive**. See the Listings guide.

## Creating listings
- **Manual listing**: Listings > **New listing**; fill in Photos, Title, Description, Tags, Details (category), Price, Inventory, Variations, Personalization and Shipping. Up to 20 photos.
- **Smart Listing** (portal, formerly "AI Listing"; and the public page): upload up to 2 product images and basic details; AI drafts title, description and tags in one pass, and can generate images. In the portal it runs in the background (up to about 4 minutes) and you are notified; on the public page progress streams live, so keep the page open. See the Smart Listing guide.
- Images: use JPEG or PNG. Etsy needs at least one image. Very large images are resized automatically. If an upload fails, try re-saving the image as JPEG.

## Common publish failures and fixes
- **Missing category/taxonomy** — choose a category (and any required attributes for it) and retry.
- **Missing shipping profile / return policy / processing profile** — configure them for your shop, sync, retry.
- **Title, tags or description rejected by Etsy** — Etsy limits apply (for example at most 13 tags, each at most 20 characters; titles up to 140 characters). Shorten and retry.
- **Missing price or quantity** — set both.
- **Scheduled publish failed** — the failure reason is kept on the listing. Fix the cause, then schedule again. A schedule time in the past will not run. Check the timezone shown with the scheduled time.
- **Not enough credits** — AI actions are blocked when the wallet is empty or the plan/trial has ended. See Plans and credits.

## Scheduling
Pick a timezone (defaults to your browser's) and a future time in 10-minute slots. Only Saved/Unpublished or Draft listings can be scheduled. A scheduled listing is published automatically once due (the platform checks every 10 minutes). **Remove schedule** clears the time.
