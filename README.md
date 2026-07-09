# GLUCOMETER-APP

GLUCOMETER-APP is an early-stage glycemic intelligence project for estimating how food may affect a person's blood glucose. The goal is to combine food recognition, nutrition lookup, glycemic index data, glycemic load calculations, and user feedback into a practical tool that becomes more personalized over time.

The initial code prototype is a FastAPI backend called `KoneyGlucometer`. It is currently designed as an API-first service that can analyze food from text input or images, calculate glycemic impact, and learn from observed glucose responses.

## Product Vision

The app should help a user answer questions like:

- What is the likely glycemic impact of this meal?
- How much does portion size change the expected glucose response?
- Does cooking method, ripeness, fiber, fat, or processing level meaningfully change the estimate?
- What does my own glucose history suggest will happen after I eat this?
- How does my response compare with broader community patterns?

The long-term direction is a user-facing meal analysis and glucose prediction app. A person should be able to type in a meal, upload a food photo, or log what they ate, then receive a clear estimate of glycemic index, glycemic load, nutrition data, and predicted glucose rise. After eating, they can provide real glucose feedback so the system improves for that individual.

## Current Prototype

The prototype backend includes these major capabilities:

- Built-in glycemic index lookup table for common foods.
- Glycemic load calculation using carbohydrates and portion size.
- Adjustment logic for cooking method, ripeness, fiber, fat, vinegar, and whole-vs-processed food state.
- Nutrition lookup through Nutritionix.
- Food image recognition through Clarifai.
- Per-user glucose response prediction using a Bayesian Ridge regression model.
- Feedback endpoints for logging observed glucose changes after meals.
- Community-level aggregation of food response observations.
- Basic user profile storage.

The first implementation uses simple local JSON files for persistence. That is useful for prototyping, but the project will eventually need a real database, authentication, better validation, privacy controls, and production-grade deployment structure.

## Core Concepts

### Glycemic Index

Glycemic index estimates how quickly a carbohydrate-containing food raises blood glucose compared with a reference. The prototype stores a small local table of GI values for common grains, fruits, legumes, dairy products, drinks, snacks, and proteins.

### Glycemic Load

Glycemic load combines glycemic index with the amount of available carbohydrate in a serving:

```text
GL = (GI * available carbohydrate in grams) / 100
```

This is more useful than GI alone because portion size matters. A high-GI food in a very small serving may have a lower practical effect than a medium-GI food in a large serving.

### Food Adjustments

The prototype adjusts estimates based on factors that can affect glucose response, including:

- Cooking method.
- Fruit ripeness.
- Portion size.
- Fiber content.
- Fat content.
- Vinegar or acid addition.
- Whether the food is whole, ground, or processed.

These adjustment rules are heuristic and should be treated as estimates, not medical conclusions.

### Personalization

The project is designed to become more useful as a user logs real outcomes. The personal model currently blends a population-style baseline with the user's own feedback history. Over time, the system should learn that different people can respond differently to the same meal.

Example feedback loop:

1. User logs or photographs a meal.
2. App estimates nutrition, GI, GL, and predicted glucose rise.
3. User later records the observed glucose change.
4. The system updates the user's personal model.
5. Future predictions become more individualized.

### Community Learning

In addition to individual learning, the prototype stores aggregate observations by food. This can support broad community statistics, such as the average observed glucose response for a specific food, while keeping the door open for privacy-preserving approaches later.

## Expected API Areas

The prototype code points toward these API areas:

- Health check and API metadata.
- Glycemic index lookup.
- Full GI table browsing and filtering.
- Glycemic load calculation.
- Nutrition lookup and automatic glycemic analysis.
- Food image analysis.
- Feedback submission and history.
- Community glycemic response stats.
- User profile management.
- Reference endpoints for cooking methods, ripeness levels, and GI/GL categories.

## Important Notes

This project is not a medical device and should not be treated as medical advice. Any glucose prediction feature should be presented as educational decision support only. Production use would require careful clinical review, safety language, privacy protections, regulatory consideration, and strong data security.

The current code should be treated as a prototype foundation. The next major work is to turn it into a clean repository with organized backend modules, tests, configuration management, documentation, and eventually a frontend experience.

## Roadmap

Near-term project setup:

- Add the prototype backend code to the repository.
- Split the single-file prototype into maintainable modules.
- Add dependency and environment configuration.
- Add tests for GI lookup, GL calculation, adjustment logic, and feedback learning.
- Add local development instructions.
- Add API examples.

Later product work:

- Add persistent database storage.
- Add user authentication.
- Add a polished web or mobile interface.
- Improve food matching and nutrition confidence handling.
- Add privacy-aware analytics and community learning.
- Add deployment infrastructure.

## Status

This repository is at the beginning of the project. The current scaffold is a local MVP foundation for text/manual meal analysis, result explanations, confidence metadata, feedback logging, and local history.

## Project Notes

- Working context for future agents lives in [`docs/context.md`](docs/context.md).
- The current MVP plan lives in [`docs/mvp.md`](docs/mvp.md).

## Local Development

The current scaffold is split into a FastAPI backend and a Vite React frontend.

Backend:

```bash
cd backend
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Frontend:

```bash
cd frontend
pnpm install
pnpm run dev --host 127.0.0.1 --port 5173
```

Then open:

```text
http://127.0.0.1:5173/
```

The app runs without Nutritionix or Clarifai credentials. External integrations are intentionally optional while the core text/manual analysis loop is being built.
