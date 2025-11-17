# test_epic_recipe_opt.py
# Test suite for EPIC: Recipe Optimization Engine (RIO-2)
# All stories assigned to Mahanth Gowda
# Assignee: Mahanth Gowda

import pytest
import sys
import os
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from epic_recipe_opt import (
    scale_recipe,
    find_matching_recipes,
    get_substitutes
)


@pytest.fixture
def sample_recipe():
    """Sample recipe for testing"""
    return {
        "id": 1,
        "title": "Chocolate Cake",
        "servings": 4,
        "ingredients": [
            {"name": "Flour", "quantity": 2.0, "unit": "cup"},
            {"name": "Sugar", "quantity": 1.0, "unit": "cup"},
            {"name": "Eggs", "quantity": 3, "unit": "pcs"}
        ]
    }


@pytest.fixture
def zero_serving_recipe():
    """Recipe with zero servings"""
    return {
        "id": 2,
        "title": "Invalid Recipe",
        "servings": 0,
        "ingredients": [
            {"name": "Flour", "quantity": 2.0, "unit": "cup"}
        ]
    }


class TestScaleRecipe:
    """Test recipe scaling functionality"""
    
    def test_scale_recipe_double(self, sample_recipe):
        """Test scaling recipe to double servings"""
        scaled = scale_recipe(sample_recipe, 8)
        
        assert scaled["servings"] == 8
        assert scaled["title"] == "Chocolate Cake"
        assert len(scaled["ingredients"]) == 3
        
        # Check quantities are doubled
        assert scaled["ingredients"][0]["quantity"] == 4.0  # Flour: 2 * 2
        assert scaled["ingredients"][1]["quantity"] == 2.0  # Sugar: 1 * 2
        assert scaled["ingredients"][2]["quantity"] == 6    # Eggs: 3 * 2
    
    def test_scale_recipe_half(self, sample_recipe):
        """Test scaling recipe to half servings"""
        scaled = scale_recipe(sample_recipe, 2)
        
        assert scaled["servings"] == 2
        assert scaled["ingredients"][0]["quantity"] == 1.0  # Flour: 2 / 2
        assert scaled["ingredients"][1]["quantity"] == 0.5  # Sugar: 1 / 2
        assert scaled["ingredients"][2]["quantity"] == 1.5  # Eggs: 3 / 2
    
    def test_scale_recipe_same_servings(self, sample_recipe):
        """Test scaling recipe to same number of servings"""
        scaled = scale_recipe(sample_recipe, 4)
        
        assert scaled["servings"] == 4
        assert scaled["ingredients"][0]["quantity"] == 2.0
        assert scaled["ingredients"][1]["quantity"] == 1.0
        assert scaled["ingredients"][2]["quantity"] == 3
    
    def test_scale_recipe_zero_servings(self, zero_serving_recipe):
        """Test scaling recipe with zero servings"""
        scaled = scale_recipe(zero_serving_recipe, 4)
        
        # Should return original recipe unchanged
        assert scaled == zero_serving_recipe
    
    def test_scale_recipe_units_preserved(self, sample_recipe):
        """Test that units are preserved during scaling"""
        scaled = scale_recipe(sample_recipe, 8)
        
        assert scaled["ingredients"][0]["unit"] == "cup"
        assert scaled["ingredients"][1]["unit"] == "cup"
        assert scaled["ingredients"][2]["unit"] == "pcs"
    
    def test_scale_recipe_ingredient_names_preserved(self, sample_recipe):
        """Test that ingredient names are preserved"""
        scaled = scale_recipe(sample_recipe, 6)
        
        assert scaled["ingredients"][0]["name"] == "Flour"
        assert scaled["ingredients"][1]["name"] == "Sugar"
        assert scaled["ingredients"][2]["name"] == "Eggs"
    
    def test_scale_recipe_rounding(self, sample_recipe):
        """Test that quantities are properly rounded"""
        scaled = scale_recipe(sample_recipe, 3)
        
        # Should round to 2 decimal places
        for ing in scaled["ingredients"]:
            # Check that quantity has at most 2 decimal places
            assert round(ing["quantity"], 2) == ing["quantity"]
    
    def test_scale_recipe_large_scale_factor(self, sample_recipe):
        """Test scaling with large scale factor"""
        scaled = scale_recipe(sample_recipe, 100)
        
        assert scaled["servings"] == 100
        assert scaled["ingredients"][0]["quantity"] == 50.0  # 2 * 25
    
    def test_scale_recipe_small_scale_factor(self, sample_recipe):
        """Test scaling with very small scale factor"""
        scaled = scale_recipe(sample_recipe, 1)
        
        assert scaled["servings"] == 1
        assert scaled["ingredients"][0]["quantity"] == 0.5  # 2 / 4
    
    def test_scale_recipe_fractional_result(self):
        """Test scaling that results in fractional quantities"""
        recipe = {
            "title": "Test",
            "servings": 3,
            "ingredients": [
                {"name": "Flour", "quantity": 1.0, "unit": "cup"}
            ]
        }
        
        scaled = scale_recipe(recipe, 2)
        assert scaled["ingredients"][0]["quantity"] == 0.67


