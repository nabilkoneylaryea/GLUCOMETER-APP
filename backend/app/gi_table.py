from __future__ import annotations

from typing import Any


GI_TABLE: dict[str, dict[str, Any]] = {
    "white bread": {"gi": 75, "category": "grain"},
    "whole wheat bread": {"gi": 74, "category": "grain"},
    "sourdough bread": {"gi": 54, "category": "grain"},
    "white rice": {"gi": 73, "category": "grain"},
    "brown rice": {"gi": 68, "category": "grain"},
    "basmati rice": {"gi": 57, "category": "grain"},
    "jasmine rice": {"gi": 89, "category": "grain"},
    "pasta": {"gi": 49, "category": "grain"},
    "spaghetti": {"gi": 46, "category": "grain"},
    "oats": {"gi": 55, "category": "grain"},
    "instant oatmeal": {"gi": 79, "category": "grain"},
    "quinoa": {"gi": 53, "category": "grain"},
    "barley": {"gi": 28, "category": "grain"},
    "white potato": {"gi": 82, "category": "vegetable"},
    "baked potato": {"gi": 85, "category": "vegetable"},
    "boiled potato": {"gi": 78, "category": "vegetable"},
    "sweet potato": {"gi": 63, "category": "vegetable"},
    "apple": {"gi": 36, "category": "fruit"},
    "orange": {"gi": 43, "category": "fruit"},
    "banana": {"gi": 51, "category": "fruit"},
    "watermelon": {"gi": 76, "category": "fruit"},
    "grapes": {"gi": 59, "category": "fruit"},
    "mango": {"gi": 51, "category": "fruit"},
    "pineapple": {"gi": 59, "category": "fruit"},
    "strawberry": {"gi": 40, "category": "fruit"},
    "blueberry": {"gi": 53, "category": "fruit"},
    "lentils": {"gi": 32, "category": "legume"},
    "chickpeas": {"gi": 28, "category": "legume"},
    "black beans": {"gi": 30, "category": "legume"},
    "kidney beans": {"gi": 24, "category": "legume"},
    "milk": {"gi": 31, "category": "dairy"},
    "yogurt": {"gi": 36, "category": "dairy"},
    "orange juice": {"gi": 50, "category": "beverage"},
    "apple juice": {"gi": 41, "category": "beverage"},
    "cola": {"gi": 63, "category": "beverage"},
    "honey": {"gi": 58, "category": "sugar"},
    "potato chips": {"gi": 51, "category": "snack"},
    "popcorn": {"gi": 55, "category": "snack"},
    "rice cakes": {"gi": 82, "category": "snack"},
    "crackers": {"gi": 67, "category": "snack"},
    "pizza": {"gi": 60, "category": "mixed"},
    "chicken": {"gi": 0, "category": "protein"},
    "beef": {"gi": 0, "category": "protein"},
    "fish": {"gi": 0, "category": "protein"},
    "eggs": {"gi": 0, "category": "protein"},
    "tofu": {"gi": 15, "category": "protein"},
    "broccoli": {"gi": 10, "category": "vegetable"},
    "spinach": {"gi": 15, "category": "vegetable"},
    "salad": {"gi": 15, "category": "vegetable"},
}


def lookup_gi(food_name: str) -> dict[str, Any] | None:
    key = food_name.lower().strip()
    if key in GI_TABLE:
        return {"food": key, "match_type": "exact", **GI_TABLE[key]}

    for table_key, data in GI_TABLE.items():
        if table_key in key or key in table_key:
            return {"food": table_key, "match_type": "partial", **data}

    return None


def categories() -> list[str]:
    return sorted({item["category"] for item in GI_TABLE.values()})

