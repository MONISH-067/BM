# Black Market — Website Plan (v1)

> Brand name: **Black Market** · Registered / payment / Google sign-in name: **B M S**
> Prepared: 11 Dec 2026 · Status: **Plan only — nothing built yet**

---

## 1. What we are building (one paragraph)

A website where college students (starting with SIMATS) sign in with Google, verify with an email OTP, add money to a wallet by UPI, and buy services (starting with **Practice Programs**). Each order is assigned by an admin to a worker, who chats with the student, delivers the work, and gets paid an amount the admin sets. Two admins control everything: services and prices, wallet top-up approval, orders, refunds, income and workers. It runs 24/7 on a free Oracle Cloud server, uses only free and open-source software, and is built to handle 5,000+ users without changes.

---

## 2. Decisions so far

| Topic | Decision |
|---|---|
| Model | Done-for-you work; first customers are SIMATS students |
| Team | 2 admins (full access) + a few workers |
| Services | Admin adds, edits and removes services and prices from the dashboard. Launch service: Practice Program |
| Payments | Manual UPI first (student pays to QR, submits UTR, admin approves). Add Razorpay/Cashfree later |
| Wallet | Closed wallet: money can only buy our services. Refund to bank only on request + admin approval |
| Failed / cancelled payments | Money goes back to the wallet automatically |
| Rush orders | Admin quotes the price |
| Worker pay | Admin assigns the order and sets the worker's pay per order |
| Revisions | 1 free revision; each extra revision costs 10% of the order price |
| Late work | Refund to wallet after admin approval |
| Ratings | Customer rates every completed order |
| Student portal passwords | Stored encrypted; kept until an admin deletes them |
| Alerts | Email + on-site bell + Telegram (WhatsApp skipped: it is paid) |
| Server | Oracle Cloud Always Free (you have a card for sign-up) |
| Domain | Free subdomain for now (e.g. `blackmarket.duckdns.org`) |
| Look | Minimal and elegant |
| Upkeep | Auto backup after every payment and completed work; auto-restart on crash + email to admins; admins do updates with AI coding tools; full admin guide booklet |

---

## 3. Users and roles

| Role | Can do |
|---|---|
| **Visitor** (not signed in) | See services and prices, terms, privacy, cookie settings; sign up / sign in |
| **Customer** | Wallet, top-up, place orders, upload files, chat on own orders, download delivered work, ask for revisions, rate, request refunds, support tickets, feedback |
| **Worker** | See only orders assigned to them, chat with that customer, view decrypted portal login for their own assigned order only, upload delivered work, see own earnings |
| **Admin** (2) | Everything: services, prices, orders, assignment, worker pay, top-up approvals, refunds, income reports, users, workers, settings, backups, audit log |

Rule: every permission check happens on the server, never only in the page.

---

## 4. Pages

### Public
- **Home**: services and prices, and a "How it works" section only if you want it later. Top right: **Sign in / Sign up**. Menu: Settings, Profile, Purchase history, Orders, Support, Feedback (items that need sign-in ask you to sign in first)
- **Terms & Conditions**, **Privacy Policy**, **Refund Policy**, **Cookie Policy** + cookie consent banner with "manage cookies"
- **Contact / Support**

### Customer (signed in)
- **Dashboard**: wallet balance, active orders, notifications
- **Wallet**: balance, "Add money" (UPI QR + UTR form + optional screenshot), full transaction history, refund-to-bank request
- **New order**: pick service → the form changes by service (see §6) → price preview → pay from wallet
- **Orders**: list + order page (status timeline, chat, files, delivered work, revision request, rating)
- **Purchase history**: invoices as downloadable PDFs. Each shows: **B M S** name + invoice number, date, customer name + reg no, course code + name (billing), **course slot**, service, price, discount, and amount paid from the wallet
- **Profile**: name, **reg no (required)**, phone, Telegram link
- **Settings**: **language preference**, email/Telegram alert choices, active sessions (sign out other devices), delete account. If the wallet has a balance, deleting **automatically creates a refund request**. The account is deleted after the admin completes the refund
- **Support**: three ways to reach us: **support tickets on the site**, a **Telegram support chat**, and a **support email address**. All are answered 9 am – 9 pm
- **Feedback**: general feedback form

### Worker
- **My orders**: assigned orders, deadlines, chat, upload delivery
- **My earnings**: per order and monthly totals, paid / unpaid