class TestFindMatchingRecipes:
    """Test recipe matching functionality"""
    
    @patch('epic_recipe_opt.fetch_all')
    def test_find_matching_recipes_exact_match(self, mock_fetch_all):
        """Test finding recipes with exact ingredient match"""
        # Mock recipes
        mock_fetch_all.side_effect = [
            # First call: get all recipes
            [{"id": 1, "title": "Pasta", "created_at": "2025-01-01"}],
            # Second call: get ingredients for recipe 1
            [
                {"name": "Pasta", "id": 1},
                {"name": "Tomato", "id": 2}
            ]
        ]
        
        user_ingredients = ["pasta", "tomato"]
        results = find_matching_recipes(user_ingredients)
        
        assert len(results) == 1
        assert results[0]["matched"] == 2
        assert results[0]["total"] == 2
        assert results[0]["score"] == 2
    
    @patch('epic_recipe_opt.fetch_all')
    def test_find_matching_recipes_partial_match(self, mock_fetch_all):
        """Test finding recipes with partial ingredient match"""
        mock_fetch_all.side_effect = [
            [{"id": 1, "title": "Pizza", "created_at": "2025-01-01"}],
            [
                {"name": "Flour", "id": 1},
                {"name": "Cheese", "id": 2},
                {"name": "Tomato", "id": 3}
            ]
        ]
        
        user_ingredients = ["flour", "cheese"]
        results = find_matching_recipes(user_ingredients)
        
        assert len(results) == 1
        assert results[0]["matched"] == 2
        assert results[0]["total"] == 3
    
    @patch('epic_recipe_opt.fetch_all')
    def test_find_matching_recipes_no_match(self, mock_fetch_all):
        """Test finding recipes with no matching ingredients"""
        mock_fetch_all.side_effect = [
            [{"id": 1, "title": "Cake", "created_at": "2025-01-01"}],
            [
                {"name": "Flour", "id": 1},
                {"name": "Sugar", "id": 2}
            ]
        ]
        
        user_ingredients = ["pasta", "tomato"]
        results = find_matching_recipes(user_ingredients)
        
        assert len(results) == 0
    
    @patch('epic_recipe_opt.fetch_all')
    def test_find_matching_recipes_case_insensitive(self, mock_fetch_all):
        """Test that matching is case-insensitive"""
        mock_fetch_all.side_effect = [
            [{"id": 1, "title": "Salad", "created_at": "2025-01-01"}],
            [
                {"name": "LETTUCE", "id": 1},
                {"name": "Tomato", "id": 2}
            ]
        ]
        
        user_ingredients = ["lettuce", "TOMATO"]
        results = find_matching_recipes(user_ingredients)
        
        assert len(results) == 1
        assert results[0]["matched"] == 2
    
    @patch('epic_recipe_opt.fetch_all')
    def test_find_matching_recipes_multiple_recipes(self, mock_fetch_all):
        """Test finding multiple matching recipes"""
        mock_fetch_all.side_effect = [
            # Get all recipes
            [
                {"id": 1, "title": "Pasta", "created_at": "2025-01-01"},
                {"id": 2, "title": "Pizza", "created_at": "2025-01-02"}
            ],
            # Ingredients for recipe 1
            [{"name": "Pasta", "id": 1}, {"name": "Tomato", "id": 2}],
            # Ingredients for recipe 2
            [{"name": "Dough", "id": 3}, {"name": "Tomato", "id": 2}]
        ]
        
        user_ingredients = ["tomato"]
        results = find_matching_recipes(user_ingredients)
        
        assert len(results) == 2
    
    @patch('epic_recipe_opt.fetch_all')
    def test_find_matching_recipes_sorting(self, mock_fetch_all):
        """Test that results are sorted by match score"""
        mock_fetch_all.side_effect = [
            [
                {"id": 1, "title": "Recipe1", "created_at": "2025-01-01"},
                {"id": 2, "title": "Recipe2", "created_at": "2025-01-02"}
            ],
            # Recipe 1: 1 match
            [{"name": "Flour", "id": 1}, {"name": "Sugar", "id": 2}],
            # Recipe 2: 2 matches
            [{"name": "Flour", "id": 1}, {"name": "Eggs", "id": 3}]
        ]
        
        user_ingredients = ["flour", "eggs"]
        results = find_matching_recipes(user_ingredients)
        
        # Recipe 2 should come first (higher score)
        assert results[0]["recipe"]["id"] == 2
        assert results[0]["score"] == 2
        assert results[1]["recipe"]["id"] == 1
        assert results[1]["score"] == 1
    
    @patch('epic_recipe_opt.fetch_all')
    def test_find_matching_recipes_empty_user_ingredients(self, mock_fetch_all):
        """Test with empty user ingredients list"""
        mock_fetch_all.return_value = [
            {"id": 1, "title": "Recipe", "created_at": "2025-01-01"}
        ]
        
        user_ingredients = []
        results = find_matching_recipes(user_ingredients)
        
        assert len(results) == 0
    
    @patch('epic_recipe_opt.fetch_all')
    def test_find_matching_recipes_empty_database(self, mock_fetch_all):
        """Test with no recipes in database"""
        mock_fetch_all.return_value = []
        
        user_ingredients = ["flour", "sugar"]
        results = find_matching_recipes(user_ingredients)
        
        assert len(results) == 0
    
    @patch('epic_recipe_opt.fetch_all')
    def test_find_matching_recipes_score_calculation(self, mock_fetch_all):
        """Test score calculation"""
        mock_fetch_all.side_effect = [
            [{"id": 1, "title": "Test", "created_at": "2025-01-01"}],
            [
                {"name": "A", "id": 1},
                {"name": "B", "id": 2},
                {"name": "C", "id": 3}
            ]
        ]
        
        user_ingredients = ["a", "b"]
        results = find_matching_recipes(user_ingredients)
        
        assert results[0]["score"] == 2
        assert results[0]["matched"] == 2
        assert results[0]["total"] == 3


