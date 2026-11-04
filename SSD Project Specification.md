# SSD Project – Specification

**Team:** Cosmin Murariu, Robert Uibar, Vlad Tomici

**Git repositories:** https://github.com/sudo3141

| Repository | Purpose |
|---|---|
| https://github.com/sudo3141/ssd-frontend | Angular client (served by Nginx) |
| https://github.com/sudo3141/ssd-backend | ASP.NET Core Web API + CMS |
| https://github.com/sudo3141/ssd-database | MariaDB container configuration |
| https://github.com/sudo3141/.github | Organization profile and shared documentation |

---

## 1. General Description

**Application topic:** _To be decided._


Independently of the topic, the system is a **containerized three-tier web application**:

- a public **web client** (Angular SPA) through which users browse and interact with the application's content;
- a **backend** (ASP.NET Core Web API) that holds the business logic and also acts as a **CMS (Content Management System)**, allowing administrators to create, edit and delete the application's data directly, without changes to the code;
- a relational **database** (MariaDB) for persistent storage.

Each tier runs in its own Docker container. All containers are hosted on a single **Hetzner Cloud VM**, communicate over an internal Docker network, and are exposed to the Internet through a dedicated **domain name** over HTTPS using a reverse **nginx** proxy.


## 2. Actors

| Actor | Description |
|---|---|
| **Visitor** (unauthenticated user) | Accesses the public part of the application, views public content, and can register or log in. |
| **Registered User** | Authenticated user (email/password or social login). Uses the core features of the application, manages their own profile and data, uploads media, and receives real-time updates and email notifications. |
| **Administrator / Content Manager** | Privileged user with access to the CMS. Manages the application's content (create / edit / delete entries), media files and user accounts. |
| **External services** (secondary actors) | OAuth identity provider (e.g. Google) for social login, and an SMTP / email service for sending notifications. |

---

## 3. Requirements

### 3.1 Functional requirements (key features required by the course)

| ID | Requirement | How it is implemented |
|---|---|---|
| **FR1** | **Authentication** – users can register and log in with email/username & password and with at least one social provider (Google). | ASP.NET Core Identity + JWT tokens; Google OAuth 2.0 / OpenID Connect. Passwords stored hashed. |
| **FR2** | **Store and retrieve elements from a database.** | REST API in ASP.NET Core; Entity Framework Core (ORM) over MariaDB. |
| **FR3** | **Real-time data synchronization** – changes made by one user or by the CMS are pushed to all connected clients without refreshing the page. | SignalR (WebSockets) hub in the backend; Angular SignalR client. |
| **FR4** | **Storage service for images / audio / video.** | Media upload endpoint in the backend; files stored on a dedicated persistent Docker volume, metadata (path, type, owner, size) stored in the database. |
| **FR5** | **Email sent when an event happens** (e.g. registration confirmation, password reset, other topic-specific events). | Backend email service using SMTP (e.g. MailKit), triggered by application events. |
| **FR6** | **CMS** – administrators can manage the application's data (CRUD on content entities, media and users) from a dedicated, role-protected admin area. | Role-based authorization (`Admin` role) on CMS endpoints; admin section in the Angular app. |
| **FR7** | **Role-based access control** – visitors, users and administrators see and can do different things. | JWT claims + ASP.NET Core authorization policies; Angular route guards. |

_Topic-specific functional requirements will be added once the topic is decided._

### 3.2 Non-functional requirements

