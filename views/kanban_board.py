"""Kanban board view for task management with drag and drop functionality."""
import tkinter as tk
from tkinter import ttk, Canvas, Frame, Label, Entry, Button, messagebox
from typing import List, Dict, Callable, Optional
from models.task import Task
from config.settings import Settings


class KanbanColumn(Frame):
    """A single column on the kanban board representing a task status."""
    
    def __init__(
        self, 
        parent: tk.Widget, 
        status: str, 
        color: str, 
        on_task_drop: Callable[[Task, str], None],
        on_task_edit: Callable[[Task], None],
        on_task_delete: Callable[[Task], None]
    ):
        super().__init__(parent)
        self.status = status
        self.color = color
        self.on_task_drop = on_task_drop
        self.on_task_edit = on_task_edit
        self.on_task_delete = on_task_delete
        self.tasks: List[Task] = []
        
        # Configure column styling
        self.configure(bg=color, padx=10, pady=10, relief="raised", borderwidth=2)
        
        # Create header
        self._create_header()
        
        # Create tasks container
        self._create_tasks_container()
        
        # Bind drag and drop events
        self._bind_dnd_events()
    
    def _create_header(self) -> None:
        """Create column header with status name and task count."""
        header_frame = Frame(self, bg=self.color)
        header_frame.pack(fill="x", pady=(0, 10))
        
        self.status_label = Label(
            header_frame, 
            text=f"{self.status}\n(0)",
            font=('Segoe UI', 10, 'bold'),
            bg=self.color,
            fg="white"
        )
        self.status_label.pack(side="left", padx=5)
        
        # Add task button
        add_btn = Button(
            header_frame,
            text="➕",
            width=2,
            command=self._add_new_task,
            bg="white",
            fg=self.color,
            relief="flat",
            font=('Segoe UI', 8, 'bold')
        )
        add_btn.pack(side="right", padx=5)
    
    def _create_tasks_container(self) -> None:
        """Create scrollable container for tasks."""
        # Create canvas for scrolling
        self.canvas = Canvas(self, bg=self.color, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = Frame(self.canvas, bg=self.color)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Bind mouse wheel
        self.canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)
    
    def _bind_dnd_events(self) -> None:
        """Bind drag and drop events."""
        self.canvas.bind("<ButtonRelease-1>", self._on_drop)
    
    def _on_mouse_wheel(self, event: tk.Event) -> None:
        """Handle mouse wheel scrolling."""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def _add_new_task(self) -> None:
        """Create a new task in this column."""
        description = tk.simpledialog.askstring("New Task", "Enter task description:")
        if not description:
            return
            
        try:
            task = Task(
                description=description.strip(),
                status=self.status,
                priority="Medium",
                category="General"
            )
            self.on_task_edit(task)  # Will handle saving
        except ValueError as e:
            messagebox.showerror("Error", str(e))
    
    def _on_drop(self, event: tk.Event) -> None:
        """Handle task drop event."""
        if hasattr(self.master, 'dragging_task') and self.master.dragging_task:
            task = self.master.dragging_task
            if task.status != self.status:
                self.on_task_drop(task, self.status)
            self.master.dragging_task = None
    
    def add_task(self, task: Task) -> None:
        """Add a task to this column."""
        self.tasks.append(task)
        self._update_task_count()
        self._render_tasks()
    
    def remove_task(self, task: Task) -> None:
        """Remove a task from this column."""
        if task in self.tasks:
            self.tasks.remove(task)
            self._update_task_count()
            self._render_tasks()
    
    def clear_tasks(self) -> None:
        """Clear all tasks from this column."""
        self.tasks.clear()
        self._update_task_count()
        self._render_tasks()
    
    def _update_task_count(self) -> None:
        """Update the task count in the header."""
        count = len(self.tasks)
        self.status_label.config(text=f"{self.status}\n({count})")
    
    def _render_tasks(self) -> None:
        """Render all tasks in this column."""
        # Clear existing tasks
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # Render tasks
        for task in self.tasks:
            TaskCard(
                parent=self.scrollable_frame,
                task=task,
                on_drag_start=self._on_drag_start,
                on_edit=self.on_task_edit,
                on_delete=self.on_task_delete
            ).pack(fill="x", pady=5)
    
    def _on_drag_start(self, task: Task) -> None:
        """Start dragging a task."""
        self.master.dragging_task = task