### Admin
- **Overview**: today's income, pending top-ups, unassigned orders, late orders, open tickets
- **Top-up approvals**: UTR, amount, screenshot → Approve / Reject (with reason). Duplicate UTR is blocked automatically
- **Orders**: filter by status, deadline and worker; assign worker; set worker pay; quote rush price; approve late refunds; cancel
- **Services & pricing**: add, edit, hide or remove services; edit price tiers; edit the order form fields for each service
- **Refund requests**: approve → admin sends money by UPI → marks paid with reference number
- **Workers**: **invite by email** (the worker signs in with Google from the invite link and gets the worker role), remove, earnings, mark payouts done. The admin decides when and how each worker is paid; the site records each payout with date, amount, method and reference
- **New account approvals**: approve / reject sign-ups (shows name, email, reg no)
- **Users**: search, view wallet ledger, suspend
- **Income reports**: daily, monthly, by service; worker payouts; profit; CSV export
- **Offers**: referral bonus amount, coupon codes, first-order discount (see §6.1b)
- **Support tickets**, **Ratings & feedback**
- **Settings**: UPI ID/QR, revision fee %, tier defaults, alert settings
- **Audit log**: every admin action recorded (who, what, when)
- **System**: last backup time, "Back up now", server health

---

## 5. Sign-up and sign-in

1. **Continue with Google** (free Google sign-in). **Anyone with a Google account can sign up, but every new customer account waits for admin approval** before it can top up or order. The user sees "Your account is being reviewed", and the admins get a bell + Telegram alert.
2. On first sign-up, and on any new device, a **6-digit email OTP** is sent. It is valid for 10 minutes, allows 5 attempts, then a 15-minute lock.
3. **Admins and workers must also use an authenticator app** (TOTP 2FA, free: Google Authenticator / Aegis).
4. Sessions: secure cookies, auto sign-out after 30 days, or after 2 hours idle for admins. "Sign out all devices" button.
5. No passwords for our own site are stored at all, because sign-in is through Google.

---

## 6. Orders

### 6.1 Practice Program order form
- Course code and topic
- Course code and name **for billing** (printed on the invoice)
- Platform login: username + password (encrypted, see §10)
- Total questions in the course
- Questions to complete now, and questions to complete later (optional)
- Deadline. If "later" questions exist, a **second, later deadline** is required, so that the student's own split can't clash with the first deadline
- Notes for the worker
- Optional attachments

**Next services (database built ready for them):** Assignments (question PDF + deadline) and Presentations/PPT (topic, slide count, template/notes + deadline). Each gets its own form fields, set by the admin. Capstone projects can be added later the same way.

### 6.1b Offers (all set by the admin)
- **Referral bonus**: each customer gets a referral link. When a friend signs up and completes a first paid order, both get wallet credit (amount set by admin). Limits: one bonus per new account, no self-referral (same Google account / device / UPI checked).
- **Coupon codes**: % or ₹ off, minimum order, expiry date, usage limit, limit per customer, specific services only.
- **First-order discount**: automatic % or ₹ off a customer's first paid order.
- Only one discount per order (the biggest wins). Discounts are recorded in the ledger so income reports stay correct.

### 6.2 Practice Program pricing (admin can change all numbers)

Based on the share of the course's questions ordered:

| Share of questions ordered | Price |
|---|---|
| Exactly 1 question (single-question order) | ₹1 |
| more than 1 question, up to 10% (minimum bulk order) | ₹15 |
| more than 10%, up to 25% | ₹39 |
| more than 25%, up to 50% | ₹69 |
| more than 50%, up to 100% | ₹99 |

- Tier edges round **down** to the cheaper tier (exactly 25% → ₹39, exactly 50% → ₹69).
- The ₹1 option is for **one question only**. Any order of 2+ questions is a bulk order and starts at the 10% tier. Students *may* place several single-question orders. Portals have 150+ questions, so this always costs at least as much per question as the tiers.
- Normal delivery for Practice Programs is **24 hours**. A shorter deadline is a rush order (admin quote).

The site shows all tiers side by side ("cup size" style) so the full course looks like the best deal.

### 6.3 Rush orders
If the deadline is shorter than the service's normal time (admin sets this per service, e.g. 48 hours), the order becomes **"Awaiting quote"**. The admin enters the extra price, the student accepts or declines, then pays from the wallet.

