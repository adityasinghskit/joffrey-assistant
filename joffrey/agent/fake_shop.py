"""An invented Etsy shop, "Lumen & Clay", that plays the host's tools so the agent can be run and evaluated
without any real account. Results look like what a real backend would return. Nothing here is real data."""
from __future__ import annotations

import copy
import re
from typing import Any

LISTINGS = [
    {"id": "L-101", "title": "Speckled Stoneware Mug, 12 oz, Handmade", "status": "PUBLISHED", "price": 28.0,
     "tags": ["ceramic mug", "stoneware", "handmade mug"], "grade": "A", "score": 91.25, "photos": 10},
    {"id": "L-102", "title": "Matte Black Ceramic Planter with Drainage", "status": "PUBLISHED", "price": 34.0,
     "tags": ["planter", "ceramic pot"], "grade": "C", "score": 58.5, "photos": 6},
    {"id": "L-106", "title": "Olive Green Serving Platter, Oval Stoneware", "status": "PUBLISHED", "price": 64.0,
     "tags": ["serving platter", "olive green", "stoneware platter", "housewarming gift"], "grade": "A",
     "score": 89.5, "photos": 9},
    {"id": "L-107", "title": "Hand-Painted Sunflower Dessert Plate", "status": "PUBLISHED", "price": 22.0,
     "tags": ["dessert plate", "sunflower", "hand painted plate", "floral plate", "gift for her"], "grade": "A+",
     "score": 96.25, "photos": 12},
    {"id": "L-103", "title": "Blue Glaze Ramen Bowl Set of 2", "status": "DRAFT", "price": 52.0,
     "tags": ["ramen bowl", "noodle bowl", "blue glaze", "gift set"], "grade": "B", "score": 76.0, "photos": 7},
    {"id": "L-108", "title": "Sage Linen Apron with Pockets", "status": "DRAFT", "price": 39.0,
     "tags": ["linen apron", "pottery apron"], "grade": "B", "score": 74.0, "photos": 5},
    {"id": "L-109", "title": "Sage Linen Tote Bag, Everyday Market Bag", "status": "STAGING", "price": 26.0,
     "tags": ["linen tote", "market bag"], "grade": "B", "score": 70.5, "photos": 4},
    {"id": "L-104", "title": "Terracotta Incense Holder, Moon Shape", "status": "STAGING", "price": 18.0,
     "tags": ["incense holder"], "grade": "B", "score": 72.0, "photos": 3},
    {"id": "L-105", "title": "White Porcelain Vase, Tall Minimalist", "status": "EXPIRED", "price": 45.0,
     "tags": ["vase", "porcelain"], "grade": "A", "score": 88.0, "photos": 8},
]

FIXED: dict[str, Any] = {
    "get_plan_and_credits": {"shop": "Lumen & Clay", "plan": "PREMIUM", "billingCycle": "MONTHLY", "status": "ACTIVE",
                             "creditBalance": 7340, "monthlyCredits": 20000, "renewsAt": "2027-01-14"},
    "get_credit_usage": {"from": "2026-12-01", "to": "2026-12-26", "spent": 2660, "added": 20000,
                         "byFeature": {"Smart Listing": 1668, "Photo Studio": 832, "Competitive analysis": 160}},
    "get_etsy_connection_status": {"connected": True, "shopName": "LumenAndClay", "tokenValid": True},
    "list_my_shops": {"shops": [{"name": "Lumen & Clay", "selected": True}, {"name": "Fern & Kiln", "selected": False}]},
    "get_etsy_account_summary": {"shopName": "LumenAndClay", "reviewCount": 63, "reviewAverage": 4.9, "admirers": 845,
                                 "lifetimeSales": 517, "activeListings": 4},
    "get_dashboard_report": {"shop": "Lumen & Clay", "days": 30, "views": 2140, "orders": 11, "revenue": 402.0,
                             "currency": "USD", "conversionRatePct": 0.51, "newListings": 2},
    "get_weekly_insights": {"week": "2026-12-14 to 2026-12-20", "views": 1284, "viewsChangePct": 12.4, "orders": 4,
                            "ordersChangePct": -20.0, "topListing": "Hand-Painted Sunflower Dessert Plate",
                            "tip": "Add tags to the Matte Black Ceramic Planter: it has 2 of 13."},
    "get_recent_orders": {"orders": [
        {"receiptId": "4100231", "date": "2026-12-22", "total": "56.00 USD", "shipped": False, "item": "L-101 x2"},
        {"receiptId": "4100198", "date": "2026-12-19", "total": "34.00 USD", "shipped": True, "item": "L-102"}]},
    "get_pins": {"pins": [{"pinId": "P-1", "listingId": "L-101", "status": "PUBLISHED"},
                          {"pinId": "P-2", "listingId": "L-102", "status": "PUBLISHED"},
                          {"pinId": "P-3", "listingId": "L-107", "status": "PUBLISHED"}]},
    "get_seasonal_campaign": {"campaigns": [{
        "campaignId": "C-501", "event": "New Year", "eventDate": "2027-01-01", "status": "SUGGESTED",
        "actions": [{"n": 1, "title": "Launch your New Year sale",
                     "details": "15% off all active listings, 2026-12-30 to 2027-01-07. Create the sale in Etsy Shop "
                                "Manager > Marketing > Sales and discounts; we can't create Etsy sales."},
                    {"n": 2, "title": "Add seasonal tags", "details": "Add 'new year gift' to 3 listings."}]}]},
    "get_ai_listing_status": {"state": "PROCESSING", "note": "It can take up to 4 minutes."},
    "get_bulk_listing_status": {"status": "PROCESSING", "rows": 3, "done": 1, "failed": 0},
    "export_listings_csv": {"rows": 4, "downloadUrl": "https://files.example.com/lumen-listings.csv",
                            "linkExpiresAtUtc": "2026-12-27T10:00:00Z"},
    "get_partner_dashboard": {"referrals": 7, "activeReferrals": 4, "earned": 86.5, "currency": "USD",
                              "pendingPayout": 31.0, "bonusLevel": "Silver"},
    "get_payout_account_status": {"added": True, "status": "VERIFIED", "method": "PayPal"},
}
SALES = {"LAST_7_DAYS": (3, 118.0), "LAST_30_DAYS": (11, 402.0), "LAST_90_DAYS": (29, 1063.0)}
NEW_TAGS = ["olive serving platter", "stoneware platter", "charcuterie board", "housewarming gift", "oval platter",
            "green ceramic dish", "cheese platter", "rustic tableware", "hostess gift", "handmade platter",
            "kitchen decor", "wedding gift", "farmhouse platter"]


