"""Task model with enhanced attributes including recurring tasks and weekend tasks."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional, List
import json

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
        
        # New attributes for task types
        task_type: Type of task (Normal, Recurring, Weekend)
        recurring_pattern: Pattern for recurring tasks (Daily, Weekly, Biweekly, Monthly, Yearly)
        recurring_days: JSON string of days for weekly patterns (e.g., ["Monday", "Wednesday"])
        recurring_interval: Interval for recurring tasks (e.g., every 2 weeks)
        recurring_end_date: End date for recurring tasks
        last_occurrence_date: Last date the recurring task was generated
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
    
    # New task type attributes
    task_type: str = Settings.DEFAULT_TASK_TYPE
    recurring_pattern: Optional[str] = None
    recurring_days: Optional[str] = None  # JSON string
    recurring_interval: int = 1
    recurring_end_date: Optional[str] = None
    last_occurrence_date: Optional[str] = None
    
    def __post_init__(self):
        """Validate task data after initialization."""
        if not self.description or not self.description.strip():
            raise ValueError("Task description cannot be empty")
        
        valid_priorities = Settings.PRIORITY_LEVELS
        if self.priority not in valid_priorities:
            raise ValueError(f"Priority must be one of {valid_priorities}")
        
        # Validate task type
        if self.task_type not in Settings.TASK_TYPES:
            raise ValueError(f"Task type must be one of {Settings.TASK_TYPES}")
        
        # Validate recurring pattern if task type is Recurring
        if self.task_type == "Recurring":
            if self.recurring_pattern and self.recurring_pattern not in Settings.RECURRING_PATTERNS:
                raise ValueError(f"Recurring pattern must be one of {Settings.RECURRING_PATTERNS}")
        
        # Validate recurring interval
        if self.recurring_interval < 1:
            raise ValueError("Recurring interval must be at least 1")
        
        # Validate recurring_days JSON format if provided
        if self.recurring_days:
            try:
                days = json.loads(self.recurring_days)
                if not isinstance(days, list):
                    raise ValueError("Recurring days must be a list")
                for day in days:
                    if day not in Settings.DAYS_OF_WEEK:
                        raise ValueError(f"Invalid day: {day}")
            except json.JSONDecodeError:
                raise ValueError("Recurring days must be valid JSON")
    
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
            'completed_at': self.completed_at,
            'task_type': self.task_type,
            'recurring_pattern': self.recurring_pattern,
            'recurring_days': self.recurring_days,
            'recurring_interval': self.recurring_interval,
            'recurring_end_date': self.recurring_end_date,
            'last_occurrence_date': self.last_occurrence_date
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
                            completed, created_at, updated_at, completed_at,
                            task_type, recurring_pattern, recurring_days, 
                            recurring_interval, recurring_end_date, last_occurrence_date)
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
            completed_at=row[8],
            task_type=row[9] if len(row) > 9 and row[9] else Settings.DEFAULT_TASK_TYPE,
            recurring_pattern=row[10] if len(row) > 10 else None,
            recurring_days=row[11] if len(row) > 11 else None,
            recurring_interval=row[12] if len(row) > 12 and row[12] else 1,
            recurring_end_date=row[13] if len(row) > 13 else None,
            last_occurrence_date=row[14] if len(row) > 14 else None
        )
    
    def is_overdue(self) -> bool:
        """Check if task is overdue."""
        if not self.due_date or self.completed:
            return False
        
        try:
            due = datetime.strptime(self.due_date, "%Y-%m-%d")
            return due.date() < datetime.now().date()
        except ValueError:
            return False
    
    def is_recurring(self) -> bool:
        """Check if this is a recurring task."""
        return self.task_type == "Recurring"
    
    def is_weekend_task(self) -> bool:
        """Check if this is a weekend-only task."""
        return self.task_type == "Weekend"
    
    def get_recurring_days_list(self) -> List[str]:
        """Get recurring days as a Python list."""
        if self.recurring_days:
            try:
                return json.loads(self.recurring_days)
            except (json.JSONDecodeError, TypeError):
                return []
        return []
    
    def set_recurring_days_list(self, days: List[str]):
        """Set recurring days from a Python list."""
        if days:
            self.recurring_days = json.dumps(days)
        else:
            self.recurring_days = None
    
    def should_generate_next_occurrence(self) -> bool:
        """Check if the next occurrence should be generated."""
        if not self.is_recurring():
            return False
        
        # If no end date specified, always can generate
        if not self.recurring_end_date:
            return True
        
        # Check if we've passed the end date
        try:
            end_date = datetime.strptime(self.recurring_end_date, "%Y-%m-%d").date()
            today = datetime.now().date()
            return today <= end_date
        except ValueError:
            return True
    
    def calculate_next_due_date(self) -> Optional[str]:
        """Calculate the next due date based on recurring pattern."""
        if not self.is_recurring():
            return None
        
        today = datetime.now().date()
        
        # Start from last occurrence or today
        if self.last_occurrence_date:
            try:
                start_date = datetime.strptime(self.last_occurrence_date, "%Y-%m-%d").date()
            except ValueError:
                start_date = today
        else:
            start_date = today
        
        pattern = self.recurring_pattern
        interval = self.recurring_interval
        
        if pattern == "Daily":
            next_date = start_date + timedelta(days=interval)
        elif pattern == "Weekly":
            next_date = self._calculate_next_weekly_date(start_date, interval)
        elif pattern == "Biweekly":
            next_date = self._calculate_next_weekly_date(start_date, interval * 2)
        elif pattern == "Monthly":
            next_date = self._calculate_next_monthly_date(start_date, interval)
        elif pattern == "Yearly":
            next_date = self._calculate_next_yearly_date(start_date, interval)
        else:
            return None
        
        # Ensure next date is in the future
        if next_date <= today:
            next_date = today + timedelta(days=1)
        
        return next_date.strftime("%Y-%m-%d")
    
    def _calculate_next_weekly_date(self, start_date, interval: int):
        """Calculate next weekly occurrence based on selected days."""
        recurring_days = self.get_recurring_days_list()
        
        if not recurring_days:
            return start_date + timedelta(weeks=interval)
        
        # Get day numbers (Monday=0, Sunday=6)
        day_map = {day: i for i, day in enumerate(Settings.DAYS_OF_WEEK)}
        target_days = sorted([day_map[day] for day in recurring_days])
        
        current_weekday = start_date.weekday()
        
        # Find next target day in current week
        for day in target_days:
            if day > current_weekday:
                return start_date + timedelta(days=day - current_weekday)
        
        # All days passed, go to next week interval
        days_to_first_day = (7 - current_weekday) + target_days[0]
        return start_date + timedelta(days=days_to_first_day, weeks=interval - 1)
    
    def _calculate_next_monthly_date(self, start_date, interval: int):
        """Calculate next monthly occurrence."""
        month = start_date.month - 1 + interval
        year = start_date.year + month // 12
        month = month % 12 + 1
        day = start_date.day
        
        # Handle months with fewer days
        if month == 2:
            if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0):
                day = min(day, 29)
            else:
                day = min(day, 28)
        elif month in [4, 6, 9, 11]:
            day = min(day, 30)
        
        return start_date.replace(year=year, month=month, day=day)
    
    def _calculate_next_yearly_date(self, start_date, interval: int):
        """Calculate next yearly occurrence."""
        year = start_date.year + interval
        month = start_date.month
        day = start_date.day
        
        # Handle leap year February 29
        if month == 2 and day == 29:
            if not (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)):
                day = 28
        
        return start_date.replace(year=year, month=month, day=day)
    
    def generate_next_occurrence(self) -> Optional['Task']:
        """Generate the next occurrence of a recurring task."""
        if not self.should_generate_next_occurrence():
            return None
        
        next_due_date = self.calculate_next_due_date()
        if not next_due_date:
            return None
        
        # Check if next due date is beyond end date
        if self.recurring_end_date:
            try:
                end_date = datetime.strptime(self.recurring_end_date, "%Y-%m-%d").date()
                next_date = datetime.strptime(next_due_date, "%Y-%m-%d").date()
                if next_date > end_date:
                    return None
            except ValueError:
                pass
        
        # Create new task (copy of this one with new due date)
        new_task = Task(
            description=self.description,
            priority=self.priority,
            category=self.category,
            due_date=next_due_date,
            task_type=self.task_type,
            recurring_pattern=self.recurring_pattern,
            recurring_days=self.recurring_days,
            recurring_interval=self.recurring_interval,
            recurring_end_date=self.recurring_end_date,
            last_occurrence_date=next_due_date
        )
        
        return new_task
    
    def __str__(self) -> str:
        """String representation of the task."""
        status = "✓" if self.completed else "○"
        due = f" (Due: {self.due_date})" if self.due_date else ""
        
        type_label = ""
        if self.task_type == "Recurring":
            pattern = self.recurring_pattern or "Daily"
            type_label = f" [Recurring: {pattern}]"
        elif self.task_type == "Weekend":
            type_label = " [Weekend]"
        
        return f"{status} [{self.priority}] {self.description}{due}{type_label}"