### 6.4 Order statuses
`Draft → Awaiting quote (rush only) → Paid → Assigned → In progress → Delivered → Revision requested → Delivered → Completed`
Side exits: `Cancelled` (refund to wallet), `Late – refund requested` → `Refunded to wallet` (admin approval).

- **Cancelling**: the customer can cancel with a **full refund to wallet until the worker presses "Start work"**. After that, only an admin can cancel, with a refund the admin decides.
- **Anonymous both ways**: the worker sees only an order number, never the customer's name or reg no. The customer sees "Expert #3", never the worker's name. *(The worker still sees the portal login for practice orders, which may reveal who the student is.)*

- Money is taken from the wallet when the order is **Paid**, and held until **Completed**.
- **Completing an order**: on delivery the student is emailed and can press **Mark completed** or **Request revision**. If the student doesn't respond, the worker and admin review the work and the **admin approves completion**. Every completion emails the student, worker and admins. **The admin is always the final authority on payment** (worker pay and any refund).
- Revision 1 is free. Revision 2+ charges 10% of the order price from the wallet before the worker sees it.
- **Revision window**: the student can request revisions **any time until the order is marked completed**. Once completed, revision is closed. Only the **worker or an admin can reopen** a revision window for that order. A revision may only fix the original order's scope, not add new questions.
- **Worker can't finish on time (assumed)**: the worker can (a) ask the admin to reassign, or (b) ask the student for more time in chat; the student accepts or declines. The admin is also alerted automatically 6 hours before any deadline that isn't delivered yet.
- **Changes after paying (assumed)**: the student can **extend** the deadline at any time, but never shorten it, since that would make it a rush order. Other changes go through chat. If a change affects the price, the admin approves it and the difference is charged to or refunded from the wallet.
- **Worker quality (assumed, admins only)**: average rating, on-time delivery %, and revisions per order for each worker.
- Rating (1–5 stars + comment) is asked for on completion.

### 6.5 Chat
- One chat for each order, between the customer and the assigned worker. Admins can read every chat.
- Live updates, file attachments (PDF, images, docs, zip; max 20 MB each), read receipts.
- Chat is kept with the order and isn't deletable by users, for disputes.

---

## 7. Wallet and money rules

- The wallet is a **ledger**: every change is a row (top-up, purchase, refund, revision fee, bank refund). The balance is always the sum of the rows, and rows are never edited or deleted. This stops balance bugs and tampering.
- **Top-up (manual UPI)**: student enters amount → sees the UPI QR for that amount → pays → enters the 12-digit UTR (+ optional screenshot) → status **Pending** → admin checks the bank app → **Approve** (money added) or **Reject**. Each UTR can be used only once.
- Minimum top-up ₹1. No maximum balance. *(Note: if a payment gateway is added later, some gateways set their own limits.)*
- **Refund to bank**: student requests an amount + UPI ID → admin approves → admin sends the money manually → enters the reference number → ledger updated.
- **Later**: Razorpay/Cashfree plugs into the same ledger. Top-ups become automatic and the manual flow stays as a backup.
- Money can't be transferred between users or withdrawn except through admin-approved refunds. In RBI's rules this makes it a closed-system wallet, which needs no RBI licence.

---

## 8. Technology (all free and open source)

