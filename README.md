# Pariksha Desk

Notifications, admit cards, answer keys, results, score cards, cut-offs, syllabus and dates
for central and state competitive exams in India. Static site, refreshed every hour. No server, no paid API.

## Go live
1. Push this folder to a GitHub repository on the `main` branch (public, so Pages and Actions are free).
2. Settings > Pages > Source: **GitHub Actions**.
3. Actions > "Refresh and publish" > Run workflow. After that it runs by itself every hour.

## What refreshes, and what does not
| Part | How it changes |
|---|---|
| Latest updates | Hourly. `scripts/update.py` reads Google News feeds (Bing News if that fails) for each exam, plus notice pages of official bodies |
| Key dates, cut-off table, syllabus, state directory | By hand. Edit `scripts/make_catalogue.py`, and the next run publishes it |

Items are sorted into types by words in the headline, so a few will be misfiled.
Many Indian government sites refuse visitors from outside India. GitHub's servers are abroad, so some
official pages may show as "not readable" on the site; the news feeds still cover those exams.
Google News feeds are offered for personal, non-commercial reading. Check the terms before adding advertising.

## Run locally
    python3 scripts/update.py
    python3 -m http.server -d site 8000
