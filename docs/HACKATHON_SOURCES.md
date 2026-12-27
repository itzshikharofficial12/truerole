# Hackathon sources: who allows access

Owner: Dev 3 · Checked 27 Dec 2026

Which platforms let TrueRole collect their listings automatically. Rule 1 in [PLAN.md](PLAN.md) allows public
APIs, permitted feeds and admin imports only. This is our reading of each site's own pages, not legal advice.

## Result

**No major hackathon platform clearly allows it today.** Launch with the admin import, and ask three platforms
for permission now.

| Platform | Verdict | Why |
|---|---|---|
| Devpost | **No** | [Terms](https://info.devpost.com/legal/devpost/terms-of-service) forbid automated access to the site and its data. Its site has a JSON address that scrapers use, but we found no official documentation for it |
| Kaggle | **No** | There is an [official API tool](https://github.com/Kaggle/kaggle-api), but the [terms](https://www.kaggle.com/terms) limit use to personal, non-commercial use, not for a third party, and forbid copying content |
| Unstop | **Ask first** | Already our rule: written permission needed. No public API documentation found. Its [terms page](https://unstop.com/terms-and-conditions) showed no terms text when we opened it |
| MLH | **Ask first** | [Terms](https://www.mlh.com/terms) allow personal, non-commercial use and need written consent to republish. No documented API found. Its [2027 season](https://www.mlh.com/seasons/2027/events) lists events in Jaipur and Pune |
| Devfolio | **Ask first** | No listings API found. Its official [MCP server](https://guide.devfolio.co/docs/guide/devfolio-mcp) needs a user's sign-in and is for that user's own submissions. We found no scraping clause in its [terms](https://devfolio.co/terms-of-use), but silence is not permission, and its `robots.txt` says bulk data collectors are not allowed |
| HackerEarth | **Ask first** | [Terms](https://www.hackerearth.com/terms-of-service) forbid republishing content that is not yours. No listings API found |
| TAIKAI | **Unknown** | Its [MCP server](https://taikai.network/blog/inside-taikai-mcp-toolkit-use-cases) can list hackathons, but the terms page did not load, so we could not check reuse |
| CTFtime | **Ask first** | [Public API](https://ctftime.org/api/), but only for "data analysis and mobile applications", and not for clones. Security contests only |
| CLIST | **Yes, with conditions** | [Terms](https://clist.by/terms/) offer a free API for personal, educational and community projects. Coding contests, not hackathons |
| Hack Club | **Yes, but a poor fit** | [Open API](https://hackathons.hackclub.com/data/) that only asks for credit and a link. The events are for high-school students; of 15 listed as upcoming, none was in India |

DoraHacks answered with a human check, so it was not examined. LinkedIn is ruled out by `PLAN.md`.

## The one usable API: CLIST

- Covers contests from 135 sites, including Codeforces, LeetCode, CodeChef and Newton School's own site
- Needs a free account and an API key, kept in `.env`; 10 requests a minute
- We must credit CLIST where the data is shown, cache results, and not offer it as a competing feed
- It fits our `competition` type, not `hackathon`

It would add many short weekly contests, which may bury real opportunities. If the team wants it, limit it to
chosen sites. It also lists contests from Kaggle, HackerEarth and CTFtime; leave those out, because their own
terms are stricter.

## Recommendation

1. Launch hackathons through the admin import. This is the fallback already in `PLAN.md` §7.
2. Ask Unstop, Devfolio and MLH for permission this week. Replies may take longer than the project has.
3. Build a collector only after a written yes. Save the reply and link it here.
4. Decide as a team whether coding contests belong in TrueRole. If yes, CLIST is the first collector.

An admin adding a hackathon by hand should write the summary in their own words and link to the official page,
not paste the platform's text.

## Message to send

> Hello, we are students at Newton School of Technology building TrueRole, a free, non-commercial portal that
> helps our students find hackathons and internships. We would like to list your public hackathons: title,
> organiser, dates, registration deadline and a link to your page, where students would register. We would credit
> you, and we would not copy descriptions or any participant data. Do you have an API or feed we may use, or
> would you give us written permission to read your public listings once a day?

## How this was checked

We read each platform's own terms, API pages and `robots.txt` on 27 Dec 2026, plus a web search for official
APIs. "Not found" means we did not find one, not that none exists. Check the terms again before writing a
collector.
