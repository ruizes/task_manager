"""Validation utilities for task data."""
import re
from datetime import datetime
from typing import Optional, Tuple

from config.settings import Settings


class TaskValidator:
    """Validator for task attributes."""
    
    @staticmethod
    def validate_description(description: str) -> Tuple[bool, Optional[str]]:
        """
        Validate task description.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not description or not description.strip():
            return False, "Description cannot be empty"
        
        if len(description) > 500:
            return False, "Description cannot exceed 500 characters"
        
        return True, None
    
    @staticmethod
    def validate_priority(priority: str) -> Tuple[bool, Optional[str]]:
        """
        Validate task priority.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if priority not in Settings.PRIORITY_LEVELS:
            return False, f"Priority must be one of {Settings.PRIORITY_LEVELS}"
        
        return True, None
    
    @staticmethod
    def validate_date(date_string: str) -> Tuple[bool, Optional[str]]:
        """
        Validate date string.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not date_string:
            return True, None  # Empty date is valid
        
        try:
            datetime.strptime(date_string, Settings.DATE_FORMAT)
            return True, None
        except ValueError:
            return False, f"Date must be in format {Settings.DATE_FORMAT}"
    
    @staticmethod
    def validate_category(category: str) -> Tuple[bool, Optional[str]]:
        """
        Validate category name.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not category or not category.strip():
            return False, "Category cannot be empty"
        
        if len(category) > 50:
            return False, "Category name cannot exceed 50 characters"
        
        # Check for valid characters (alphanumeric, spaces, hyphens, underscores)
        if not re.match(r'^[\w\s\-]+$', category):
            return False, "Category can only contain letters, numbers, spaces, hyphens, and underscores"
        
        return True, None
    
    @staticmethod
    def validate_status(status: str) -> Tuple[bool, Optional[str]]:
        """
        Validate task status.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if status not in Settings.TASK_STATUSES:
            return False, f"Status must be one of {Settings.TASK_STATUSES}"
        
        return True, None
    
    @staticmethod
    def validate_status_transition(current_status: str, new_status: str) -> Tuple[bool, Optional[str]]:
        """
        Validate status transition according to allowed rules.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if new_status not in Settings.TASK_STATUSES:
            return False, f"Invalid status: {new_status}"
        
        if current_status not in Settings.STATUS_TRANSITIONS:
            return False, f"Unknown current status: {current_status}"
        
        if new_status not in Settings.STATUS_TRANSITIONS[current_status]:
            return False, f"Cannot transition from {current_status} to {new_status}"
        
        return True, None
    
    @staticmethod
    def validate_blocked_status_with_date(status: str, due_date: Optional[str]) -> Tuple[bool, Optional[str]]:
        """
        Validate that Blocked status cannot have due date.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if status == "Blocked" and due_date is not None and due_date.strip():
            return False, "Blocked tasks cannot have a due date"
        
        return True, None
