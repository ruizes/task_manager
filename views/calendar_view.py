"""Calendar view for displaying tasks by their due dates with interactive month view."""
import tkinter as tk
from tkinter import ttk, messagebox, Canvas, Frame, Label
from typing import List, Dict, Callable, Optional
from datetime import datetime, date, timedelta
from models.task import Task
from config.settings import Settings


class MonthCalendar(Frame):
    """Interactive month calendar view for displaying tasks by date."""
    
    def __init__(
        self, 
        parent: tk.Widget,
        on_task_click: Callable[[Task], None],
        on_date_click: Callable[[Optional[date]], None]
    ):
        super().__init__(parent, bg="white")
        self.on_task_click = on_task_click
        self.on_date_click = on_date_click
        
        self.current_date = date.today()
        self.tasks_by_date: Dict[str, List[Task]] = {}
        
        # Setup header
        self._setup_header()
        
        # Setup days grid
        self._setup_days_grid()
        
        # Setup task detail panel
        self._setup_task_panel()
    
    def _setup_header(self) -> None:
        """Create calendar header with month navigation."""
        header_frame = Frame(self, bg="white", padx=10, pady=10)
        header_frame.pack(fill="x")
        
        # Previous month button
        self.prev_btn = ttk.Button(
            header_frame,
            text="<",
            command=self._previous_month
        )
        self.prev_btn.pack(side="left", padx=5)
        
        # Month/year display
        self.month_label = Label(
            header_frame,
            text="",
            font=('Segoe UI', 12, 'bold'),
            bg="white"
        )
        self.month_label.pack(side="left", padx=20)
        
        # Next month button
        self.next_btn = ttk.Button(
            header_frame,
            text=">",
            command=self._next_month
        )
        self.next_btn.pack(side="left", padx=5)
        
        # Today button
        ttk.Button(
            header_frame,
            text="Today",
            command=self._go_to_today
        ).pack(side="right", padx=5)
    
    def _setup_days_grid(self) -> None:
        """Create grid for displaying days of the month."""
        # Days header
        days_frame = Frame(self, bg="white")
        days_frame.pack(fill="x", padx=10)
        
        week_days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for i, day_name in enumerate(week_days):
            day_label = Label(
                days_frame,
                text=day_name,
                font=('Segoe UI', 9, 'bold'),
                bg="white",
                fg="#666666"
            )
            day_label.grid(row=0, column=i, padx=2, pady=5, sticky="nsew")
            days_frame.grid_columnconfigure(i, weight=1)
        
        # Calendar grid
        self.calendar_frame = Frame(self, bg="#EEEEEE")
        self.calendar_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Create 6 weeks x 7 days grid
        for week in range(6):
            for day_col in range(7):
                day_frame = DayFrame(
                    self.calendar_frame,
                    on_click=self._on_day_click
                )
                day_frame.grid(row=week, column=day_col, padx=1, pady=1, sticky="nsew")
                self.calendar_frame.grid_rowconfigure(week, weight=1)
                self.calendar_frame.grid_columnconfigure(day_col, weight=1)
    
    def _setup_task_panel(self) -> None:
        """Create panel to show tasks for selected day."""
        task_panel = Frame(self, bg="white", relief="solid", borderwidth=1)
        task_panel.pack(fill="x", padx=10, pady=(0, 10), ipady=5)
        
        Label(
            task_panel,
            text="Today's Tasks:",
            font=('Segoe UI', 10, 'bold'),
            bg="white",
            padx=10
        ).pack(anchor="w")
        
        self.task_list_frame = Frame(task_panel, bg="white", padx=10, pady=5)
        self.task_list_frame.pack(fill="x", anchor="w")
    
    def _previous_month(self) -> None:
        """Navigate to previous month."""
        if self.current_date.month == 1:
            self.current_date = self.current_date.replace(year=self.current_date.year - 1, month=12)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month - 1)
        self.refresh()
    
    def _next_month(self) -> None:
        """Navigate to next month."""
        if self.current_date.month == 12:
            self.current_date = self.current_date.replace(year=self.current_date.year + 1, month=1)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month + 1)
        self.refresh()
    
    def _go_to_today(self) -> None:
        """Return to current month."""
        self.current_date = date.today()
        self.refresh()
    
    def _on_day_click(self, day_date: Optional[date]) -> None:
        """Handle day cell click event."""
        self.on_date_click(day_date)
        self._show_tasks_for_date(day_date)
    
    def _show_tasks_for_date(self, selected_date: Optional[date]) -> None:
        """Show tasks for the selected date in the task panel."""
        # Clear existing tasks
        for widget in self.task_list_frame.winfo_children():
            widget.destroy()
        
        if not selected_date:
            return
        
        date_str = selected_date.strftime("%Y-%m-%d")
        tasks = self.tasks_by_date.get(date_str, [])
        
        if not tasks:
            Label(
                self.task_list_frame,
                text="No tasks for this day",
                font=('Segoe UI', 9),
                bg="white",
                fg="#999999"
            ).pack(anchor="w")
            return
        
        # Show tasks
        for task in tasks:
            TaskItem(
                parent=self.task_list_frame,
                task=task,
                on_click=lambda t=task: self.on_task_click(t)
            ).pack(fill="x", pady=2)
    
    def populate_tasks(self, tasks: List[Task]) -> None:
        """Populate calendar with tasks organized by due date."""
        self.tasks_by_date = {}
        
        for task in tasks:
            if task.due_date and task.status not in ["Completed", "Archived"]:
                if task.due_date not in self.tasks_by_date:
                    self.tasks_by_date[task.due_date] = []
                self.tasks_by_date[task.due_date].append(task)
    
    def refresh(self) -> None:
        """Refresh the calendar view."""
        # Update month label
        month_year = self.current_date.strftime("%B %Y")
        self.month_label.config(text=month_year)
        
        # Get first day of the month
        first_day = date(self.current_date.year, self.current_date.month, 1)
        start_day = first_day - timedelta(days=first_day.weekday())  # Monday of the first week
        
        # Update each day cell
        widgets = self.calendar_frame.winfo_children()
        today = date.today()
        
        for i, day_widget in enumerate(widgets):
            cell_date = start_day + timedelta(days=i)
            is_current_month = cell_date.month == self.current_date.month
            is_today = cell_date == today
            
            # Get tasks for this date
            date_str = cell_date.strftime("%Y-%m-%d")
            tasks = self.tasks_by_date.get(date_str, [])
            
            # Update day widget
            day_widget.update_date(
                date=cell_date,
                is_current_month=is_current_month,
                is_today=is_today,
                tasks_count=len(tasks)
            )
        
        # Show today's tasks by default
        self._show_tasks_for_date(today)


