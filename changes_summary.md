# Summary of Changes — Airline Network Copilot

## What we changed and why

We updated three files:

1. **`retrieval.py`** (backend) — the part of the app that decides what background information to give the AI before it answers a question.
2. **`service.py`** (backend) — the part that talks to the AI and tells it how to behave.
3. **`app.py`** (frontend) — the Streamlit dashboard, including the home page that visitors see first.

The goal was to fix two real product problems and significantly strengthen the landing page so it actually pitches the product instead of just showing features:

- Queries like *"Suggest routes from Dallas to Rome"* didn't work properly, because the app only understood three-letter airport codes (like FCO), not city names.
- Queries like *"Suggest routes from India to Italy"* returned UNKNOWN for every airport — the AI was being too cautious and refusing to pick specific airports.
- The home page was visually polished but didn't communicate the business problem, the target customer, or the value of the product — things our project rubric explicitly requires.

All three problems are now fixed. Details below.

---

## Part 1 — Changes to `retrieval.py`

### What this file does, in one sentence

Before the AI answers anything, this file pulls useful facts from our data files (airport profiles, fleet info, competition info) so the AI has real context to work with — like a research assistant gathering notes before a meeting.

### Change 1: The app no longer crashes if a data file is broken

**Before:** If one of our JSON data files was missing or had a typo, the app would crash on startup. Nobody could use it until someone fixed the file.

**After:** If a file is missing or broken, the app writes a warning to the logs, treats that file as empty, and keeps running. The user might get a slightly less detailed answer, but the app stays up.

**Why this matters:** services should not die because of one bad character in a config file.

### Change 2: The app now understands city and country names

This is the biggest improvement.

**Before:** The app only recognized three-letter IATA airport codes. If you typed *"Rome"*, the app didn't know that meant FCO (Rome's main airport). It would look for the literal word "ROME" in our airport list, find nothing, and pass no context to the AI.

**After:** We added two lookup tables inside the file:

- A **city table** with about 50 cities → their airport codes. Example: "Rome" → FCO and CIA. "New York" → JFK, LGA, and EWR.
- A **country table** with about 20 countries → their major airports. Example: "Italy" → FCO, MXP, LIN, and others. "India" → DEL, BOM, BLR, MAA, HYD.

Now when the user mentions a city or country, the app automatically figures out which airports they could be talking about and looks up the relevant data for each one.

**Why this matters:** real users talk in city and country names, not airport codes. We meet them where they are.

### Change 3: Smarter route matching

The competition data file has entries like "DFW-FCO" (Dallas to Rome). Previously, this entry could get pulled into the AI's context even if the user only mentioned Rome and not Dallas — which was confusing.

**After:** A route entry like "DFW-FCO" is now only used when **both** airports (Dallas AND Rome) are relevant to the question. This keeps the AI focused on what the user actually asked.

### Change 4: Small but useful fixes

- **No more false matches inside other words.** The old code might have thought "DCA" (Reagan National Airport) was mentioning "DC" (Washington). Now we only count exact word matches.
- **More fleet keywords.** Queries mentioning 777, A350, A380, "widebody", or "transatlantic" now trigger the fleet specs to be included — not just queries mentioning "787" or "long-haul."

---

## Part 2 — Changes to `service.py`

### What this file does, in one sentence

This file runs the four-step AI workflow (market brief → fleet check → competition scan → final synthesis) and tells the AI exactly how to behave at each step.

### The change: handling country-level questions

We updated the instructions in **Step 4** (the final step where the AI puts everything together and returns route recommendations).

**Before, the instruction to the AI was, in plain words:**

> "If you're not sure which specific airport the user meant, say UNKNOWN and ask them to clarify."

This sounded reasonable but caused problems. When a user asked *"Suggest routes from India to Italy"*, the AI thought: *"Well, India has many airports and Italy has many airports — I'm not 100% sure which ones to pick — better say UNKNOWN to be safe."*

The result: every route came back as UNKNOWN → UNKNOWN. The map showed nothing. The user got nothing useful.

**After, the instruction is:**

> "If the user mentions a country or region (like 'India' or 'Italy' or 'Europe') instead of a specific airport, pick 2-3 major hub airports for each country and use those. Note in your response that you made these assumptions. Only say UNKNOWN if the user named a very specific airport that you genuinely cannot identify."

The AI now picks sensible defaults — for India it will use DEL, BOM, and BLR; for Italy it will use FCO and MXP — and explicitly tells the user "I picked these airports because you mentioned the country, not a specific airport."

**Why this matters:** real planning conversations start broad ("we want to fly to Italy") and then narrow down. The AI is now useful at every stage of that conversation, not just when the user already knows the IATA codes.

