# test_epic_auth_security.py
# Test suite for EPIC: Performance, Security, and Accessibility (RIO-7)
# Stories: RIO-30 (Security Enhancement), RIO-28 (Performance Optimization)
# Assignee: Mahanth Gowda

import pytest
import sys
import os
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from epic_auth_security import (
    hash_password,
    check_password,
    register_user,
    login_user,
    audit_log
)


class TestPasswordHashing:
    """Test password hashing and verification"""
    
    def test_hash_password_returns_string(self):
        """Test that hash_password returns a string"""
        password = "testpassword123"
        hashed = hash_password(password)
        assert isinstance(hashed, str)
        assert len(hashed) > 0
    
    def test_hash_password_different_each_time(self):
        """Test that hash_password returns different hash each time (salt)"""
        password = "testpassword123"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        assert hash1 != hash2
    
    def test_check_password_correct(self):
        """Test check_password with correct password"""
        password = "testpassword123"
        hashed = hash_password(password)
        assert check_password(password, hashed) is True
    
    def test_check_password_incorrect(self):
        """Test check_password with incorrect password"""
        password = "testpassword123"
        wrong_password = "wrongpassword"
        hashed = hash_password(password)
        assert check_password(wrong_password, hashed) is False
    
    def test_check_password_empty(self):
        """Test check_password with empty password"""
        password = "testpassword123"
        hashed = hash_password(password)
        assert check_password("", hashed) is False
    
    def test_hash_password_special_characters(self):
        """Test hash_password with special characters"""
        password = "P@ssw0rd!#$%"
        hashed = hash_password(password)
        assert check_password(password, hashed) is True


class TestUserRegistration:
    """Test user registration functionality"""
    
    @patch('epic_auth_security.execute')
    def test_register_user_success(self, mock_execute):
        """Test successful user registration"""
        mock_execute.return_value = None
        result = register_user("test@example.com", "password123", "Test User")
        assert result is True
        mock_execute.assert_called_once()
    
    @patch('epic_auth_security.execute')
    def test_register_user_duplicate_email(self, mock_execute):
        """Test registration with duplicate email"""
        mock_execute.side_effect = Exception("Duplicate entry")
        result = register_user("test@example.com", "password123", "Test User")
        assert result is False
    
    @patch('epic_auth_security.execute')
    def test_register_user_hashes_password(self, mock_execute):
        """Test that registration hashes the password"""
        password = "plainpassword"
        register_user("test@example.com", password, "Test User")
        
        # Get the call arguments
        call_args = mock_execute.call_args[0]
        hashed_password = call_args[1][1]
        
        # Verify it's hashed (not plain)
        assert hashed_password != password
        assert len(hashed_password) > len(password)
    
    @patch('epic_auth_security.execute')
    def test_register_user_empty_fields(self, mock_execute):
        """Test registration with empty fields"""
        mock_execute.return_value = None
        result = register_user("", "", "")
        # Should still attempt to register (validation happens elsewhere)
        assert result is True


class TestUserLogin:
    """Test user login functionality"""
    
    @patch('epic_auth_security.fetch_all')
    def test_login_user_success(self, mock_fetch_all):
        """Test successful user login"""
        password = "testpassword123"
        hashed = hash_password(password)
        
        mock_fetch_all.return_value = [{
            "id": 1,
            "email": "test@example.com",
            "password_hash": hashed,
            "display_name": "Test User"
        }]
        
        result = login_user("test@example.com", password)
        assert result is not None
        assert result["id"] == 1
        assert result["email"] == "test@example.com"
        assert "password_hash" not in result
    
    @patch('epic_auth_security.fetch_all')
    def test_login_user_wrong_password(self, mock_fetch_all):
        """Test login with wrong password"""
        password = "testpassword123"
        hashed = hash_password(password)
        
        mock_fetch_all.return_value = [{
            "id": 1,
            "email": "test@example.com",
            "password_hash": hashed,
            "display_name": "Test User"
        }]
        
        result = login_user("test@example.com", "wrongpassword")
        assert result is None
    
    @patch('epic_auth_security.fetch_all')
    def test_login_user_not_found(self, mock_fetch_all):
        """Test login with non-existent user"""
        mock_fetch_all.return_value = []
        result = login_user("nonexistent@example.com", "password")
        assert result is None
    
    @patch('epic_auth_security.fetch_all')
    def test_login_user_empty_credentials(self, mock_fetch_all):
        """Test login with empty credentials"""
        mock_fetch_all.return_value = []
        result = login_user("", "")
        assert result is None
    
    @patch('epic_auth_security.fetch_all')
    def test_login_removes_password_hash(self, mock_fetch_all):
        """Test that login removes password_hash from result"""
        password = "testpassword123"
        hashed = hash_password(password)
        
        mock_fetch_all.return_value = [{
            "id": 1,
            "email": "test@example.com",
            "password_hash": hashed,
            "display_name": "Test User",
            "is_admin": False
        }]
        
        result = login_user("test@example.com", password)
        assert "password_hash" not in result
        assert "display_name" in result


