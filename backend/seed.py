import os
from datetime import datetime, timedelta
from database import engine, SessionLocal, Base
from models import Agent, Ticket, Message

os.makedirs("data", exist_ok=True)
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Only seed if the database is empty (safe to run on every container restart)
if db.query(Agent).count() > 0:
    print("Database already seeded — skipping.")
    db.close()
    exit(0)

# ── Agents ──────────────────────────────────────────────────────────────────
agents_data = [
    {"name": "Sara Chen",    "email": "sara@support.co",  "color": "#6366f1"},
    {"name": "James Okafor", "email": "james@support.co", "color": "#ec4899"},
    {"name": "Leila Ahmadi", "email": "leila@support.co", "color": "#14b8a6"},
    {"name": "Tom Brewer",   "email": "tom@support.co",   "color": "#f59e0b"},
    {"name": "Priya Sharma", "email": "priya@support.co", "color": "#8b5cf6"},
]

agents = []
for a in agents_data:
    agent = Agent(**a)
    db.add(agent)
    agents.append(agent)
db.commit()
for a in agents:
    db.refresh(a)

# ── Tickets ──────────────────────────────────────────────────────────────────
tickets_raw = [
    # ---- CRITICAL ----
    {
        "subject": "URGENT: Payment system down — all transactions failing",
        "body": "Our entire payment system is down. Hundreds of orders are failing every minute. This is a critical outage costing us thousands. We need immediate escalation!",
        "customer_name": "Alex Thompson", "customer_email": "alex@bigcorp.com",
        "status": "open", "priority": "critical", "sentiment": "angry",
        "sentiment_reason": "Extreme frustration due to business-critical payment outage",
        "assigned_to": agents[0].id,
    },
    {
        "subject": "Production database unresponsive — potential data loss",
        "body": "Our production database has been unresponsive for 30 minutes. We may be experiencing data loss. All services are down. This is an emergency.",
        "customer_name": "Maria Santos", "customer_email": "maria@techfirm.io",
        "status": "in_progress", "priority": "critical", "sentiment": "angry",
        "sentiment_reason": "Panicking due to potential data loss and full outage",
        "assigned_to": agents[1].id,
    },
    {
        "subject": "Security breach — unauthorized access detected in auth API",
        "body": "Our monitoring detected unauthorized access through the auth API. Multiple failed logins then success from unknown IPs. We need immediate investigation and incident response.",
        "customer_name": "David Kim", "customer_email": "david@secureapp.com",
        "status": "in_progress", "priority": "critical", "sentiment": "negative",
        "sentiment_reason": "Deep concern over a live security incident",
        "assigned_to": agents[2].id,
    },
    {
        "subject": "All API endpoints returning 500 — client demo in 2 hours",
        "body": "Every API endpoint returns 500 Internal Server Error. Our entire application is down. We have a demo with a major enterprise client in 2 hours. Please escalate immediately.",
        "customer_name": "Yuki Tanaka", "customer_email": "yuki@startup.jp",
        "status": "open", "priority": "critical", "sentiment": "angry",
        "sentiment_reason": "Extreme stress due to imminent high-stakes client demo",
        "assigned_to": None,
    },
    {
        "subject": "Duplicate billing charges — hundreds of customer complaints",
        "body": "We're receiving hundreds of complaints from customers charged twice. Duplicate charges started 3 hours ago. Stop this immediately and provide a refund plan.",
        "customer_name": "Rachel Moore", "customer_email": "rachel@ecommerce.co",
        "status": "open", "priority": "critical", "sentiment": "angry",
        "sentiment_reason": "Furious about financial impact on customers",
        "assigned_to": agents[3].id,
    },
    # ---- HIGH ----
    {
        "subject": "Login failing for 20% of users after yesterday's update",
        "body": "Since your update yesterday, around 20% of our users cannot log in. They see a cryptic error. We have verified credentials are correct. This needs fixing urgently.",
        "customer_name": "James Wilson", "customer_email": "james@saas.com",
        "status": "open", "priority": "high", "sentiment": "negative",
        "sentiment_reason": "Frustrated with regression introduced by update",
        "assigned_to": agents[4].id,
    },
    {
        "subject": "Webhook deliveries silently failing for 48 hours",
        "body": "Our webhooks stopped delivering to our endpoints. We get 200 responses but events never arrive. We've been silently losing order events for two days and just discovered it.",
        "customer_name": "Sarah Lin", "customer_email": "sarah@webhookco.io",
        "status": "in_progress", "priority": "high", "sentiment": "negative",
        "sentiment_reason": "Alarmed about silent data loss over two days",
        "assigned_to": agents[0].id,
    },
    {
        "subject": "Bulk export broken — 50,000 records — compliance deadline Friday",
        "body": "The bulk export returns an empty CSV for datasets over 10,000 records. We have 50,000 customer records needed for compliance reporting due Friday. This is blocking a legal obligation.",
        "customer_name": "Michael Chang", "customer_email": "michael@dataops.com",
        "status": "open", "priority": "high", "sentiment": "negative",
        "sentiment_reason": "Stressed about legal compliance deadline at risk",
        "assigned_to": None,
    },
    {
        "subject": "Enterprise plan rate limits incorrectly applied",
        "body": "Our enterprise tier is being throttled at basic-plan rate limits. Our integration breaks every 5 minutes. Per your documentation, enterprise is exempt from these limits.",
        "customer_name": "Fatima Al-Rashid", "customer_email": "fatima@enterprise.ae",
        "status": "resolved", "priority": "high", "sentiment": "neutral",
        "sentiment_reason": "Factual, professional report of a billing/config discrepancy",
        "assigned_to": agents[1].id,
    },
    {
        "subject": "SDK v2.4.1 throws NullPointerException on fetchUser — 100% repro",
        "body": "The latest SDK throws NullPointerException when calling fetchUser() with any valid user ID. I've attached the full stack trace and a minimal reproduction case. Happens every time.",
        "customer_name": "Tom Nguyen", "customer_email": "tom@devshop.vn",
        "status": "in_progress", "priority": "high", "sentiment": "neutral",
        "sentiment_reason": "Professional, matter-of-fact bug report with good reproduction steps",
        "assigned_to": agents[2].id,
    },
    # ---- MEDIUM ----
    {
        "subject": "Analytics charts not rendering in Firefox 120",
        "body": "All dashboard charts fail to render in Firefox 120. The page loads but chart areas are blank. Works fine in Chrome and Safari. About 30% of our users are on Firefox.",
        "customer_name": "Emily Rodriguez", "customer_email": "emily@agency.com",
        "status": "open", "priority": "medium", "sentiment": "neutral",
        "sentiment_reason": "Calm, detailed browser-specific bug report",
        "assigned_to": agents[3].id,
    },
    {
        "subject": "SSO/SAML integration with Okta — enterprise evaluation",
        "body": "We're evaluating your platform for a 500-person company. SSO with Okta is a hard requirement. Is it on your roadmap? What's the timeline? Happy to discuss enterprise pricing.",
        "customer_name": "Chris Park", "customer_email": "chris@bigenterprise.com",
        "status": "open", "priority": "medium", "sentiment": "positive",
        "sentiment_reason": "Enthusiastic prospect exploring enterprise partnership",
        "assigned_to": agents[4].id,
    },
    {
        "subject": "Cursor pagination returning duplicate records at page boundaries",
        "body": "When paginating large result sets, records at page boundaries appear on both current and next page. Using cursor-based pagination with limit=25. Reproducible when records are updated mid-pagination.",
        "customer_name": "Nina Petrov", "customer_email": "nina@backend.ru",
        "status": "resolved", "priority": "medium", "sentiment": "neutral",
        "sentiment_reason": "Technical, well-researched bug report",
        "assigned_to": agents[0].id,
    },
    {
        "subject": "Transactional emails landing in spam — SPF and DKIM set up",
        "body": "Users report password reset and welcome emails go to spam. We've configured SPF and DKIM records correctly. Can you check the email reputation of your sending infrastructure?",
        "customer_name": "Lucas Meyer", "customer_email": "lucas@eu-startup.de",
        "status": "in_progress", "priority": "medium", "sentiment": "neutral",
        "sentiment_reason": "Constructive, technical report about email deliverability",
        "assigned_to": agents[1].id,
    },
    {
        "subject": "Feature request: bulk ticket actions in admin panel",
        "body": "It would save hours weekly if we could select multiple tickets and bulk-update status or assignee. Currently we do each one by one. Clear use case with large ticket volume.",
        "customer_name": "Priya Nair", "customer_email": "priya@customersuccess.in",
        "status": "closed", "priority": "medium", "sentiment": "positive",
        "sentiment_reason": "Enthusiastic feature request with clear ROI justification",
        "assigned_to": agents[2].id,
    },
    # ---- LOW ----
    {
        "subject": "Typo in API documentation for /users endpoint",
        "body": "On the docs page for the /users endpoint, 'recieve' should be 'receive'. Small thing but wanted to flag it for accuracy.",
        "customer_name": "Oliver White", "customer_email": "oliver@docs.uk",
        "status": "resolved", "priority": "low", "sentiment": "positive",
        "sentiment_reason": "Friendly, helpful community contribution",
        "assigned_to": agents[3].id,
    },
    {
        "subject": "How do I update my account email address?",
        "body": "I recently changed my work email. How do I update it in your system without losing access to my account? Is there a self-service option or do I need to contact support?",
        "customer_name": "Anna Kowalski", "customer_email": "anna@newcompany.pl",
        "status": "resolved", "priority": "low", "sentiment": "neutral",
        "sentiment_reason": "Simple, polite informational request",
        "assigned_to": agents[4].id,
    },
    {
        "subject": "Request invoice for March subscription — $299",
        "body": "Could you send the invoice for our March subscription? I need it for quarterly accounting. The amount was $299. Thank you!",
        "customer_name": "Ravi Gupta", "customer_email": "ravi@accountant.in",
        "status": "closed", "priority": "low", "sentiment": "positive",
        "sentiment_reason": "Polite, straightforward administrative request",
        "assigned_to": agents[0].id,
    },
    {
        "subject": "Dark mode for the dashboard would be great",
        "body": "My team works late and the bright white dashboard is tough on the eyes. A dark mode toggle would be fantastic. I'm sure many power users would appreciate it!",
        "customer_name": "Mei Zhang", "customer_email": "mei@nightowl.cn",
        "status": "open", "priority": "low", "sentiment": "positive",
        "sentiment_reason": "Enthusiastic, constructive UX improvement request",
        "assigned_to": None,
    },
    {
        "subject": "How do I export my data to CSV?",
        "body": "I've looked through the docs but can't find how to export data to CSV. I need to share reports with my manager who prefers spreadsheets. Is this feature available?",
        "customer_name": "Ben Carter", "customer_email": "ben@reports.au",
        "status": "closed", "priority": "low", "sentiment": "neutral",
        "sentiment_reason": "Simple how-to question, friendly and patient tone",
        "assigned_to": agents[1].id,
    },
]

