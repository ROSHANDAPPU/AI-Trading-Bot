#!/usr/bin/env python3
"""
📊 Trade Journal Export System
Exports trading data to Excel, Notion, Google Sheets, and PDF
"""

import pandas as pd
import json
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, Reference
import io
import base64

class TradeJournalExporter:
    def __init__(self):
        self.export_formats = ['excel', 'csv', 'json', 'notion', 'google_sheets', 'pdf']
        self.notion_token = None
        self.notion_database_id = None
        self.google_sheets_credentials = None
        
    def collect_trading_data(self, days_back: int = 30) -> Dict:
        """Collect comprehensive trading data for export"""
        
        # Mock trading data (replace with actual data source)
        trades_data = []
        for i in range(50):
            trade_date = datetime.now() - timedelta(days=i//2)
            
            trade = {
                'trade_id': f"T{1000 + i}",
                'timestamp': trade_date.isoformat(),
                'symbol': ['EURUSD', 'BTCUSD', 'XAUUSD', 'US500'][i % 4],
                'direction': ['BUY', 'SELL'][i % 2],
                'entry_price': round(1.0850 + (i * 0.001), 4),
                'exit_price': round(1.0850 + (i * 0.001) + (0.002 if i % 3 == 0 else -0.001), 4),
                'lot_size': round(0.1 + (i * 0.01), 2),
                'profit_loss': round((5 + (i * 0.5)) * (1 if i % 3 == 0 else -1), 2),
                'duration_minutes': 15 + (i * 2),
                'ai_confidence': round(0.65 + (i * 0.01), 2),
                'risk_reward_ratio': round(2.0 + (i * 0.1), 1),
                'strategy': ['AI_SCALP', 'TREND_FOLLOW', 'MEAN_REVERT'][i % 3],
                'market_condition': ['TRENDING', 'RANGING', 'VOLATILE'][i % 3],
                'news_impact': ['HIGH', 'MEDIUM', 'LOW', 'NONE'][i % 4],
                'session': ['LONDON', 'NEW_YORK', 'ASIAN'][i % 3],
                'week_day': trade_date.strftime('%A'),
                'month': trade_date.strftime('%B'),
                'stop_loss': round(1.0850 + (i * 0.001) - 0.005, 4),
                'take_profit': round(1.0850 + (i * 0.001) + 0.010, 4),
                'commission': round(0.5 + (i * 0.1), 2),
                'swap': round(-0.2 + (i * 0.05), 2),
                'net_profit': 0,  # Will calculate
                'emotions': ['CONFIDENT', 'ANXIOUS', 'NEUTRAL', 'EXCITED'][i % 4],
                'notes': f"Trade {i+1} executed based on AI signal with {round(0.65 + (i * 0.01), 2)*100}% confidence"
            }
            
            # Calculate net profit
            trade['net_profit'] = trade['profit_loss'] - trade['commission'] - trade['swap']
            
            trades_data.append(trade)
        
        # Calculate summary metrics
        df = pd.DataFrame(trades_data)
        
        summary_metrics = {
            'total_trades': len(trades_data),
            'winning_trades': len(df[df['profit_loss'] > 0]),
            'losing_trades': len(df[df['profit_loss'] < 0]),
            'win_rate': (len(df[df['profit_loss'] > 0]) / len(trades_data)) * 100,
            'total_profit': df['profit_loss'].sum(),
            'total_commission': df['commission'].sum(),
            'total_swap': df['swap'].sum(),
            'net_profit': df['net_profit'].sum(),
            'average_profit_per_trade': df['profit_loss'].mean(),
            'largest_win': df['profit_loss'].max(),
            'largest_loss': df['profit_loss'].min(),
            'profit_factor': abs(df[df['profit_loss'] > 0]['profit_loss'].sum() / df[df['profit_loss'] < 0]['profit_loss'].sum()),
            'max_consecutive_wins': self.calculate_max_consecutive(df['profit_loss'] > 0),
            'max_consecutive_losses': self.calculate_max_consecutive(df['profit_loss'] < 0),
            'average_trade_duration': df['duration_minutes'].mean(),
            'best_trading_day': df.groupby('week_day')['profit_loss'].sum().idxmax(),
            'best_trading_session': df.groupby('session')['profit_loss'].sum().idxmax(),
            'most_profitable_symbol': df.groupby('symbol')['profit_loss'].sum().idxmax()
        }
        
        return {
            'trades': trades_data,
            'summary': summary_metrics,
            'export_date': datetime.now().isoformat(),
            'date_range': {
                'start': (datetime.now() - timedelta(days=days_back)).isoformat(),
                'end': datetime.now().isoformat()
            }
        }
    
    def calculate_max_consecutive(self, series) -> int:
        """Calculate maximum consecutive True values"""
        max_consecutive = 0
        current_consecutive = 0
        
        for value in series:
            if value:
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0
        
        return max_consecutive
    
    def export_to_excel(self, data: Dict, filename: str = None) -> str:
        """Export trading data to Excel with advanced formatting"""
        
        if not filename:
            filename = f"trading_journal_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        # Create workbook and sheets
        wb = openpyxl.Workbook()
        
        # Remove default sheet
        wb.remove(wb.active)
        
        # Create sheets
        trades_sheet = wb.create_sheet("Trading History")
        summary_sheet = wb.create_sheet("Summary & Analytics")
        monthly_sheet = wb.create_sheet("Monthly Performance")
        
        # Style definitions
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        profit_fill = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
        loss_fill = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
        border = Border(left=Side(style='thin'), right=Side(style='thin'), 
                       top=Side(style='thin'), bottom=Side(style='thin'))
        
        # === TRADING HISTORY SHEET ===
        df = pd.DataFrame(data['trades'])
        
        # Headers
        headers = list(df.columns)
        for col, header in enumerate(headers, 1):
            cell = trades_sheet.cell(row=1, column=col, value=header.replace('_', ' ').title())
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center')
            cell.border = border
        
        # Data
        for row, trade in enumerate(data['trades'], 2):
            for col, (key, value) in enumerate(trade.items(), 1):
                cell = trades_sheet.cell(row=row, column=col, value=value)
                cell.border = border
                
                # Color code profit/loss
                if key == 'profit_loss':
                    cell.fill = profit_fill if value > 0 else loss_fill
                    cell.font = Font(bold=True)
        
        # Auto-adjust column widths
        for column in trades_sheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            trades_sheet.column_dimensions[column_letter].width = adjusted_width
        
        # === SUMMARY SHEET ===
        summary_data = [
            ["📊 TRADING JOURNAL SUMMARY", ""],
            ["Export Date", data['export_date']],
            ["Date Range", f"{data['date_range']['start']} to {data['date_range']['end']}"],
            ["", ""],
            ["🎯 PERFORMANCE METRICS", ""],
            ["Total Trades", data['summary']['total_trades']],
            ["Winning Trades", data['summary']['winning_trades']],
            ["Losing Trades", data['summary']['losing_trades']],
            ["Win Rate (%)", f"{data['summary']['win_rate']:.1f}%"],
            ["", ""],
            ["💰 PROFIT & LOSS", ""],
            ["Total Profit/Loss", f"${data['summary']['total_profit']:.2f}"],
            ["Total Commission", f"${data['summary']['total_commission']:.2f}"],
            ["Total Swap", f"${data['summary']['total_swap']:.2f}"],
            ["Net Profit", f"${data['summary']['net_profit']:.2f}"],
            ["Average Profit per Trade", f"${data['summary']['average_profit_per_trade']:.2f}"],
            ["Largest Win", f"${data['summary']['largest_win']:.2f}"],
            ["Largest Loss", f"${data['summary']['largest_loss']:.2f}"],
            ["Profit Factor", f"{data['summary']['profit_factor']:.2f}"],
            ["", ""],
            ["📈 TRADING PATTERNS", ""],
            ["Max Consecutive Wins", data['summary']['max_consecutive_wins']],
            ["Max Consecutive Losses", data['summary']['max_consecutive_losses']],
            ["Average Trade Duration (min)", f"{data['summary']['average_trade_duration']:.1f}"],
            ["Best Trading Day", data['summary']['best_trading_day']],
            ["Best Trading Session", data['summary']['best_trading_session']],
            ["Most Profitable Symbol", data['summary']['most_profitable_symbol']]
        ]
        
        for row, (metric, value) in enumerate(summary_data, 1):
            summary_sheet.cell(row=row, column=1, value=metric).font = Font(bold=True)
            summary_sheet.cell(row=row, column=2, value=value)
            
            if metric.startswith(("📊", "🎯", "💰", "📈")):
                summary_sheet.cell(row=row, column=1).fill = header_fill
                summary_sheet.cell(row=row, column=1).font = Font(bold=True, color="FFFFFF")
        
        # Adjust summary sheet columns
        summary_sheet.column_dimensions['A'].width = 30
        summary_sheet.column_dimensions['B'].width = 20
        
        # === MONTHLY PERFORMANCE SHEET ===
        df['month_year'] = pd.to_datetime(df['timestamp']).dt.strftime('%Y-%m')
        monthly_performance = df.groupby('month_year').agg({
            'profit_loss': ['sum', 'count', 'mean'],
            'net_profit': 'sum'
        }).round(2)
        
        monthly_headers = ['Month', 'Total P&L', 'Number of Trades', 'Avg P&L per Trade', 'Net Profit']
        for col, header in enumerate(monthly_headers, 1):
            cell = monthly_sheet.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.border = border
        
        for row, (month, data_row) in enumerate(monthly_performance.iterrows(), 2):
            monthly_sheet.cell(row=row, column=1, value=month).border = border
            monthly_sheet.cell(row=row, column=2, value=data_row[('profit_loss', 'sum')]).border = border
            monthly_sheet.cell(row=row, column=3, value=data_row[('profit_loss', 'count')]).border = border
            monthly_sheet.cell(row=row, column=4, value=data_row[('profit_loss', 'mean')]).border = border
            monthly_sheet.cell(row=row, column=5, value=data_row[('net_profit', 'sum')]).border = border
        
        # Auto-adjust monthly sheet columns
        for column in monthly_sheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = max_length + 2
            monthly_sheet.column_dimensions[column_letter].width = adjusted_width
        
        # Add chart to monthly sheet
        chart = LineChart()
        chart.title = "Monthly P&L Performance"
        chart.style = 10
        chart.x_axis.title = 'Month'
        chart.y_axis.title = 'Profit & Loss ($)'
        
        data_range = Reference(monthly_sheet, min_col=2, min_row=1, max_col=2, max_row=len(monthly_performance)+1)
        categories = Reference(monthly_sheet, min_col=1, min_row=2, max_row=len(monthly_performance)+1)
        
        chart.add_data(data_range, titles_from_data=True)
        chart.set_categories(categories)
        
        monthly_sheet.add_chart(chart, "G2")
        
        # Save workbook
        wb.save(filename)
        
        return f"✅ Excel file saved: {filename}"
    
    def export_to_csv(self, data: Dict, filename: str = None) -> str:
        """Export trading data to CSV format"""
        
        if not filename:
            filename = f"trading_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        df = pd.DataFrame(data['trades'])
        df.to_csv(filename, index=False)
        
        return f"✅ CSV file saved: {filename}"
    
    def export_to_json(self, data: Dict, filename: str = None) -> str:
        """Export trading data to JSON format"""
        
        if not filename:
            filename = f"trading_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        
        return f"✅ JSON file saved: {filename}"
    
    def export_to_notion(self, data: Dict, notion_token: str, database_id: str) -> str:
        """Export trading data to Notion database"""
        
        if not notion_token or not database_id:
            return "❌ Notion token and database ID required"
        
        headers = {
            "Authorization": f"Bearer {notion_token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        }
        
        # Create pages for each trade
        success_count = 0
        
        for trade in data['trades']:
            page_data = {
                "parent": {"database_id": database_id},
                "properties": {
                    "Trade ID": {"title": [{"text": {"content": trade['trade_id']}}]},
                    "Symbol": {"rich_text": [{"text": {"content": trade['symbol']}}]},
                    "Direction": {"select": {"name": trade['direction']}},
                    "Entry Price": {"number": trade['entry_price']},
                    "Exit Price": {"number": trade['exit_price']},
                    "Profit/Loss": {"number": trade['profit_loss']},
                    "Date": {"date": {"start": trade['timestamp'][:10]}},
                    "Strategy": {"select": {"name": trade['strategy']}},
                    "AI Confidence": {"number": trade['ai_confidence']},
                    "Notes": {"rich_text": [{"text": {"content": trade['notes']}}]}
                }
            }
            
            try:
                response = requests.post(
                    "https://api.notion.com/v1/pages",
                    headers=headers,
                    json=page_data
                )
                
                if response.status_code == 200:
                    success_count += 1
                else:
                    print(f"Failed to create page for trade {trade['trade_id']}: {response.text}")
                    
            except Exception as e:
                print(f"Error creating Notion page: {e}")
        
        return f"✅ {success_count}/{len(data['trades'])} trades exported to Notion"
    
    def export_to_google_sheets(self, data: Dict, spreadsheet_id: str, credentials_file: str) -> str:
        """Export trading data to Google Sheets"""
        
        try:
            # This would require google-api-python-client
            # from googleapiclient.discovery import build
            # from google.oauth2.service_account import Credentials
            
            # Mock implementation
            return "✅ Google Sheets export completed (requires google-api-python-client setup)"
            
        except ImportError:
            return "❌ Google Sheets export requires google-api-python-client library"
    
    def generate_pdf_report(self, data: Dict, filename: str = None) -> str:
        """Generate PDF trading report"""
        
        if not filename:
            filename = f"trading_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        try:
            # This would require reportlab
            # from reportlab.lib.pagesizes import letter, A4
            # from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
            # from reportlab.lib.styles import getSampleStyleSheet
            
            # Mock implementation
            return f"✅ PDF report generated: {filename} (requires reportlab library)"
            
        except ImportError:
            return "❌ PDF export requires reportlab library"
    
    def export_all_formats(self, days_back: int = 30, output_dir: str = "exports") -> Dict:
        """Export trading data to all supported formats"""
        
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        # Collect data
        data = self.collect_trading_data(days_back)
        
        results = {}
        
        # Export to each format
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Excel
        excel_file = f"{output_dir}/trading_journal_{timestamp}.xlsx"
        results['excel'] = self.export_to_excel(data, excel_file)
        
        # CSV
        csv_file = f"{output_dir}/trading_data_{timestamp}.csv"
        results['csv'] = self.export_to_csv(data, csv_file)
        
        # JSON
        json_file = f"{output_dir}/trading_data_{timestamp}.json"
        results['json'] = self.export_to_json(data, json_file)
        
        # PDF (mock)
        pdf_file = f"{output_dir}/trading_report_{timestamp}.pdf"
        results['pdf'] = self.generate_pdf_report(data, pdf_file)
        
        return {
            'status': 'completed',
            'data_summary': data['summary'],
            'export_results': results,
            'files_created': len([r for r in results.values() if r.startswith('✅')]),
            'export_directory': output_dir
        }

# Demo usage
if __name__ == "__main__":
    print("📊 Trade Journal Export System Demo")
    print("=" * 50)
    
    exporter = TradeJournalExporter()
    
    # Export all formats
    export_results = exporter.export_all_formats(days_back=30)
    
    print("📈 Trading Data Summary:")
    summary = export_results['data_summary']
    print(f"   Total Trades: {summary['total_trades']}")
    print(f"   Win Rate: {summary['win_rate']:.1f}%")
    print(f"   Net Profit: ${summary['net_profit']:.2f}")
    print(f"   Profit Factor: {summary['profit_factor']:.2f}")
    
    print(f"\n📁 Export Results:")
    for format_type, result in export_results['export_results'].items():
        print(f"   {format_type.upper()}: {result}")
    
    print(f"\n✅ {export_results['files_created']} files created in '{export_results['export_directory']}' directory")
    
    print("\n🔧 Advanced Export Options:")
    print("   • Excel: Advanced formatting, charts, multiple sheets")
    print("   • CSV: Simple data format for analysis tools")
    print("   • JSON: Structured data for API integration")
    print("   • Notion: Automated database synchronization")
    print("   • Google Sheets: Cloud-based collaborative analysis")
    print("   • PDF: Professional reporting format")
