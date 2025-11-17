# Epic: Recipe Optimization Engine (RIO-2)

**Assignee:** Mahanth Gowda

## Stories Assigned

### All RIO-2 Stories
- Enhance recipe matching with fuzzy matching
- Implement ML-based ingredient substitution scoring
- Add pantry management for users
- Implement smart recipe scaling with unit conversions
- Add meal planning algorithm (weekly meal prep)
- Implement dietary restriction filtering
- Add cost estimation per recipe
- Implement seasonal ingredient recommendations
- Add "What can I cook?" feature based on pantry
- Create recipe recommendation engine based on user history

## Files to Modify/Create

### Core Files (Already Included)
- `epic_recipe_opt.py` - Recipe optimization module

### New Modules to Create
- `optimization/matcher_engine.py` - Fuzzy matching
- `optimization/substitution_engine.py` - Ingredient substitution
- `optimization/scaling_engine.py` - Smart recipe scaling
- `optimization/meal_planner.py` - Meal planning
- `optimization/pantry_manager.py` - Pantry management
- `optimization/cost_calculator.py` - Cost estimation
- `optimization/recommendation_engine.py` - Recipe recommendations

## APIs to Expose

```python
# Recipe Matching
find_matching_recipes_fuzzy(user_ingredients: List[str], threshold: float) -> List[dict]
rank_recipes_by_availability(user_pantry: List[str]) -> List[dict]

# Substitution
get_smart_substitutes(ingredient_id: int, dietary_restrictions: List[str]) -> List[dict]
suggest_substitute_in_context(recipe: dict, missing_ingredient: str) -> List[dict]

# Scaling
scale_recipe_smart(recipe: dict, new_servings: int) -> dict
convert_units(quantity: float, from_unit: str, to_unit: str) -> float

# Meal Planning
generate_meal_plan(user_id: int, days: int, meals_per_day: int) -> dict
optimize_shopping_list(meal_plan: dict) -> List[dict]

# Pantry
add_to_pantry(user_id: int, ingredient: str, quantity: float, unit: str) -> None
get_user_pantry(user_id: int) -> List[dict]
suggest_recipes_from_pantry(user_id: int) -> List[dict]
```

## Dependencies
- fuzzywuzzy (for fuzzy matching)
- python-Levenshtein (for fuzzy matching optimization)
- numpy (for ML calculations)
- scikit-learn (for recommendation engine)

## Testing
- Unit tests for recipe matching
- Integration tests for meal planning
- Performance tests for optimization algorithms