class DayFrame(Frame):
    """Individual day cell in the calendar."""
    
    def __init__(self, parent: tk.Widget, on_click: Callable[[Optional[date]], None]):
        super().__init__(parent, bg="white", relief="flat", borderwidth=0)
        self.on_click = on_click
        self.date: Optional[date] = None
        
        self._setup_widgets()
        self.bind("<Button-1>", lambda e: self.on_click(self.date))
    
    def _setup_widgets(self) -> None:
        """Create widgets for day cell."""
        self.day_label = Label(
            self,
            text="",
            font=('Segoe UI', 9),
            bg="white",
            anchor="nw"
        )
        self.day_label.pack(anchor="nw", padx=3, pady=2)
        
        self.tasks_indicator = Frame(self, bg="white")
        self.tasks_indicator.pack(fill="x", padx=3, pady=(0, 2))
    
    def update_date(self, date: date, is_current_month: bool, is_today: bool, tasks_count: int) -> None:
        """Update the day cell with new date information."""
        self.date = date
        
        # Configure day label
        self.day_label.config(text=str(date.day))
        
        # Set colors
        if is_today:
            self.day_label.config(fg="white", bg="#2196F3")
            self.day_label.pack_configure(padx=2, pady=2)
        else:
            self.day_label.config(bg="white")
            self.day_label.pack_configure(padx=3, pady=2)
            
            if is_current_month:
                self.day_label.config(fg="#333333")
            else:
                self.day_label.config(fg="#CCCCCC")
        
        # Update tasks indicator
        for widget in self.tasks_indicator.winfo_children():
            widget.destroy()
        
        if tasks_count > 0:
            # Create task dots
            max_dots = 3
            displayed_dots = min(tasks_count, max_dots)
            
            for i in range(displayed_dots):
                dot = Canvas(
                    self.tasks_indicator,
                    width=6,
                    height=6,
                    bg="white",
                    highlightthickness=0
                )
                dot.create_oval(1, 1, 5, 5, fill="#2196F3")
                dot.pack(side="left", padx=1)
            
            if tasks_count > max_dots:
                more_label = Label(
                    self.tasks_indicator,
                    text=f"+{tasks_count - max_dots}",
                    font=('Segoe UI', 6),
                    bg="white",
                    fg="#2196F3"
                )
                more_label.pack(side="left", padx=2)


