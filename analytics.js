const express = require('express');
const fs = require('fs');
const path = require('path');

// Trade History Export Function
function exportTradeHistory(format = 'csv') {
  try {
    const logFilePath = path.join(__dirname, 'trade_log.json');
    
    if (!fs.existsSync(logFilePath)) {
      throw new Error('No trade history found');
    }
    
    const data = JSON.parse(fs.readFileSync(logFilePath, 'utf8'));
    const trades = data.tradeHistory || [];
    
    if (format.toLowerCase() === 'csv') {
      // CSV Export
      let csvContent = 'Timestamp,Type,Symbol,Price,Quantity,Reason,Profit_USD,Profit_PCT\n';
      
      trades.forEach(trade => {
        const row = [
          trade.timestamp || '',
          trade.type || '',
          trade.symbol || '',
          trade.price || 0,
          trade.quantity || 0,
          `"${trade.reason || ''}"`, // Quote reason to handle commas
          trade.profit_usd || 0,
          trade.profit_pct || 0
        ].join(',');
        csvContent += row + '\n';
      });
      
      return {
        content: csvContent,
        filename: `trade_history_${new Date().toISOString().split('T')[0]}.csv`,
        contentType: 'text/csv'
      };
      
    } else if (format.toLowerCase() === 'json') {
      // JSON Export
      const exportData = {
        export_date: new Date().toISOString(),
        total_trades: trades.length,
        trades: trades
      };
      
      return {
        content: JSON.stringify(exportData, null, 2),
        filename: `trade_history_${new Date().toISOString().split('T')[0]}.json`,
        contentType: 'application/json'
      };
    }
    
  } catch (error) {
    throw new Error(`Export failed: ${error.message}`);
  }
}

// Performance Analytics Function
function generatePerformanceReport() {
  try {
    const logFilePath = path.join(__dirname, 'trade_log.json');
    
    if (!fs.existsSync(logFilePath)) {
      return { error: 'No trade data found' };
    }
    
    const data = JSON.parse(fs.readFileSync(logFilePath, 'utf8'));
    const trades = data.tradeHistory || [];
    
    if (trades.length === 0) {
      return { error: 'No trades found' };
    }
    
    // Calculate performance metrics
    const buyTrades = trades.filter(t => t.type === 'BUY');
    const sellTrades = trades.filter(t => t.type === 'SELL');
    
    const totalProfit = trades.reduce((sum, trade) => sum + (trade.profit_usd || 0), 0);
    const totalTrades = trades.length;
    const winningTrades = trades.filter(t => (t.profit_usd || 0) > 0).length;
    const losingTrades = trades.filter(t => (t.profit_usd || 0) < 0).length;
    const winRate = totalTrades > 0 ? (winningTrades / totalTrades) * 100 : 0;
    
    const avgProfitPerTrade = totalTrades > 0 ? totalProfit / totalTrades : 0;
    const maxProfit = Math.max(...trades.map(t => t.profit_usd || 0), 0);
    const maxLoss = Math.min(...trades.map(t => t.profit_usd || 0), 0);
    
    // Trading frequency analysis
    const tradingDays = new Set(trades.map(t => t.timestamp?.split('T')[0])).size;
    const avgTradesPerDay = tradingDays > 0 ? totalTrades / tradingDays : 0;
    
    return {
      summary: {
        total_trades: totalTrades,
        buy_trades: buyTrades.length,
        sell_trades: sellTrades.length,
        total_profit_usd: totalProfit,
        avg_profit_per_trade: avgProfitPerTrade,
        win_rate_percent: winRate,
        winning_trades: winningTrades,
        losing_trades: losingTrades
      },
      performance: {
        max_profit_usd: maxProfit,
        max_loss_usd: maxLoss,
        avg_trades_per_day: avgTradesPerDay,
        trading_days: tradingDays
      },
      recent_trades: trades.slice(-10) // Last 10 trades
    };
    
  } catch (error) {
    return { error: `Performance analysis failed: ${error.message}` };
  }
}

module.exports = {
  exportTradeHistory,
  generatePerformanceReport
};
