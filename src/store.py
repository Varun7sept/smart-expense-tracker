from typing import Dict, List, Optional
from src.models import ExpenseCreate, ExpenseResponse, ExpenseUpdate
from datetime import date


class ExpenseStore:
    def __init__(self):
        self._expenses: Dict[int, ExpenseResponse] = {}
        self._next_id: int = 1

    def add(self, expense: ExpenseCreate) -> ExpenseResponse:
        exp_id = self._next_id
        self._next_id += 1
        record = ExpenseResponse(id=exp_id, **expense.model_dump())
        self._expenses[exp_id] = record
        return record

    def get_all(self) -> List[ExpenseResponse]:
        return list(self._expenses.values())

    def get_by_id(self, exp_id: int) -> Optional[ExpenseResponse]:
        return self._expenses.get(exp_id)

    def filter_by_category(self, category: str) -> List[ExpenseResponse]:
        return [e for e in self._expenses.values() if e.category == category]

    def update(self, exp_id: int, data: ExpenseUpdate) -> Optional[ExpenseResponse]:
        existing = self._expenses.get(exp_id)
        if existing is None:
            return None
        updates = data.model_dump(exclude_unset=True)
        updated = existing.model_copy(update=updates)
        self._expenses[exp_id] = updated
        return updated

    def delete(self, exp_id: int) -> bool:
        if exp_id in self._expenses:
            del self._expenses[exp_id]
            return True
        return False

    def total(self) -> float:
        return sum(e.amount for e in self._expenses.values())

    def total_by_category(self) -> Dict[str, float]:
        totals: Dict[str, float] = {}
        for e in self._expenses.values():
            totals[e.category] = totals.get(e.category, 0) + e.amount
        return totals

    def search(self, query: str) -> List[ExpenseResponse]:
        q = query.lower()
        return [
            e for e in self._expenses.values()
            if q in e.title.lower() or q in e.category.lower()
        ]

    def monthly_summary(self, year: int, month: int) -> List[dict]:
        result = {}
        for e in self._expenses.values():
            if e.date.year == year and e.date.month == month:
                key = e.category
                if key not in result:
                    result[key] = dict(total=0.0, count=0)
                result[key]["total"] += e.amount
                result[key]["count"] += 1
        return [{"category": k, **v} for k, v in result.items()]

store = ExpenseStore()
