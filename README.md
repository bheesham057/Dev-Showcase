<div align="center">

# Dev-Showcase

**A curated engineering portfolio of 12 full-stack, AI, mobile, IoT, and cloud systems.**

[![Projects](https://img.shields.io/badge/Projects-12-6366F1?style=for-the-badge)](#projects)
[![Status](https://img.shields.io/badge/Status-Active-10B981?style=for-the-badge)](#roadmap)
[![Author](https://img.shields.io/badge/Author-@bheesham057-0F172A?style=for-the-badge&logo=github)](https://github.com/bheesham057)

[Overview](#about) · [Directory](#project-directory) · [Projects](#projects) · [Standards](#development-standards) · [Structure](#repository-structure) · [Roadmap](#roadmap)

</div>

---

## About

**Dev-Showcase** is a multi-domain engineering repository focused on building practical, production-minded software from the ground up—emphasizing clean architecture, reliability, observability, and developer experience.

### Domains Covered

- **Frontend & Full-Stack Web:** Next.js, TypeScript, React, Tailwind CSS, shadcn/ui, multi-tenant systems
- **Backend & API Engineering:** NestJS, FastAPI, event queues, background workers, OpenAPI, workflow orchestration
- **AI & Computer Vision:** RAG pipelines, `pgvector`, OpenCV, YOLO, ML Kit
- **Data & Real-Time Systems:** PostgreSQL, Prisma, Redis, WebSockets / Socket.IO, TimescaleDB
- **Mobile, IoT & Cloud:** Kotlin + Jetpack Compose, ESP32 + MQTT, Docker, Kubernetes, Terraform, GitHub Actions, AWS, Prometheus & Grafana

---

## Project Directory

| # | Project | Domain | Level | Work |
| :-: | :--- | :--- | :--- | :--- |
| 01 | [Music Web Application](#01-music-web-application) | Frontend+PY | Advanced | __ |
| 02 | [SaaS Analytics Platform](#02-saas-analytics-platform) | Full Stack | Advanced | Working.. |
| 03 | [E-Commerce Marketplace](#03-e-commerce-marketplace) | Full Stack | Production | Pending.. |
| 04 | [AI-Powered SaaS Platform](#04-ai-powered-saas-application) | AI Engineering | Advanced |  Pending.. |
| 05 | [Real-Time Project Management Platform](#05-real-time-project-management-platform) | Real-Time Systems | Advanced |  Pending.. |
| 06 | [Personal Finance & Investment Dashboard](#06-personal-finance--investment-dashboard) | Fintech | Advanced |  Pending.. |
| 07 | [TaskFlow — Enterprise Workflow Automation](#07-taskflow--enterprise-workflow-automation) | Backend Engineering | Advanced |  Pending.. |
| 08 | [API Explorer — Developer API Platform](#08-api-explorer--advanced-api-platform) | API Engineering | Advanced |  Pending.. |
| 09 | [PocketTrack — Android Finance App](#09-pockettrack--advanced-android-finance-app) | Mobile Engineering | Advanced |  Pending.. |
| 10 | [SmartScan — Intelligent Recognition Platform](#10-smartscan--intelligent-recognition-platform) | Computer Vision + AI | Advanced |  Pending.. |
| 11 | [IoT Smart Monitoring Platform](#11-iot-smart-monitoring-platform) | IoT + Cloud | Advanced | Pending.. |
| 12 | [DevOps & Cloud Infrastructure Platform](#12-devops--cloud-infrastructure-platform) | DevOps | Advanced |  Pending.. |

---

## Projects

### 01. Music Web Application
`Frontend` · `Next.js` `TypeScript` `Tailwind CSS` `shadcn/ui` `Framer Motion`

A responsive web music player built around smooth playback controls, queue management, and a clean dark-mode interface.

<details>
<summary><strong>Stack & Key Features</strong></summary>

- **Stack:** Next.js, TypeScript, Tailwind CSS, shadcn/ui, Framer Motion, Web Audio / HTML5 Audio APIs, Vercel
- **Features:** Custom audio player bar, playlist & queue management, search & genre filtering, keyboard shortcuts, smooth micro-interactions, dark mode, responsive layout

</details>

---

### 02. SaaS Analytics Platform
`Full Stack` · `Next.js` `NestJS` `PostgreSQL` `Prisma` `Redis` `BullMQ`

A multi-tenant analytics platform with role-based access, background aggregation workers, and interactive reporting dashboards.

<details>
<summary><strong>Stack & Key Features</strong></summary>

- **Stack:** Next.js, TypeScript, TanStack Query, Zustand, Tailwind CSS, shadcn/ui, Node.js, NestJS, PostgreSQL, Prisma, Redis, BullMQ, Recharts
- **Features:** Multi-tenant workspace isolation, RBAC permissions, interactive charts & funnels, subscription billing, async report jobs, live dashboard updates, org & member management

</details>

---

### 03. E-Commerce Marketplace
`Full Stack` · `Next.js` `NestJS` `PostgreSQL` `Prisma` `Redis` `Stripe` `S3`

A multi-vendor commerce platform supporting storefront catalog browsing, seller operations, checkout, and order fulfillment.

<details>
<summary><strong>Stack & Key Features</strong></summary>

- **Stack:** Next.js, TypeScript, Tailwind CSS, shadcn/ui, NestJS, Node.js, PostgreSQL, Prisma, Redis, Stripe, S3-compatible object storage
- **Features:** Multi-vendor storefronts, catalog search & filters, stock/inventory locking, Stripe checkout & webhooks, order lifecycle tracking, seller analytics dashboard, media uploads

</details>

---

### 04. AI-Powered SaaS Application
`AI Engineering` · `Next.js` `FastAPI` `OpenAI API` `LangChain` `pgvector` `Redis` `Docker`

An AI workspace combining conversational chat, document ingestion, and semantic retrieval over user-uploaded files.

<details>
<summary><strong>Stack & Key Features</strong></summary>

- **Stack:** Next.js, TypeScript, Python, FastAPI, OpenAI API, LangChain, PostgreSQL (`pgvector`), Redis, Docker
- **Features:** Streaming assistant responses, RAG document search with citations, multi-session chat history, file upload & chunking pipeline, token/usage quotas, structured prompt guardrails

</details>

---

### 05. Real-Time Project Management Platform
`Real-Time Systems` · `Next.js` `NestJS` `PostgreSQL` `Prisma` `Redis` `Socket.IO`

A collaborative workspace for teams to organize sprints, move cards on Kanban boards, and sync state live across clients.

<details>
<summary><strong>Stack & Key Features</strong></summary>

- **Stack:** Next.js, TypeScript, Tailwind CSS, NestJS, PostgreSQL, Prisma, Redis, Socket.IO, WebSockets
- **Features:** Interactive Kanban boards, instant task & status sync, threaded comments, real-time notifications, role permissions, audit/activity feed

</details>

---

### 06. Personal Finance & Investment Dashboard
`Fintech` · `Next.js` `NestJS` `PostgreSQL` `Prisma` `Redis` `Recharts`

A personal finance hub for tracking cash flow, monthly budgets, transactions, and investment performance.

<details>
<summary><strong>Stack & Key Features</strong></summary>

- **Stack:** Next.js, TypeScript, Tailwind CSS, shadcn/ui, NestJS, PostgreSQL, Prisma, Redis, Recharts, Financial Data APIs
- **Features:** Spending & savings analytics, budget targets & alerts, portfolio & watchlists, automated transaction categorization, monthly statements, interactive charts

</details>

---

### 07. TaskFlow — Enterprise Workflow Automation
`Backend Engineering` · `Next.js` `FastAPI` `NestJS` `PostgreSQL` `BullMQ` `Temporal` `Docker`

A durable workflow and job orchestration engine for multi-step pipelines, human approvals, retries, and scheduled tasks.

<details>
<summary><strong>Stack & Key Features</strong></summary>

- **Stack:** Next.js, TypeScript, Python, FastAPI, NestJS, PostgreSQL, Redis, BullMQ, Temporal, Docker
- **Features:** DAG/step workflow execution, cron & delayed schedules, dependency resolution, approval gates, immutable audit trails, webhook/API connectors, fault-tolerant retries

</details>

---

### 08. API Explorer — Developer API Platform
`API Engineering` · `Next.js` `Monaco Editor` `NestJS` `PostgreSQL` `Redis` `OpenAPI` `Docker`

A browser-based API client and workspace for authoring requests, managing environments, and inspecting responses.

<details>
<summary><strong>Stack & Key Features</strong></summary>

- **Stack:** Next.js, TypeScript, Monaco Editor, Node.js, NestJS, PostgreSQL, Redis, OpenAPI / Swagger, Docker
- **Features:** HTTP request builder & runner, organized collections, auth profiles (Bearer, API key, OAuth), environment variables, formatted response/header viewer, OpenAPI import, execution history

</details>

---

### 09. PocketTrack — Android Finance App
`Mobile Engineering` · `Kotlin` `Jetpack Compose` `Room` `Hilt` `Retrofit` `WorkManager`

An offline-first Android expense and budget tracker built with modern Jetpack architecture and background sync.

<details>
<summary><strong>Stack & Key Features</strong></summary>

- **Stack:** Kotlin, Jetpack Compose, Android Architecture Components (MVVM/UDF), Room, Hilt, Retrofit, WorkManager
- **Features:** Offline-first local persistence, quick expense logging, background sync with conflict handling, category & trend analytics, budget reminders, encrypted local storage

</details>

---

### 10. SmartScan — Intelligent Recognition Platform
`Computer Vision + AI` · `Python` `FastAPI` `OpenCV` `YOLO` `ML Kit` `PostgreSQL` `Redis` `Docker`

A visual recognition service for detecting objects, reading codes/barcodes, and running inference pipelines via API.

<details>
<summary><strong>Stack & Key Features</strong></summary>

- **Stack:** Python, FastAPI, OpenCV, YOLO, Google ML Kit, PostgreSQL, Redis, Docker
- **Features:** QR & barcode decoding, image preprocessing & detection, object & product recognition, scan event analytics, REST API endpoints for client apps

</details>

---

### 11. IoT Smart Monitoring Platform
`IoT + Cloud` · `C++` `ESP32` `MicroPython` `MQTT` `FastAPI` `TimescaleDB` `React` `Docker`

An end-to-end telemetry system connecting ESP32 hardware nodes over MQTT to a time-series backend and live dashboard.

<details>
<summary><strong>Stack & Key Features</strong></summary>

- **Stack:** C++ (ESP32), MicroPython, MQTT, Python, FastAPI, TimescaleDB, React, TypeScript, Docker
- **Features:** Live sensor telemetry ingestion, MQTT pub/sub broker integration, time-series historical queries, device registry & health status, threshold alerts, real-time web charts

</details>

---

### 12. DevOps & Cloud Infrastructure Platform
`DevOps` · `Docker` `Kubernetes` `Terraform` `GitHub Actions` `AWS` `Prometheus` `Grafana` `Nginx`

Infrastructure-as-code, container orchestration, CI/CD pipelines, and observability stacks for repeatable deployments.

<details>
<summary><strong>Stack & Key Features</strong></summary>

- **Stack:** Docker, Kubernetes, Terraform, GitHub Actions, AWS, Prometheus, Grafana, Nginx
- **Features:** Multi-stage container builds, Kubernetes manifests/workloads, Terraform IaC modules, automated CI/CD checks & rollouts, reverse proxy & TLS routing, metrics dashboards & alerting

</details>

---

## Development Standards

Across every project in this repository, I aim to maintain:

- **Code & Architecture:** Clean modularity, strict typing, clear boundaries, and readable documentation
- **Security & Reliability:** Input validation, proper authn/authz, secrets via environment config, graceful error handling
- **Performance & Ops:** Indexed queries, caching where warranted, automated tests, and reproducible local/cloud setups

---

## Repository Structure

```text
Dev-Showcase/
├── README.md
├── 01-music-web-app/
├── 02-saas-analytics/
├── 03-ecommerce-marketplace/
├── 04-ai-saas/
├── 05-project-management/
├── 06-finance-dashboard/
├── 07-taskflow-automation/
├── 08-api-explorer/
├── 09-pockettrack-android/
├── 10-smartscan/
├── 11-iot-monitoring/
└── 12-devops-infrastructure/