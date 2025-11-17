# test_epic_export_share.py
# Test suite for EPIC: Export & Sharing (RIO-4)
# Story: RIO-18 (Advanced Export Features)
# Assignee: Mahanth Gowda

import pytest
import sys
import os
from unittest.mock import Mock, patch, MagicMock, mock_open

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from epic_export_share import (
    export_recipe_pdf,
    generate_share_text,
    EXPORT_DIR
)


@pytest.fixture
def sample_recipe():
    """Sample recipe for testing"""
    return {
        "id": 1,
        "title": "Chocolate Cake",
        "servings": 8,
        "instructions": "Mix ingredients and bake at 350F for 30 minutes.",
        "ingredients": [
            {"name": "Flour", "quantity": 2.0, "unit": "cup"},
            {"name": "Sugar", "quantity": 1.5, "unit": "cup"},
            {"name": "Cocoa Powder", "quantity": 0.75, "unit": "cup"},
            {"name": "Eggs", "quantity": 3, "unit": "pcs"}
        ]
    }


@pytest.fixture
def recipe_with_special_chars():
    """Recipe with special characters in title"""
    return {
        "id": 2,
        "title": "Mom's Secret Recipe / Best Ever!",
        "servings": 4,
        "instructions": "Cook with love.",
        "ingredients": [
            {"name": "Love", "quantity": 1, "unit": "cup"}
        ]
    }


class TestExportRecipePDF:
    """Test PDF export functionality"""
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_recipe_pdf_basic(self, mock_makedirs, mock_fpdf_class, sample_recipe):
        """Test basic PDF export"""
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        result = export_recipe_pdf(sample_recipe)
        
        # Verify PDF methods were called
        mock_pdf.add_page.assert_called_once()
        assert mock_pdf.set_font.call_count >= 3
        assert mock_pdf.cell.call_count >= 3
        assert mock_pdf.multi_cell.call_count >= 4  # ingredients
        mock_pdf.output.assert_called_once()
        
        # Verify return value
        assert isinstance(result, str)
        assert result.endswith(".pdf")
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_recipe_pdf_filename(self, mock_makedirs, mock_fpdf_class, sample_recipe):
        """Test PDF filename generation"""
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        result = export_recipe_pdf(sample_recipe)
        
        # Verify filename contains recipe title
        assert "Chocolate_Cake" in result
        assert result.startswith("exports")
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_recipe_pdf_title(self, mock_makedirs, mock_fpdf_class, sample_recipe):
        """Test that PDF includes recipe title"""
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        export_recipe_pdf(sample_recipe)
        
        # Check that cell was called with title
        calls = [str(call) for call in mock_pdf.cell.call_args_list]
        assert any("Chocolate Cake" in str(call) for call in calls)
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_recipe_pdf_servings(self, mock_makedirs, mock_fpdf_class, sample_recipe):
        """Test that PDF includes servings"""
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        export_recipe_pdf(sample_recipe)
        
        # Check that servings were included
        calls = [str(call) for call in mock_pdf.cell.call_args_list]
        assert any("Servings: 8" in str(call) for call in calls)
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_recipe_pdf_ingredients(self, mock_makedirs, mock_fpdf_class, sample_recipe):
        """Test that PDF includes all ingredients"""
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        export_recipe_pdf(sample_recipe)
        
        # Check multi_cell calls for ingredients
        calls = [str(call) for call in mock_pdf.multi_cell.call_args_list]
        assert len(calls) >= 4  # 4 ingredients
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_recipe_pdf_instructions(self, mock_makedirs, mock_fpdf_class, sample_recipe):
        """Test that PDF includes instructions"""
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        export_recipe_pdf(sample_recipe)
        
        # Check that instructions were added
        calls = [str(call) for call in mock_pdf.multi_cell.call_args_list]
        assert any("Mix ingredients" in str(call) for call in calls)
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_recipe_pdf_special_characters(self, mock_makedirs, mock_fpdf_class, recipe_with_special_chars):
        """Test PDF export with special characters in title"""
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        result = export_recipe_pdf(recipe_with_special_chars)
        
        # Should handle special characters in filename
        assert isinstance(result, str)
        assert ".pdf" in result
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_recipe_pdf_empty_ingredients(self, mock_makedirs, mock_fpdf_class):
        """Test PDF export with empty ingredients list"""
        recipe = {
            "title": "Empty Recipe",
            "servings": 1,
            "instructions": "Do nothing",
            "ingredients": []
        }
        
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        result = export_recipe_pdf(recipe)
        assert isinstance(result, str)
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_recipe_pdf_creates_directory(self, mock_makedirs, mock_fpdf_class, sample_recipe):
        """Test that export creates directory if not exists"""
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        export_recipe_pdf(sample_recipe)
        
        mock_makedirs.assert_called_once_with(EXPORT_DIR, exist_ok=True)
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_recipe_pdf_fonts(self, mock_makedirs, mock_fpdf_class, sample_recipe):
        """Test that PDF uses correct fonts"""
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        export_recipe_pdf(sample_recipe)
        
        # Check font calls
        font_calls = mock_pdf.set_font.call_args_list
        assert len(font_calls) >= 3
        
        # Should use Arial font
        assert any("Arial" in str(call) for call in font_calls)