| ID | Requirement |
|---|---|
| **NFR1** | **Deployment:** the application is publicly accessible on the Internet, hosted on a Hetzner VM, under a custom domain. |
| **NFR2** | **Security:** HTTPS (TLS certificate, e.g. Let's Encrypt); the database is not exposed outside the VM; secrets are kept in untracked `.env` files / GitHub Secrets; parameterized queries via EF Core; hashed passwords. |
| **NFR3** | **Containerization:** every tier runs in its own Docker container, orchestrated with Docker Compose, so environments are identical in development and production. |
| **NFR4** | **Persistence:** database data and uploaded media are stored on Docker volumes and survive container restarts and redeployments. |
| **NFR5** | **CI/CD:** each push to `main` automatically builds and deploys the corresponding service to the VM (GitHub Actions). |
| **NFR6** | **Usability:** responsive UI that works on desktop and mobile (Angular Material + Tailwind CSS). |
| **NFR7** | **Maintainability:** each tier lives in a separate repository and can be developed, built and deployed independently. |

---

## 4. Use Cases

The course requires at least 3 use cases per student (9 total). The use cases below cover the platform features that are needed regardless of the topic; the topic-specific use cases will be added once the topic is decided.

| # | Use case | Actor(s) | Responsible |
|---|---|---|---|
| UC1 | Register an account with email & password (receives a confirmation email) | Visitor, Email service | _<Student>_ |
| UC2 | Log in with email & password or with Google | Visitor, OAuth provider | _<Student>_ |
| UC3 | Reset a forgotten password via email | Registered User, Email service | _<Student>_ |
| UC4 | View and edit own profile (including profile picture upload) | Registered User | _<Student>_ |
| UC5 | Upload and view media files (images / audio / video) | Registered User, Administrator | _<Student>_ |
| UC6 | Receive real-time updates when content changes | Visitor, Registered User | _<Student>_ |
| UC7 | Create, edit and delete content entries from the CMS | Administrator | _<Student>_ |
| UC8 | Manage the media library from the CMS | Administrator | _<Student>_ |
| UC9 | Manage user accounts and roles from the CMS | Administrator | _<Student>_ |
| UC10+ | _Topic-specific use cases – to be decided_ | | |

---

## 5. Architecture

### 5.1 Overview

```mermaid
flowchart LR
    user([User / Browser])

    subgraph vm[Hetzner VM - Docker host]
        subgraph net[Internal Docker bridge network]
            fe["Frontend<br/>Angular SPA<br/>Nginx (Alpine)"]
            be["Backend + CMS<br/>ASP.NET Core Web API<br/>SignalR · EF Core"]
            db[("Database<br/>MariaDB :3306")]
        end
        media[(Media volume)]
        dbdata[(Database volume)]
    end

    oauth[[Google OAuth]]
    mail[[SMTP email service]]

    user -- "HTTPS :443 (domain)" --> fe
    user -. OAuth flow .-> oauth
    fe -- "REST /api" --> be
    fe <-->|"WebSocket /hubs (SignalR)"| be
    be -- "SQL (EF Core)" --> db
    be --- media
    db --- dbdata
    be -- email --> mail
```

### 5.2 Containers

| Container | Base image | Exposed to the Internet | Communicates with | Persistent volume |
|---|---|---|---|---|
| **Frontend** | `nginx:alpine` (multi-stage build from `node:22-alpine`) | Yes – ports `80` / `443` | Backend (HTTP + WebSocket) | – |
| **Backend** | `mcr.microsoft.com/dotnet/aspnet` | No – reached only through Nginx | Database, SMTP, OAuth provider | Uploaded media |
| **Database** | `mariadb:lts` | No – bound to `127.0.0.1` / internal network only | – | Database data |

### 5.3 Request flow

1. The browser opens `https://<domain>`; Nginx (frontend container) terminates TLS and serves the compiled Angular app.
2. API calls (`/api/...`) and SignalR connections (`/hubs/...`) are reverse-proxied by Nginx to the backend container over the internal Docker network, so the backend is never directly exposed.
3. The backend validates the JWT, runs the business logic and reads/writes the database through EF Core.
4. When data changes (from a user action or from the CMS), the backend broadcasts the change through SignalR to all connected clients.
5. Uploaded files are written to the media volume and served back through the backend.

### 5.4 Deployment & CI/CD

- Every repository has a **GitHub Actions** pipeline triggered on push to `main`.
- **Frontend / Backend:** the Docker image is built, pushed to the **GitHub Container Registry (ghcr.io)** and tagged with the commit SHA; the pipeline then connects to the VM over SSH, pulls the new image and restarts the service with `docker compose up -d`.
- **Database:** the pipeline connects over SSH, updates the compose configuration in `/opt/docker/ssd-project/ssd-database` and applies it. Passwords are kept in an untracked `.env` file on the server.
- Server credentials (host, user, SSH key) are stored as **GitHub Secrets**.
- The domain's DNS `A` record points to the VM's public IP; the TLS certificate is issued by Let's Encrypt.

---

## 6. Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | Angular 21 (TypeScript), Angular Material, Tailwind CSS 4, RxJS, `@microsoft/signalr` client, Vitest (unit tests) |
| **Backend** | .NET / ASP.NET Core Web API (C#), Entity Framework Core (Pomelo MariaDB provider), ASP.NET Core Identity + JWT, Google OAuth, SignalR, MailKit (SMTP) |
| **Database** | MariaDB (LTS) |
| **Infrastructure** | Docker, Docker Compose, Nginx, Hetzner Cloud VM (Linux), custom domain + Let's Encrypt TLS |
| **DevOps** | Git + GitHub (organization with one repository per tier), GitHub Actions, GitHub Container Registry |

---

## 7. Mapping to the Course Key Features

| Course requirement | Our solution |
|---|---|
| Social login (Google / Facebook / email & password) | ASP.NET Core Identity (email & password) + Google OAuth |
| Store and retrieve elements from a database | MariaDB + EF Core via REST API |
| Real-time data synchronization | SignalR (WebSockets) |
| Storage service for images / audio / video | Backend media endpoint + persistent Docker volume |
| Send an email when an event happens | SMTP email service in the backend (e.g. on registration) |
| _Optional:_ hosting on a server | Hetzner VM + custom domain, deployed automatically with CI/CD |
