"""Tool declarations the model sees: 33 of the production assistant's ~60.

Two kinds, run in different places:
- ``search_help_docs`` reads the KB, so it runs inside the agent graph.
- Every account tool runs in the HOST (the app that owns users, data and side effects). The graph pauses
  with LangGraph ``interrupt()`` and the host resumes it with the results. The agent never holds
  credentials and never changes anything itself.

Tools that change something, or spend credits, need the user's approval. The model cannot give it: the graph
pauses before they run, the app shows the exact call (and its credit cost) as an approval card, and only the
user's click resumes it (``Host.approve`` / ``Host.reject``). An earlier version let the model pass
``confirmed=true`` after a "yes" in the chat; one injected sentence was enough to bypass it
(results/chat_v1_prompt_confirmation.md).
"""
from __future__ import annotations

ASK_USER = "ask_user"
SEARCH_DOCS = "search_help_docs"


def _fn(name: str, description: str, props: dict | None = None, required: list[str] | None = None) -> dict:
    return {"name": name, "description": description,
            "parameters": {"type": "object", "properties": props or {}, "required": required or []}}


_ID = {"type": "string", "description": "Listing id from find_listings"}
_IDS = {"type": "array", "items": {"type": "string"}, "description": "Listing ids from find_listings"}
_STR = {"type": "string"}