now = datetime.utcnow()
ticket_objs = []
for i, t in enumerate(tickets_raw):
    created = now - timedelta(hours=i * 4, minutes=i * 11)
    ticket = Ticket(**t, created_at=created, updated_at=created)
    db.add(ticket)
    ticket_objs.append(ticket)
db.commit()
for t in ticket_objs:
    db.refresh(t)

# ── Seed messages ─────────────────────────────────────────────────────────────
seed_messages = [
    # Ticket 0 — critical payment outage
    (ticket_objs[0].id, "customer",     "This is absolutely unacceptable! Every payment is failing. Fix this NOW!"),
    (ticket_objs[0].id, "Sara Chen",    "Hi Alex, I've escalated this to our infrastructure team immediately. Can you share your account ID and the exact error codes you're seeing?"),

    # Ticket 1 — database outage
    (ticket_objs[1].id, "customer",     "Database down 30 mins. Potential data loss. We need help RIGHT NOW."),
    (ticket_objs[1].id, "James Okafor", "I'm on this right now. What's your cluster ID and region?"),
    (ticket_objs[1].id, "customer",     "Cluster: prod-cluster-7, Region: us-east-1. Please hurry!"),

    # Ticket 2 — security breach
    (ticket_objs[2].id, "customer",     "Unauthorized access detected. Need incident response team engaged immediately."),
    (ticket_objs[2].id, "Leila Ahmadi", "Security team is now engaged. Please rotate your API keys immediately while we investigate. I'll keep you updated every 30 minutes."),

    # Ticket 5 — login regression
    (ticket_objs[5].id, "customer",     "20% of users locked out since your update. Here are affected user IDs: u123, u456, u789..."),
    (ticket_objs[5].id, "Priya Sharma", "Thank you for the user IDs. I'm reproducing this now in our staging environment. Will update you within the hour."),

    # Ticket 6 — webhooks
    (ticket_objs[6].id, "customer",     "Webhooks silently failing 48 hours. Just discovered it now. Lost critical order events."),
    (ticket_objs[6].id, "Sara Chen",    "This is a serious issue. Can you share your webhook endpoint URL and the event types you're subscribed to? I'll pull the server logs now."),
    (ticket_objs[6].id, "customer",     "Endpoint: https://api.myapp.com/webhooks, Events: order.created, order.updated"),

    # Ticket 8 — rate limits (resolved)
    (ticket_objs[8].id, "customer",     "Enterprise plan getting throttled at basic limits. This breaks our integration every 5 minutes."),
    (ticket_objs[8].id, "James Okafor", "I've confirmed this was a misconfiguration on our end. Your account has been correctly provisioned to enterprise rate limits. The change is live now."),
    (ticket_objs[8].id, "customer",     "Confirmed, throttling stopped. Thank you for the quick fix!"),

    # Ticket 12 — pagination (resolved)
    (ticket_objs[12].id, "customer",    "Seeing duplicate records at page boundaries with cursor pagination. limit=25."),
    (ticket_objs[12].id, "Sara Chen",   "This is a known edge case when records are modified during pagination. Fixed in v2.4.2 — please update your SDK version."),
    (ticket_objs[12].id, "customer",    "Updated to v2.4.2. Confirmed fixed! Great turnaround, thank you."),

    # Ticket 15 — typo (resolved)
    (ticket_objs[15].id, "customer",    "Found a typo on /users docs: 'recieve' should be 'receive'."),
    (ticket_objs[15].id, "Tom Brewer",  "Great catch! Fixed and deployed. Thanks for helping keep our docs accurate!"),

    # Ticket 18 — dark mode
    (ticket_objs[18].id, "customer",    "Dark mode would really help my team. Hope you'll consider it!"),
    (ticket_objs[18].id, "Leila Ahmadi","Thanks for the suggestion! I've added this to our product feedback board. We'll notify you if it moves to the roadmap."),
]

for ticket_id, author, body in seed_messages:
    db.add(Message(ticket_id=ticket_id, author=author, body=body))
db.commit()
db.close()

print(f"Seeded: {len(agents_data)} agents, {len(tickets_raw)} tickets, {len(seed_messages)} messages")
