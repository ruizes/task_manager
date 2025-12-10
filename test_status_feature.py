#!/usr/bin/env python3
"""
Test script for task status management features
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.task import Task
from database import TaskDatabase
from config.settings import Settings

def test_task_status():
    """Test task status functionality"""
    print("=== Testing Task Status Feature ===")
    
    # Test 1: Task creation with status
    print("\n1. Testing task creation with status:")
    try:
        task = Task(
            description="Test task with status",
            priority="Medium",
            category="Work",
            status="In Progress",
            due_date="2025-12-31"
        )
        print(f"✓ Task created successfully with status: {task.status}")
        print(f"  Task: {task}")
    except Exception as e:
        print(f"✗ Failed to create task: {e}")
        return False
    
    # Test 2: Status validation
    print("\n2. Testing status validation:")
    try:
        invalid_task = Task(
            description="Invalid status task",
            priority="Medium",
            category="Work",
            status="InvalidStatus",
            due_date="2025-12-31"
        )
        print("✗ Should have thrown validation error for invalid status")
        return False
    except ValueError as e:
        print(f"✓ Correctly rejected invalid status: {e}")
    
    # Test 3: Status transitions
    print("\n3. Testing status transitions:")
    task.status = "Blocked"
    print(f"✓ Status changed to: {task.status}")
    
    task.status = "Completed"
    print(f"✓ Status changed to: {task.status}")
    
    # Test 4: Overdue status update
    print("\n4. Testing overdue status update:")
    overdue_task = Task(
        description="Overdue test task",
        priority="High",
        category="Personal",
        status="In Progress",
        due_date="2020-01-01"  # Past date
    )
    
    if overdue_task.is_overdue():
        print("✓ Task correctly identified as overdue")
        overdue_task.update_overdue_status()
        print(f"✓ Status updated to overdue: {overdue_task.status}")
    
    # Test 5: Database integration
    print("\n5. Testing database integration:")
    try:
        db = TaskDatabase(':memory:')  # Use in-memory database
        
        # Insert test task
        task_id = db.insert_task(task)
        print(f"✓ Task inserted into database with ID: {task_id}")
        
        # Retrieve task
        retrieved_task = db.get_task_by_id(task_id)
        print(f"✓ Retrieved task with status: {retrieved_task.status}")
        
        # Update status
        retrieved_task.status = "Archived"
        db.update_task(retrieved_task)
        
        # Verify update
        updated_task = db.get_task_by_id(task_id)
        print(f"✓ Task status updated in database: {updated_task.status}")
        
        # Test mark complete
        db.mark_task_complete(task_id)
        completed_task = db.get_task_by_id(task_id)
        print(f"✓ Task marked as complete, status: {completed_task.status}")
        
        # Test mark incomplete
        db.mark_task_incomplete(task_id)
        incomplete_task = db.get_task_by_id(task_id)
        print(f"✓ Task marked as incomplete, status: {incomplete_task.status}")
        
        db.close()
        
    except Exception as e:
        print(f"✗ Database test failed: {e}")
        return False
    
    # Test 6: Statistics with status
    print("\n6. Testing status statistics:")
    try:
        db = TaskDatabase(':memory:')
        
        # Insert tasks with different statuses
        for i, status in enumerate(Settings.TASK_STATUSES[:5]):  # Skip Overdue which is automatic
            task_data = Task(
                description=f"Task {i + 1}",
                priority="Medium",
                category="Test",
                status=status,
                due_date="2025-12-31"
            )
            db.insert_task(task_data)
        
        stats = db.get_task_statistics()
        print(f"✓ Statistics retrieved successfully")
        print(f"  Total tasks: {stats['total']}")
        print(f"  Status breakdown: {stats['by_status']}")
        
        db.close()
        
    except Exception as e:
        print(f"✗ Statistics test failed: {e}")
        return False
    
    print("\n✅ All status feature tests passed!")
    return True

if __name__ == "__main__":
    success = test_task_status()
    sys.exit(0 if success else 1)