class TestGetSubstitutes:
    """Test ingredient substitution functionality"""
    
    @patch('epic_recipe_opt.fetch_all')
    def test_get_substitutes_basic(self, mock_fetch_all):
        """Test getting basic substitutes"""
        mock_fetch_all.return_value = [
            {"score": 0.9, "name": "Almond Milk"},
            {"score": 0.8, "name": "Soy Milk"}
        ]
        
        result = get_substitutes(1)
        
        assert len(result) == 2
        assert result[0]["name"] == "Almond Milk"
        assert result[0]["score"] == 0.9
        assert result[1]["name"] == "Soy Milk"
        assert result[1]["score"] == 0.8
    
    @patch('epic_recipe_opt.fetch_all')
    def test_get_substitutes_no_results(self, mock_fetch_all):
        """Test getting substitutes with no results"""
        mock_fetch_all.return_value = []
        
        result = get_substitutes(999)
        
        assert len(result) == 0
    
    @patch('epic_recipe_opt.fetch_all')
    def test_get_substitutes_sorted_by_score(self, mock_fetch_all):
        """Test that substitutes are sorted by score"""
        mock_fetch_all.return_value = [
            {"score": 0.95, "name": "Best Sub"},
            {"score": 0.90, "name": "Good Sub"},
            {"score": 0.85, "name": "OK Sub"}
        ]
        
        result = get_substitutes(1)
        
        # Should be in descending order by score
        assert result[0]["score"] == 0.95
        assert result[1]["score"] == 0.90
        assert result[2]["score"] == 0.85
    
    @patch('epic_recipe_opt.fetch_all')
    def test_get_substitutes_multiple_ingredients(self, mock_fetch_all):
        """Test getting substitutes for different ingredients"""
        # First call
        mock_fetch_all.return_value = [
            {"score": 0.9, "name": "Sub1"}
        ]
        result1 = get_substitutes(1)
        
        # Second call
        mock_fetch_all.return_value = [
            {"score": 0.8, "name": "Sub2"}
        ]
        result2 = get_substitutes(2)
        
        assert result1[0]["name"] == "Sub1"
        assert result2[0]["name"] == "Sub2"
    
    @patch('epic_recipe_opt.fetch_all')
    def test_get_substitutes_query_structure(self, mock_fetch_all):
        """Test that correct query is executed"""
        mock_fetch_all.return_value = []
        
        get_substitutes(5)
        
        # Verify fetch_all was called
        mock_fetch_all.assert_called_once()
        
        # Check query contains expected elements
        call_args = mock_fetch_all.call_args[0]
        query = call_args[0]
        assert "substitutes" in query.lower()
        assert "score" in query.lower()
        assert call_args[1] == (5,)


