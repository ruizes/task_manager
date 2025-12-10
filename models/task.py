"""Task model with enhanced attributes."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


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
        status: Task status (Pending, In Progress, Blocked, Completed, Archived, Overdue)
        created_at: When the task was created
        updated_at: When the task was last updated
        completed_at: When the task was completed
    """
    description: str
    priority: str = "Medium"
    category: str = "General"
    status: str = "Pending"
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
        
        valid_statuses = ["Pending", "In Progress", "Blocked", "Completed", "Archived", "Overdue"]
        if self.status not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")
        
        # Blocked status cannot have due date
        if self.status == "Blocked" and self.due_date is not None:
            raise ValueError("Blocked tasks cannot have a due date")
    
    def to_dict(self) -> dict:
        """Convert task to dictionary for serialization."""
        return {
            'id': self.id,
            'description': self.description,
            'priority': self.priority,
            'category': self.category,
            'due_date': self.due_date,
            'status': self.status,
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
                            status, created_at, updated_at, completed_at)
        """
        return cls(
            id=row[0],
            description=row[1],
            priority=row[2],
            category=row[3],
            due_date=row[4],
            status=row[5],
            created_at=row[6],
            updated_at=row[7],
            completed_at=row[8]
        )
    
    def is_overdue(self) -> bool:
        """Check if task is overdue."""
        if not self.due_date or self.status in ["Completed", "Archived"]:
            return False
        
        try:
            due = datetime.strptime(self.due_date, "%Y-%m-%d")
            return due.date() < datetime.now().date()
        except ValueError:
            return False
    
    def update_overdue_status(self) -> bool:
        """Update task status to Overdue if applicable."""
        if self.status == "In Progress" and self.is_overdue():
            old_status = self.status
            self.status = "Overdue"
            return old_status != self.status
        return False
    
    def can_transition_to(self, new_status: str) -> bool:
        """Check if task can transition to the given status."""
        from config.settings import Settings
        return new_status in Settings.STATUS_TRANSITIONS.get(self.status, [])
    
    def transition_to(self, new_status: str):
        """Transition task to new status if allowed."""
        if not self.can_transition_to(new_status):
            raise ValueError(f"Cannot transition from {self.status} to {new_status}")
        
        # Blocked status cannot have due date
        if new_status == "Blocked" and self.due_date is not None:
            self.due_date = None
        
        # Update completed_at when transitioning to Completed
        if new_status == "Completed" and self.status != "Completed":
            self.completed_at = datetime.now().isoformat()
        elif new_status != "Completed" and self.completed_at is not None:
            self.completed_at = None
            
        self.status = new_status
    
    def __str__(self) -> str:
        """String representation of the task."""
        status_emojis = {
            "Pending": "○",
            "In Progress": "⏳",
            "Blocked": "⛔",
            "Completed": "✓",
            "Archived": "📦",
            "Overdue": "⚠️"
        }
        emoji = status_emojis.get(self.status, "○")
        due = f" (Due: {self.due_date})" if self.due_date else ""
        return f"{emoji} [{self.status}] [{self.priority}] {self.description}{due}"
