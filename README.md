# SalonSync AI

**AI-Powered Facebook Automation Platform for Salon Businesses**

SalonSync AI automates your entire Facebook marketing workflow — from scheduling posts and running campaigns to engaging customers with AI and converting leads into booked appointments. Built on Meta's Graph API and powered by Claude AI.

---

## What It Does

```
Salon Owner                         SalonSync AI Platform
    |                                       |
    |── Creates Campaign ──────────────────>|── Auto-posts content at scheduled times
    |   (photos, offers, stories)          |── Tracks every user interaction
    |                                       |── AI replies to comments & messages
    |                                       |── Scores and qualifies leads
    |                                       |── Sends discount banners to hot leads
    |                                       |── Converts leads (appointment booked)
    |                                       |── Shows analytics dashboard
    |<── Gets more customers ──────────────|
```

---

## Core Features

### 1. Campaign Management
Create digital marketing campaigns with promotional offers. Attach content (photos, stories, reels), set schedules, and let the platform handle everything.

- Create campaigns with goals (awareness, engagement, conversion)
- Attach discount banners and coupon codes
- Track reach, impressions, leads, and conversions per campaign
- Activate, pause, or archive campaigns anytime

### 2. AI-Powered Customer Engagement
When users interact with your campaign posts, our AI engine (Claude or OpenAI) responds intelligently in your brand voice.

- **Auto-replies to comments** — "Thanks for your interest! DM us to book."
- **Messenger conversations** — Full AI-driven chat that answers questions, shares pricing, and guides toward booking
- **Lead qualification** — AI analyzes conversations to determine if a user is ready to convert
- **Content generation** — AI suggests captions, hashtags, and optimal posting times

### 3. Lead Tracking & Conversion Funnel

Every user interaction is tracked and scored:

| Action | Score |
|--------|-------|
| Like / Reaction | +1 |
| Share | +2 |
| Comment | +3 |
| Story Reply | +4 |
| Message / DM | +5 |
| Ad Click | +5 |
| Form Submit | +10 |

```
Lead Funnel:
Interaction → Lead Created → Engaged → Qualified → Offer Sent → Converted
                                                        |
                                             AI sends discount banner
                                             via Messenger automatically
```

When a lead crosses the score threshold, the system automatically:
1. Qualifies the lead
2. Sends a promotional offer (banner + coupon) via Messenger
3. Tracks conversion when the customer books

### 4. Scheduled Content Posting
Build a content calendar and let the platform auto-publish at the right times.

- Schedule posts, photos, stories, and reels
- Support for single and carousel (multi-photo) posts
- AI-generated captions with hashtags
- Auto-retry on publish failures
- Publish immediately or at scheduled time

### 5. Analytics Dashboard
Real-time insights into campaign performance, lead funnel, and AI effectiveness.

- Campaign performance (reach, engagement, conversions)
- Lead conversion funnel visualization
- AI engine metrics (response rate, conversations handled)
- Top-performing content ranking
- Engagement timeline charts

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    ADMIN DASHBOARD (React + Vite)                │
│   Dashboard | Campaigns | Content Calendar | Leads | Analytics  │
└────────────────────────────┬────────────────────────────────────┘
                             │ REST API
┌────────────────────────────▼────────────────────────────────────┐
│                    BACKEND (Python + FastAPI)                    │
│                                                                  │
│  ┌────────────────┐  ┌──────────────┐  ┌─────────────────────┐  │
│  │ Campaign       │  │ Post         │  │ Webhook Handler     │  │
│  │ Manager        │  │ Scheduler    │  │ (Comments, Messages │  │
│  │                │  │              │  │  Reactions, Leads)   │  │
│  └────────────────┘  └──────────────┘  └─────────┬───────────┘  │
│                                                    │             │
│  ┌────────────────┐  ┌──────────────┐  ┌──────────▼──────────┐  │
│  │ Lead Manager   │  │ Meta API     │  │ AI Engine           │  │
│  │ (Score, Track, │  │ Client       │  │ (Claude / OpenAI)   │  │
│  │  Convert)      │  │ (Graph API)  │  │                     │  │
│  └────────────────┘  └──────────────┘  └─────────────────────┘  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Celery + Redis (Task Queue)                  │   │
│  │  • Scheduled post publishing (every minute)               │   │
│  │  • AI response processing (async)                         │   │
│  │  • Analytics sync from Meta (hourly)                      │   │
│  │  • Lead follow-up automation (every 15 min)               │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
         │                    │                    │
    PostgreSQL             Redis           Meta Graph API
    (Data Store)       (Queue + Cache)    (Facebook Platform)