---

## Part 3 — Changes to `app.py`

### What this file does, in one sentence

This is the Streamlit frontend — everything the user sees in the browser, including the home/landing page and the route analysis dashboard.

### Why we changed it

Unlike Parts 1 and 2, this change is about **how we present the product**, not about how the AI behaves. The project rubric (Slide 32 of the assignment brief) gives 20 of 100 points for the landing page and product demo, and explicitly requires that the page communicate:

- the **business problem**,
- the **target customer**,
- the **AI solution and value proposition**, and
- the **key product features and business outcomes**.

The old home page had a beautiful animated hero and three feature cards — but it never named the problem, never said who it was for, and didn't differentiate us from a generic AI chatbot. The new home page fixes all of that.

### What the new home page contains

The hero (the animated planes flying along curved routes) is **unchanged** — it looked great. We added four new sections beneath it:

1. **The problem.** A short panel that names the real pain network planners face today: hours of analyst time spent assembling preliminary route briefs that often get thrown away. Ends with a green "Built for…" pill that names the target customer (network planning analysts, route development teams, airports, tourism authorities).

2. **How it works.** A horizontal 4-step flow diagram (Market Brief → Fleet & Ops Check → Competition Scan → Synthesis) that visually walks visitors through our agentic AI workflow. This section does double duty — it explains the product AND pre-empts the "isn't this just a chatbot?" critique by showing the structure.

3. **What you get.** The three feature cards from before, but rewritten in outcome language. "Market & demand" became "Triage faster"; "Fleet & operations" became "Fleet feasibility in seconds"; "Risk & competition" became "See risks before commitment." Same information, but now framed as the business benefit, not the technical feature.

4. **What makes it different.** Three new cards that explain why this is not a generic GPT wrapper: grounded retrieval over our own data, schema-enforced output with validated airport codes, and the optional OpenSky real-traffic integration.

5. **Call to action.** A centered "Try the dashboard →" button that takes the visitor straight to the Route Analysis page.

### Other things to know

- The dashboard, sidebar, route map, history selector, and JSON download are **all unchanged**. The only edits were in the home page rendering and the CSS that supports it.
- The new sections respect the existing dark theme and cyan-accent color palette. They look like they belong, not like they were bolted on.
- All new visual elements have a `prefers-reduced-motion` fallback for accessibility — animations turn off for users who've set that preference in their OS.

**Why this matters:** the home page is the first impression for anyone evaluating the project — the instructor grading us, classmates reviewing the demo, or any future stakeholder. The old page showed *what the tool does*; the new page tells a *story* about why it matters.

---

## What these changes mean for users

| Query / scenario | Before | After |
|---|---|---|
| "Routes from DFW to Rome" | No context found (didn't know Rome = FCO) | Full context, real route recommendations |
| "Suggest routes from India to Italy" | Every route returned UNKNOWN → UNKNOWN | Real airport pairs like DEL → FCO with an assumption note |
| Broken data file | App crashes on startup | App logs a warning and keeps running |
| First visit to the home page | "Nice animation. What does this thing do?" | Clear story: problem → solution → outcomes → try it |

## What we did NOT change

- The four-step AI workflow is unchanged.
- The JSON response format is unchanged.
- The data files themselves (`airport_profiles.json`, `fleet_specs.json`, `competition_snapshot.json`) are untouched.
- The Route Analysis dashboard page, sidebar, route map rendering, history selector, and JSON download are all untouched.
- The animated hero on the home page is untouched.

## Files modified

- `backend/app/retrieval.py` — full rewrite, same external interface
- `backend/app/service.py` — small edit to the `STEP4_SYNTHESIS_PROMPT` text block only
- `app.py` (frontend) — added CSS for the new landing-page sections and replaced `render_home()` with the new version. Nothing else in this file changed.

## How to test it

After pulling the changes and restarting both the backend and the Streamlit app, do these four checks:

1. **Visit the home page** — you should see the new sections (The problem, How it works, What you get, What makes it different, and the "Try the dashboard" button). The animated hero should still look the same as before.
2. *"Suggest routes from DFW to Italy"* — should return route candidates ending in FCO or MXP, with an assumption note explaining the airports were chosen as representative hubs.
3. *"Evaluate DFW to Rome market potential"* — should return the DFW-FCO route with full competition context.
4. *"Suggest routes from India to Italy"* — should return real airport pairs, not UNKNOWN.

If any of these still return UNKNOWN, empty results, or a broken-looking home page, something didn't deploy correctly — flag it and we'll dig in.
