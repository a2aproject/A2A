---
date: 2026-12-15
author: A2A Protocol Community
slug: become-an-a2a-partner
categories:
  - Announcements
---

# How to become an A2A partner

More than 150 companies are now listed on the [A2A partners page](../../partners.md), and the list grows every week. If your product uses A2A, you can join them. This guide shows you how to check you're ready, open the pull request, and get it merged on the first review.

<!-- more -->

## Who can join

Partners use A2A in a product that real customers use. That usually means one of two things:

- **You run a platform for A2A agents.** Your users build, host, find, or connect A2A agents with your product. Examples: an agent marketplace, a hosting platform, an agent gateway.
- **Your product offers its features over A2A.** You publish an A2A agent, so your customers' agents can use your service when they need it. Example: a store that lets agents search products and place orders.

In both cases A2A helps your customers get work done, and your product helps A2A solve more real problems.

These don't qualify:

- Personal projects, or a GitHub repository with no product behind it.
- A new protocol or standard. Propose it as an A2A extension in a GitHub issue instead.
- A site that shows a login screen before visitors can see what you offer.

## Before you open a pull request

Check these three things. Most rejected pull requests miss one of them.

### 1. A public landing page

Open your link in a private browser window. Someone with no account should be able to see what your product does and how it uses A2A.

### 2. Public proof that you use A2A

Link to a docs page, blog post, or press release that mentions A2A. A page that shows how your users connect to your agent is the best proof.

### 3. A working Agent Card (if you publish an agent)

Serve your card at `/.well-known/agent-card.json` and advertise A2A 1.0. You can keep a 0.3 interface alongside it for older clients.

Test it with the [A2A CLI](https://github.com/a2aproject/a2a-cli), the same tool reviewers use:

```bash
brew tap a2aproject/a2a-cli https://github.com/a2aproject/a2a-cli
brew install a2a

a2a card get -a https://your-company.com
```

On Windows, run `winget install a2aproject.a2acli`. A good result lists your agent's name, skills, and an `A2A v1.0` interface:

```text
Interfaces:
  JSONRPC (A2A v1.0)     https://your-company.com/a2a
```

Paste this output into your pull request. It's the fastest way to get approved.

## Open the pull request

1. Fork [a2aproject/A2A](https://github.com/a2aproject/A2A).
2. Add one line to `docs/partners.md`, in alphabetical order:

    ```markdown
    - [Your Company](https://your-company.com)
    ```

3. Open a pull request titled `docs: add Your Company to partners list`.
4. Fill in the **Partner PRs** section of the template:
    - One sentence on what your product does with A2A.
    - Your proof link.
    - Your Agent Card URL and the `a2a card get` output.
5. Reply to review comments within 14 days. Pull requests with no activity are marked stale and then closed.

The full checklist is in the [Partner PR Guide](https://github.com/a2aproject/A2A/blob/main/PARTNER_GUIDE.md).

## Stay listed

We check partner links automatically and remove dead ones without notice. If your domain or landing page changes, open a pull request to update your entry.

## Thank you

Every partner makes A2A more useful for the next developer. Thank you for building with A2A, and welcome to the community.
