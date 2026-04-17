"""Unit tests for Task model including task types and recurring tasks."""
import unittest
from datetime import datetime, timedelta

from models.task import Task
from config.settings import Settings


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
        self.assertEqual(task.task_type, Settings.DEFAULT_TASK_TYPE)
    
    def test_task_validation(self):
        """Test task validation."""
        # Empty description should raise error
        with self.assertRaises(ValueError):
            Task(description="")
        
        # Invalid priority should raise error
        with self.assertRaises(ValueError):
            Task(description="Test", priority="Invalid")
        
        # Invalid task type should raise error
        with self.assertRaises(ValueError):
            Task(description="Test", task_type="InvalidType")
        
        # Invalid recurring pattern should raise error
        with self.assertRaises(ValueError):
            Task(description="Test", task_type="Recurring", recurring_pattern="InvalidPattern")
        
        # Invalid recurring interval should raise error
        with self.assertRaises(ValueError):
            Task(description="Test", task_type="Recurring", recurring_interval=0)
    
    def test_task_to_dict(self):
        """Test task serialization to dict."""
        task = Task(
            id=1,
            description="Test task",
            priority="High",
            category="Work",
            due_date="2025-12-31",
            task_type="Recurring",
            recurring_pattern="Daily",
            recurring_interval=2,
            recurring_end_date="2026-01-31"
        )
        
        data = task.to_dict()
        
        self.assertEqual(data['id'], 1)
        self.assertEqual(data['description'], "Test task")
        self.assertEqual(data['priority'], "High")
        self.assertEqual(data['category'], "Work")
        self.assertEqual(data['due_date'], "2025-12-31")
        self.assertEqual(data['task_type'], "Recurring")
        self.assertEqual(data['recurring_pattern'], "Daily")
        self.assertEqual(data['recurring_interval'], 2)
        self.assertEqual(data['recurring_end_date'], "2026-01-31")
    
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
            'completed_at': None,
            'task_type': "Weekend",
            'recurring_pattern': None,
            'recurring_days': None,
            'recurring_interval': 1,
            'recurring_end_date': None,
            'last_occurrence_date': None
        }
        
        task = Task.from_dict(data)
        
        self.assertEqual(task.id, 1)
        self.assertEqual(task.description, "Test task")
        self.assertEqual(task.priority, "Low")
        self.assertEqual(task.category, "Personal")
        self.assertEqual(task.task_type, "Weekend")
    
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
    
    def test_task_type_methods(self):
        """Test task type detection methods."""
        # Normal task
        normal_task = Task(description="Normal task", task_type="Normal")
        self.assertFalse(normal_task.is_recurring())
        self.assertFalse(normal_task.is_weekend_task())
        
        # Recurring task
        recurring_task = Task(description="Recurring task", task_type="Recurring")
        self.assertTrue(recurring_task.is_recurring())
        self.assertFalse(recurring_task.is_weekend_task())
        
        # Weekend task
        weekend_task = Task(description="Weekend task", task_type="Weekend")
        self.assertFalse(weekend_task.is_recurring())
        self.assertTrue(weekend_task.is_weekend_task())
    
    def test_recurring_days_handling(self):
        """Test recurring days list handling."""
        task = Task(description="Test recurring days", task_type="Recurring")
        
        # Initially no days
        self.assertEqual(task.get_recurring_days_list(), [])
        
        # Set some days
        days = ["Monday", "Wednesday", "Friday"]
        task.set_recurring_days_list(days)
        
        # Verify days are stored correctly
        self.assertEqual(task.get_recurring_days_list(), days)
        
        # Verify JSON format
        import json
        self.assertEqual(json.loads(task.recurring_days), days)
        
        # Clear days
        task.set_recurring_days_list([])
        self.assertIsNone(task.recurring_days)
        self.assertEqual(task.get_recurring_days_list(), [])
    
    def test_calculate_next_due_date_daily(self):
        """Test calculating next due date for daily recurring tasks."""
        task = Task(
            description="Daily task",
            task_type="Recurring",
            recurring_pattern="Daily",
            recurring_interval=1
        )
        
        next_date = task.calculate_next_due_date()
        self.assertIsNotNone(next_date)
        
        # With interval of 2
        task.recurring_interval = 2
        next_date2 = task.calculate_next_due_date()
        self.assertIsNotNone(next_date2)
    
    def test_calculate_next_due_date_weekly(self):
        """Test calculating next due date for weekly recurring tasks."""
        task = Task(
            description="Weekly task",
            task_type="Recurring",
            recurring_pattern="Weekly",
            recurring_interval=1
        )
        task.set_recurring_days_list(["Monday", "Wednesday"])
        
        next_date = task.calculate_next_due_date()
        self.assertIsNotNone(next_date)
    
    def test_should_generate_next_occurrence(self):
        """Test should_generate_next_occurrence method."""
        # Normal task should not generate
        normal_task = Task(description="Normal task")
        self.assertFalse(normal_task.should_generate_next_occurrence())
        
        # Recurring task without end date should generate
        recurring_task = Task(description="Recurring task", task_type="Recurring")
        self.assertTrue(recurring_task.should_generate_next_occurrence())
        
        # Recurring task with future end date should generate
        future_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        task_with_future_end = Task(
            description="Recurring with future end",
            task_type="Recurring",
            recurring_end_date=future_date
        )
        self.assertTrue(task_with_future_end.should_generate_next_occurrence())
    
    def test_generate_next_occurrence(self):
        """Test generating next occurrence of a recurring task."""
        task = Task(
            description="Daily recurring task",
            priority="Medium",
            category="Work",
            task_type="Recurring",
            recurring_pattern="Daily",
            recurring_interval=1
        )
        
        next_task = task.generate_next_occurrence()
        
        self.assertIsNotNone(next_task)
        self.assertEqual(next_task.description, task.description)
        self.assertEqual(next_task.priority, task.priority)
        self.assertEqual(next_task.category, task.category)
        self.assertEqual(next_task.task_type, task.task_type)
        self.assertEqual(next_task.recurring_pattern, task.recurring_pattern)
        self.assertIsNotNone(next_task.due_date)
        self.assertIsNotNone(next_task.last_occurrence_date)
    
    def test_task_str_with_types(self):
        """Test string representation of tasks with different types."""
        # Normal task
        normal_task = Task(description="Normal task")
        str_normal = str(normal_task)
        self.assertIn("Normal task", str_normal)
        self.assertNotIn("Recurring", str_normal)
        self.assertNotIn("Weekend", str_normal)
        
        # Recurring task
        recurring_task = Task(description="Recurring task", task_type="Recurring", recurring_pattern="Weekly")
        str_recurring = str(recurring_task)
        self.assertIn("Recurring task", str_recurring)
        self.assertIn("Recurring", str_recurring)
        self.assertIn("Weekly", str_recurring)
        
        # Weekend task
        weekend_task = Task(description="Weekend task", task_type="Weekend")
        str_weekend = str(weekend_task)
        self.assertIn("Weekend task", str_weekend)
        self.assertIn("Weekend", str_weekend)
    
    def test_recurring_days_validation(self):
        """Test validation of recurring days JSON format."""
        # Valid JSON
        valid_task = Task(
            description="Valid",
            task_type="Recurring",
            recurring_days='["Monday", "Wednesday"]'
        )
        self.assertEqual(valid_task.get_recurring_days_list(), ["Monday", "Wednesday"])
        
        # Invalid JSON should raise error
        with self.assertRaises(ValueError):
            Task(
                description="Invalid JSON",
                task_type="Recurring",
                recurring_days='invalid json'
            )
        
        # Invalid day should raise error
        with self.assertRaises(ValueError):
            Task(
                description="Invalid day",
                task_type="Recurring",
                recurring_days='["InvalidDay"]'
            )
    
    def test_from_db_row_compatibility(self):
        """Test from_db_row with old schema (without task type fields)."""
        # Old format (9 fields)
        old_row = (
            1, "Old task", "Medium", "General", "2025-12-31",
            0, "2025-01-01T10:00:00", "2025-01-01T10:00:00", None
        )
        
        task = Task.from_db_row(old_row)
        
        self.assertEqual(task.id, 1)
        self.assertEqual(task.description, "Old task")
        self.assertEqual(task.priority, "Medium")
        self.assertEqual(task.category, "General")
        # Default values for new fields
        self.assertEqual(task.task_type, Settings.DEFAULT_TASK_TYPE)
        self.assertIsNone(task.recurring_pattern)
        self.assertEqual(task.recurring_interval, 1)
        
        # New format (15+ fields)
        new_row = (
            1, "New task", "High", "Work", "2025-12-31",
            0, "2025-01-01T10:00:00", "2025-01-01T10:00:00", None,
            "Recurring", "Daily", '["Monday"]', 2, "2026-01-31", "2025-12-30"
        )
        
        task2 = Task.from_db_row(new_row)
        
        self.assertEqual(task2.id, 1)
        self.assertEqual(task2.description, "New task")
        self.assertEqual(task2.task_type, "Recurring")
        self.assertEqual(task2.recurring_pattern, "Daily")
        self.assertEqual(task2.recurring_interval, 2)
        self.assertEqual(task2.recurring_end_date, "2026-01-31")
        self.assertEqual(task2.last_occurrence_date, "2025-12-30")


if __name__ == '__main__':
    unittest.main()
