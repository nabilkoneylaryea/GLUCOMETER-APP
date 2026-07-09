# Project Context

This file captures the working context for future agents and contributors. It should be updated whenever product direction, architecture, or major implementation decisions change.

## Repository

- GitHub repo: `nabilkoneylaryea/GLUCOMETER-APP`
- Local checkout: `/Users/nabil/Dev/web/GLUCOMETER-APP`
- Current project state: early scaffold for a locally runnable MVP

## Product Intent

GLUCOMETER-APP is a glycemic intelligence app. The goal is to help a user understand the likely blood glucose impact of a meal before or after eating.

The user should eventually be able to:

- Type in a meal.
- Upload or take a food photo.
- Review glycemic index, glycemic load, nutrition assumptions, and estimated glucose impact.
- Adjust assumptions like portion, cooking method, ripeness, fiber, fat, vinegar, and processing level.
- Log what actually happened after eating.
- Build personal intuition over time from feedback.

The product should feel like an educational glucose intuition tool, not a diagnostic or treatment product.

## Source Prototype

The initial code came from a PDF containing a single-file FastAPI prototype called `KoneyGlucometer`.

That prototype included:

- A built-in glycemic index table.
- Glycemic load calculation.
- Preparation and portion adjustments.
- Clarifai food image recognition.
- Nutritionix nutrition lookup.
- Per-user Bayesian Ridge learning.
- Feedback logging.
- Community model aggregation.
- Basic user profiles.

We decided to treat that as source inspiration, not production-ready code.

## Design Principles

The strongest agreed principles are:

- Inform, do not diagnose.
- Show confidence clearly.
- Make the reasoning visible.
- Let personal data matter more over time.
- Reduce meal logging friction.
- Treat food neutrally, without shame language.
- Prefer actionable comparisons over bare scores.
- Protect health data by default.
- Design for messy real meals, not perfect examples.
- Build the feedback loop into the product.

North star:

> Help people build intuition about their own glucose response, without fear, shame, or false certainty.

## Known Gaps In The Prototype

The prototype does not yet fully satisfy:

- Privacy and health data protection.
- Authentication or user authorization.
- Confidence modeling across all analysis sources.
- Structured explanations for results.
- Real mixed-meal handling.
- Production storage.
- Production safety language.
- Robust external API failure handling.

These should shape the architecture early.

## MVP Direction

The recommended MVP is a locally runnable web app with a functioning backend.

Authentication is intentionally out of scope for now.

MVP should include:

- Text meal analysis.
- Manual meal/item entry.
- Local glycemic index lookup.
- Local fallback nutrition data.
- Glycemic load and estimated glucose rise range.
- Confidence metadata.
- Explanation steps.
- Editable assumptions and recalculation.
- Feedback logging.
- Local history.
- Safety language.

Photo upload can be added after the core loop is stable. It should not block the first working MVP.

## Minimum Viable Interaction Design

First screen should be the actual analysis workflow, not a marketing page.

Text flow:

1. User types a meal.
2. User clicks Analyze.
3. App shows a loading state.
4. Results show glycemic category, estimated glucose rise range, confidence, and explanation.
5. User adjusts assumptions.
6. User recalculates.
7. User optionally logs observed glucose response.

Photo flow, later:

1. User uploads or takes a food photo.
2. App shows an image preview.
3. App shows recognition loading state.
4. App displays the top food guess and confidence.
5. User can accept or correct the food name.
6. App runs the same analysis flow as text/manual entry.

Low-confidence results should invite correction instead of failing silently.

## Architecture Direction

Initial scaffold:

```text
backend/
  app/
  tests/
  pyproject.toml
  .env.example

frontend/
  src/
  package.json

docs/
  context.md
  mvp.md

.gitignore
README.md
```

Backend:

- FastAPI.
- SQLite for local history and feedback.
- Structured response objects for confidence and explanations.
- Local fallback mode when Nutritionix or Clarifai keys are absent.

Frontend:

- Vite + React + TypeScript.
- Calm, practical interface.
- No shame or alarmist food language.
- Dense enough to be useful, simple enough for daily logging.

## Current Build Recommendation

Start with text/manual analysis plus explainability and confidence.

Then add:

1. Local history and feedback loop.
2. Frontend controls for assumptions.
3. Recalculation and comparison views.
4. Optional external nutrition lookup.
5. Optional image recognition.

## Safety Position

The app must clearly state that predictions are educational estimates only. It should not provide medical instructions, insulin dosing advice, diagnosis, or treatment recommendations.

