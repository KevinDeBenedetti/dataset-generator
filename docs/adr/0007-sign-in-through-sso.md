---
title: "7. Users sign in through SSO only: Hugging Face, GitHub and Google"
---

# 7. Users sign in through SSO only: Hugging Face, GitHub and Google

Supersedes the user sign-in of [ADR 0002](./0002-sign-in-hf-token-and-admin-secrets.md),
whose admin sign-in still holds. Map:
[#346](https://github.com/KevinDeBenedetti/dataset-generator/issues/346).

## Context

ADR 0002 had users sign in with their Hugging Face username and token, and
retired the Infomaniak and GitHub SSO. In practice, pasting a token is how
users sign in to nothing else. It also ties signing in to the one secret
that can write to their Hub account. A user who only wants to explore data
sources has to create a write token first.

The app still publishes with each user's own Hugging Face credential, so that
credential stays mandatory: to publish, not to sign in.

Alternatives considered:

- Keep the token form next to SSO. That leaves two ways in, and the weaker
  one is a long-lived secret typed into a form.
- Sign in with Hugging Face only. That fits the publishing account, but
  users who live in GitHub or Google would need a Hub account before they
  could look around.
- Merge accounts that share an email. It is convenient, but an email
  verified by one provider would open another provider's account.

## Decision

Taken by the owner on 2026-11-29; Google replaced Infomaniak on 2026-11-30.

- Users sign in with a provider button only: Hugging Face (OIDC), GitHub
  (OAuth 2) or Google (OIDC). There is no token form and no password.
- A provider is on when its client id and secret are set in the deployment.
  There is no admin setting for it.
- The **publishing credential** is the Hugging Face sign-in itself (scopes
  `openid profile write-repos`, its refresh token stored encrypted for the
  worker), or a Hugging Face token pasted in Settings. A GitHub or Google user
  adds one before publishing.
- GitHub and Google tokens are dropped once the identity is read, and never
  stored.
- A **linked account** is added explicitly, from Settings, while signed in.
  Accounts are never merged by matching emails.
- The sign-up policy (closed, any account, members of listed Hugging Face
  organisations) applies to every provider. Under the organisations policy,
  a GitHub or Google account opens only once a Hugging Face account of one of
  those organisations is linked to it.
- The admin is unchanged: deployment secrets only (`ADMIN_USERNAME`,
  `ADMIN_PASSWORD_HASH`, TOTP), never SSO.

## Consequences

- Nobody types a write secret to get in, and exploring data sources needs no
  Hub account.
- Publishing can fail for a signed-in user who has no publishing credential
  yet. The app says so and points to Settings.
- Each provider is one more OAuth app to create and keep. Its secrets live in
  the deployment ([#350](https://github.com/KevinDeBenedetti/dataset-generator/issues/350)).
- An organisations policy can leave a GitHub or Google account pending until
  a Hugging Face account is linked, which a closed or open policy never does.
- Accounts made from tokens or passwords before this change move to linked
  accounts ([#302](https://github.com/KevinDeBenedetti/dataset-generator/issues/302)).

Governs: [#321](https://github.com/KevinDeBenedetti/dataset-generator/issues/321), [#348](https://github.com/KevinDeBenedetti/dataset-generator/issues/348), [#349](https://github.com/KevinDeBenedetti/dataset-generator/issues/349),
[#302](https://github.com/KevinDeBenedetti/dataset-generator/issues/302).
