# Listings (Listing Manager), listing editor, bulk listing and templates

## Listings page (sidebar > Listings)
This page used to be called **Listing Manager**; it is now titled **Listings**. Needs a linked marketplace. It has two tabs: **Listings** and **Templates**.

### Buttons on the Listings tab
- **Filters** (shows a count when filters are on): left panel with
  - **Filter by status**: **Active**, **Draft**, **Scheduled**, **Sold out**, **Expired**, **Inactive**, **Saved**, **Copied** (with counts). The page opens with **Active** selected; pick another status or **Clear filter** to see the rest.
  - **Filter by score**: grades A to F
  - **Filter by category** ("No categories in these listings." if none)
  Picking one filter replaces the previous one; click it again to clear, or use **Clear filter**.
- **New listing**: write a listing yourself.
- **Smart Listing** (was "AI Listing"): let AI create it (see the Smart Listing guide).
- **⋮ (More listing actions) > New bulk listing**: CSV upload.
- Sidebar **Schedule listing** (PREMIUM): the same table in schedule mode, titled "Schedule Listing - Select a listing to schedule it for publish". It opens on **Draft** listings and also offers **Scheduled** ones, with a **Scheduled for** column. Click a listing: the **Schedule publish** box opens, or **Change schedule** if it is already scheduled (see Scheduling below).
- **Sync icon (circular arrows)** next to the search box ("Re-read this shop's listings from Etsy"): a "Syncing with Etsy…" message shows, and **Last synced** shows the last time. Listings also sync automatically every night and when you connect. If it fails: "Could not sync with Etsy. Please try again later."

### Table columns
**#**, **Image**, **Title** (click to open), **Stock**, **Price**, **Section** (status), **Score** (letter grade and 0-100 bar, or "Not scored").
- In the status cell, a **clock icon** means the listing is scheduled (hover: "Scheduled for <date> at <time> (<timezone>)") and a **Pinterest icon** means it is pinned.
- **Expand a row** (click it) to see **Scheduled for** (date and timezone, or "Not scheduled") and **Channels**: Pinterest "Pinned" / "Not pinned", with **View on Pinterest** when pinned.
- **Hover (or tab to) the grade** to see the score details: "Grade X", the score out of 100 and a list of checks, each passed (green tick) or failed (red cross) with what to fix. "Loading score details…" shows while it loads; "Could not load score details. Please try again later." if it fails.

### Row menu (⋮ on a row; hidden in schedule mode)
- **Edit** opens the editor.
- **Duplicate** (was "Copy") asks how: **Manual** ("The listing is duplicated as is.") or **AI** ("The listing is duplicated and enhanced by ShopPilot's Smart Listing AI."), then **Create duplicate**. Messages: "Listing duplicated." / "Listing duplicated and enhanced." A new Saved listing is created; the original is not changed.
- **Delete** is offered for **every listing, whatever its status** (Saved, Draft, Active, Sold out…). It asks "Delete listing?" — "This removes the listing from the portal and from Etsy. It cannot be undone." Buttons: **Keep listing** / **Delete listing**. Message: "Listing deleted." On failure the reason is shown, or "Could not delete the listing. Please try again later."
- **Open in Etsy** appears for live (Active) listings.
- **Pinterest group** (PREMIUM plan, for Active or Scheduled listings): **Pin** pins the listing to Pinterest ("Listing pinned to Pinterest."); if it is already pinned the option is **Unpin** ("Unpin listing?" — "This removes the pin from Pinterest." — **Keep pin** / **Unpin**, then "Listing unpinned from Pinterest."). If Pinterest is not connected the option reads **Connect Pinterest to pin** and opens the Pinterest page. "Checking Pinterest…" shows while it looks it up; "Could not reach Pinterest" if the lookup fails.

### What the status labels mean
| You see | Meaning |
|---|---|
| **Saved** | Only on the platform; not on Etsy as a listing yet. Also what you see for listings that are waiting to be pushed or whose last push failed — open the listing and try Save as Etsy draft or Publish on Etsy again. |
| **Draft** | On Etsy as a private draft. |
| **Scheduled** | Will publish automatically at the chosen time. |
| **Active** | Live on Etsy. |
| **Sold out** | Live but no stock left. |
| **Expired** | The Etsy listing expired; renew it on Etsy. |
| **Inactive** | Deactivated on Etsy. |
Internally the platform also tracks UNPUBLISHED (no Etsy connection when saved), PUBLISHING (publish running now, about a minute) and FAILED (last push failed); the table groups these under Saved.

