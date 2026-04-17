"""Reminder service for task management application."""
import logging
from datetime import datetime, timedelta
from typing import Callable, List, Optional, Set

from config.settings import Settings
from database import TaskDatabase, DatabaseError
from models.task import Task

logger = logging.getLogger("TaskManager.Reminder")


class ReminderService:
    """
    Service to check for tasks that are due soon and trigger reminders.
    
    This service:
    1. Periodically checks for tasks due within the reminder window
    2. Keeps track of already-reminded tasks to avoid duplicate notifications
    3. Provides callbacks for UI integration
    """
    
    def __init__(
        self, 
        db: TaskDatabase,
        on_reminder: Optional[Callable[[List[Task]], None]] = None,
        check_interval: Optional[int] = None,
        minutes_before: Optional[int] = None
    ):
        """
        Initialize the reminder service.
        
        Args:
            db: TaskDatabase instance for querying tasks
            on_reminder: Callback function when reminders should be shown
            check_interval: How often to check for reminders (seconds)
            minutes_before: Minutes before due time to trigger reminder
        """
        self.db = db
        self.on_reminder = on_reminder
        self.check_interval = check_interval or Settings.REMINDER_CHECK_INTERVAL
        self.minutes_before = minutes_before or Settings.REMINDER_MINUTES_BEFORE
        
        self._enabled = Settings.REMINDER_ENABLED
        self._reminded_task_ids: Set[int] = set()
        self._running = False
        self._last_check: Optional[datetime] = None
        
        logger.info(f"Reminder service initialized (check every {self.check_interval}s, remind {self.minutes_before}min before due)")
    
    def enable(self):
        """Enable the reminder service."""
        self._enabled = True
        logger.info("Reminder service enabled")
    
    def disable(self):
        """Disable the reminder service."""
        self._enabled = False
        logger.info("Reminder service disabled")
    
    def is_enabled(self) -> bool:
        """Check if reminder service is enabled."""
        return self._enabled
    
    def get_tasks_due_soon(self) -> List[Task]:
        """
        Get all tasks that are due soon (within the reminder window).
        
        Returns:
            List of Task objects that are due soon and not completed
        """
        try:
            all_tasks = self.db.get_all_tasks(include_completed=False)
            
            due_soon = []
            for task in all_tasks:
                if task.is_soon_due(self.minutes_before):
                    due_soon.append(task)
            
            return due_soon
        except DatabaseError as e:
            logger.error(f"Failed to get tasks due soon: {e}")
            return []
    
    def get_new_reminders(self) -> List[Task]:
        """
        Get tasks that need a new reminder (not yet reminded in this session).
        
        Returns:
            List of Task objects that need reminders
        """
        due_soon = self.get_tasks_due_soon()
        
        new_reminders = []
        for task in due_soon:
            if task.id is not None and task.id not in self._reminded_task_ids:
                new_reminders.append(task)
                self._reminded_task_ids.add(task.id)
        
        return new_reminders
    
    def check_and_remind(self) -> List[Task]:
        """
        Check for tasks due soon and trigger reminders if needed.
        
        Returns:
            List of tasks that triggered new reminders
        """
        if not self._enabled:
            return []
        
        self._last_check = datetime.now()
        
        new_reminders = self.get_new_reminders()
        
        if new_reminders and self.on_reminder:
            try:
                self.on_reminder(new_reminders)
                logger.info(f"Triggered reminders for {len(new_reminders)} tasks")
            except Exception as e:
                logger.error(f"Failed to execute reminder callback: {e}")
        
        return new_reminders
    
    def clear_reminded_cache(self):
        """Clear the cache of reminded tasks (useful after task updates)."""
        self._reminded_task_ids.clear()
        logger.debug("Reminded task cache cleared")
    
    def clear_task_from_cache(self, task_id: int):
        """
        Remove a specific task from the reminded cache.
        
        Args:
            task_id: ID of task to remove from cache
        """
        if task_id in self._reminded_task_ids:
            self._reminded_task_ids.discard(task_id)
            logger.debug(f"Task {task_id} removed from reminder cache")
    
    def get_last_check_time(self) -> Optional[datetime]:
        """Get the time of the last reminder check."""
        return self._last_check
    
    def get_reminder_count(self) -> int:
        """Get the number of tasks that have been reminded in this session."""
        return len(self._reminded_task_ids)


class ReminderScheduler:
    """
    Scheduler for periodic reminder checks in Tkinter applications.
    
    Uses Tkinter's after() method to schedule periodic checks.
    """
    
    def __init__(
        self,
        root,  # tk.Tk
        reminder_service: ReminderService
    ):
        """
        Initialize the reminder scheduler.
        
        Args:
            root: Tkinter root window
            reminder_service: ReminderService instance
        """
        self.root = root
        self.reminder_service = reminder_service
        self._after_id = None
        self._running = False
        
        logger.info("Reminder scheduler initialized")
    
    def start(self):
        """Start the periodic reminder checks."""
        if self._running:
            return
        
        self._running = True
        logger.info("Reminder scheduler started")
        self._schedule_next_check()
    
    def stop(self):
        """Stop the periodic reminder checks."""
        if self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None
        
        self._running = False
        logger.info("Reminder scheduler stopped")
    
    def _schedule_next_check(self):
        """Schedule the next reminder check."""
        if not self._running:
            return
        
        interval_ms = self.reminder_service.check_interval * 1000
        self._after_id = self.root.after(interval_ms, self._do_check)
    
    def _do_check(self):
        """Perform a reminder check and schedule the next one."""
        try:
            self.reminder_service.check_and_remind()
        except Exception as e:
            logger.error(f"Error during reminder check: {e}")
        finally:
            self._schedule_next_check()
    
    def is_running(self) -> bool:
        """Check if the scheduler is running."""
        return self._running