class TaskCard(Frame):
    """A draggable task card widget."""
    
    def __init__(
        self, 
        parent: tk.Widget, 
        task: Task,
        on_drag_start: Callable[[Task], None],
        on_edit: Callable[[Task], None],
        on_delete: Callable[[Task], None]
    ):
        super().__init__(parent, bg="white", relief="raised", borderwidth=1, padx=8, pady=8)
        self.task = task
        self.on_drag_start = on_drag_start
        self.on_edit = on_edit
        self.on_delete = on_delete
        
        self._create_widgets()
        self._bind_events()
    
    def _create_widgets(self) -> None:
        """Create task card widgets."""
        # Priority indicator
        priority_colors = {
            "Low": "#4CAF50",
            "Medium": "#FFC107", 
            "High": "#FF9800",
            "Urgent": "#F44336"
        }
        
        priority_frame = Frame(self, bg="white")
        priority_frame.pack(side="left", padx=(0, 8))
        
        priority_dot = Canvas(priority_frame, width=12, height=12, bg="white", highlightthickness=0)
        priority_dot.create_oval(2, 2, 10, 10, fill=priority_colors.get(self.task.priority, "#9E9E9E"))
        priority_dot.pack()
        
        # Task content
        content_frame = Frame(self, bg="white")
        content_frame.pack(side="left", fill="both", expand=True)
        
        # Task description
        desc_label = Label(
            content_frame, 
            text=self.task.description,
            font=('Segoe UI', 9),
            bg="white",
            anchor="w",
            justify="left",
            wraplength=200
        )
        desc_label.pack(anchor="w", pady=(0, 4))
        
        # Task metadata
        meta_frame = Frame(content_frame, bg="white")
        meta_frame.pack(anchor="w", fill="x")
        
        if self.task.category:
            category_label = Label(
                meta_frame,
                text=f"#{self.task.category}",
                font=('Segoe UI', 7),
                bg="#E0E0E0",
                padx=4,
                pady=1
            )
            category_label.pack(side="left", padx=(0, 4))
        
        if self.task.due_date:
            due_label = Label(
                meta_frame,
                text=f"Due: {self.task.due_date}",
                font=('Segoe UI', 7),
                bg="white",
                fg="#666666"
            )
            due_label.pack(side="left")
        
        # Actions
        actions_frame = Frame(self, bg="white")
        actions_frame.pack(side="right")
        
        edit_btn = Button(
            actions_frame,
            text="✏️",
            width=2,
            command=self._edit_task,
            bg="white",
            relief="flat"
        )
        edit_btn.pack(pady=2)
        
        delete_btn = Button(
            actions_frame,
            text="🗑️",
            width=2,
            command=self._delete_task,
            bg="white",
            relief="flat"
        )
        delete_btn.pack(pady=2)
    
    def _bind_events(self) -> None:
        """Bind mouse events for dragging."""
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
    
    def _on_press(self, event: tk.Event) -> None:
        """Handle mouse press event for dragging."""
        self.start_x = event.x_root
        self.start_y = event.y_root
        self.configure(relief="sunken", borderwidth=2)
    
    def _on_release(self, event: tk.Event) -> None:
        """Handle mouse release event for dragging."""
        self.configure(relief="raised", borderwidth=1)
        
        # Only start drag if mouse moved enough
        delta_x = abs(event.x_root - self.start_x)
        delta_y = abs(event.y_root - self.start_y)
        if delta_x > 5 or delta_y > 5:
            self.on_drag_start(self.task)
    
    def _edit_task(self) -> None:
        """Edit this task."""
        self.on_edit(self.task)
    
    def _delete_task(self) -> None:
        """Delete this task."""
        if messagebox.askyesno("Delete Task", f"Are you sure you want to delete this task?\n{self.task.description}"):
            self.on_delete(self.task)


class KanbanBoard(Frame):
    """Main kanban board view."""
    
    def __init__(
        self, 
        parent: tk.Widget,
        on_task_update: Callable[[Task], None],
        on_task_delete: Callable[[Task], None],
        on_task_create: Callable[[Task], None]
    ):
        super().__init__(parent)
        self.on_task_update = on_task_update
        self.on_task_delete = on_task_delete
        self.on_task_create = on_task_create
        
        self.columns: Dict[str, KanbanColumn] = {}
        self.dragging_task: Optional[Task] = None
        
        # Create columns
        self._create_columns()
        
        # Configure layout
        self._configure_layout()
    
    def _create_columns(self) -> None:
        """Create kanban columns for each task status."""
        status_colors = {
            "Pending": "#ECEFF1",
            "In Progress": "#BBDEFB",
            "Blocked": "#FFCCBC",
            "Completed": "#C8E6C9",
            "Archived": "#F3E5F5"
        }
        
        for status, color in status_colors.items():
            column = KanbanColumn(
                parent=self,
                status=status,
                color=color,
                on_task_drop=self._on_task_drop,
                on_task_edit=self._on_task_edit,
                on_task_delete=self._on_task_delete
            )
            self.columns[status] = column
    
    def _configure_layout(self) -> None:
        """Configure grid layout for columns."""
        for i, column in enumerate(self.columns.values()):
            self.grid_columnconfigure(i, weight=1)
            column.grid(row=0, column=i, sticky="nsew", padx=5, pady=5)
        
        self.grid_rowconfigure(0, weight=1)
    
    def _on_task_drop(self, task: Task, new_status: str) -> None:
        """Handle task being dropped into a new column."""
        old_status = task.status
        task.status = new_status
        
        # Update completed status if moving to/from Completed
        if new_status == "Completed":
            task.completed = True
        elif task.status != "Completed":
            task.completed = False
            
        self.on_task_update(task)
        self.refresh()
    
    def _on_task_edit(self, task: Task) -> None:
        """Handle task edit event."""
        if task.id is None:
            self.on_task_create(task)
        else:
            self.on_task_update(task)
        self.refresh()
    
    def _on_task_delete(self, task: Task) -> None:
        """Handle task delete event."""
        self.on_task_delete(task)
        self.refresh()
    
    def populate_tasks(self, tasks: List[Task]) -> None:
        """Populate the kanban board with tasks."""
        # Clear existing tasks
        for column in self.columns.values():
            column.clear_tasks()
        
        # Add tasks to appropriate columns
        for task in tasks:
            if task.status in self.columns:
                self.columns[task.status].add_task(task)
            elif task.status == "Overdue":
                # Show overdue tasks in In Progress column
                self.columns["In Progress"].add_task(task)
    
    def refresh(self) -> None:
        """Refresh the kanban board display."""
        # Clear and re-render all columns
        for column in self.columns.values():
            column._render_tasks()
