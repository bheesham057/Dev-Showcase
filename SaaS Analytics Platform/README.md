# SaaS Analytics Platform

A scalable, multi-tenant analytics platform that helps businesses
understand performance, manage organizations and teams, monitor usage,
generate reports, and manage subscriptions from one centralized
workspace.

> **Project status:** Planned / In development\
> **Project type:** Advanced full-stack SaaS application

------------------------------------------------------------------------

## Table of Contents

-   [Overview](#overview)
-   [Goals](#goals)
-   [Planned Pages](#planned-pages)
-   [Core Features](#core-features)
-   [Technology Stack](#technology-stack)
-   [Architecture](#architecture)
-   [User Roles and Permissions](#user-roles-and-permissions)
-   [Multi-Tenant Data Isolation](#multi-tenant-data-isolation)
-   [Project Structure](#project-structure)
-   [Development Roadmap](#development-roadmap)
-   [Getting Started](#getting-started)
-   [Environment Configuration](#environment-configuration)
-   [Development Guidelines](#development-guidelines)
-   [Testing](#testing)
-   [Security Considerations](#security-considerations)
-   [Deployment](#deployment)
-   [Contributing](#contributing)
-   [License](#license)

------------------------------------------------------------------------

## Overview

The SaaS Analytics Platform is designed for multiple businesses to use a
shared application while keeping each organization's users, settings,
reports, and analytics securely separated.

Organizations will be able to:

-   View business metrics through interactive dashboards.
-   Track revenue, users, traffic, conversions, and retention.
-   Invite team members and assign roles.
-   Manage organization settings and access permissions.
-   Generate and export reports.
-   Review subscription plans, usage, invoices, and billing history.
-   Receive live updates and notifications.

The application will use a separate **Next.js frontend** and **NestJS
backend**, supported by PostgreSQL, Redis, and background workers.

## Goals

1.  Build a maintainable, modular full-stack application.
2.  Support multiple organizations with secure tenant isolation.
3.  Provide role-based access control enforced by the backend.
4.  Present useful analytics through interactive visualizations.
5.  Process reports and scheduled tasks asynchronously.
6.  Support subscription and billing workflows.
7.  Provide real-time dashboard updates and notifications.
8.  Include automated tests, documentation, and deployment
    configuration.

## Planned Pages

The initial product scope contains approximately **30 planned pages**.
Some pages may later be combined or split as the product design becomes
clearer.

### 1. Authentication --- 5 pages

  \#   Page                 Purpose
  ---- -------------------- --------------------------------
  1    Login                Sign in to an existing account
  2    Register             Create a new account
  3    Forgot Password      Request a password reset
  4    Reset Password       Set a new password
  5    Email Verification   Verify an email address

### 2. Main Dashboard and Analytics --- 5 pages

  -----------------------------------------------------------------------
  \#                      Page                    Purpose
  ----------------------- ----------------------- -----------------------
  6                       Overview Dashboard      Summary of important
                                                  business metrics

  7                       Analytics               Explore analytics
                                                  across the organization

  8                       Revenue Analytics       Review revenue and
                                                  recurring revenue
                                                  metrics

  9                       User Analytics          Review active users and
                                                  user growth

  10                      Traffic and Conversion  Understand traffic
                          Analytics               sources and conversion
                                                  performance
  -----------------------------------------------------------------------

### 3. Organization and Team --- 5 pages

  \#   Page                    Purpose
  ---- ----------------------- ----------------------------------------
  11   Organizations           View and switch organizations
  12   Organization Settings   Configure organization details
  13   Team Members            View and manage team members
  14   Invitations             Send and manage member invitations
  15   Roles and Permissions   Configure access roles and permissions

### 4. Reports --- 3 pages

  \#   Page                Purpose
  ---- ------------------- -----------------------------------------
  16   Reports Dashboard   Browse available reports
  17   Generate Report     Configure and generate a report
  18   Report History      View previous report jobs and downloads

### 5. Subscription and Billing --- 4 pages

  -----------------------------------------------------------------------
  \#                      Page                    Purpose
  ----------------------- ----------------------- -----------------------
  19                      Pricing Plans           Compare available
                                                  subscription plans

  20                      Subscription Management View or change the
                                                  current subscription

  21                      Billing History         Review billing
                                                  transactions

  22                      Invoices                View and download
                                                  invoices
  -----------------------------------------------------------------------

### 6. Account and Settings --- 4 pages

  \#   Page                    Purpose
  ---- ----------------------- -------------------------------------
  23   User Profile            Manage personal profile information
  24   Account Settings        Configure account preferences
  25   Notification Settings   Manage notification preferences
  26   Security Settings       Manage account security options

### 7. Administration --- 4 pages

  -----------------------------------------------------------------------
  \#                      Page                    Purpose
  ----------------------- ----------------------- -----------------------
  27                      Super Admin Dashboard   Platform-wide overview

  28                      User Management         Manage platform
                                                  accounts

  29                      Organization Management Review and manage
                                                  tenant organizations

  30                      System Monitoring and   Review system activity
                          Audit Logs              and audit events
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## Core Features

### Authentication and Account Management

-   Account registration and login.
-   Email verification.
-   Password reset workflow.
-   Secure session management.
-   Protected frontend routes.
-   Server-side authentication and authorization.
-   Account profile and security settings.

### Multi-Tenant Organizations

-   Create and manage organizations.
-   Switch between organizations.
-   Invite and remove team members.
-   Maintain organization-specific settings.
-   Associate business records with their owning organization.
-   Prevent users from accessing another tenant's data.

### Role-Based Access Control (RBAC)

Planned roles:

-   **Super Admin:** Platform-level administration.
-   **Organization Owner:** Full control over their organization.
-   **Administrator:** Manage organization members and settings within
    assigned permissions.
-   **Manager:** Manage permitted team and business workflows.
-   **Analyst:** Access permitted analytics and reports.
-   **Viewer:** Read-only access to permitted information.

Authorization must be checked by the backend for every protected
operation. Hiding a button in the frontend is not an authorization
mechanism.

### Analytics and Dashboards

Planned metrics include:

-   Revenue and revenue trends.
-   Monthly recurring revenue (MRR), where applicable.
-   User growth and active users.
-   Customer acquisition.
-   Conversion rates.
-   Retention metrics.
-   Traffic analytics.
-   Comparisons between selected date ranges.

Dashboard capabilities:

-   Interactive Recharts visualizations.
-   Date-range filters.
-   Previous-period comparisons.
-   Customizable dashboard widgets.
-   Loading, empty, and error states.
-   Report export.

**Data note:** Analytics must be calculated from defined, validated data
sources. Seed data is for development and demonstration only; it must
never be presented as verified customer activity.

### Reports

-   Configure report parameters.
-   Generate reports asynchronously.
-   Track report status and history.
-   Download completed reports.
-   Handle failed jobs and retry where appropriate.

### Subscription and Billing

Planned plans:

-   Free
-   Starter
-   Professional
-   Enterprise

Planned capabilities:

-   View available plans.
-   Track subscription status.
-   Enforce plan-based usage limits.
-   View billing history.
-   Store invoice records.
-   Integrate a payment provider using server-side credentials.
-   Support provider sandbox/test mode during development.

A payment provider, tax rules, currencies, and billing policies must be
selected before production billing is enabled. Do not store raw
payment-card details in the application database.

### Background Processing

Redis and BullMQ will support asynchronous tasks such as:

-   Scheduled analytics aggregation.
-   Report generation.
-   Email notifications.
-   Data processing.
-   Retry and failure handling.
-   Job status and monitoring.

Jobs should be designed to handle retries safely and avoid duplicate
side effects.

### Real-Time Features

-   Live dashboard updates.
-   WebSocket-based communication.
-   Live activity feed.
-   Real-time notifications.

The backend must authenticate WebSocket connections and verify
organization permissions before sending tenant-specific events.

### Administration and Auditing

-   Platform-wide administrative overview.
-   User and organization management.
-   System activity monitoring.
-   Audit events for important account and organization actions.

Administrative access must be restricted and audited.

------------------------------------------------------------------------

## Technology Stack

  Layer                     Technology        Responsibility
  ------------------------- ----------------- ----------------------------------
  Frontend framework        Next.js           Application pages and routing
  Language                  TypeScript        Typed application code
  Styling                   Tailwind CSS      Utility-first styling
  UI components             shadcn/ui         Reusable interface components
  Server state              TanStack Query    API data fetching and caching
  Client state              Zustand           Shared client-side state
  Charts                    Recharts          Analytics visualizations
  Backend framework         NestJS            Modular backend services
  Runtime                   Node.js           Backend execution
  API                       REST API          Frontend/backend communication
  Database                  PostgreSQL        Persistent relational data
  ORM                       Prisma            Database access and migrations
  Cache and queue support   Redis             Caching and queue infrastructure
  Background jobs           BullMQ            Asynchronous task processing
  Real-time                 WebSockets        Live events and updates
  Forms                     React Hook Form   Form state and handling
  Validation                Zod               Schema-based validation
  Testing                   Jest              Unit and integration testing
  API testing               Supertest         HTTP endpoint testing
  Browser testing           Playwright        End-to-end testing
  Version control           Git and GitHub    Source control and collaboration

Exact package versions should be selected and pinned during project
setup.

## Architecture

The system will use a monorepo containing separate frontend, backend,
and shared packages.

``` text
                    Users / Browser
                          |
                          v
              Next.js Frontend Application
              - Pages and layouts
              - Dashboard and charts
              - TanStack Query
              - Zustand
                          |
                    HTTPS / REST
                          |
                          v
                NestJS Backend API
              - Authentication
              - RBAC and authorization
              - Organizations / tenants
              - Analytics
              - Reports
              - Billing
              - WebSocket gateway
                    /          \
                   v            v
             PostgreSQL        Redis
                |                |
              Prisma          BullMQ
                                 |
                                 v
                         Background Workers
                         - Reports
                         - Aggregation
                         - Notifications
```

### Architectural principles

-   Keep frontend and backend as separate applications.
-   Keep business logic in NestJS services, not UI components.
-   Use shared TypeScript types and validation contracts where
    appropriate.
-   Enforce tenant scope in backend queries and database design.
-   Use database transactions for multi-step operations that must remain
    consistent.
-   Use Redis for cache and queue infrastructure, not as the primary
    source of truth.
-   Keep secrets and credentials on the server.
-   Document external integrations and their required configuration.

## User Roles and Permissions

The initial role model is:

  -----------------------------------------------------------------------
  Role                                Intended access
  ----------------------------------- -----------------------------------
  Super Admin                         Platform-wide administrative
                                      capabilities

  Organization Owner                  Full control over their
                                      organization

  Administrator                       Organization administration within
                                      granted permissions

  Manager                             Assigned team and operational
                                      capabilities

  Analyst                             Analytics and report access

  Viewer                              Read-only access
  -----------------------------------------------------------------------

The final permission matrix must be defined before implementation.
Permissions should be granular enough to control actions such as viewing
analytics, exporting reports, inviting members, changing roles, and
managing billing.

## Multi-Tenant Data Isolation

Tenant isolation is a critical security requirement.

-   Every tenant-owned record must be associated with an organization.
-   Every tenant-scoped API request must establish the user's authorized
    organization context.
-   The backend must verify organization membership and permission
    before accessing tenant data.
-   Queries and background jobs must include the correct tenant scope.
-   WebSocket subscriptions must be authorized per organization.
-   Tests must attempt cross-tenant access and confirm that it is
    rejected.
-   Consider PostgreSQL Row-Level Security as an additional defense
    where appropriate.

Never trust an organization ID supplied by the browser without checking
the authenticated user's membership and permissions.

## Project Structure

Proposed monorepo layout:

``` text
saas-analytics-platform/
|
├── apps/
│   ├── web/                       # Next.js frontend
│   │   ├── public/
│   │   └── src/
│   │       ├── app/               # App Router pages and layouts
│   │       ├── components/        # Shared UI components
│   │       ├── features/          # Feature-specific UI
│   │       ├── hooks/
│   │       ├── lib/
│   │       ├── services/          # API client and services
│   │       ├── stores/            # Zustand stores
│   │       └── types/
│   │
│   └── api/                       # NestJS backend
│       └── src/
│           ├── auth/
│           ├── users/
│           ├── organizations/
│           ├── memberships/
│           ├── permissions/
│           ├── analytics/
│           ├── reports/
│           ├── billing/
│           ├── notifications/
│           ├── audit/
│           ├── websocket/
│           ├── common/
│           └── main.ts
│
├── packages/
│   ├── shared/                    # Shared types and utilities
│   └── config/                    # Shared configuration
│
├── infrastructure/
│   ├── docker/
│   └── deployment/
│
├── docs/
│   ├── architecture.md
│   ├── database-schema.md
│   ├── api.md
│   └── security.md
│
├── .env.example
├── .gitignore
├── package.json
└── README.md
```

This is a proposed structure. It can be adjusted as implementation
decisions are finalized.

## Development Roadmap

Development will proceed in phases. Each phase should be reviewed and
tested before the next begins.

  -----------------------------------------------------------------------
  Phase                   Scope                   Main deliverables
  ----------------------- ----------------------- -----------------------
  01                      Architecture and setup  Monorepo, apps, shared
                                                  packages, tooling

  02                      Database and            Prisma schema,
                          authentication          migrations,
                                                  registration, login,
                                                  sessions

  03                      Organizations and RBAC  Tenants, memberships,
                                                  invitations,
                                                  permissions

  04                      Frontend dashboard      Navigation, layouts,
                                                  overview, analytics UI

  05                      Analytics APIs          Metrics definitions,
                                                  aggregation, filters,
                                                  charts

  06                      Background processing   Redis, BullMQ, workers,
                                                  report jobs

  07                      Subscription and        Plans, entitlements,
                          billing                 billing provider
                                                  sandbox

  08                      Real-time functionality WebSockets, activity
                                                  feed, notifications

  09                      Security and testing    Tenant isolation tests,
                                                  authorization tests,
                                                  E2E tests

  10                      Documentation and       Setup guides, API docs,
                          deployment              production
                                                  configuration
  -----------------------------------------------------------------------

## Getting Started

The following is the intended local setup. Commands may need adjustment
once the monorepo tooling and package manager are selected.

### Prerequisites

-   Node.js LTS
-   npm, pnpm, or another selected package manager
-   PostgreSQL
-   Redis
-   Git

### Installation

``` bash
# Clone the repository
git clone <your-repository-url>

# Enter the project
cd saas-analytics-platform

# Install dependencies
npm install

# Create your local environment file
cp .env.example .env
```

Configure the environment variables, create the development database,
and then run the Prisma migration and seed scripts once they have been
implemented.

``` bash
# Example Prisma commands
npx prisma generate
npx prisma migrate dev
npx prisma db seed
```

Run the frontend, backend, and worker processes using the scripts
defined in the root and application package files.

``` bash
# Example only; actual script names depend on project setup
npm run dev
```

## Environment Configuration

Create a `.env` file for local development. Never commit real secrets.

Example variable names:

``` dotenv
# Application
NODE_ENV=development
WEB_URL=http://localhost:3000
API_URL=http://localhost:4000

# PostgreSQL
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/saas_analytics

# Redis
REDIS_URL=redis://localhost:6379

# Authentication
SESSION_SECRET=replace_with_a_long_random_secret

# Email provider (configure when selected)
EMAIL_PROVIDER_API_KEY=

# Billing provider (configure when selected)
BILLING_SECRET_KEY=
BILLING_WEBHOOK_SECRET=
```

These are placeholders, not working credentials. Actual variable names
and values must match the implemented integrations. Use a secure secret
manager for production deployments.

## Development Guidelines

-   Use TypeScript consistently across frontend and backend.
-   Keep modules focused and maintainable.
-   Prefer reusable UI components and backend services.
-   Validate untrusted input at API boundaries.
-   Use consistent API response and error formats.
-   Add database migrations for schema changes.
-   Include loading, empty, success, and error states.
-   Avoid hardcoded production data and fake integrations.
-   Clearly label seeded demonstration data.
-   Add tests for important business rules and permissions.
-   Document new environment variables and setup requirements.
-   Do not mark a feature complete until its end-to-end workflow has
    been tested.

## Testing

Planned test coverage:

-   **Unit tests:** Services, utilities, validation, calculations, and
    permission rules.
-   **Integration tests:** Database operations, authentication, APIs,
    and queue processing.
-   **Tenant isolation tests:** Attempts to access another
    organization's records.
-   **End-to-end tests:** Registration, organization setup, invitations,
    dashboards, reports, and billing workflows.
-   **Security tests:** Unauthorized requests, invalid sessions, and
    privilege escalation attempts.

Suggested commands once configured:

``` bash
npm run test
npm run test:e2e
npm run lint
npm run typecheck
```

## Security Considerations

Security must be built into the architecture rather than added at the
end.

-   Hash passwords using a suitable password-hashing algorithm.
-   Use secure, HTTP-only cookies for browser sessions where applicable.
-   Apply CSRF protection when required by the chosen authentication
    design.
-   Rate-limit sensitive endpoints.
-   Validate and normalize user input.
-   Enforce authorization on the backend.
-   Protect tenant data in API queries, jobs, exports, and real-time
    events.
-   Keep secrets out of source control and client bundles.
-   Record important administrative and security events.
-   Apply database backups and a recovery plan.
-   Review dependencies and security updates regularly.

## Deployment

The production deployment will require:

-   A frontend hosting environment for Next.js.
-   A backend hosting environment for NestJS.
-   Managed or self-hosted PostgreSQL.
-   Redis infrastructure.
-   A background worker process.
-   HTTPS and secure domain configuration.
-   Environment-specific secrets.
-   Database migration and backup procedures.
-   Logging, monitoring, and error reporting.

The frontend, API, and workers may be deployed independently. Production
readiness must be verified before real customer data or payments are
enabled.

## Contributing

Contributions are welcome once the repository is available.

1.  Create a feature branch.
2.  Keep changes focused.
3.  Follow the existing code style.
4.  Add or update tests.
5.  Update documentation when behavior or configuration changes.
6.  Submit a pull request describing the changes.

## License

A license has not yet been selected. Add a `LICENSE` file before
distributing the project publicly. Until then, do not assume that the
code is open-source or freely reusable.

------------------------------------------------------------------------

## Project Status

This README describes the **planned scope and intended architecture**.
It does not claim that the features, integrations, tests, or deployment
have already been implemented.

**Next milestone:** Finalize the monorepo structure, database schema,
tenant model, and authentication design before implementing the
application.
