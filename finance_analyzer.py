import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta, date
import json
import csv
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
import warnings
warnings.filterwarnings('ignore')

@dataclass
class Transaction:
    id: Optional[int] = None
    date: str = ""
    description: str = ""
    category: str = ""
    amount: float = 0.0
    type: str = "expense"
    account: str = "main"
    notes: str = ""
    recurring_id: Optional[str] = None

@dataclass
class RecurringTransaction:
    id: str = ""
    description: str = ""
    category: str = ""
    amount: float = 0.0
    type: str = "expense"
    frequency: str = "monthly"
    next_date: str = ""
    account: str = "main"
    active: bool = True

@dataclass
class Budget:
    category: str = ""
    amount: float = 0.0
    period: str = "monthly"

@dataclass
class Goal:
    id: str = ""
    name: str = ""
    target_amount: float = 0.0
    target_date: str = ""           # NON-DEFAULT FIRST
    current_amount: float = 0.0     # THEN DEFAULT
    active: bool = True

class FinanceAnalyzer:
    def __init__(self, data_dir: str = "finance_data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.transactions: List[Transaction] = []
        self.recurring: List[RecurringTransaction] = []
        self.budgets: List[Budget] = []
        self.goals: List[Goal] = []
        self.accounts: Dict[str, Dict] = {}
        
        self.load_all_data()
    
    def load_all_data(self):
        self.transactions = self._load_json('transactions.json', Transaction)
        self.recurring = self._load_json('recurring.json', RecurringTransaction)
        self.budgets = self._load_json('budgets.json', Budget)
        self.goals = self._load_json('goals.json', Goal)
        self.accounts = self._load_json('accounts.json', dict, default={})
    
    def _load_json(self, filename: str, cls=None, default=None):
        file_path = self.data_dir / filename
        if file_path.exists():
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    if cls:
                        return [cls(**item) for item in data]
                    return data
            except:
                return default or []
        return default or []
    
    def save_all(self):
        self._save_json('transactions.json', [asdict(t) for t in self.transactions])
        self._save_json('recurring.json', [asdict(r) for r in self.recurring])
        self._save_json('budgets.json', [asdict(b) for b in self.budgets])
        self._save_json('goals.json', [asdict(g) for g in self.goals])
        self._save_json('accounts.json', self.accounts)
    
    def _save_json(self, filename: str, data):
        file_path = self.data_dir / filename
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def add_transaction(self, **kwargs) -> Transaction:
        trans = Transaction(**kwargs)
        trans.id = len(self.transactions) + 1
        self.transactions.append(trans)
        self.save_all()
        return trans
    
    def get_df(self, filters: Dict = None) -> pd.DataFrame:
        if not self.transactions:
            return pd.DataFrame()
        df = pd.DataFrame([asdict(t) for t in self.transactions])
        df['date'] = pd.to_datetime(df['date'])
        if filters:
            for key, value in filters.items():
                df = df[df[key] == value]
        return df
    
    def get_current_balance(self) -> float:
        df = self.get_df()
        return float(df['amount'].sum()) if not df.empty else 0.0
    
    def monthly_summary(self, period: str = None) -> Dict:
        df = self.get_df()
        if df.empty:
            return {'income': 0, 'expenses': 0, 'net': 0, 'savings_rate': 0}
        
        income = df[df['type'] == 'income']['amount'].sum()
        expenses = abs(df[df['type'] == 'expense']['amount'].sum())
        
        return {
            'income': float(income),
            'expenses': float(expenses),
            'net': float(income - expenses),
            'savings_rate': (income - expenses) / income * 100 if income > 0 else 0
        }
    
    def import_csv(self, file_path: str, account: str = "main"):
        df = pd.read_csv(file_path)
        for _, row in df.iterrows():
            self.add_transaction(
                date=str(row['date']),
                description=str(row['description']),
                amount=float(row['amount']),
                category=str(row.get('category', 'uncategorized')),
                type='income' if row['amount'] > 0 else 'expense',
                account=account
            )
    
    def export_csv(self, filename: str = "export.csv"):
        df = self.get_df()
        df.to_csv(self.data_dir / filename, index=False)
    
    def create_dashboard(self):
        print("📊 Opening dashboard...")
        print("💡 Run: streamlit run app.py")
        df = self.get_df()
        if not df.empty:
            print(f"📈 Quick stats: {len(df)} transactions, balance ${self.get_current_balance():.2f}")
        else:
            print("📭 No data yet. Add transactions first!")