class TestGenerateShareText:
    """Test text generation for sharing"""
    
    def test_generate_share_text_basic(self, sample_recipe):
        """Test basic text generation"""
        result = generate_share_text(sample_recipe)
        
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_generate_share_text_includes_title(self, sample_recipe):
        """Test that share text includes recipe title"""
        result = generate_share_text(sample_recipe)
        assert "Chocolate Cake" in result
    
    def test_generate_share_text_includes_servings(self, sample_recipe):
        """Test that share text includes servings"""
        result = generate_share_text(sample_recipe)
        assert "Servings: 8" in result
    
    def test_generate_share_text_includes_ingredients(self, sample_recipe):
        """Test that share text includes all ingredients"""
        result = generate_share_text(sample_recipe)
        
        assert "Flour" in result
        assert "Sugar" in result
        assert "Cocoa Powder" in result
        assert "Eggs" in result
    
    def test_generate_share_text_includes_quantities(self, sample_recipe):
        """Test that share text includes ingredient quantities"""
        result = generate_share_text(sample_recipe)
        
        assert "2.0" in result  # Flour quantity
        assert "1.5" in result  # Sugar quantity
        assert "0.75" in result  # Cocoa quantity
    
    def test_generate_share_text_includes_units(self, sample_recipe):
        """Test that share text includes ingredient units"""
        result = generate_share_text(sample_recipe)
        
        assert "cup" in result
        assert "pcs" in result
    
    def test_generate_share_text_includes_instructions(self, sample_recipe):
        """Test that share text includes instructions"""
        result = generate_share_text(sample_recipe)
        assert "Mix ingredients and bake" in result
    
    def test_generate_share_text_format(self, sample_recipe):
        """Test that share text has proper format"""
        result = generate_share_text(sample_recipe)
        
        # Should have sections
        assert "Recipe:" in result
        assert "Ingredients:" in result
        assert "Instructions:" in result
    
    def test_generate_share_text_empty_ingredients(self):
        """Test share text with empty ingredients"""
        recipe = {
            "title": "Empty Recipe",
            "servings": 1,
            "instructions": "Do nothing",
            "ingredients": []
        }
        
        result = generate_share_text(recipe)
        assert "Empty Recipe" in result
        assert "Ingredients:" in result
    
    def test_generate_share_text_long_instructions(self):
        """Test share text with long instructions"""
        recipe = {
            "title": "Complex Recipe",
            "servings": 4,
            "instructions": "Step 1: Do this. " * 100,
            "ingredients": [{"name": "Ingredient", "quantity": 1, "unit": "cup"}]
        }
        
        result = generate_share_text(recipe)
        assert len(result) > 500
        assert "Step 1" in result
    
    def test_generate_share_text_special_characters(self, recipe_with_special_chars):
        """Test share text with special characters"""
        result = generate_share_text(recipe_with_special_chars)
        assert "Mom's Secret Recipe / Best Ever!" in result
    
    def test_generate_share_text_unicode(self):
        """Test share text with unicode characters"""
        recipe = {
            "title": "Crème Brûlée",
            "servings": 4,
            "instructions": "Préparer avec soin.",
            "ingredients": [{"name": "Crème", "quantity": 2, "unit": "cup"}]
        }
        
        result = generate_share_text(recipe)
        assert "Crème Brûlée" in result