class TestEdgeCases:
    """Test edge cases and error scenarios"""
    
    def test_scale_recipe_missing_servings(self):
        """Test scaling recipe without servings field"""
        recipe = {
            "title": "Test",
            "ingredients": [{"name": "Flour", "quantity": 2, "unit": "cup"}]
        }
        
        scaled = scale_recipe(recipe, 4)
        # Should use default of 1 serving
        assert scaled["servings"] == 4
    
    @patch('epic_recipe_opt.fetch_all')
    def test_find_matching_recipes_special_characters(self, mock_fetch_all):
        """Test matching with special characters in ingredient names"""
        mock_fetch_all.side_effect = [
            [{"id": 1, "title": "Test", "created_at": "2025-01-01"}],
            [{"name": "Crème Fraîche", "id": 1}]
        ]
        
        user_ingredients = ["crème fraîche"]
        results = find_matching_recipes(user_ingredients)
        
        assert len(results) == 1
    
    def test_scale_recipe_negative_servings(self):
        """Test scaling with negative servings"""
        recipe = {
            "title": "Test",
            "servings": 4,
            "ingredients": [{"name": "Flour", "quantity": 2, "unit": "cup"}]
        }
        
        # Should still calculate (though not practical)
        scaled = scale_recipe(recipe, -2)
        assert scaled["servings"] == -2
    
    @patch('epic_recipe_opt.fetch_all')
    def test_find_matching_recipes_database_error(self, mock_fetch_all):
        """Test handling of database errors"""
        mock_fetch_all.side_effect = Exception("Database error")
        
        user_ingredients = ["flour"]
        
        with pytest.raises(Exception):
            find_matching_recipes(user_ingredients)


class TestIntegration:
    """Integration tests for optimization engine"""
    
    @patch('epic_recipe_opt.fetch_all')
    @patch('epic_recipe_opt.get_recipe')
    def test_scale_and_match_workflow(self, mock_get_recipe, mock_fetch_all, sample_recipe):
        """Test workflow of matching and then scaling a recipe"""
        # Mock finding recipes
        mock_fetch_all.side_effect = [
            [{"id": 1, "title": "Pasta", "created_at": "2025-01-01"}],
            [{"name": "Pasta", "id": 1}, {"name": "Tomato", "id": 2}]
        ]
        
        # Find matching recipes
        user_ingredients = ["pasta", "tomato"]
        results = find_matching_recipes(user_ingredients)
        
        assert len(results) > 0
        
        # Scale the matched recipe
        scaled = scale_recipe(sample_recipe, 8)
        assert scaled["servings"] == 8


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=epic_recipe_opt", "--cov-report=term-missing"])
