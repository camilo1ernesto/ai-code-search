"""
User validation utilities for the application
"""

import re
from typing import Optional, List

class UserValidator:
    """Handles user input validation"""
    
    def __init__(self):
        self.email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        self.phone_pattern = re.compile(r'^\+?1?\d{9,15}$')
    
    def validate_email(self, email: str) -> bool:
        """Validate email address format"""
        if not email or not isinstance(email, str):
            return False
        
        return bool(self.email_pattern.match(email.strip()))
    
    def validate_phone(self, phone: str) -> bool:
        """Validate phone number format"""
        if not phone or not isinstance(phone, str):
            return False
        
        # Remove all non-digit characters
        clean_phone = re.sub(r'\D', '', phone)
        return bool(self.phone_pattern.match(clean_phone))
    
    def validate_password(self, password: str) -> tuple[bool, List[str]]:
        """Validate password strength"""
        errors = []
        
        if not password:
            errors.append("Password cannot be empty")
            return False, errors
        
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long")
        
        if not re.search(r'[A-Z]', password):
            errors.append("Password must contain at least one uppercase letter")
        
        if not re.search(r'[a-z]', password):
            errors.append("Password must contain at least one lowercase letter")
        
        if not re.search(r'\d', password):
            errors.append("Password must contain at least one digit")
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            errors.append("Password must contain at least one special character")
        
        return len(errors) == 0, errors
    
    def validate_username(self, username: str) -> tuple[bool, List[str]]:
        """Validate username format"""
        errors = []
        
        if not username:
            errors.append("Username cannot be empty")
            return False, errors
        
        if len(username) < 3:
            errors.append("Username must be at least 3 characters long")
        
        if len(username) > 20:
            errors.append("Username must be no more than 20 characters long")
        
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            errors.append("Username can only contain letters, numbers, and underscores")
        
        return len(errors) == 0, errors

def sanitize_input(user_input: str) -> str:
    """Sanitize user input to prevent XSS attacks"""
    if not user_input:
        return ""
    
    # Remove potentially dangerous characters
    sanitized = re.sub(r'[<>"\']', '', user_input)
    return sanitized.strip()

def validate_age(age: str) -> tuple[bool, Optional[int]]:
    """Validate and convert age input"""
    try:
        age_int = int(age)
        if 0 <= age_int <= 150:
            return True, age_int
        else:
            return False, None
    except (ValueError, TypeError):
        return False, None