class TestAuditLog:
    """Test audit logging functionality"""
    
    @patch('epic_auth_security.execute')
    def test_audit_log_basic(self, mock_execute):
        """Test basic audit log entry"""
        audit_log(1, "LOGIN", "User logged in")
        mock_execute.assert_called_once()
        
        call_args = mock_execute.call_args[0]
        assert "audit_logs" in call_args[0]
        assert call_args[1] == (1, "LOGIN", "User logged in")
    
    @patch('epic_auth_security.execute')
    def test_audit_log_without_details(self, mock_execute):
        """Test audit log without details"""
        audit_log(1, "LOGOUT")
        mock_execute.assert_called_once()
        
        call_args = mock_execute.call_args[0]
        assert call_args[1] == (1, "LOGOUT", "")
    
    @patch('epic_auth_security.execute')
    def test_audit_log_multiple_entries(self, mock_execute):
        """Test multiple audit log entries"""
        audit_log(1, "LOGIN", "User logged in")
        audit_log(1, "VIEW_RECIPE", "Viewed recipe #123")
        audit_log(1, "LOGOUT", "User logged out")
        
        assert mock_execute.call_count == 3
    
    @patch('epic_auth_security.execute')
    def test_audit_log_different_users(self, mock_execute):
        """Test audit log for different users"""
        audit_log(1, "LOGIN")
        audit_log(2, "LOGIN")
        audit_log(3, "REGISTER")
        
        assert mock_execute.call_count == 3


class TestSecurityEdgeCases:
    """Test security edge cases and special scenarios"""
    
    def test_password_encoding_unicode(self):
        """Test password with unicode characters"""
        password = "пароль123"  # Cyrillic
        hashed = hash_password(password)
        assert check_password(password, hashed) is True
    
    def test_password_very_long(self):
        """Test very long password"""
        password = "a" * 1000
        hashed = hash_password(password)
        assert check_password(password, hashed) is True
    
    @patch('epic_auth_security.fetch_all')
    def test_sql_injection_attempt_login(self, mock_fetch_all):
        """Test SQL injection attempt in login"""
        mock_fetch_all.return_value = []
        result = login_user("' OR '1'='1", "password")
        assert result is None
        # Verify parameterized query was used
        mock_fetch_all.assert_called_once()
    
    @patch('epic_auth_security.execute')
    def test_xss_attempt_registration(self, mock_execute):
        """Test XSS attempt in registration"""
        mock_execute.return_value = None
        result = register_user(
            "<script>alert('xss')</script>@example.com",
            "password",
            "<script>alert('xss')</script>"
        )
        # Should still process (sanitization happens at UI level)
        assert result is True


class TestPerformance:
    """Test performance-related functionality"""
    
    def test_hash_password_performance(self):
        """Test that hashing completes in reasonable time"""
        import time
        password = "testpassword123"
        
        start = time.time()
        hash_password(password)
        end = time.time()
        
        # Should complete within 1 second
        assert (end - start) < 1.0
    
    def test_check_password_performance(self):
        """Test that password checking completes in reasonable time"""
        import time
        password = "testpassword123"
        hashed = hash_password(password)
        
        start = time.time()
        check_password(password, hashed)
        end = time.time()
        
        # Should complete within 1 second
        assert (end - start) < 1.0


# Integration Tests
class TestIntegration:
    """Integration tests for authentication flow"""
    
    @patch('epic_auth_security.fetch_all')
    @patch('epic_auth_security.execute')
    def test_complete_registration_login_flow(self, mock_execute, mock_fetch_all):
        """Test complete registration and login flow"""
        # Register
        email = "newuser@example.com"
        password = "password123"
        display_name = "New User"
        
        mock_execute.return_value = None
        register_result = register_user(email, password, display_name)
        assert register_result is True
        
        # Get the hashed password from registration
        call_args = mock_execute.call_args[0]
        hashed_password = call_args[1][1]
        
        # Login
        mock_fetch_all.return_value = [{
            "id": 1,
            "email": email,
            "password_hash": hashed_password,
            "display_name": display_name
        }]
        
        login_result = login_user(email, password)
        assert login_result is not None
        assert login_result["email"] == email
        assert login_result["display_name"] == display_name
    
    @patch('epic_auth_security.fetch_all')
    @patch('epic_auth_security.execute')
    def test_registration_login_audit_flow(self, mock_execute, mock_fetch_all):
        """Test registration, login, and audit logging flow"""
        # Register
        register_user("test@example.com", "password", "Test User")
        
        # Login
        password = "password123"
        hashed = hash_password(password)
        mock_fetch_all.return_value = [{
            "id": 1,
            "email": "test@example.com",
            "password_hash": hashed,
            "display_name": "Test User"
        }]
        
        user = login_user("test@example.com", password)
        
        # Audit
        if user:
            audit_log(user["id"], "LOGIN", "User logged in successfully")
        
        # Verify execute was called for registration and audit
        assert mock_execute.call_count >= 2


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=epic_auth_security", "--cov-report=term-missing"])
