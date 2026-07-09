# MVP Plan

## Objective

Build a locally runnable web app that lets a user analyze a meal, understand the estimated glycemic impact, adjust assumptions, and log what happened afterward.

## In Scope

- FastAPI backend.
- React frontend.
- Text meal analysis.
- Manual item analysis.
- Local GI table.
- Local fallback nutrition values.
- Confidence metadata.
- Explanation steps.
- SQLite history and feedback.
- Safety language in the UI.

## Out Of Scope For First Build

- Authentication.
- Production user accounts.
- Cloud storage.
- Real medical recommendations.
- Insulin dosing guidance.
- Community model.
- Personal ML model.
- Fully working image recognition.
- Nutritionix and Clarifai integration as hard dependencies.

## First Walking Skeleton

1. Backend health endpoint.
2. Backend text/manual analysis endpoints.
3. Backend history and feedback endpoints.
4. Frontend meal input.
5. Frontend editable assumptions.
6. Frontend results panel with GL, glucose range, confidence, and explanation.
7. Frontend feedback form.
8. Local run instructions.

## Success Criteria

- The app runs locally without external API keys.
- A user can analyze "white rice and chicken".
- Results include confidence and explanation, not just numbers.
- A user can save feedback.
- A user can see recent analysis history.

