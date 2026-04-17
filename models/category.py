"""Category model for task organization."""
from dataclasses import dataclass
from typing import Optional
from config.settings import Settings


@dataclass
class Category:
    """
    Category model for organizing tasks.
    
    Attributes:
        name: Category name
        description: Optional category description
        icon: Optional icon identifier for the category
        color: Optional color hex code for the category
        parent_id: Optional parent category ID for hierarchical categories
        is_system: Whether this is a system-defined category (cannot be deleted)
        id: Unique identifier for the category
    """
    name: str
    description: Optional[str] = None
    icon: Optional[str] = None
    color: Optional[str] = None
    parent_id: Optional[int] = None
    is_system: bool = False
    id: Optional[int] = None
    
    def __post_init__(self):
        """Validate category data."""
        if not self.name or not self.name.strip():
            raise ValueError("Category name cannot be empty")
        
        if self.color and not self._is_valid_hex_color(self.color):
            raise ValueError(f"Invalid color format: {self.color}. Expected hex color like #RRGGBB")
    
    @staticmethod
    def _is_valid_hex_color(color: str) -> bool:
        """Validate hex color format."""
        if not color.startswith('#'):
            return False
        if len(color) not in [7, 9]:  # #RRGGBB or #RRGGBBAA
            return False
        try:
            int(color[1:], 16)
            return True
        except ValueError:
            return False
    
    def to_dict(self) -> dict:
        """Convert category to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'icon': self.icon,
            'color': self.color,
            'parent_id': self.parent_id,
            'is_system': self.is_system
        }
    
    @classmethod
    def from_db_row(cls, row: tuple) -> 'Category':
        """
        Create a Category instance from a database row.
        Expected row format: (id, name, description, icon, color, parent_id, is_system)
        """
        return cls(
            id=row[0],
            name=row[1],
            description=row[2] if len(row) > 2 and row[2] else None,
            icon=row[3] if len(row) > 3 and row[3] else None,
            color=row[4] if len(row) > 4 and row[4] else None,
            parent_id=row[5] if len(row) > 5 and row[5] else None,
            is_system=bool(row[6]) if len(row) > 6 else False
        )
    
    def get_display_color(self) -> str:
        """Get the display color, defaulting to settings if not set."""
        if self.color:
            return self.color
        return Settings.DEFAULT_CATEGORY_COLOR
    
    def __str__(self) -> str:
        """String representation of the category."""
        return self.name
