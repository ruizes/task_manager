"""Task model with enhanced attributes."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from config.settings import Settings


@dataclass
class Task:
    """
    Task model representing a task with all its attributes.
    
    Attributes:
        id: Unique identifier for the task
        description: Task description
        priority: Task priority (Low, Medium, High, Urgent)
        category: Task category/tag
        due_date: Optional due date for the task
        completed: Whether the task is completed
        created_at: When the task was created
        updated_at: When the task was last updated
        completed_at: When the task was completed
    """
    description: str
    priority: str = "Medium"
    category: str = "General"
    completed: bool = False
    id: Optional[int] = None
    due_date: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    completed_at: Optional[str] = None
    
    def __post_init__(self):
        """Validate task data after initialization."""
        if not self.description or not self.description.strip():
            raise ValueError("Task description cannot be empty")
        
        valid_priorities = ["Low", "Medium", "High", "Urgent"]
        if self.priority not in valid_priorities:
            raise ValueError(f"Priority must be one of {valid_priorities}")
    
    def to_dict(self) -> dict:
        """Convert task to dictionary for serialization."""
        return {
            'id': self.id,
            'description': self.description,
            'priority': self.priority,
            'category': self.category,
            'due_date': self.due_date,
            'completed': self.completed,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'completed_at': self.completed_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Task':
        """Create a Task instance from a dictionary."""
        return cls(**data)
    
    @classmethod
    def from_db_row(cls, row: tuple) -> 'Task':
        """
        Create a Task instance from a database row.
        Expected row format: (id, description, priority, category, due_date, 
                            completed, created_at, updated_at, completed_at)
        """
        return cls(
            id=row[0],
            description=row[1],
            priority=row[2],
            category=row[3],
            due_date=row[4],
            completed=bool(row[5]),
            created_at=row[6],
            updated_at=row[7],
            completed_at=row[8]
        )
    
    @staticmethod
    def _parse_datetime(datetime_string: str) -> Optional[datetime]:
        """
        Parse a datetime string, trying multiple formats.
        
        Args:
            datetime_string: String to parse (may be date-only or datetime)
            
        Returns:
            Parsed datetime object, or None if invalid
        """
        if not datetime_string:
            return None
        
        formats_to_try = [
            Settings.DATETIME_INPUT_FORMAT,
            Settings.DATETIME_FORMAT,
            Settings.DATE_FORMAT,
        ]
        
        for fmt in formats_to_try:
            try:
                parsed = datetime.strptime(datetime_string, fmt)
                return parsed
            except ValueError:
                continue
        
        return None
    
    def get_due_datetime(self) -> Optional[datetime]:
        """Get the due date as a datetime object."""
        if not self.due_date:
            return None
        
        return self._parse_datetime(self.due_date)
    
    def is_overdue(self) -> bool:
        """Check if task is overdue."""
        if not self.due_date or self.completed:
            return False
        
        due_datetime = self.get_due_datetime()
        if not due_datetime:
            return False
        
        now = datetime.now()
        
        if due_datetime.time() == datetime.min.time():
            return due_datetime.date() < now.date()
        
        return due_datetime < now
    
    def is_soon_due(self, minutes_before: Optional[int] = None) -> bool:
        """
        Check if task is due soon (within the reminder window).
        
        Args:
            minutes_before: Number of minutes before due time to consider as "soon".
                           If None, uses Settings.REMINDER_MINUTES_BEFORE.
        
        Returns:
            True if task is due soon and not completed, False otherwise
        """
        if not self.due_date or self.completed:
            return False
        
        if minutes_before is None:
            minutes_before = Settings.REMINDER_MINUTES_BEFORE
        
        due_datetime = self.get_due_datetime()
        if not due_datetime:
            return False
        
        now = datetime.now()
        reminder_time = due_datetime - timedelta(minutes=minutes_before)
        
        if self.is_overdue():
            return False
        
        return now >= reminder_time
    
    def get_time_until_due(self) -> Optional[timedelta]:
        """
        Get the time remaining until the task is due.
        
        Returns:
            Time delta until due date, or None if no due date or already overdue
        """
        if not self.due_date or self.completed:
            return None
        
        due_datetime = self.get_due_datetime()
        if not due_datetime:
            return None
        
        now = datetime.now()
        
        if due_datetime <= now:
            return None
        
        return due_datetime - now
    
    def __str__(self) -> str:
        """String representation of the task."""
        status = "✓" if self.completed else "○"
        due = f" (Due: {self.due_date})" if self.due_date else ""
        return f"{status} [{self.priority}] {self.description}{due}"
