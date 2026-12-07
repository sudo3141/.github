# CodeRoom – Development TODO

Development tasks grouped by stage. Every task carries two tags.

**Area** (who owns it):

- **[A]** Rooms & real-time editing
- **[B]** Sharing & communication
- **[C]** Accounts, admin & email
- **[All]** Shared / infrastructure

**Repository** (where its GitHub issue is created):

- `fe` → [ssd-frontend](https://github.com/sudo3141/ssd-frontend)
- `be` → [ssd-backend](https://github.com/sudo3141/ssd-backend)
- `db` → [ssd-database](https://github.com/sudo3141/ssd-database)
- `org` → [.github](https://github.com/sudo3141/.github) (planning, docs and presentation tasks that are not code)

Issues are generated from this file by [`scripts/create_issues.py`](scripts/create_issues.py).
Keep the format `- [ ] **[Area]** \`repo\` Task text` when adding tasks.

Use case IDs (UC1–UC21) refer to [SSD Project Specification.md](SSD%20Project%20Specification.md).
Week numbers assume the week of 7 December 2026 is week 10 of the semester.

---

## Stage 0 – Setup & decisions (now)

- [ ] **[All]** `org` Assign areas A, B and C to team members and update the spec
- [ ] **[All]** `org` Agree on branch naming, PR template and the one-reviewer-per-PR rule
- [ ] **[All]** `org` Export the updated specification to PDF
- [ ] **[All]** `db` Rename the database from `igor` to `coderoom` in `docker-compose.yml` and `.env.example`
- [ ] **[All]** `db` Local development compose file that runs frontend + backend + MariaDB on one network
- [ ] **[All]** `be` Choose an SMTP provider and store its credentials in GitHub Secrets and the server `.env`
- [ ] **[All]** `be` Create a Google OAuth client (authorized origins: localhost + production domain)

## Stage 1 – Foundations (week 10)

### Backend skeleton
- [ ] **[All]** `be` Create the ASP.NET Core Web API solution (`Api`, `Domain`, `Infrastructure` projects)
- [ ] **[All]** `be` Add EF Core + Pomelo MariaDB provider, `AppDbContext` and the first migration
- [ ] **[All]** `be` Health endpoint `GET /api/health`
- [ ] **[All]** `be` Multi-stage `Dockerfile` (sdk → aspnet) with the media volume mount
- [ ] **[All]** `be` GitHub Actions workflow: build, push to GHCR, deploy over SSH
- [ ] **[All]** `be` Global error-handling middleware with a consistent error response format
- [ ] **[All]** `be` Swagger / OpenAPI in development

### Database
- [ ] **[All]** `db` Attach MariaDB to the shared Docker network used by the backend (keep it off the public interface)
- [ ] **[All]** `db` Add a healthcheck so the backend starts only when MariaDB is ready
- [ ] **[All]** `db` Configure `utf8mb4` character set and collation

### Frontend skeleton
- [ ] **[All]** `fe` Install Angular Material + Tailwind CSS 4, set up the theme and base layout
- [ ] **[All]** `fe` Routing: `/`, `/login`, `/register`, `/rooms`, `/rooms/:id`, `/explore`, `/profile`, `/admin/**`
- [ ] **[All]** `fe` HTTP interceptor that attaches the JWT and handles 401 responses
- [ ] **[All]** `fe` Environment config for the API and hub base URLs
- [ ] **[All]** `fe` Nginx: proxy `/api` and `/hubs` to the backend, with WebSocket upgrade headers

### Real-time spike (highest risk – do first)
- [ ] **[A]** `be` Minimal SignalR hub that relays byte arrays to a room group
- [ ] **[A]** `be` Decide the server-side document state approach: `YDotNet` vs. storing the raw update log
- [ ] **[A]** `fe` Test page with Monaco Editor + Yjs + `y-monaco`
- [ ] **[A]** `fe` Yjs ↔ SignalR bridge service (send local updates, apply remote updates)
- [ ] **[A]** `fe` Verify two browsers can edit the same document without conflicts
- [ ] **[A]** `org` If the spike fails by the end of week 10, switch to the fallback "driver mode"

### Authentication (UC1, UC2)
- [ ] **[C]** `be` ASP.NET Core Identity with the `User` entity, JWT issuing and validation
- [ ] **[C]** `be` `POST /auth/register` and `POST /auth/login`
- [ ] **[C]** `be` `POST /auth/google`: validate the Google ID token, create or link the user
- [ ] **[C]** `be` Seed the `Admin` role and a first admin account
- [ ] **[C]** `fe` Login and register pages with a Google sign-in button
- [ ] **[C]** `fe` `AuthService` and route guards (`authGuard`, `adminGuard`)

### Media & profile (UC4, UC5)
- [ ] **[B]** `be` `IMediaStorage` interface with a local-volume implementation
- [ ] **[B]** `be` `MediaFile` entity, `POST /media` (size and MIME validation), `GET /media/{id}`
- [ ] **[B]** `be` Profile endpoints `GET /users/me` and `PATCH /users/me`
- [ ] **[B]** `fe` Profile page: display name and avatar upload with preview
- [ ] **[B]** `fe` Reusable image upload component (also used by the chat)

## Stage 2 – Core editing (week 11) → Checkpoint 2

Goal: UC1, UC2, UC10, UC11, UC14 and UC16 working on the hosted version.

### Rooms & live editing (UC10, UC11)
- [ ] **[A]** `be` Entities `Room`, `RoomMember`, `RoomDocument`, `Language`, `Template` + migration and seed data
- [ ] **[A]** `be` Room REST endpoints: create, list mine, get, update, delete
- [ ] **[A]** `be` `RoomHub`: `JoinRoom` (membership check, returns stored state), `LeaveRoom`, `SendDocUpdate`
- [ ] **[A]** `be` JWT authentication on the SignalR connection (`access_token` query string)
- [ ] **[A]** `be` In-memory room document manager with periodic save to `RoomDocument`
- [ ] **[A]** `be` Reject `SendDocUpdate` from room Viewers
- [ ] **[A]** `fe` "My rooms" page and "Create room" dialog (name, language/template, public/private)
- [ ] **[A]** `fe` Room page: Monaco editor bound to the room's Yjs document over the hub
- [ ] **[A]** `fe` Read-only editor mode for room Viewers

### Sharing & chat (UC14, UC16)
- [ ] **[B]** `be` `Invitation` entity, `POST /rooms/{id}/invitations`, `POST /invitations/{token}/accept`
- [ ] **[B]** `be` `ChatMessage` entity, hub `SendMessage` / `MessageReceived`, paged `GET /rooms/{id}/messages`
- [ ] **[B]** `fe` Share dialog: invite by email with a role, copy share link
- [ ] **[B]** `fe` Accept-invitation page (login if needed, then join the room)
- [ ] **[B]** `fe` Chat side panel with message history and image attachments

### Email (UC1, UC14)
- [ ] **[C]** `be` `IEmailSender` with a MailKit SMTP implementation
- [ ] **[C]** `be` HTML email templates: account confirmation and room invitation
- [ ] **[C]** `be` Domain events (`UserRegistered`, `InvitationCreated`) with email handlers
- [ ] **[C]** `be` Email confirmation endpoint `GET /auth/confirm-email`
- [ ] **[C]** `fe` "Email confirmed" page
- [ ] **[C]** `org` Verify the production deploy end to end (HTTPS, WebSockets through Nginx, env vars)

### Checkpoint 2 preparation
- [ ] **[All]** `org` Demo script for the six checkpoint use cases (two browsers side by side)
- [ ] **[All]** `org` Checkpoint 2 slides: progress, what works, what's next

## Stage 3 – Full feature set (weeks 12–13)

### Presence & history (UC6, UC12, UC13)
- [ ] **[A]** `be` Hub awareness relay (`SendAwareness` / `Awareness`) and `PresenceChanged` events
- [ ] **[A]** `be` `Snapshot` entity with save, list and restore endpoints
- [ ] **[A]** `be` Broadcast `SnapshotRestored`, `RoleChanged` and `RoomDeleted` to open rooms
- [ ] **[A]** `be` Answer Yjs state-vector sync requests from reconnecting clients
- [ ] **[A]** `fe` Live cursors and selections with names and colours (Yjs awareness)
- [ ] **[A]** `fe` Participants list with online status
- [ ] **[A]** `fe` "Follow" mode that scrolls to another participant's cursor
- [ ] **[A]** `fe` Version history panel with Monaco diff view and a restore button
- [ ] **[A]** `fe` Resync the document after a dropped connection

### Access & comments (UC15, UC17)
- [ ] **[B]** `be` Access requests for private rooms (create, approve, reject)
- [ ] **[B]** `be` Emails: "access requested" to the owner, "approved / rejected" to the requester
- [ ] **[B]** `be` Member endpoints: change role, remove member (owner only)
- [ ] **[B]** `be` `LineComment` entity with hub `AddComment` / `ResolveComment`
- [ ] **[B]** `fe` Request-access screen and owner approval list
- [ ] **[B]** `fe` Members panel: change role, remove member
- [ ] **[B]** `fe` Comment markers in the editor gutter with thread popover, reply and resolve

### CMS & moderation (UC3, UC7, UC8, UC9, UC19, UC20)
- [ ] **[C]** `be` Admin CRUD endpoints for languages and templates (`Admin` policy)
- [ ] **[C]** `be` Admin user management endpoints: list, search, change role, disable
- [ ] **[C]** `be` Admin media library endpoints: list and delete files
- [ ] **[C]** `be` `Report` entity, report endpoint and admin review actions (hide / delete room)
- [ ] **[C]** `be` Password reset: `forgot-password` and `reset-password` endpoints with email
- [ ] **[C]** `fe` Admin layout and navigation under `/admin`
- [ ] **[C]** `fe` Admin screens for languages and templates (Monaco for starter code)
- [ ] **[C]** `fe` Admin user management screen
- [ ] **[C]** `fe` Admin media library screen
- [ ] **[C]** `fe` "Report room" action and admin review queue
- [ ] **[C]** `fe` Forgot-password and reset-password pages

## Stage 4 – Polish & final demo (weeks 13–14)

### Remaining features (UC18, UC21)
- [ ] **[A]** `be` Public rooms search endpoint `GET /rooms/public?search=`
- [ ] **[A]** `be` Export endpoint `GET /rooms/{id}/export`
- [ ] **[A]** `be` *Stretch:* run code through an external sandbox API (Piston / Judge0) and broadcast output
- [ ] **[A]** `fe` Explore page: search and browse public rooms, join as a viewer
- [ ] **[A]** `fe` Export button in the room toolbar

### Quality
- [ ] **[B]** `fe` Responsive layout for mobile (collapsible chat and participants panels)
- [ ] **[B]** `fe` Loading, empty and error states on every page; toast notifications
- [ ] **[All]** `fe` Unit tests (Vitest) for the auth service, guards and the Yjs bridge
- [ ] **[All]** `fe` Update the README (local setup, env vars)
- [ ] **[All]** `be` Unit tests for room permissions and invitation logic
- [ ] **[All]** `be` Security pass: role checks on every hub method, upload limits, CORS, auth rate limiting
- [ ] **[All]** `be` Seed a demo dataset (users, rooms, snapshots) for the presentation
- [ ] **[All]** `be` Update the README (local setup, env vars, API overview)
- [ ] **[All]** `db` Backup script (`mysqldump`) with restore instructions
- [ ] **[All]** `db` Update the README (setup, env vars, backups)

### Final presentation
- [ ] **[C]** `org` Online slides: idea, problem, audience, architecture, data structures, technologies, patterns, who did what
- [ ] **[All]** `org` Live demo script (about 5 min per person), rehearse with two laptops
- [ ] **[All]** `org` Q&A preparation: CRDT vs. OT, why SignalR, permission checks, deployment pipeline
- [ ] **[All]** `org` Backup plan: run the full stack locally with Docker Compose if the server fails
