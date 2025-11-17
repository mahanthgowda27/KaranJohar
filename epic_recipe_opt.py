# epic_recipe_opt.py
# EPIC: Recipe Optimization Engine (RIO-2)
# Stories: Multiple stories assigned to Mahanth Gowda
# Assignee: Mahanth Gowda

from db import fetch_all, fetch_one

def scale_recipe(recipe, new_servings):
    old = recipe.get("servings", 1)
    if old == 0:
        return recipe
    factor = new_servings / old
    scaled = {
        "title": recipe["title"],
        "servings": new_servings,
        "ingredients": []
    }
    for ing in recipe["ingredients"]:
        scaled["ingredients"].append({
            "name": ing["name"],
            "quantity": round(ing["quantity"] * factor, 2),
            "unit": ing["unit"]
        })
    return scaled

def find_matching_recipes(user_ingredients):
    user_set = set([u.lower() for u in user_ingredients])
    recipes = fetch_all("SELECT * FROM recipes ORDER BY created_at DESC")
    results = []
    for r in recipes:
        rid = r["id"]
        rows = fetch_all("""
            SELECT i.name, i.id
            FROM recipe_ingredients ri
            JOIN ingredients i ON ri.ingredient_id = i.id
            WHERE ri.recipe_id=%s
        """, (rid,))
        recipe_ings = [row["name"].lower() for row in rows]
        matched = len([x for x in recipe_ings if x in user_set])
        if matched == 0:
            continue
        total = len(recipe_ings)
        results.append({
            "recipe": r,
            "matched": matched,
            "total": total,
            "score": matched
        })
    results.sort(key=lambda x: (x["score"], x["total"]), reverse=True)
    return results

def get_substitutes(ingredient_id):
    rows = fetch_all("""
        SELECT s.score, i.name
        FROM substitutes s
        JOIN ingredients i ON s.substitute_ingredient_id = i.id
        WHERE s.ingredient_id=%s
        ORDER BY s.score DESC
    """, (ingredient_id,))
    return [{"name": r["name"], "score": r["score"]} for r in rows]
