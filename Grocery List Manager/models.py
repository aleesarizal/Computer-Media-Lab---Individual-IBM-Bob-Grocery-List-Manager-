"""
models.py — In-memory data models for the Grocery List Manager.
No external dependencies; uses only stdlib (dataclasses, uuid, typing).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional
import uuid


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_UNITS: List[str] = [
    "each", "lbs", "oz", "kg", "dozen", "cans",
    "boxes", "bags", "liters", "gallons", "packs",
]

DEFAULT_CATEGORIES: List[str] = [
    "Produce", "Dairy", "Frozen", "Meat & Seafood",
    "Bakery", "Pantry", "Beverages", "Snacks", "Household", "Other",
]


# ---------------------------------------------------------------------------
# Item
# ---------------------------------------------------------------------------

@dataclass
class Item:
    name: str
    price: float
    quantity: float
    unit: str
    category: str
    checked: bool = False
    id: str = field(default_factory=lambda: str(uuid.uuid4()))


# ---------------------------------------------------------------------------
# GroceryList
# ---------------------------------------------------------------------------

class GroceryList:
    def __init__(self, name: str) -> None:
        self.name = name
        self.items: List[Item] = []

    def add_item(
        self,
        name: str,
        price: float,
        quantity: float,
        unit: str,
        category: str,
    ) -> Item:
        item = Item(
            name=name,
            price=price,
            quantity=quantity,
            unit=unit,
            category=category,
        )
        self.items.append(item)
        return item

    def update_item(
        self,
        item_id: str,
        name: str,
        price: float,
        quantity: float,
        unit: str,
        category: str,
    ) -> None:
        for item in self.items:
            if item.id == item_id:
                item.name = name
                item.price = price
                item.quantity = quantity
                item.unit = unit
                item.category = category
                return

    def delete_item(self, item_id: str) -> None:
        self.items = [i for i in self.items if i.id != item_id]

    def get_items_by_category(self) -> Dict[str, List[Item]]:
        """Return items grouped by category, default categories first."""
        grouped: Dict[str, List[Item]] = {}
        for item in self.items:
            grouped.setdefault(item.category, []).append(item)
        # Order: default categories that have items, then any custom categories
        ordered: Dict[str, List[Item]] = {}
        for cat in DEFAULT_CATEGORIES:
            if cat in grouped:
                ordered[cat] = grouped[cat]
        for cat in grouped:
            if cat not in ordered:
                ordered[cat] = grouped[cat]
        return ordered


# ---------------------------------------------------------------------------
# DataStore
# ---------------------------------------------------------------------------

class DataStore:
    def __init__(self) -> None:
        self.lists: List[GroceryList] = []
        self.active_list: Optional[GroceryList] = None
        self.custom_categories: List[str] = []

    def add_list(self, name: str) -> GroceryList:
        gl = GroceryList(name)
        self.lists.append(gl)
        return gl

    def rename_list(self, grocery_list: GroceryList, new_name: str) -> None:
        grocery_list.name = new_name

    def delete_list(self, grocery_list: GroceryList) -> None:
        self.lists = [l for l in self.lists if l is not grocery_list]
        if self.active_list is grocery_list:
            self.active_list = self.lists[0] if self.lists else None

    def set_active(self, grocery_list: Optional[GroceryList]) -> None:
        self.active_list = grocery_list
