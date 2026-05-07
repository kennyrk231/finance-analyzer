#!/usr/bin/env python3
"""
Simple Finance CLI - NO IMPORT ISSUES!
"""
import click
import json
from datetime import date
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from finance_analyzer import FinanceAnalyzer
    print("✅ finance_analyzer imported!")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("💡 Make sure finance_analyzer.py is in same folder!")
    sys.exit(1)

@click.group()
def cli():
    """🏦 Personal Finance CLI"""
    pass

@cli.command()
@click.option('--date', '-d', default=str(date.today()))
@click.option('--desc', '-D', required=True)
@click.option('--amount', '-a', type=float, required=True)
@click.option('--category', '-c', default='uncategorized')
@click.option('--type', '-t', type=click.Choice(['income', 'expense']), default='expense')
def add(date, desc, amount, category, type):
    """Add transaction"""
    analyzer = FinanceAnalyzer()
    analyzer.add_transaction(date=date, description=desc, category=category, 
                           amount=amount, type=type)
    click.echo(click.style("✅ Added!", fg='green'))

@cli.command()
def balance():
    """Current balance"""
    analyzer = FinanceAnalyzer()
    balance = analyzer.get_current_balance()
    click.echo(f"💰 Balance: ${balance:,.2f}")

@cli.command()
def summary():
    """Monthly summary"""
    analyzer = FinanceAnalyzer()
    summary = analyzer.monthly_summary()
    click.echo(json.dumps(summary, indent=2))

@cli.command()
def test():
    """Test if everything works"""
    analyzer = FinanceAnalyzer()
    click.echo("✅ CLI WORKS!")
    click.echo(f"📁 Data folder: {analyzer.data_dir}")

if __name__ == '__main__':
    cli()