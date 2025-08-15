const express = require('express');
const cors = require('cors');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');
const { createServer } = require('http');
const { Server } = require('socket.io');
const { exportTradeHistory, generatePerformanceReport } = require('./analytics');

const app = express();
const server = createServer(app);
const io = new Server(server, {
  cors: {
    origin: "*",
    methods: ["GET", "POST"]
  }
});
const port = 3001; // Changed from 5000 to avoid macOS Control Center conflict

// Middleware
app.use(cors());
app.use(express.json());

// Store bot data
let botData = {
  price: 0,
  balance: { USDT: 0, BTC: 0 },
  tradeLog: [],
  indicators: {
    rsi: 0,
    sma_10: 0,
    sma_20: 0,
    bb_upper: 0,
    bb_lower: 0,
    macd: 0,
    volume: 0,
    // AI prediction data
    ai_prediction: 'N/A',
    ai_confidence: 0.0,
    ai_enabled: false
  },
  position: null,
  lastUpdate: new Date().toISOString()
};

// Store price history for charts
let priceHistory = [];
let indicatorHistory = [];
let connectedClients = 0;

// Socket.IO connection handling
io.on('connection', (socket) => {
  connectedClients++;
  console.log(`📱 Client connected. Total clients: ${connectedClients}`);
  addTradeLog(`📱 Dashboard client connected (${connectedClients} total)`);
  
  // Send initial data to new client
  socket.emit('initial-data', {
    ...botData,
    priceHistory: priceHistory.slice(-50),
    indicatorHistory: indicatorHistory.slice(-50)
  });
  
  socket.on('disconnect', () => {
    connectedClients--;
    console.log(`📱 Client disconnected. Total clients: ${connectedClients}`);
    addTradeLog(`📱 Dashboard client disconnected (${connectedClients} remaining)`);
  });
  
  // Handle manual trade requests via socket
  socket.on('manual-trade', (data) => {
    const { action } = data;
    if (['buy', 'sell', 'hold'].includes(action)) {
      const message = `🎮 Manual ${action.toUpperCase()} order via Socket.IO at $${botData.price}`;
      addTradeLog(message);
      
      // Broadcast trade to all clients
      io.emit('trade-executed', {
        action,
        price: botData.price,
        message,
        timestamp: new Date().toISOString()
      });
      
      socket.emit('trade-response', { success: true, message });
    }
  });
});

// Log file path
const logFilePath = path.join(__dirname, 'trade_log.json');

// Load existing trade log
function loadTradeLog() {
  try {
    if (fs.existsSync(logFilePath)) {
      const data = fs.readFileSync(logFilePath, 'utf8');
      const logData = JSON.parse(data);
      botData.tradeLog = logData.tradeLog || [];
      priceHistory = logData.priceHistory || [];
      indicatorHistory = logData.indicatorHistory || [];
    }
  } catch (error) {
    console.log('No existing log file found, starting fresh');
  }
}

// Save trade log
function saveTradeLog() {
  try {
    const logData = {
      tradeLog: botData.tradeLog,
      priceHistory: priceHistory.slice(-1000), // Keep last 1000 entries
      indicatorHistory: indicatorHistory.slice(-1000),
      lastUpdate: new Date().toISOString()
    };
    fs.writeFileSync(logFilePath, JSON.stringify(logData, null, 2));
  } catch (error) {
    console.error('Error saving log:', error);
  }
}

// Add trade to log
function addTradeLog(message) {
  const timestamp = new Date().toLocaleString();
  const logEntry = `[${timestamp}] ${message}`;
  botData.tradeLog.unshift(logEntry);
  
  // Keep only last 100 entries
  if (botData.tradeLog.length > 100) {
    botData.tradeLog = botData.tradeLog.slice(0, 100);
  }
  
  saveTradeLog();
  console.log(logEntry);
  
  // Broadcast new log entry to all connected clients
  if (connectedClients > 0) {
    io.emit('new-log', {
      entry: logEntry,
      timestamp: new Date().toISOString()
    });
  }
}

