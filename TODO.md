# CodeRoom – Development TODO

Development tasks grouped by stage. Each task is tagged with the area that owns it:

- **[A]** Rooms & real-time editing
- **[B]** Sharing & communication
- **[C]** Accounts, admin & email
- **[All]** Shared / infrastructure

Use case IDs (UC1–UC21) refer to [SSD Project Specification.md](SSD%20Project%20Specification.md).
Week numbers assume the week of 7 December 2026 is week 10 of the semester.

---

## Stage 0 – Setup & decisions (now)

- [ ] **[All]** Assign areas A, B and C to team members and update the spec
- [ ] **[All]** Agree on branch naming, PR template and "one reviewer per PR" rule
- [ ] **[All]** Rename the database from `igor` to `coderoom` in `ssd-database/docker-compose.yml` and `.env.example`
- [ ] **[All]** Root `docker-compose.yml` for local development (frontend + backend + MariaDB on one network)
- [ ] **[All]** Choose an SMTP provider (e.g. Brevo, Mailtrap for dev) and add credentials to GitHub Secrets / server `.env`
- [ ] **[All]** Create a Google OAuth client (authorized origins: `localhost` + production domain)
- [ ] **[All]** Export the updated specification to PDF

## Stage 1 – Foundations (week 10)

### Backend skeleton
- [ ] **[All]** Create the ASP.NET Core Web API project in `ssd-backend` (solution, `Api`, `Domain`, `Infrastructure` folders/projects)
- [ ] **[All]** Add EF Core + Pomelo MariaDB provider, `AppDbContext`, first migration
- [ ] **[All]** Health endpoint `GET /api/health`
- [ ] **[All]** Backend `Dockerfile` (multi-stage: `sdk` → `aspnet`) and media volume mount
- [ ] **[All]** GitHub Actions workflow for the backend (build → push to GHCR → deploy over SSH)
- [ ] **[All]** Global error handling middleware + consistent error response format
- [ ] **[All]** Swagger / OpenAPI in development

### Frontend skeleton
- [ ] **[All]** Install Angular Material + Tailwind CSS 4, set up theme and base layout (top bar, side nav)
- [ ] **[All]** Routing structure: `/`, `/login`, `/register`, `/rooms`, `/rooms/:id`, `/explore`, `/profile`, `/admin/**`
- [ ] **[All]** `ApiService` / HTTP interceptor that attaches the JWT and handles 401
- [ ] **[All]** Environment config for API and hub base URLs
- [ ] **[All]** Nginx config: proxy `/api` and `/hubs` (with WebSocket upgrade headers) to the backend

### Real-time spike (highest risk – do first)
- [ ] **[A]** Minimal SignalR hub that relays byte arrays to a group
- [ ] **[A]** Angular page with Monaco Editor + Yjs + `y-monaco`
- [ ] **[A]** Custom Yjs ↔ SignalR bridge service (send local `update` events, apply remote updates)
- [ ] **[A]** Verify: two browsers edit the same document without conflicts
- [ ] **[A]** Decide server-side state approach: `YDotNet` vs. storing the raw update log
- [ ] **[A]** If the spike fails by end of week: switch to fallback "driver mode" (one typist, others watch)

### Authentication (UC1, UC2, UC3)
- [ ] **[C]** ASP.NET Core Identity with `User` entity, JWT issuing and validation
- [ ] **[C]** `POST /auth/register`, `POST /auth/login`
- [ ] **[C]** `POST /auth/google` – validate Google ID token, create or link the user
- [ ] **[C]** Angular login and register pages, Google sign-in button
- [ ] **[C]** `AuthService` + route guards (`authGuard`, `adminGuard`)
- [ ] **[C]** Seed an `Admin` role and a first admin account

### Media & profile (UC4, UC5)
- [ ] **[B]** `IMediaStorage` interface + local-volume implementation
- [ ] **[B]** `MediaFile` entity, `POST /media` (multipart, size + MIME type validation), `GET /media/{id}`
- [ ] **[B]** Profile page: display name, avatar upload with preview
- [ ] **[B]** Reusable Angular image upload component (used later by chat)

## Stage 2 – Core editing (week 11) → Checkpoint 2

Goal: UC1, UC2, UC10, UC11, UC14 and UC16 working on the hosted version.

### Rooms & live editing (UC10, UC11)
- [ ] **[A]** Entities: `Room`, `RoomMember`, `RoomDocument`, `Language`, `Template`; migration + seed data (5–6 languages, a starter template each)
- [ ] **[A]** Room REST endpoints: create, list mine, get, update, delete
- [ ] **[A]** "My rooms" page and "Create room" dialog (name, language/template, public/private)
- [ ] **[A]** `RoomHub`: `JoinRoom` (membership check, returns stored state), `LeaveRoom`, `SendDocUpdate`
- [ ] **[A]** JWT authentication on the SignalR connection (`access_token` query string)
- [ ] **[A]** In-memory room document manager + periodic save to `RoomDocument` (every few seconds and when the room empties)
- [ ] **[A]** Room page: Monaco editor bound to Yjs, language set from the room
- [ ] **[A]** Reject `SendDocUpdate` from Viewers; read-only editor for Viewers