class TaskItem(Frame):
    """Task item display in the calendar task panel."""
    
    def __init__(self, parent: tk.Widget, task: Task, on_click: Callable[[Task], None]):
        super().__init__(parent, bg="white", padx=2, pady=2)
        self.task = task
        self.on_click = on_click
        
        self._create_widgets()
        self.bind("<Button-1>", lambda e: on_click(task))
        self.configure(cursor="hand2")
    
    def _create_widgets(self) -> None:
        """Create task item widgets."""
        priority_colors = {
            "Low": "#4CAF50",
            "Medium": "#FFC107", 
            "High": "#FF9800",
            "Urgent": "#F44336"
        }
        
        # Priority indicator
        priority_frame = Frame(self, bg="white")
        priority_frame.pack(side="left", padx=(0, 8))
        
        priority_dot = Canvas(priority_frame, width=8, height=8, bg="white", highlightthickness=0)
        priority_dot.create_oval(1, 1, 7, 7, fill=priority_colors.get(self.task.priority, "#9E9E9E"))
        priority_dot.pack()
        
        # Status indicator
        status_colors = Settings.STATUS_COLORS
        status_frame = Frame(self, bg="white")
        status_frame.pack(side="left", padx=(0, 8))
        
        status_label = Label(
            status_frame,
            text=self.task.status[:2],
            font=('Segoe UI', 7, 'bold'),
            bg=status_colors.get(self.task.status, "#EEEEEE"),
            fg="white",
            width=2
        )
        status_label.pack()
        
        # Task description
        desc_label = Label(
            self,
            text=self.task.description,
            font=('Segoe UI', 9),
            bg="white",
            anchor="w",
            justify="left"
        )
        desc_label.pack(side="left", fill="x", expand=True)


class CalendarView(Frame):
    """Main calendar view component."""
    
    def __init__(
        self, 
        parent: tk.Widget,
        on_task_edit: Callable[[Task], None],
        on_task_delete: Callable[[Task], None],
        on_add_task: Callable[[Optional[date]], None]
    ):
        super().__init__(parent)
        self.on_task_edit = on_task_edit
        self.on_task_delete = on_task_delete
        self.on_add_task = on_add_task
        
        self._create_layout()
    
    def _create_layout(self) -> None:
        """Create the calendar view layout."""
        # Top toolbar
        toolbar = Frame(self, bg="white", padx=10, pady=5)
        toolbar.pack(fill="x")
        
        ttk.Button(
            toolbar,
            text="Add Task for Date",
            command=lambda: self.on_add_task(None)
        ).pack(side="left", padx=5)
        
        # Calendar
        self.calendar = MonthCalendar(
            parent=self,
            on_task_click=self._on_task_click,
            on_date_click=self._on_date_click
        )
        self.calendar.pack(fill="both", expand=True, padx=5, pady=5)
    
    def _on_task_click(self, task: Task) -> None:
        """Handle task click event."""
        self.on_task_edit(task)
    
    def _on_date_click(self, selected_date: Optional[date]) -> None:
        """Handle date click event."""
        if selected_date:
            # Create popup menu for date actions
            menu = tk.Menu(self, tearoff=0)
            menu.add_command(
                label="Add Task",
                command=lambda: self.on_add_task(selected_date)
            )
            menu.post(tk.winfo_pointerx(), tk.winfo_pointery())
    
    def populate_tasks(self, tasks: List[Task]) -> None:
        """Populate calendar with tasks."""
        self.calendar.populate_tasks(tasks)
        self.calendar.refresh()
    
    def refresh(self) -> None:
        """Refresh the calendar view."""
        self.calendar.refresh()