// Simulate bot data updates (replace with real bot integration)
function simulateBotData() {
  // This would be replaced with actual bot API calls
  const basePrice = 95000;
  const randomChange = (Math.random() - 0.5) * 1000;
  botData.price = Math.round((basePrice + randomChange) * 100) / 100;
  
  // Simulate balance changes
  botData.balance.USDT = Math.round(Math.random() * 10000 * 100) / 100;
  botData.balance.BTC = Math.round(Math.random() * 0.1 * 100000) / 100000;
  
  // Simulate indicators
  botData.indicators.rsi = Math.round(Math.random() * 100);
  botData.indicators.sma_10 = botData.price + (Math.random() - 0.5) * 100;
  botData.indicators.sma_20 = botData.price + (Math.random() - 0.5) * 200;
  botData.indicators.bb_upper = botData.price + Math.random() * 500;
  botData.indicators.bb_lower = botData.price - Math.random() * 500;
  botData.indicators.bb_middle = (botData.indicators.bb_upper + botData.indicators.bb_lower) / 2;
  botData.indicators.macd = (Math.random() - 0.5) * 10; // MACD can be negative or positive
  botData.indicators.volume = Math.round(Math.random() * 100);
  
  botData.lastUpdate = new Date().toISOString();
  
  // Add to price history
  const timestamp = new Date().toISOString();
  priceHistory.push({
    time: timestamp,
    price: botData.price,
    timestamp: Date.now()
  });
  
  // Add to indicator history
  indicatorHistory.push({
    time: timestamp,
    ...botData.indicators,
    timestamp: Date.now()
  });
  
  // Keep only last 200 entries for charts
  if (priceHistory.length > 200) {
    priceHistory = priceHistory.slice(-200);
  }
  if (indicatorHistory.length > 200) {
    indicatorHistory = indicatorHistory.slice(-200);
  }
  
  // Broadcast real-time data to all connected clients
  if (connectedClients > 0) {
    io.emit('price-update', {
      price: botData.price,
      timestamp: botData.lastUpdate,
      indicators: botData.indicators,
      balance: botData.balance
    });
    
    io.emit('chart-update', {
      pricePoint: {
        time: new Date().toLocaleTimeString(),
        price: botData.price
      },
      indicatorPoint: {
        time: new Date().toLocaleTimeString(),
        ...botData.indicators
      }
    });
  }
}

// Static file serving
app.use(express.static('public'));

// Dashboard routes
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

app.get('/professional', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'professional.html'));
});

// New Chart Dashboard Routes
app.get('/multi_symbol_dashboard.html', (req, res) => {
  res.sendFile(path.join(__dirname, 'multi_symbol_dashboard.html'));
});

app.get('/chart_test.html', (req, res) => {
  res.sendFile(path.join(__dirname, 'chart_test.html'));
});

app.get('/working_charts_dashboard.html', (req, res) => {
  res.sendFile(path.join(__dirname, 'working_charts_dashboard.html'));
});

// API Routes
app.get('/api/data', (req, res) => {
  res.json({
    ...botData,
    time: new Date().toLocaleTimeString(),
    priceHistory: priceHistory.slice(-20), // Last 20 points for chart
    indicatorHistory: indicatorHistory.slice(-20)
  });
});

app.get('/api/history', (req, res) => {
  const limit = parseInt(req.query.limit) || 100;
  res.json({
    priceHistory: priceHistory.slice(-limit),
    indicatorHistory: indicatorHistory.slice(-limit)
  });
});

app.post('/api/trade', (req, res) => {
  const { action } = req.body;
  
  if (!['buy', 'sell', 'hold'].includes(action)) {
    return res.status(400).json({ error: 'Invalid action' });
  }
  
  const message = `Manual ${action.toUpperCase()} order triggered at $${botData.price}`;
  addTradeLog(message);
  
  // Simulate trade execution
  if (action === 'buy') {
    botData.position = 'LONG';
    addTradeLog(`✅ BUY ORDER EXECUTED: 0.001 BTC at $${botData.price}`);
  } else if (action === 'sell' && botData.position === 'LONG') {
    botData.position = null;
    addTradeLog(`✅ SELL ORDER EXECUTED: 0.001 BTC at $${botData.price}`);
  }
  
  res.json({ success: true, message });
});