## The listing editor (New listing / Edit listing)
Header: subtitle "New listing" / "Editing listing" (plus "• Draft on Etsy" or "• Active on Etsy"), **Open in Etsy** (live listings), **Compare vs Competitors** (live listings only, PRO plan), overall **Score** badge (hover for the list of checks and what to fix). A jump bar lists sections: **Photos, Videos, Title, Description, Tags, Details, Price, Inventory, Variations, Personalization, Shipping**. Sections that need attention are flagged; a red box lists them: "N sections need attention in order to publish your listing."

### Photos
- Up to **20** photos ("N/20 photos"); the first photo is the **Thumbnail**. At least one photo is required ("Add at least one photo").
- Add photos two ways (there is no separate upload box on the listing any more):
  - **Choose from library** — "Upload new photos or reuse ones you have added before." Opens **Add from media library**: click **Upload** to add new photos from your device (PNG, JPG, WEBP or HEIC, up to 20 MB each), tick the ones you want and click **Add to listing (N)**. Images already on the listing show as Added. Needs the PRO plan or higher (otherwise "Comes with the PRO plan. Upgrade to reuse your images."). Errors: "Invalid file type. Upload a PNG, JPG, WEBP or HEIC image.", "File size exceeds 20MB", "Not enough storage: X left of N GB. Delete some files or upgrade your plan."
  - **Generate using AI** — "Lifestyle, white-background and A+ shots, made from the photos you have." Opens the **Photo Studio** for this listing (PRO plan or higher; otherwise "Comes with the PRO plan. Upgrade to generate photos."). Only shown once the listing is saved and has at least one photo. See the Photo Studio guide.
- While photos upload the bar shows "Uploading photos…" and Save/Publish wait until they finish.
- On each photo: move earlier/later arrows, **Edit photo** (pencil; or click the photo) opens the **Photo editor** (PRO plan or higher), and remove (trash).
- **Photo markers**: a small **ALT** badge shows the photo's alt text on hover. A **magic-wand button** on a photo means it has issues: hover it for the list ("Alt text is missing", "Below 2000px on the shortest side"), then **click it to fix with AI**: it writes alt text and upscales the photo if it is below 2000px. The Photos section's own magic-wand button does the same for every photo at once (also on a new, unsaved listing). Messages: "Photos optimized — saved alt text for N photos and upscaled N photos." (plus "N could not be done." if some failed), "Your photos are already optimized.", "Could not optimize these photos. Please try again later." If the listing is live: "Publish on Etsy to update your live listing." "Wait for your photos to finish processing." means don't add, remove or reorder photos until it finishes. Needs the PRO plan ("Upgrade to PRO to optimize photos."); alt text costs 2 credits per photo.