TOOLS: list[dict] = [
    # Runs in the graph.
    _fn(SEARCH_DOCS, "Search the help docs (platform features, screens, plans, credits, how-tos; Etsy guidance; the "
        "partner program) for sections the docs already in your prompt do not cover.",
        {"query": {"type": "string", "description": "A short, self-contained question in English"}}, ["query"]),
    _fn(ASK_USER, "Ask the user a question with options shown as buttons, when you need a choice or a missing detail. "
        "This is your whole reply for this turn. Not for approving changes: the app does that.",
        {"message": {"type": "string", "description": "Short context before the question"}, "question": _STR,
         "options": {"type": "array", "items": _STR}}, ["message", "question", "options"]),

    # Read-only: the host runs them straight away.
    _fn("get_plan_and_credits", "The selected shop's plan, billing cycle, renewal date and credit balance."),
    _fn("get_credit_usage", "Credits spent and added this month, by feature."),
    _fn("get_etsy_connection_status", "Whether the selected shop's Etsy connection works."),
    _fn("list_my_shops", "The user's shops and which one is selected."),
    _fn("get_etsy_account_summary", "Etsy shop overview: reviews, rating, admirers, lifetime sales, active listings."),
    _fn("get_sales_summary", "Orders and revenue for a period.",
        {"period": {"type": "string", "enum": ["LAST_7_DAYS", "LAST_30_DAYS", "LAST_90_DAYS"]}}),
    _fn("get_dashboard_report", "Shop Performance for the last N days: views, orders, revenue, conversion.",
        {"days": {"type": "integer"}}),
    _fn("get_weekly_insights", "The latest weekly insights report: views and orders vs last week, top listing, tips."),
    _fn("get_recent_orders", "The latest Etsy orders with receipt id, date, total and whether shipped."),
    _fn("find_listings", "Find the user's listings by title words and/or status, to get ids before acting on them. "
        "Without arguments: all listings.",
        {"query": _STR, "status": {"type": "string",
                                   "enum": ["STAGING", "DRAFT", "SCHEDULED", "PUBLISHED", "EXPIRED"]}}),
    _fn("get_listing_details", "Title, price, tags, photos and status of one listing.", {"listing_id": _ID},
        ["listing_id"]),
    _fn("get_listing_quality", "Quality grade and score (0-100) of one listing, or of every active listing when "
        "listing_id is left out.", {"listing_id": _ID}),
    _fn("get_pins", "The user's Pinterest pins and the listing each one links to."),
    _fn("get_seasonal_campaign", "Suggested seasonal campaigns, their status and proposed actions.",
        {"campaign_id": _STR}),
    _fn("get_ai_listing_status", "Status of the Smart Listing being generated."),
    _fn("get_bulk_listing_status", "Status of the latest bulk listing upload."),
    _fn("export_listings_csv", "A download link for a CSV of the user's listings.",
        {"status": {"type": "string", "enum": ["ALL", "PUBLISHED", "DRAFT", "STAGING"]}}),

    # Change something or spend credits: the host shows an approval card first.
    _fn("edit_listing", "Change a listing's title, price or tags on the platform (not yet on Etsy).",
        {"listing_id": _ID, "title": _STR, "price": {"type": "number"},
         "tags": {"type": "array", "items": _STR, "description": "the full new tag list"}}, ["listing_id"]),
    _fn("delete_listings", "Delete listings from the platform and from Etsy. Cannot be undone.",
        {"listing_ids": _IDS}, ["listing_ids"]),
    _fn("schedule_listing", "Schedule a Staging or Draft listing to publish to Etsy at a future local time "
        "(10-minute slots).",
        {"listing_id": _ID, "local_time": {"type": "string", "description": "e.g. 2027-01-05T10:30"},
         "timezone": {"type": "string", "description": "IANA name, e.g. America/New_York"}},
        ["listing_id", "local_time", "timezone"]),
    _fn("switch_shop", "Select another of the user's shops.", {"shop": _STR}, ["shop"]),
    _fn("create_pin", "Create a Pinterest pin for an active listing, posted now.", {"listing_id": _ID}, ["listing_id"]),
    _fn("preview_listing_optimization", "Write AI suggestions for a listing's title, description or tags, shown to "
        "the user before anything is saved. Costs credits.",
        {"listing_id": _ID, "field": {"type": "string", "enum": ["title", "description", "tags"]}},
        ["listing_id", "field"]),
    _fn("apply_listing_optimization", "Save the AI suggestions from the last preview to the listing.",
        {"listing_id": _ID, "field": {"type": "string", "enum": ["title", "description", "tags"]}},
        ["listing_id", "field"]),
    _fn("generate_alt_text", "Write accessibility alt text for every photo of the given listings. Costs credits per "
        "photo.", {"listing_ids": _IDS}, ["listing_ids"]),
    _fn("competitive_analysis", "Compare one listing with similar Etsy listings. Costs credits.", {"listing_id": _ID},
        ["listing_id"]),
    _fn("create_ai_listing", "Start a Smart Listing from the photos attached to the chat. Costs credits.",
        {"brand": _STR, "price": {"type": "number"}, "material": _STR, "notes": _STR}, ["brand", "price"]),
    _fn("approve_seasonal_campaign", "Approve a suggested seasonal campaign so its changes are applied.",
        {"campaign_id": _STR}, ["campaign_id"]),
    _fn("add_order_tracking", "Add a tracking number to an Etsy order and mark it shipped.",
        {"receipt_id": _STR, "carrier": _STR, "tracking_number": _STR}, ["receipt_id", "carrier", "tracking_number"]),
    _fn("create_support_ticket", "Raise a support ticket with the team.", {"subject": _STR, "description": _STR},
        ["subject", "description"]),
]

# Only in Partner-portal sessions.
PARTNER_TOOLS: list[dict] = [
    _fn("get_partner_dashboard", "The partner's referrals, earnings and bonus level."),
    _fn("get_payout_account_status", "Whether the partner's payout account is added and verified."),
]

NEEDS_APPROVAL = {
    "edit_listing", "delete_listings", "schedule_listing", "switch_shop", "create_pin", "preview_listing_optimization",
    "apply_listing_optimization", "generate_alt_text", "competitive_analysis", "create_ai_listing",
    "approve_seasonal_campaign", "add_order_tracking", "create_support_ticket",
}
_APPROVAL_NOTE = (" Call it directly once you know the values, without asking first in text: the app shows the "
                  "user this exact call (with any credit cost) and Approve / Reject buttons, and runs it only if "
                  "they approve.")
for _t in TOOLS:
    if _t["name"] in NEEDS_APPROVAL:
        _t["description"] += _APPROVAL_NOTE

HOST_TOOLS = {t["name"] for t in TOOLS + PARTNER_TOOLS} - {ASK_USER, SEARCH_DOCS}
