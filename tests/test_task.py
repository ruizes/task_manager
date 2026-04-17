"""Unit tests for Task model."""
import unittest
from datetime import datetime, timedelta

from models.task import Task


class TestTask(unittest.TestCase):
    """Test cases for Task model."""
    
    def test_task_creation(self):
        """Test basic task creation."""
        task = Task(
            description="Test task",
            priority="Medium",
            category="General"
        )
        
        self.assertEqual(task.description, "Test task")
        self.assertEqual(task.priority, "Medium")
        self.assertEqual(task.category, "General")
        self.assertFalse(task.completed)
    
    def test_task_validation(self):
        """Test task validation."""
        # Empty description should raise error
        with self.assertRaises(ValueError):
            Task(description="")
        
        # Invalid priority should raise error
        with self.assertRaises(ValueError):
            Task(description="Test", priority="Invalid")
    
    def test_task_to_dict(self):
        """Test task serialization to dict."""
        task = Task(
            id=1,
            description="Test task",
            priority="High",
            category="Work",
            due_date="2025-12-31"
        )
        
        data = task.to_dict()
        
        self.assertEqual(data['id'], 1)
        self.assertEqual(data['description'], "Test task")
        self.assertEqual(data['priority'], "High")
        self.assertEqual(data['category'], "Work")
        self.assertEqual(data['due_date'], "2025-12-31")
    
    def test_task_from_dict(self):
        """Test task deserialization from dict."""
        data = {
            'id': 1,
            'description': "Test task",
            'priority': "Low",
            'category': "Personal",
            'due_date': None,
            'completed': False,
            'created_at': None,
            'updated_at': None,
            'completed_at': None
        }
        
        task = Task.from_dict(data)
        
        self.assertEqual(task.id, 1)
        self.assertEqual(task.description, "Test task")
        self.assertEqual(task.priority, "Low")
        self.assertEqual(task.category, "Personal")
    
    def test_task_is_overdue(self):
        """Test overdue task detection."""
        # Task with past due date
        task_overdue = Task(
            description="Overdue task",
            due_date="2020-01-01"
        )
        self.assertTrue(task_overdue.is_overdue())
        
        # Task with future due date
        task_future = Task(
            description="Future task",
            due_date="2030-12-31"
        )
        self.assertFalse(task_future.is_overdue())
        
        # Completed task should not be overdue
        task_completed = Task(
            description="Completed task",
            due_date="2020-01-01",
            completed=True
        )
        self.assertFalse(task_completed.is_overdue())
        
        # Task without due date
        task_no_date = Task(description="No date task")
        self.assertFalse(task_no_date.is_overdue())
    
    def test_get_due_datetime(self):
        """Test parsing due date datetime."""
        # Test date-only format
        task_date = Task(description="Date task", due_date="2025-12-31")
        dt = task_date.get_due_datetime()
        self.assertIsNotNone(dt)
        self.assertEqual(dt.year, 2025)
        self.assertEqual(dt.month, 12)
        self.assertEqual(dt.day, 31)
        
        # Test datetime format
        task_datetime = Task(description="Datetime task", due_date="2025-12-31 14:30")
        dt = task_datetime.get_due_datetime()
        self.assertIsNotNone(dt)
        self.assertEqual(dt.hour, 14)
        self.assertEqual(dt.minute, 30)
        
        # Test None due date
        task_none = Task(description="No due date")
        self.assertIsNone(task_none.get_due_datetime())
    
    def test_is_soon_due(self):
        """Test detection of tasks due soon."""
        now = datetime.now()
        
        # Task due in 30 minutes (should be considered soon due)
        due_in_30 = now + timedelta(minutes=30)
        task_soon = Task(
            description="Soon due task",
            due_date=due_in_30.strftime("%Y-%m-%d %H:%M")
        )
        self.assertTrue(task_soon.is_soon_due(minutes_before=60))
        
        # Task due in 2 hours (should NOT be considered soon due with 60min window)
        due_in_2h = now + timedelta(hours=2)
        task_not_soon = Task(
            description="Not soon due task",
            due_date=due_in_2h.strftime("%Y-%m-%d %H:%M")
        )
        self.assertFalse(task_not_soon.is_soon_due(minutes_before=60))
        
        # Completed task should not be soon due
        task_completed = Task(
            description="Completed task",
            due_date=due_in_30.strftime("%Y-%m-%d %H:%M"),
            completed=True
        )
        self.assertFalse(task_completed.is_soon_due())
        
        # Overdue task should not be soon due
        overdue_time = now - timedelta(hours=1)
        task_overdue = Task(
            description="Overdue task",
            due_date=overdue_time.strftime("%Y-%m-%d %H:%M")
        )
        self.assertFalse(task_overdue.is_soon_due())
    
    def test_get_time_until_due(self):
        """Test getting time until due date."""
        now = datetime.now()
        
        # Task due in 45 minutes
        due_in_45 = now + timedelta(minutes=45)
        task = Task(
            description="Future task",
            due_date=due_in_45.strftime("%Y-%m-%d %H:%M")
        )
        time_remaining = task.get_time_until_due()
        self.assertIsNotNone(time_remaining)
        self.assertGreater(time_remaining.total_seconds(), 0)
        
        # Overdue task should return None
        overdue_time = now - timedelta(hours=1)
        task_overdue = Task(
            description="Overdue task",
            due_date=overdue_time.strftime("%Y-%m-%d %H:%M")
        )
        self.assertIsNone(task_overdue.get_time_until_due())
        
        # Completed task should return None
        task_completed = Task(
            description="Completed task",
            due_date=due_in_45.strftime("%Y-%m-%d %H:%M"),
            completed=True
        )
        self.assertIsNone(task_completed.get_time_until_due())
        
        # No due date should return None
        task_no_date = Task(description="No date task")
        self.assertIsNone(task_no_date.get_time_until_due())


if __name__ == '__main__':
    unittest.main()
