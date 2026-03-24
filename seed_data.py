"""Seed the database with TechCorp Solutions FAQ data."""
from database import SessionLocal, init_db
from knowledge import create_entry, count_entries

SEED_DATA = [
    {
        "title": "Pricing Plans Overview",
        "category": "pricing",
        "content": (
            "TechCorp Solutions offers three pricing tiers: Starter ($29/month), Professional ($79/month), "
            "and Enterprise (custom pricing). The Starter plan includes up to 5 users, 10GB storage, and "
            "email support. The Professional plan supports up to 25 users, 100GB storage, priority support, "
            "and API access. Enterprise plans include unlimited users, dedicated storage, SLA guarantees, "
            "a dedicated account manager, and custom integrations."
        ),
    },
    {
        "title": "Free Trial Information",
        "category": "pricing",
        "content": (
            "TechCorp Solutions offers a 14-day free trial on all plans with no credit card required. "
            "During the trial you get full access to all Professional plan features. After the trial ends, "
            "you can choose a paid plan or your account will revert to a limited free tier with 1 user "
            "and 1GB storage. Trial accounts cannot be extended, but you can export all your data at any time."
        ),
    },
    {
        "title": "Annual Billing Discounts",
        "category": "pricing",
        "content": (
            "Customers who choose annual billing receive a 20% discount compared to monthly billing. "
            "The Starter plan is $279/year (saves $69), Professional is $759/year (saves $189). "
            "Annual plans are billed upfront and are non-refundable after 30 days. "
            "You can upgrade your annual plan at any time and we will prorate the difference."
        ),
    },
    {
        "title": "Refund Policy",
        "category": "billing",
        "content": (
            "TechCorp Solutions offers a 30-day money-back guarantee on all paid plans. "
            "To request a refund, contact billing@techcorp.io with your account email and reason. "
            "Refunds are processed within 5–7 business days to your original payment method. "
            "Annual plan refunds are prorated after 30 days. Refunds are not available for add-ons "
            "or one-time professional services fees."
        ),
    },
    {
        "title": "Payment Methods Accepted",
        "category": "billing",
        "content": (
            "We accept Visa, Mastercard, American Express, and PayPal for monthly subscriptions. "
            "Annual enterprise contracts can also be paid by bank transfer or ACH. "
            "All payments are processed securely via Stripe. We do not store card details on our servers. "
            "Invoices are emailed automatically and available in your billing dashboard."
        ),
    },
    {
        "title": "Support Hours and Channels",
        "category": "support",
        "content": (
            "TechCorp Solutions support is available Monday–Friday, 9 AM–6 PM EST. "
            "Starter plan customers receive email support with a 48-hour response SLA. "
            "Professional customers get email + live chat with a 4-hour response SLA. "
            "Enterprise customers have 24/7 phone, email, and dedicated Slack channel access. "
            "Our help center at help.techcorp.io is available around the clock with 500+ articles."
        ),
    },
    {
        "title": "Onboarding Process",
        "category": "onboarding",
        "content": (
            "After signing up, you will receive a welcome email with a link to our onboarding wizard. "
            "The wizard guides you through: (1) setting up your workspace, (2) inviting team members, "
            "(3) connecting your first integration, and (4) importing existing data. "
            "Professional and Enterprise customers are assigned an onboarding specialist for a live 45-minute "
            "kickoff call. Average time to first value is under 2 hours."
        ),
    },
    {
        "title": "Data Import and Migration",
        "category": "onboarding",
        "content": (
            "TechCorp Solutions supports importing data from CSV, Excel (.xlsx), and JSON formats. "
            "We also offer native migration tools for Salesforce, HubSpot, Zendesk, and Intercom. "
            "Enterprise customers receive assisted migration services at no extra cost. "
            "Data imports are processed asynchronously; you will receive an email when the import completes. "
            "Maximum file size for imports is 500MB per file."
        ),
    },
    {
        "title": "Core Product Features",
        "category": "product",
        "content": (
            "TechCorp Solutions is a unified customer operations platform. Core features include: "
            "CRM with deal pipeline management, helpdesk ticketing system, live chat widget, "
            "email marketing campaigns, analytics dashboard, workflow automation, and a knowledge base builder. "
            "All features are accessible from a single dashboard with role-based access control. "
            "Mobile apps for iOS and Android are available on all paid plans."
        ),
    },
    {
        "title": "Workflow Automation",
        "category": "product",
        "content": (
            "The workflow automation engine lets you build no-code automations using a visual drag-and-drop editor. "
            "Triggers include: new contact, ticket status change, deal stage move, form submission, or a scheduled time. "
            "Actions include: send email, update record, create task, notify team, call webhook, or add to campaign. "
            "Professional plans include up to 50 active workflows. Enterprise plans have unlimited workflows and "
            "advanced conditional branching."
        ),
    },
    {
        "title": "Analytics and Reporting",
        "category": "product",
        "content": (
            "TechCorp Solutions includes a built-in analytics dashboard covering: ticket resolution times, "
            "agent performance, deal conversion rates, email campaign metrics, and customer satisfaction scores. "
            "Reports can be filtered by date range, team, or customer segment. "
            "Export reports as PDF or CSV. Professional plans include scheduled report emails. "
            "Enterprise plans unlock custom report builder and data warehouse sync (BigQuery, Snowflake)."
        ),
    },
    {
        "title": "Integrations Available",
        "category": "integrations",
        "content": (
            "TechCorp Solutions integrates with 100+ tools including: Slack, Microsoft Teams, Google Workspace, "
            "Zoom, Jira, GitHub, Stripe, Shopify, Zapier, and Webhooks. "
            "All integrations are available on Professional and Enterprise plans. "
            "Starter plan users can connect up to 3 integrations. "
            "API integrations require a generated API key from Settings > Integrations > API."
        ),
    },
    {
        "title": "API Access and Rate Limits",
        "category": "integrations",
        "content": (
            "The TechCorp REST API follows OpenAPI 3.0 specification. Documentation is at api.techcorp.io/docs. "
            "Professional plan API rate limits: 1,000 requests/hour. Enterprise: 10,000 requests/hour. "
            "Authentication uses Bearer tokens. API keys are generated per-user in Settings > API. "
            "Webhooks support real-time event delivery for 30+ event types. "
            "SDK libraries are available for Python, Node.js, Ruby, and PHP."
        ),
    },
    {
        "title": "Security and Compliance",
        "category": "security",
        "content": (
            "TechCorp Solutions is SOC 2 Type II certified and GDPR compliant. "
            "All data is encrypted at rest (AES-256) and in transit (TLS 1.3). "
            "We offer SSO via SAML 2.0 and OAuth 2.0 (Google, Microsoft, Okta). "
            "Two-factor authentication (2FA) is available and enforced on Enterprise plans. "
            "Data residency options (US, EU) are available for Enterprise customers. "
            "Penetration testing is conducted quarterly by a third-party security firm."
        ),
    },
    {
        "title": "Data Backup and Recovery",
        "category": "security",
        "content": (
            "Customer data is backed up automatically every 24 hours with 30-day retention. "
            "Enterprise plans include point-in-time recovery with 90-day retention. "
            "You can export your full data at any time from Settings > Data Export in JSON or CSV format. "
            "Our infrastructure runs on AWS with 99.9% uptime SLA for Professional and 99.99% for Enterprise. "
            "Status page is available at status.techcorp.io."
        ),
    },
    {
        "title": "Team and User Management",
        "category": "product",
        "content": (
            "Admins can invite team members by email from Settings > Team. "
            "Roles available: Admin, Manager, Agent, and Read-Only. "
            "Permissions are granular — you can restrict access per module (CRM, helpdesk, analytics). "
            "Starter plan: up to 5 users. Professional: up to 25. Enterprise: unlimited. "
            "Deactivated users do not count toward the seat limit and their data is preserved."
        ),
    },
    {
        "title": "Cancellation Policy",
        "category": "billing",
        "content": (
            "You can cancel your subscription at any time from Settings > Billing > Cancel Subscription. "
            "Monthly plans: cancel before next billing date to avoid charges; access continues until period end. "
            "Annual plans: no refund after 30 days, but you retain access until the subscription year ends. "
            "After cancellation, your data is retained for 90 days before permanent deletion. "
            "You can reactivate within 90 days and all data will be restored."
        ),
    },
    {
        "title": "White Label and Reseller Program",
        "category": "pricing",
        "content": (
            "TechCorp Solutions offers a white-label program for agencies and resellers. "
            "White-label includes: custom domain, custom logo/branding, and removal of TechCorp branding. "
            "Resellers receive 20–30% recurring commission depending on volume. "
            "Minimum commitment: 10 active client accounts. "
            "Contact partners@techcorp.io for the partner agreement and onboarding kit."
        ),
    },
    {
        "title": "Mobile App Features",
        "category": "product",
        "content": (
            "The TechCorp mobile app is available on iOS (13+) and Android (8+). "
            "Features include: view and respond to tickets, manage CRM contacts and deals, "
            "send and receive live chats, view dashboard metrics, and receive push notifications. "
            "The mobile app syncs in real-time with the web platform. "
            "Offline mode supports read access to recent records. Available on all paid plans."
        ),
    },
    {
        "title": "Customer Success and Training",
        "category": "support",
        "content": (
            "Professional and Enterprise customers have access to TechCorp Academy — "
            "a library of 80+ video tutorials, live weekly webinars, and certification courses. "
            "Enterprise customers receive a dedicated Customer Success Manager who conducts quarterly "
            "business reviews and proactively monitors account health. "
            "Custom training sessions can be booked for Enterprise teams. "
            "Community forum is available at community.techcorp.io for all users."
        ),
    },
    {
        "title": "Uptime SLA and Maintenance",
        "category": "security",
        "content": (
            "TechCorp Solutions guarantees 99.9% monthly uptime for Professional plans and 99.99% for Enterprise. "
            "Scheduled maintenance windows are Sundays 2–4 AM EST and communicated 72 hours in advance. "
            "SLA credits apply if uptime falls below guaranteed levels: 10% credit per affected day. "
            "Incident history and live status available at status.techcorp.io. "
            "Emergency patches may be deployed outside maintenance windows with minimal notice."
        ),
    },
]


def seed():
    init_db()
    db = SessionLocal()
    try:
        if count_entries(db) > 0:
            print("Database already seeded. Skipping.")
            return
        for item in SEED_DATA:
            create_entry(db, title=item["title"], content=item["content"], category=item["category"])
        print(f"Seeded {len(SEED_DATA)} knowledge base entries.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