### Videos
- Add videos with **Choose from library** (opens **Add videos from media library**; upload there, then **Add to listing**). Needs the PRO plan ("Comes with the PRO plan. Upgrade to add videos."). You can add **up to 2 videos per listing** (Etsy's limit); each has a **Remove** button. To add another when a listing already has 2, remove one first.
- MP4, MOV or WEBM, up to 100 MB, and **5 to 15 seconds long** (Etsy's rule). A video outside that shows "Etsy accepts videos 5–15 seconds long; this one is X seconds. Remove it or pick another." and blocks publishing until removed. Optional, but listings with a video convert better.

### Other rules
- **Tags**: Etsy allows at most 13, each up to 20 characters. **Title** up to 140 characters.
- **Shipping**: choose your shop's shipping profile, processing profile and return policy (loaded from your Etsy shop). If none show, set them up on Etsy and sync.
- **Details**: category, shop section and category attributes.
- **Price**: the **Open Cost Calculator** link opens a side panel; **Apply Price to Listing** fills the price.
- **AI on Title, Description, Tags**: each section header has a small **magic-wand icon button** ("Optimize with AI", "Try again with AI" after a suggestion, "Optimizing…" while running). It is disabled with "Add a photo first to use the AI features." until there is a photo; on a new listing the Title wand also needs at least 5 characters typed ("Please enter a few characters for the AI to optimize it."). The suggestion is written into the fields ("AI suggestion applied below. The score shows what keeping it would give you."); click **Keep** or **Discard** (or **Try again**). You can edit the prompt in the panel first. Errors: "Could not generate a suggestion. Please try again later.", "No improvement was suggested for this section." Costs: Title, Description or Tags suggestion 2 credits each. If an AI step fails after credits were taken, they are refunded.
- **Start from a template** (new listing only, PRO plan; otherwise "Templates come with the PRO plan." + **Upgrade to PRO**): fills every section except photos and videos. If you already typed details you are asked "Overwrite your details?" (photos and videos are kept).

### Bottom bar buttons
| Button | When | What it does |
|---|---|---|
| **Cancel** | always | Leave; asks "Discard changes?" (**Keep editing** / **Discard changes**) if unsaved |
| **Duplicate** | saved listings | "Duplicate this listing": same Manual / AI choice as in the row menu. Made from the saved version, so unsaved edits are not copied |
| **Save as Template** | saved listings | Name it (up to 120 characters) and keep its fields for reuse |
| **Save Changes** | not on Etsy yet (incl. Scheduled) | Saves on the platform only ("Listing saved.") |
| **Save as Etsy draft** | not on Etsy yet | Sends to Etsy as a private draft ("Saved as a draft on Etsy.") |
| **Save as Etsy Draft** | listing is a draft on Etsy | Saves and syncs your changes to the draft ("Changes synced to Etsy.") |
| **Publish on Etsy** | any listing | Publishes now, or pushes your edits to a live listing ("Your listing has been published.") |
| split menu **Publish at scheduled time** / **Change scheduled time** | not live | Opens the scheduler (not offered on live listings) |
Buttons briefly show "Saved", "Saved to Etsy", "Published" or "Scheduled" after success. Leaving a live listing with unpublished changes opens "You have unpublished changes" — "Your live Etsy listing won't show these changes until you publish them." — **Don't publish** / **Publish**.
Errors: "Could not save the listing.", "Could not save the draft on Etsy.", "Could not publish the listing.", "Could not sync the changes to Etsy." (each "Please try again later."), "Fix the highlighted sections before saving."

### Scheduling a publish (PREMIUM plan)
The **Schedule publish** box: pick a **Timezone** (searchable; defaults to your browser's timezone, or the listing's saved one when rescheduling — each option shows that zone's current time), a date on the calendar and a **Time** in **10-minute steps** ("10 minute intervals"); **Quick picks**: **Morning** 09:00, **Afternoon** 14:00, **Evening** 18:00, **Midnight** 00:00 (past ones are greyed out). The default is about an hour from now. Click **Schedule publish** (or **Update schedule** when changing); "Publish scheduled." appears and the bar shows "Publishing 5 Dec 2026 at 14:00 (Asia/Kolkata)". To stop it, open the schedule and click **Remove schedule** ("Remove this schedule? The listing won't be published automatically." — **Keep schedule** / **Remove schedule**; then "Schedule removed."). Cancel only closes the box. Saved, Unpublished or Draft listings can be scheduled. The platform checks every 10 minutes and publishes anything due.
Errors: "Choose a time in the future", "Enter a valid time, such as 10:30", "Timezone is required", "Couldn't load the timezone list." (**Retry**), "HH:MM doesn't exist in <zone> on this day because of a daylight-saving change. Pick another time.", "Could not schedule the listing. Please try again later."

## Bulk listing (Listings > ⋮ > New bulk listing, or sidebar > Bulk listing; PREMIUM plan)
Create many listings from one CSV. Title: "New bulk listing - Create many listings at once from a single CSV".
1. Click **Download template** to get the format. Leave a cell empty to skip it.
2. Fill one row per listing. Columns: **image1Url** (required, a public link to the main image), image2Url, category, productName, productPrice (number only, no currency symbol), skus (separate several with a comma), length, width, height, weight, weightUnit (g, kg, oz or lb), dimensionsUnit (cm, mm or in), attributes (name:value pairs separated by a semicolon), variants (one variant per semicolon; inside, key=value pairs separated by commas, for example size=small,price=999;size=medium,price=1299).
3. Upload the file (CSV only, up to 10 MB). Remove it with the cross if wrong.
4. Click **Confirm** ("Nothing is created until you confirm."). If the file is rejected the errors stay in a red box under the upload and **Confirm** stays disabled until you remove the file.
5. The run screen shows "Creating your listings", "Ready by about <time>", "~N min left · N min elapsed · X of Y done", a progress bar, and each row as Pending, Processing, Success or Failed (with its error, or its Etsy status and listing id). Allow roughly 5 minutes per row — "Perfect time for a coffee break"; you can leave, you are notified as each listing is ready and it appears in Listings. At the end: "Bulk listing finished" with created / failed counts. Click **Back to listings**.
Limits (from the platform): **at most 5 rows per file**; the file must have the image1Url column and every row needs image1Url. Bulk rows go through the same listing-creation pipeline as Smart Listing, and each row is charged as one Smart Listing (see the Smart Listing guide for the cost). Every bulk listing gets exactly **10 photos**: image1 as uploaded (the thumbnail), a white-background version, 3 lifestyle photos, a features infographic, a measurements image and top/front/side views. image2Url and image3Url are not added as photos — the AI uses them as extra reference so the generated photos match the product. productName is used as the base of the title; the AI expands it so the title meets Etsy's quality checks. Check your balance in Settings > Credit Usage after a run.

## Templates (PRO plan)
- The **Templates** tab lists saved templates with columns **Template**, **Listing title**, **Stock**, **Price**, **Created**. Click a template name to preview it (read only, "Template · read only"). On a lower plan the tab shows a crown and opens the upgrade page.
- Create one from a saved listing: open it > **Save as Template** > type a **Template name** > **Save template** ("Saved as the template …").
- Use one: **New listing** > **Start from a template** > choose; review and save. Message: "Template applied. Review the listing before saving."
- The templates tab says "No templates yet — save a listing as one to reuse it here." until you make one.

## Common problems and fixes
- **"Could not load listings. Please try again later."** — click **Retry**; if it repeats, raise a ticket.
- **"I only see some of my listings"** — the page opens filtered to **Active**; pick another status or **Clear filter**.
- **Listing missing after I made it on Etsy** — click the sync icon and wait for "Last synced" to update.
- **Publish failed ("Could not publish the listing. Please try again later.")** — check required sections flagged in red (photo, video length, category, price, quantity, shipping, return and processing profiles), shorten Title/Tags, then retry. See Listings KB for causes.
- **Cannot schedule** — live listings cannot be scheduled (no split menu); use a future time in 10-minute steps and pick a timezone; needs PREMIUM.
- **"Scheduled at the wrong time"** — check the timezone shown in brackets; open the schedule and change the Timezone.
- **No upload button for photos/videos** — use **Choose from library** and click **Upload** there (PRO plan).
- **No Pin option / "Connect Pinterest to pin"** — the listing must be Active or Scheduled, the shop must be on PREMIUM or higher, and Pinterest must be connected. "Could not pin the listing. Please try again later." — reconnect Pinterest and retry.
- **"Where is Copy?"** — it is now called **Duplicate**.
- **Generate using AI is missing in Photos** — save the listing and add at least one photo first.
- **Bulk errors**: "CSV is missing required column(s)… Required columns: image1Url", "Row N is missing a required value (image1Url)", "CSV has N rows; max 5 per batch", "CSV file has no data rows", "Row N: invalid attributes entry / invalid variant entry" — remove the file, fix it and upload again. "This file is larger than 10 MB." or "Only CSV files can be uploaded here." — export as CSV and split the file. "Could not start the bulk listing. Please try again later." — retry, then raise a ticket.
- **"Lost track of this run"** (bulk) — it is still running; click **Watch again** or check Listings.
- **Failed rows in a bulk run** — the row shows the reason; fix that row and upload it again.
- **Delete by mistake** — deletion is permanent and also removes the listing from Etsy; recreate the listing or raise a ticket.