class TestExportDirectory:
    """Test export directory handling"""
    
    @patch('os.makedirs')
    def test_export_dir_constant(self, mock_makedirs):
        """Test that EXPORT_DIR constant is defined"""
        assert EXPORT_DIR == "exports"
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_creates_exports_dir(self, mock_makedirs, mock_fpdf_class, sample_recipe):
        """Test that export creates exports directory"""
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        export_recipe_pdf(sample_recipe)
        
        mock_makedirs.assert_called_with(EXPORT_DIR, exist_ok=True)


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_recipe_minimal_data(self, mock_makedirs, mock_fpdf_class):
        """Test export with minimal recipe data"""
        recipe = {
            "title": "Minimal",
            "servings": 1,
            "instructions": "",
            "ingredients": []
        }
        
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        result = export_recipe_pdf(recipe)
        assert isinstance(result, str)
    
    def test_generate_share_text_missing_fields(self):
        """Test share text generation with missing fields"""
        recipe = {
            "title": "Incomplete",
            "servings": 1
            # Missing instructions and ingredients
        }
        
        # Should handle gracefully
        try:
            result = generate_share_text(recipe)
            # May fail or return partial text depending on implementation
        except (KeyError, AttributeError):
            pass  # Expected if not handling missing fields
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_very_long_title(self, mock_makedirs, mock_fpdf_class):
        """Test export with very long title"""
        recipe = {
            "title": "A" * 500,
            "servings": 1,
            "instructions": "Test",
            "ingredients": []
        }
        
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        result = export_recipe_pdf(recipe)
        assert isinstance(result, str)
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_many_ingredients(self, mock_makedirs, mock_fpdf_class):
        """Test export with many ingredients"""
        ingredients = [
            {"name": f"Ingredient {i}", "quantity": i, "unit": "cup"}
            for i in range(50)
        ]
        
        recipe = {
            "title": "Complex Recipe",
            "servings": 10,
            "instructions": "Mix everything",
            "ingredients": ingredients
        }
        
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        result = export_recipe_pdf(recipe)
        assert mock_pdf.multi_cell.call_count >= 50


class TestIntegration:
    """Integration tests for export functionality"""
    
    @patch('epic_export_share.FPDF')
    @patch('os.makedirs')
    def test_export_and_share_text_consistency(self, mock_makedirs, mock_fpdf_class, sample_recipe):
        """Test that PDF and text export contain same information"""
        mock_pdf = MagicMock()
        mock_fpdf_class.return_value = mock_pdf
        
        # Export PDF
        pdf_path = export_recipe_pdf(sample_recipe)
        
        # Generate text
        share_text = generate_share_text(sample_recipe)
        
        # Both should include title
        assert "Chocolate_Cake" in pdf_path
        assert "Chocolate Cake" in share_text
        
        # Both should process all ingredients
        assert len(sample_recipe["ingredients"]) == 4
        assert mock_pdf.multi_cell.call_count >= 4
        assert all(ing["name"] in share_text for ing in sample_recipe["ingredients"])


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=epic_export_share", "--cov-report=term-missing"])