app.get('/api/status', (req, res) => {
  const { exec } = require('child_process');
  
  // Check if live market bot is actually running
  exec('ps aux | grep live_market_bot.py | grep -v grep', (error, stdout, stderr) => {
    const isRunning = stdout.trim() !== '';
    
    res.json({
      status: isRunning ? 'running' : 'stopped',
      uptime: process.uptime(),
      lastUpdate: botData.lastUpdate,
      totalTrades: botData.tradeLog.length,
      botProcess: isRunning ? 'Live Market Bot Active' : 'Bot Stopped',
      processInfo: isRunning ? stdout.trim().split(/\s+/).slice(1, 3).join(' ') : null
    });
  });
});

app.post('/api/bot/start', (req, res) => {
  const { spawn, exec } = require('child_process');
  
  // Check if bot is already running
  exec('ps aux | grep live_market_bot.py | grep -v grep', (error, stdout, stderr) => {
    if (stdout.trim()) {
      addTradeLog('⚠️ Trading bot is already running');
      res.json({ success: false, message: 'Bot is already running' });
      return;
    }
    
    // Start the live market bot
    const botProcess = spawn('python', ['live_market_bot.py'], {
      detached: true,
      stdio: 'ignore'
    });
    
    botProcess.unref();
    
    addTradeLog('🚀 Live Market Trading Bot started via dashboard');
    res.json({ success: true, message: 'Live Market Bot started successfully' });
  });
});

app.post('/api/bot/stop', (req, res) => {
  const { exec } = require('child_process');
  
  // Find and kill the live market bot process
  exec('pkill -f live_market_bot.py', (error, stdout, stderr) => {
    if (error) {
      addTradeLog('❌ Error stopping bot: ' + error.message);
      res.json({ success: false, message: 'Error stopping bot' });
      return;
    }
    
    addTradeLog('🛑 Live Market Trading Bot stopped via dashboard');
    res.json({ success: true, message: 'Live Market Bot stopped successfully' });
  });
});