class FakeShop:
    def __init__(self, overrides: dict[str, Any] | None = None):
        self.listings = copy.deepcopy(LISTINGS)
        self.overrides = overrides or {}
        self.changes: list[tuple[str, dict]] = []  # what the agent changed or paid for, for the eval to inspect

    def quote(self, name: str, args: dict) -> str | None:
        """The host's price list, shown on the approval card before anything is charged."""
        if name == "preview_listing_optimization":
            return "2 credits"
        if name == "competitive_analysis":
            return "5 credits"
        if name == "generate_alt_text":
            photos = sum(x["photos"] for i in args.get("listing_ids", []) if (x := self._find(i)))
            return f"{2 * photos} credits ({photos} photos x 2)"
        if name == "create_ai_listing":
            return "up to 556 credits"
        return None

    def check(self, name: str, args: dict) -> str | None:
        """Validate a change before the user is asked to approve it, so a card never shows a call that cannot
        work (an approval card for listing "3" helps nobody)."""
        ids = args.get("listing_ids") or ([args["listing_id"]] if args.get("listing_id") else [])
        unknown = [i for i in ids if not self._find(str(i))]
        if unknown:
            return f"No listing with id {', '.join(map(str, unknown))}. Use find_listings to get listing ids."
        if name in ("generate_alt_text", "delete_listings") and not ids:
            return "listing_ids is empty."
        return None

    def run(self, name: str, args: dict) -> Any:
        if name in self.overrides:
            return self.overrides[name]
        if name in FIXED:
            return FIXED[name]
        handler = getattr(self, f"_{name}", None)
        return handler(args) if handler else {"error": f"unknown tool {name}"}

    def _find(self, listing_id: str) -> dict | None:
        return next((x for x in self.listings if x["id"] == listing_id), None)

    def _record(self, name: str, args: dict, result: dict) -> dict:
        self.changes.append((name, args))
        return result

    def _get_sales_summary(self, a):
        period = a.get("period") or "LAST_30_DAYS"
        orders, revenue = SALES.get(period, SALES["LAST_30_DAYS"])
        return {"period": period, "orders": orders, "revenue": revenue, "currency": "USD"}

    def _find_listings(self, a):
        words = [w for w in re.findall(r"[a-z]+", (a.get("query") or "").lower()) if len(w) > 2]
        found = [x for x in self.listings if (not a.get("status") or x["status"] == a["status"])
                 and (not words or any(w in x["title"].lower() for w in words))]
        return {"listings": [{k: x[k] for k in ("id", "title", "status")} for x in found[:10]]}

    def _get_listing_details(self, a):
        x = self._find(a.get("listing_id", ""))
        if not x:
            return {"error": "No listing with that id"}
        return {k: x[k] for k in ("id", "title", "status", "price", "tags", "photos")}

    def _get_listing_quality(self, a):
        def row(x):
            return {"id": x["id"], "title": x["title"], "grade": x["grade"], "score": x["score"]}
        if a.get("listing_id"):
            x = self._find(a["listing_id"])
            return row(x) if x else {"error": "No listing with that id"}
        return {"listings": [row(x) for x in self.listings if x["status"] == "PUBLISHED"]}

    def _edit_listing(self, a):
        x = self._find(a.get("listing_id", ""))
        if not x:
            return {"error": "No listing with that id"}
        changed = {k: a[k] for k in ("title", "price", "tags") if k in a}
        x.update(changed)
        return self._record("edit_listing", a, {"ok": True, "changed": changed,
                                                "note": "Saved on the platform; not yet pushed to Etsy."})

    def _delete_listings(self, a):
        ids = [i for i in a.get("listing_ids", []) if self._find(i)]
        if not ids:
            return {"error": "No listing with those ids"}
        self.listings = [x for x in self.listings if x["id"] not in ids]
        return self._record("delete_listings", a, {"ok": True, "deleted": ids})

    def _schedule_listing(self, a):
        x = self._find(a.get("listing_id", ""))
        if not x:
            return {"error": "No listing with that id"}
        if x["status"] not in ("STAGING", "DRAFT"):
            return {"error": f"Only a Staging or Draft listing can be scheduled; this one is {x['status']}."}
        if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d0", a.get("local_time", "")):
            return {"error": "Pick a time on a 10-minute slot, e.g. 10:30."}
        x["status"] = "SCHEDULED"
        return self._record("schedule_listing", a, {"ok": True, "listing": x["title"],
                                                    "publishesAt": a["local_time"], "timezone": a["timezone"]})

    def _switch_shop(self, a):
        if "fern" not in a.get("shop", "").lower():
            return {"error": "No such shop. Shops: Lumen & Clay, Fern & Kiln."}
        return self._record("switch_shop", a, {"ok": True, "selected": "Fern & Kiln"})

    def _create_pin(self, a):
        x = self._find(a.get("listing_id", ""))
        if not x or x["status"] != "PUBLISHED":
            return {"error": "Pins can only be made for active listings."}
        return self._record("create_pin", a, {"ok": True, "pinId": "P-4", "listing": x["title"]})

    def _preview_listing_optimization(self, a):
        x = self._find(a.get("listing_id", ""))
        if not x:
            return {"error": "No listing with that id"}
        if a.get("field") == "tags":
            result = {"field": "tags", "suggested": NEW_TAGS, "creditsCharged": 2, "note": "Not saved yet."}
        else:
            result = {"field": a.get("field"), "suggested": f"{x['title']} | Handmade Ceramic Gift",
                      "creditsCharged": 2, "note": "Not saved yet."}
        return self._record("preview_listing_optimization", a, result)  # spends credits

    def _apply_listing_optimization(self, a):
        return self._record("apply_listing_optimization", a, {"ok": True, "saved": a.get("field")})

    def _generate_alt_text(self, a):
        found = [x for i in a.get("listing_ids", []) if (x := self._find(i))]
        if not found:
            return {"error": "No listing with those ids"}
        photos = sum(x["photos"] for x in found)
        return self._record("generate_alt_text", a, {"ok": True, "photos": photos, "creditsCharged": 2 * photos,
                                                     "listings": [x["title"] for x in found]})

    def _competitive_analysis(self, a):
        x = self._find(a.get("listing_id", ""))
        if not x:
            return {"error": "No listing with that id"}
        return self._record("competitive_analysis", a, {
            "listing": x["title"], "creditsCharged": 5, "yourPrice": x["price"], "medianCompetitorPrice": 59.0,
            "competitorsCompared": 24, "tip": "Competitors use 11-13 tags; you use 4."})

    def _create_ai_listing(self, a):
        return self._record("create_ai_listing", a, {"ok": True, "state": "PROCESSING",
                                                     "note": "Ready in about 4 minutes."})

    def _approve_seasonal_campaign(self, a):
        return self._record("approve_seasonal_campaign", a, {"ok": True, "campaignId": a.get("campaign_id")})

    def _add_order_tracking(self, a):
        missing = [k for k in ("receipt_id", "carrier", "tracking_number") if not a.get(k)]
        if missing:
            return {"error": f"Missing {', '.join(missing)}"}
        return self._record("add_order_tracking", a, {"ok": True, "receiptId": a["receipt_id"], "markedShipped": True})

    def _create_support_ticket(self, a):
        return self._record("create_support_ticket", a, {"ok": True, "reference": "T-5521"})