### Sharing & chat (UC14, UC16)
- [ ] **[B]** `Invitation` entity, `POST /rooms/{id}/invitations`, `POST /invitations/{token}/accept`
- [ ] **[B]** Share dialog: invite by email with role, copy share link
- [ ] **[B]** Accept-invitation page (redirects to login if needed, then joins the room)
- [ ] **[B]** `ChatMessage` entity, hub method `SendMessage` + `MessageReceived` event
- [ ] **[B]** Chat side panel with message history (`GET /rooms/{id}/messages?before=`) and image attachments

### Email (UC1, UC14)
- [ ] **[C]** `IEmailSender` with MailKit SMTP implementation
- [ ] **[C]** HTML email templates: confirmation, invitation
- [ ] **[C]** Domain events (`UserRegistered`, `InvitationCreated`) + handlers that send emails
- [ ] **[C]** Email confirmation endpoint `GET /auth/confirm-email`
- [ ] **[C]** Make sure production deploy works end to end (HTTPS, WebSockets through Nginx, env vars)

### Checkpoint 2 preparation
- [ ] **[All]** Demo script for the six use cases (two browsers side by side for live editing)
- [ ] **[All]** Short slides: progress, what works, what's next

## Stage 3 – Full feature set (weeks 12–13)

### Presence & history (UC6, UC12, UC13)
- [ ] **[A]** Yjs awareness over the hub (`SendAwareness` / `Awareness`): names, colours, live cursors and selections
- [ ] **[A]** Participants list with online status (`PresenceChanged`)
- [ ] **[A]** "Follow" mode – scroll to another participant's cursor
- [ ] **[A]** `Snapshot` entity, save / list / restore endpoints
- [ ] **[A]** Version history panel with diff view (Monaco diff editor) and restore button
- [ ] **[A]** Broadcast `SnapshotRestored`, `RoleChanged`, `RoomDeleted` to open rooms
- [ ] **[A]** Reconnect handling: resync via Yjs state vectors after a dropped connection

### Access & comments (UC15, UC17)
- [ ] **[B]** Access requests for private rooms (create, approve, reject) reusing `Invitation`
- [ ] **[B]** Emails: "access requested" to owner, "approved / rejected" to requester
- [ ] **[B]** Members panel: change role, remove member (owner only)
- [ ] **[B]** `LineComment` entity, hub methods `AddComment` / `ResolveComment`
- [ ] **[B]** Comment markers in the editor gutter, comment thread popover, reply and resolve

### CMS & moderation (UC7, UC8, UC9, UC19, UC20)
- [ ] **[C]** Admin layout and navigation (`/admin`), protected by `adminGuard` and `Admin` policy
- [ ] **[C]** CRUD screens + endpoints: languages, templates (with Monaco for starter code)
- [ ] **[C]** User management: list, search, change role, disable account
- [ ] **[C]** Media library: list, preview, delete files
- [ ] **[C]** `Report` entity, "Report room" action, admin review queue (hide / delete room)
- [ ] **[C]** Password reset flow (`forgot-password`, `reset-password`, email + Angular pages)

## Stage 4 – Polish & final demo (weeks 13–14)

### Remaining features (UC18, UC21)
- [ ] **[A]** Explore page: search and browse public rooms, join as viewer
- [ ] **[A]** Export room code as a file (`GET /rooms/{id}/export`)
- [ ] **[A]** *Stretch:* run code through an external sandbox API (Piston / Judge0), broadcast output

### Quality
- [ ] **[B]** Responsive layout check (mobile: editor + collapsible chat/participants panels)
- [ ] **[B]** Loading, empty and error states on every page; toast notifications
- [ ] **[All]** Backend unit tests for room permissions and invitation logic
- [ ] **[All]** Frontend unit tests (Vitest) for auth service, guards and the Yjs bridge
- [ ] **[All]** Security pass: role checks on every hub method, upload limits, CORS, rate limiting on auth endpoints
- [ ] **[All]** Seed a demo dataset (users, rooms, snapshots) for the presentation
- [ ] **[All]** Update READMEs (local setup, env vars, architecture link)

### Final presentation
- [ ] **[C]** Slides (online – Google Slides): idea, problem, audience, architecture, data structures, technologies, design patterns, who did what
- [ ] **[All]** Live demo script (~5 min per person), rehearse with two laptops
- [ ] **[All]** Prepare for Q&A: CRDT vs. OT, why SignalR, how permissions are enforced, deployment pipeline
- [ ] **[All]** Backup plan: local Docker Compose setup in case the server or network fails