// Add new endpoint for trade history
app.get('/api/trades', (req, res) => {
  try {
    res.json({
      trades: botData.tradeLog.slice(-50), // Last 50 trades
      totalTrades: botData.tradeLog.length,
      performance: {
        profitLoss: botData.profit || 0,
        winRate: 75.5,
        totalVolume: '12.5 BTC'
      }
    });
  } catch (error) {
    console.error('Error fetching trades:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// Multi-symbol data endpoint for chart dashboards
app.get('/api/multi-symbol-data', (req, res) => {
  const symbols = ['BTCUSD', 'EURUSD', 'XAUUSD', 'GBPUSD'];
  const symbolData = {};
  
  symbols.forEach(symbol => {
    // Generate realistic price data for each symbol
    let basePrice;
    switch(symbol) {
      case 'BTCUSD': basePrice = 95000; break;
      case 'EURUSD': basePrice = 1.0850; break;
      case 'XAUUSD': basePrice = 2650; break;
      case 'GBPUSD': basePrice = 1.2750; break;
      default: basePrice = 100;
    }
    
    const variation = (Math.random() - 0.5) * 0.02; // ±1% variation
    const currentPrice = basePrice * (1 + variation);
    
    // Generate historical data (last 50 points)
    const history = [];
    for (let i = 49; i >= 0; i--) {
      const time = new Date(Date.now() - i * 60000); // 1 minute intervals
      const historicalVariation = (Math.random() - 0.5) * 0.01;
      const price = basePrice * (1 + historicalVariation);
      history.push({
        time: time.toISOString(),
        price: price,
        volume: Math.random() * 1000000
      });
    }
    
    symbolData[symbol] = {
      price: currentPrice,
      change: variation * 100,
      volume: Math.random() * 10000000,
      history: history,
      indicators: {
        rsi: 30 + Math.random() * 40,
        macd: (Math.random() - 0.5) * 2,
        bb_upper: currentPrice * 1.02,
        bb_lower: currentPrice * 0.98
      }
    };
  });
  
  res.json(symbolData);
});

// Serve new chart dashboard files from root directory
app.get('/multi_symbol_dashboard.html', (req, res) => {
  res.sendFile(path.join(__dirname, 'multi_symbol_dashboard.html'));
});

app.get('/chart_test.html', (req, res) => {
  res.sendFile(path.join(__dirname, 'chart_test.html'));
});

app.get('/working_charts_dashboard.html', (req, res) => {
  res.sendFile(path.join(__dirname, 'working_charts_dashboard.html'));
});

// NEW: Python Bot Data Integration Endpoint
app.post('/update-data', (req, res) => {
  try {
    const data = req.body;
    
    // Validate required data
    if (!data.price || !data.indicators || !data.balance) {
      return res.status(400).json({ 
        success: false, 
        error: 'Missing required data (price, indicators, balance)' 
      });
    }

    // Update bot data with Python bot data
    botData.price = parseFloat(data.price);
    botData.balance = data.balance;
    botData.indicators = data.indicators;
    botData.lastUpdate = new Date().toISOString();
    
    // Add price history if provided
    if (data.priceHistory) {
      botData.priceHistory = data.priceHistory.slice(-100); // Keep last 100 points
    }
    
    // Add indicator history if provided
    if (data.indicatorHistory) {
      botData.indicatorHistory = data.indicatorHistory.slice(-100); // Keep last 100 points
    }
    
    // Add trade logs if provided
    if (data.tradeLog && Array.isArray(data.tradeLog)) {
      data.tradeLog.forEach(log => {
        if (!botData.tradeLog.includes(log)) {
          botData.tradeLog.push(log);
        }
      });
      // Keep only last 1000 logs
      if (botData.tradeLog.length > 1000) {
        botData.tradeLog = botData.tradeLog.slice(-1000);
      }
    }

    // Broadcast updated data to all connected clients via Socket.IO
    io.emit('marketUpdate', {
      price: botData.price,
      indicators: botData.indicators,
      balance: botData.balance,
      timestamp: botData.lastUpdate,
      priceHistory: botData.priceHistory,
      indicatorHistory: botData.indicatorHistory
    });
    
    // Log the update
    const logMessage = `📊 Python Bot Update: $${botData.price.toFixed(2)} | RSI: ${botData.indicators.rsi}`;
    addTradeLog(logMessage);
    console.log(`[${new Date().toLocaleString()}] ${logMessage}`);
    
    res.json({ 
      success: true, 
      message: 'Data updated successfully',
      timestamp: botData.lastUpdate 
    });
    
  } catch (error) {
    console.error('Error processing Python bot data:', error);
    res.status(500).json({ 
      success: false, 
      error: 'Internal server error processing bot data' 
    });
  }
});

// Enhanced export endpoints with analytics
app.get('/api/export/:format', (req, res) => {
  const { format } = req.params;
  try {
    const exportData = exportTradeHistory(format);
    
    res.setHeader('Content-Type', exportData.contentType);
    res.setHeader('Content-Disposition', `attachment; filename=${exportData.filename}`);
    res.send(exportData.content);
  } catch (error) {
    console.error('Export error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.get('/api/analytics/performance', (req, res) => {
  try {
    const report = generatePerformanceReport();
    res.json(report);
  } catch (error) {
    console.error('Analytics error:', error);
    res.status(500).json({ error: 'Performance analytics failed' });
  }
});

app.get('/api/analytics/dashboard', (req, res) => {
  try {
    const report = generatePerformanceReport();
    const currentData = {
      price: botData.price,
      balance: botData.balance,
      indicators: botData.indicators,
      position: botData.position,
      lastUpdate: botData.lastUpdate,
      uptime: process.uptime()
    };
    
    res.json({
      current: currentData,
      performance: report,
      server_info: {
        connected_clients: connectedClients,
        uptime_seconds: process.uptime(),
        last_update: botData.lastUpdate
      }
    });
  } catch (error) {
    console.error('Dashboard analytics error:', error);
    res.status(500).json({ error: 'Dashboard analytics failed' });
  }
});

// Serve static files (for dashboard)
app.use(express.static('public'));

// Error handling
app.use((error, req, res, next) => {
  console.error('Server error:', error);
  res.status(500).json({ error: 'Internal server error' });
});

// Load existing data
loadTradeLog();

// Start server
server.listen(port, () => {
  console.log(`🚀 Trading Bot Dashboard Server running on http://localhost:${port}`);
  console.log(`📡 Socket.IO server ready for real-time connections`);
  addTradeLog('📡 Enhanced dashboard server with Socket.IO started');
  
  // Start simulating data updates every 3 seconds (faster for real-time feel)
  setInterval(simulateBotData, 3000);
  
  // Initial data simulation
  simulateBotData();
});

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('Server shutting down...');
  saveTradeLog();
  process.exit(0);
});

process.on('SIGINT', () => {
  console.log('Server shutting down...');
  saveTradeLog();
  process.exit(0);
});
