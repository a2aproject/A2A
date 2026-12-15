---
date: 2026-12-15
author: A2A Protocol Community
slug: become-an-a2a-partner
categories:
  - Announcements
---

# How to become an A2A partner

The [A2A partners page](../../partners.md) lists companies that use A2A in real products. This post covers who qualifies, what we check, and how to get your pull request merged on the first try.

<!-- more -->

## Who qualifies

You qualify if your product uses A2A in one of two ways:

1. **You run a platform for A2A agents.** Your users build, host, find, or connect A2A agents on your platform, and use them to reach your services. Examples: an agent marketplace, a hosting or orchestration platform, a gateway.
2. **Your product offers its features over A2A.** Your product exposes an A2A agent, so your customers' agents can call it when they need it. Example: a SaaS product that publishes an Agent Card so other agents can check stock, place orders, or read account data.

Either way, A2A is part of how your customers get value from your product. You get more from A2A, and you help it reach more real problems.

These don't qualify:

- Personal projects or a GitHub repository on its own.
- New protocols or standards. Propose those as A2A extensions in a GitHub issue.
- Sites where visitors hit a login screen before they can see what you offer.

## What we check

- **A public landing page** that explains your A2A offering without a login.
- **Public proof of A2A use**, such as a docs page, blog post, or press release that mentions A2A.
- **An Agent Card** (if you have one) at `/.well-known/agent-card.json` that advertises A2A 1.0. You can keep 0.3 as a second interface for older clients.

We test cards with the [A2A CLI](https://github.com/a2aproject/a2a-cli):

```bash
a2a card get -a https://your-company.com
```

Run it yourself first and paste the output into your PR. It's the fastest way to get approved.

## How to apply

1. Fork [a2aproject/A2A](https://github.com/a2aproject/A2A) and add one line to `docs/partners.md`, in alphabetical order: `- [Your Company](https://your-company.com)`.
2. Open a PR titled `docs: add <Company> to partners list`.
3. Fill in the partner section of the PR template: a one-sentence description, your proof link, your Agent Card URL, and the CLI output.
4. Reply to reviewer questions within 14 days. Inactive PRs are marked stale and then closed.

The full checklist is in the [Partner PR Guide](https://github.com/a2aproject/A2A/blob/main/PARTNER_GUIDE.md).

## Why PRs stall

- The link goes to a login page.
- The submission is a personal project.
- There's no public proof of A2A use.
- The Agent Card only advertises 0.3.
- A link fails the automated link check.
- Someone already opened a PR for the same company.

## Staying listed

We check partner links automatically and clean up the list regularly. If your domain or URL changes, open a PR to update your entry. Dead links are removed without notice.
