# RealSaathi — Engineering case study

A high-level public technical overview of a mobile-first social communication product. This document describes architecture and development focus rather than exposing proprietary implementation.

## Product scope

Native Android user and host experiences, real-time calling, direct messaging, notifications, wallet and verification workflows, and administrative operations.

## Stack

Kotlin / Android SDK, Firebase Authentication and Cloud Messaging, Supabase / PostgreSQL, Stream Video SDK, Vite-based admin dashboard.

## Architecture decisions

- Keep call lifecycle transitions explicit and avoid duplicate joins.
- Handle incoming calls and notifications across Android lifecycle states.
- Enforce database access policies and server-side authorization.
- Treat wallet and withdrawal state transitions as auditable business workflows.
- Separate user, host and administrator responsibilities.

## Quality assurance

Audio call acceptance, rejection, cancellation and timeout behavior have been tested in development. Background and lock-screen handling require device-specific validation; video calling, billing and production behavior remain subject to further QA.

## Security and privacy

This public case study intentionally excludes API keys, tokens, private source code, database records, production endpoints and confidential operating details.

[Product website](https://realsaathi.in) · [Back to profile](../README.md)