```

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Backend | Python 3.12 + FastAPI | Async REST API, webhook handling |
| Frontend | React 18 + TypeScript + Vite | Admin dashboard |
| Styling | Tailwind CSS | UI components |
| Database | PostgreSQL 16 | Campaigns, leads, posts, analytics |
| Task Queue | Celery + Redis | Scheduled jobs, async processing |
| AI | Claude (Anthropic) / OpenAI | Auto-responses, lead qualification |
| Facebook | Meta Graph API v21.0 | Posts, Messenger, Webhooks, Insights |
| Deployment | Docker + Docker Compose | One-command setup |

---

## Project Structure

```
salonsync-ai/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point
│   │   ├── config.py                # Environment configuration
│   │   ├── database.py              # PostgreSQL + async SQLAlchemy
│   │   ├── api/routes/
│   │   │   ├── auth.py              # Facebook OAuth flow
│   │   │   ├── campaigns.py         # Campaign CRUD + activate/pause
│   │   │   ├── posts.py             # Content calendar + scheduling
│   │   │   ├── leads.py             # Lead management + conversion
│   │   │   ├── webhooks.py          # Meta webhook receiver
│   │   │   └── analytics.py         # Dashboard data endpoints
│   │   ├── services/
│   │   │   ├── meta_api.py          # Facebook Graph API client
│   │   │   ├── ai_engine.py         # Claude/OpenAI integration
│   │   │   ├── campaign_manager.py  # Campaign business logic
│   │   │   ├── lead_manager.py      # Lead scoring + conversion
│   │   │   ├── scheduler.py         # Post scheduling + publishing
│   │   │   ├── webhook_processor.py # Event routing + processing
│   │   │   └── analytics.py         # Metrics aggregation
│   │   ├── models/                  # SQLAlchemy data models
│   │   ├── schemas/                 # Pydantic request/response schemas
│   │   └── tasks/
│   │       ├── celery_app.py        # Celery configuration + beat schedule
│   │       ├── publish_posts.py     # Scheduled publishing worker
│   │       ├── process_webhook.py   # Async webhook processing
│   │       ├── sync_analytics.py    # Meta insights sync
│   │       └── follow_up.py         # Lead follow-up automation
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.tsx                  # Root layout + routing
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx        # Overview with stats + recent leads
│   │   │   ├── Campaigns.tsx        # Campaign cards with metrics
│   │   │   ├── ContentCalendar.tsx  # Scheduled posts timeline
│   │   │   ├── Leads.tsx            # Lead table with funnel
│   │   │   ├── Analytics.tsx        # Charts + AI performance
│   │   │   └── Settings.tsx         # Facebook + AI configuration
│   │   └── services/
│   │       └── api.ts               # Typed API client
│   ├── package.json
│   ├── tailwind.config.js
│   └── Dockerfile
├── docker-compose.yml               # Full stack: 6 services
└── README.md
```

---

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Facebook Developer Account ([developers.facebook.com](https://developers.facebook.com))
- Anthropic API key (for Claude) or OpenAI API key

### 1. Clone & Configure

```bash
git clone <repo-url>
cd salonsync-ai

# Set up environment variables
cp backend/.env.example backend/.env
# Edit backend/.env with your credentials
```

### 2. Launch

```bash
docker-compose up -d
```

This starts all 6 services:
- **Backend API** → http://localhost:8000
- **API Docs** → http://localhost:8000/docs
- **Frontend Dashboard** → http://localhost:5173
- **PostgreSQL** → localhost:5432
- **Redis** → localhost:6379
- **Celery Worker + Beat** → Background

### 3. Connect Facebook

1. Go to **Settings** in the dashboard
2. Enter your Meta App ID and App Secret
3. Click **Connect Facebook** to authorize your salon's page
4. The webhook URL is: `https://your-domain.com/api/v1/webhooks/meta`

### 4. Create Your First Campaign

1. Go to **Campaigns** → **New Campaign**
2. Name it, set the type, and add a promotional offer
3. Go to **Content Calendar** → schedule posts for the campaign
4. **Activate** the campaign — the AI takes it from here

---

## API Documentation

Once running, visit **http://localhost:8000/docs** for the interactive Swagger UI with all endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/campaigns` | POST | Create campaign with offer |
| `/api/v1/campaigns/{id}/activate` | POST | Start campaign |
| `/api/v1/posts` | POST | Schedule a post |
| `/api/v1/posts/{id}/publish-now` | POST | Publish immediately |
| `/api/v1/posts/generate-caption` | POST | AI caption generator |
| `/api/v1/leads` | GET | List leads with filters |
| `/api/v1/leads/{id}/send-offer` | POST | Send discount to lead |
| `/api/v1/leads/{id}/convert` | POST | Mark as converted |
| `/api/v1/webhooks/meta` | POST | Facebook event receiver |
| `/api/v1/analytics/overview` | GET | Dashboard metrics |
| `/api/v1/analytics/lead-funnel` | GET | Conversion funnel |

---

## How the AI Engine Works

```
                    User interacts with campaign post
                                  │
                    ┌─────────────▼──────────────┐
                    │     Facebook Webhook        │
                    │  (comment / message / like)  │
                    └─────────────┬──────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │     Webhook Processor       │
                    │  Identify event type         │
                    │  Find associated campaign    │
                    └─────────────┬──────────────┘
                                  │
              ┌───────────────────┼───────────────────┐
              ▼                   ▼                   ▼
        ┌───────────┐     ┌───────────┐      ┌───────────────┐
        │ Record     │     │ AI Engine │      │ Lead Manager  │
        │ Interaction│     │ Generate  │      │ Update Score  │
        │            │     │ Response  │      │ Check Qualify │
        └───────────┘     └─────┬─────┘      └───────┬───────┘
                                │                     │
                    ┌───────────▼──────────┐          │
                    │ Post Reply / Send DM │          │
                    │ via Meta API         │          │
                    └──────────────────────┘          │
                                              ┌───────▼───────┐
                                              │ Score >= 15?  │
                                              │ Auto-send     │
                                              │ discount offer│
                                              └───────────────┘
```

---

## Meta API Permissions Required

| Permission | Purpose |
|-----------|---------|
| `pages_manage_posts` | Publish posts, stories, reels |
| `pages_read_engagement` | Read comments, reactions |
| `pages_read_user_content` | Read user comments on posts |
| `pages_messaging` | Send/receive Messenger messages |
| `pages_manage_metadata` | Subscribe to webhooks |
| `ads_management` | Campaign management + Conversions API |
| `ads_read` | Read campaign insights |
| `leads_retrieval` | Access Lead Ad form submissions |
| `business_management` | Business account access |

> **Note:** Most permissions require [Meta App Review](https://developers.facebook.com/docs/app-review) before production use.

---

## License

Proprietary - All rights reserved.