| Part | Tool | Why |
|---|---|---|
| Language / framework | **Python + Django 5** | Built-in security, admin tools and database handling; very well known to AI coding tools, so vibe-coding fixes are easy |
| Page interactivity | **HTMX + Alpine.js** | Smooth pages without a separate frontend app, so there's less to break |
| Styling | **Tailwind CSS** | Minimal, elegant look; light + dark mode. **Website first**: it adapts to phone screens automatically. An installable app comes later if the business succeeds |
| Languages | **Django translations** | **Launch language: English only.** The Settings language picker is built in, so each user can pick a language once more are added; all text is kept in translation files so new languages can be added without code changes |
| Database | **PostgreSQL 16** | Handles millions of rows; 5,000 users is a tiny load |
| Google sign-in + OTP | **django-allauth** | Google login, email OTP, TOTP 2FA in one package |
| Live chat + notifications | **Django Channels + Redis** | Real-time chat and bell icon |
| Background jobs | **Celery + Redis** | Emails, Telegram alerts, backups, auto-complete timers |
| Telegram alerts | **Telegram Bot API** (free) | User links their Telegram once from Settings |
| Email | **Gmail SMTP** (free, 500/day) at start → Brevo free (300/day) as backup | Enough for 100s of users |
| Web server + HTTPS | **Caddy** | Free automatic HTTPS (Let's Encrypt), auto-renewing |
| Packaging | **Docker Compose** | Whole site starts with one command; same on any server |
| Crash recovery | Docker `restart: always` + **Uptime Kuma** | Auto restart + email to admins if the site goes down |
| Firewall / attack blocking | **UFW + Fail2ban + Django rate limits** | Blocks brute force and spam |
| Backups | **pg_dump + restic** → Oracle Object Storage (free) + Google Drive copy | Encrypted, off-server |
| Invoices | **WeasyPrint** | PDF invoices |
| Code storage | **GitHub private repo** (free) | History of every change; easy rollback |

---

## 9. Hosting and domain

- **Server**: Oracle Cloud Always Free, ARM VM, **2 cores / 12 GB RAM** (Oracle reduced this from 4/24 in late 2026) + 200 GB disk. Region: **Mumbai or Hyderabad**, for speed in India.
- Oracle can reclaim idle free VMs. Our site is always lightly busy (backups, health checks), which keeps it active. Check this in the guide each month.
- **Free address**: **DuckDNS** (`blackmarket.duckdns.org` or similar, if free). It points to the Oracle server, and Caddy gives it HTTPS automatically.
- **Google sign-in note**: Google needs a home page, privacy policy and an "authorized domain" for the sign-in screen. Test this with DuckDNS on day 1. If Google rejects the free subdomain, the fix is a ₹500–900/yr `.in` domain. This is the one possible unavoidable cost.
- Up to 100 test users can use Google sign-in before Google's app review, which is enough for the 50-user launch.

---

## 10. Security checklist ("like a big store site")

**Accounts**
- Google sign-in + email OTP; TOTP 2FA required for admins and workers
- Rate limits on login, OTP, top-up, chat and file upload
- Lock after repeated failures; alert email on new-device sign-in

**Student portal passwords** (the biggest risk on the site)
- Encrypted with a key stored **outside the database**, so a leaked database alone is useless
- Visible only to the assigned worker and admins, behind a "Reveal" button that is logged every time
- Hidden after the order is completed; deleted when an admin deletes it. Admin gets a monthly reminder of passwords older than 30 days
- Students must tick a consent box ("I'm sharing my own login and accept the risk")

**Web**
- HTTPS everywhere (HSTS), secure + HttpOnly + SameSite cookies
- Django protections: CSRF, XSS escaping, SQL-injection-safe queries, clickjacking headers
- Content-Security-Policy, Referrer-Policy and Permissions-Policy headers
- File uploads: type + size checks, renamed, stored outside the public folder, downloaded only through permission checks
- Every admin action is audit-logged

**Server**
- SSH keys only (no password login), firewall opens only ports 80/443/SSH, Fail2ban
- Automatic OS security patches (unattended-upgrades): this is safe to leave on
- Secrets in a `.env` file that is never put in GitHub

**Legal pages**
- Terms, Privacy Policy (India's DPDP Act 2023: what we collect, why, how to delete), Refund Policy, Cookie Policy + consent banner. Only essential cookies are used, so there's no tracking.

---

## 11. Notifications

| Event | Customer | Worker | Admins |
|---|---|---|---|
| Top-up submitted | — | — | Bell + Telegram |
| Top-up approved / rejected | Bell + email + Telegram | — | — |
| Order paid | Bell + email | — | Bell + Telegram |
| Order assigned | Bell | Bell + Telegram + email | — |
| Rush quote ready | Bell + email + Telegram | — | — |
| New chat message | Bell + Telegram | Bell + Telegram | — |
| Work delivered | Bell + email + Telegram | — | Bell |
| Deadline in 6 h, not delivered | — | Telegram | Telegram |
| Order late | Bell | Telegram | Bell + Telegram |
| Refund request | — | — | Bell + Telegram |
| Site down / crash / backup failed | — | — | **Email + Telegram** |

---

## 12. Backups and staying up

- **Automatic backup** of the database + uploaded files **after every approved payment and every completed order** (batched: at most one every 10 minutes) + one full backup every night.
- Backups are encrypted and stored **off the server** (Oracle Object Storage + Google Drive), keeping 30 daily + 12 monthly copies.
- **Test restore every month**, a step listed in the guide.
- **Crash**: Docker restarts the site automatically. Uptime Kuma checks every minute and emails + Telegrams the admins if it stays down.
- **Disk/memory alerts** at 80% use.

---

## 13. Capacity

- 5,000 users and ~50,000 orders/year is about 100 MB of database. PostgreSQL on this server handles 50× that.
- Main growth is **uploaded files**. Files, chats and delivered work are **kept until an admin deletes them**. 200 GB of disk is enough for years. The admin dashboard shows disk use and has a bulk "delete files older than…" tool.
- If you ever outgrow the free server, the same Docker setup moves to any paid server in under an hour.

---

## 14. Build phases (when you say "start")

| Phase | What | Result |
|---|---|---|
| 0 | Oracle account, server, DuckDNS, GitHub repo, Google sign-in setup | Empty site live on HTTPS |
| 1 | Sign-in (Google + OTP + 2FA), roles, profile, settings, legal pages, cookie banner | Users can sign up safely |
| 2 | Services & pricing admin, home page | Public can see services |
| 3 | Wallet ledger, manual UPI top-up, admin approval | Money in |
| 4 | Orders, forms per service, pricing tiers, rush quotes, assignment, worker pay | Orders flow |
| 5 | Chat, file uploads, delivery, revisions, ratings, refunds | Full order life cycle |
| 6 | Notifications (bell, email, Telegram) | Everyone kept informed |
| 7 | Admin reports, audit log, invoices, offers (referrals, coupons, first-order discount) | Business view + growth tools |
| 8 | Backups, crash alerts, security hardening, load test with 5,000 fake users | Launch-ready |
| 9 | Admin guide booklet + soft launch with ~20 friends | Go live |

---

## 15. Admin guide booklet (delivered with the site)

1. How the site works (one diagram)
2. Daily admin routine: approve top-ups, assign orders, check deadlines
3. Adding or editing services and prices
4. Handling refunds, late orders and disputes
5. Adding and removing workers; paying workers
6. **Restore a backup** (step by step, with screenshots)
7. **Restart the site** / what to do when you get a "site down" alert
8. Updating the site safely: change → test copy → GitHub → deploy → roll back if broken
9. How to use AI coding tools on this codebase (prompts that work, files never to touch)
10. Monthly checklist: test restore, delete old passwords, check disk, check Oracle account
11. Moving to a paid domain or server later
12. Adding Razorpay/Cashfree later
13. Emergency contacts and passwords list (stored offline, not in the repo)

---

## 16. Costs

| Item | Cost |
|---|---|
| Server, database, software, HTTPS, email, Telegram, backups | **₹0** |
| Domain | ₹0 now (DuckDNS); ₹500–900/yr if Google rejects the free subdomain, or later by choice |
| Payment gateway (later) | ~2% per payment, no setup fee |

---

## 17. Open questions — please answer before building

*Resolved so far: pricing tiers and edges, ₹1 single questions, neutral name (B M S), 24 h normal delivery, completion flow, wallet limits, worker payouts.*

*Also resolved: cancellation, offers, anonymity, next services (Assignments, PPT), reg no required, data kept until admin deletes, refund on account deletion, 9 am–9 pm hours.*

1. **Normal delivery time** for services other than Practice Programs (set when each is added).

---

## 18. Risks to know about

- **College rules**: done-for-you submitted work breaks most colleges' academic integrity rules, SIMATS' included. Customers and the team, all SIMATS students, could face disciplinary action if found. The Terms should say students use the work at their own responsibility, but that doesn't remove the risk.
- **Storing other people's portal passwords**: using another person's login may break the portal's own terms. A leak would harm every customer at once. §10 reduces this but can't remove it.
- **Payment gateway approval later**: gateways review the business type during KYC and may decline academic-work services.
- **Free tiers change**: Oracle halved its free tier in 2026. The guide includes a "move to paid server" section in case it changes again.
- **Manual UPI** depends on an admin checking the bank app. Slow approvals mean unhappy customers. **Service hours: 9 am – 9 pm daily** (shown on the site). Top-ups submitted at night are approved next morning.
- **Keeping data forever** + **required reg nos** means a leak would expose more. India's DPDP Act also expects data not to be kept longer than needed. The Privacy Policy must say this plainly, and admins should clear old data now and then.
