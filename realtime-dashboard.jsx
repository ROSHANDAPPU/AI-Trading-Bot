import { useEffect, useState, useRef } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { 
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, 
  ReferenceLine, BarChart, Bar, Area, AreaChart, ComposedChart
} from "recharts";
import { 
  TrendingUp, TrendingDown, Activity, DollarSign, Bitcoin, 
  AlertCircle, Bell, Download, Settings, BarChart3, Wifi, WifiOff, Zap
} from "lucide-react";
import { io } from 'socket.io-client';

export default function RealtimeDashboard() {
  const [price, setPrice] = useState(null);
  const [balance, setBalance] = useState({ USDT: 0, BTC: 0 });
  const [tradeLog, setTradeLog] = useState([]);
  const [chartData, setChartData] = useState([]);
  const [indicators, setIndicators] = useState({
    rsi: 0,
    sma_10: 0,
    sma_20: 0,
    bb_upper: 0,
    bb_lower: 0,
    macd: 0,
    volume: 0
  });
  const [position, setPosition] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [socketConnected, setSocketConnected] = useState(false);
  const [lastUpdate, setLastUpdate] = useState(null);
  const [notifications, setNotifications] = useState([]);
  const [tradeHistory, setTradeHistory] = useState([]);
  const [totalProfit, setTotalProfit] = useState(0);
  const [realTimeUpdates, setRealTimeUpdates] = useState(0);
  
  const socketRef = useRef(null);
  const chartDataRef = useRef([]);

  useEffect(() => {
    // Initialize Socket.IO connection
    socketRef.current = io('http://localhost:3001', {
      transports: ['websocket', 'polling']
    });

    const socket = socketRef.current;

    // Socket.IO event handlers
    socket.on('connect', () => {
      console.log('🔌 Socket.IO connected');
      setSocketConnected(true);
      setIsConnected(true);
      addNotification('🔌 Real-time connection established', 'success');
    });

    socket.on('disconnect', () => {
      console.log('🔌 Socket.IO disconnected');
      setSocketConnected(false);
      setIsConnected(false);
      addNotification('⚠️ Real-time connection lost', 'warning');
    });

    // Initial data when connecting
    socket.on('initial-data', (data) => {
      console.log('📊 Initial data received:', data);
      setPrice(data.price);
      setBalance(data.balance);
      setTradeLog(data.tradeLog || []);
      setIndicators(data.indicators || {});
      setPosition(data.position);
      setLastUpdate(new Date().toLocaleTimeString());
      
      // Set initial chart data
      if (data.priceHistory && data.indicatorHistory) {
        const formattedData = data.priceHistory.map((item, index) => {
          const indicators = data.indicatorHistory[index] || {};
          return {
            time: new Date(item.time).toLocaleTimeString(),
            price: item.price,
            ...indicators
          };
        });
        setChartData(formattedData);
        chartDataRef.current = formattedData;
      }
    });

    // Real-time price updates
    socket.on('price-update', (data) => {
      setPrice(data.price);
      setBalance(data.balance);
      setIndicators(data.indicators);
      setLastUpdate(new Date().toLocaleTimeString());
      setRealTimeUpdates(prev => prev + 1);
    });

    // Real-time chart updates
    socket.on('chart-update', (data) => {
      const newDataPoint = {
        time: data.pricePoint.time,
        price: data.pricePoint.price,
        ...data.indicatorPoint
      };
      
      chartDataRef.current = [...chartDataRef.current.slice(-49), newDataPoint];
      setChartData([...chartDataRef.current]);
    });

    // New log entries
    socket.on('new-log', (data) => {
      setTradeLog(prev => [data.entry, ...prev.slice(0, 99)]);
    });

    // Trade execution notifications
    socket.on('trade-executed', (data) => {
      addNotification(`🔄 ${data.action.toUpperCase()} executed at $${data.price}`, 'info');
    });

    // Cleanup on unmount
    return () => {
      if (socketRef.current) {
        socketRef.current.disconnect();
      }
    };
  }, []);

  // Fallback HTTP polling for non-Socket.IO data
  useEffect(() => {
    if (!socketConnected) {
      const fetchFallbackData = async () => {
        try {
          const response = await fetch("http://localhost:3001/api/data");
          if (response.ok) {
            const data = await response.json();
            setPrice(data.price);
            setBalance(data.balance);
            setTradeLog(data.tradeLog || []);
            setIndicators(data.indicators || {});
            setPosition(data.position);
            setLastUpdate(new Date().toLocaleTimeString());
          }
        } catch (error) {
          console.error("Fallback data fetch failed:", error);
        }
      };

      const interval = setInterval(fetchFallbackData, 5000);
      return () => clearInterval(interval);
    }
  }, [socketConnected]);

  const addNotification = (message, type = 'info') => {
    setNotifications(prev => [...prev.slice(-4), {
      id: Date.now(),
      message,
      time: new Date().toLocaleTimeString(),
      type
    }]);
  };

  const handleTrade = (action) => {
    if (socketRef.current && socketConnected) {
      // Use Socket.IO for real-time trade
      socketRef.current.emit('manual-trade', { action });
    } else {
      // Fallback to HTTP request
      handleTradeHTTP(action);
    }
  };

  const handleTradeHTTP = async (action) => {
    try {
      const response = await fetch(`http://localhost:3001/api/trade`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action })
      });
      
      if (response.ok) {
        const result = await response.json();
        addNotification(result.message, 'success');
      }
    } catch (error) {
      console.error("Trade failed:", error);
      addNotification('Trade execution failed', 'error');
    }
  };

  const downloadData = async (type) => {
    try {
      const response = await fetch(`http://localhost:3001/api/export/${type}`);
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = `${type}_data_${new Date().toISOString().split('T')[0]}.json`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
      }
    } catch (error) {
      console.error("Download failed:", error);
    }
  };

  const getRSIColor = (rsi) => {
    if (rsi > 70) return "text-red-500";
    if (rsi < 30) return "text-green-500";
    return "text-yellow-500";
  };

  const getRSILabel = (rsi) => {
    if (rsi > 70) return "Overbought";
    if (rsi < 30) return "Oversold";
    return "Neutral";
  };

  return (
    <div className="min-h-screen bg-gray-50 p-4">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Enhanced Header */}
        <div className="flex justify-between items-center">
          <div className="flex items-center gap-4">
            <h1 className="text-3xl font-bold text-gray-900">⚡ Real-time Trading Dashboard</h1>
            <Badge variant={totalProfit > 0 ? "success" : totalProfit < 0 ? "destructive" : "secondary"}>
              Total P&L: ${totalProfit.toFixed(2)}
            </Badge>
            <Badge variant={socketConnected ? "success" : "outline"} className="flex items-center gap-1">
              {socketConnected ? <Zap className="h-3 w-3" /> : <WifiOff className="h-3 w-3" />}
              {socketConnected ? 'Live' : 'Polling'}
            </Badge>
          </div>
          <div className="flex items-center gap-4">
            <div className="text-sm text-gray-500">
              Updates: {realTimeUpdates}
            </div>
            <Button variant="outline" size="sm" onClick={() => downloadData('trades')}>
              <Download className="h-4 w-4 mr-2" />
              Export
            </Button>
            <Badge variant={isConnected ? "success" : "destructive"} className="flex items-center gap-1">
              {isConnected ? <Wifi className="h-3 w-3" /> : <WifiOff className="h-3 w-3" />}
              {isConnected ? "Connected" : "Offline"}
            </Badge>
            {lastUpdate && (
              <span className="text-sm text-gray-500">Updated: {lastUpdate}</span>
            )}
          </div>
        </div>

        {/* Connection Alerts */}
        {!isConnected && (
          <Alert>
            <AlertCircle className="h-4 w-4" />
            <AlertDescription>
              Unable to connect to the trading bot server. Real-time updates unavailable.
            </AlertDescription>
          </Alert>
        )}

        {socketConnected && (
          <Alert className="border-green-200 bg-green-50">
            <Zap className="h-4 w-4 text-green-600" />
            <AlertDescription className="text-green-800">
              ⚡ Real-time Socket.IO connection active - receiving live updates!
            </AlertDescription>
          </Alert>
        )}

        {/* Notifications */}
        {notifications.length > 0 && (
          <div className="space-y-2">
            {notifications.map(notification => (
              <Alert key={notification.id} className="py-2">
                <Bell className="h-4 w-4" />
                <AlertDescription>
                  <span className="font-medium">[{notification.time}]</span> {notification.message}
                </AlertDescription>
              </Alert>
            ))}
          </div>
        )}

        {/* Key Metrics */}
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-5">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">BTC/USDT Price</CardTitle>
              <div className="flex items-center gap-1">
                <Bitcoin className="h-4 w-4 text-orange-500" />
                {socketConnected && <Zap className="h-3 w-3 text-green-500" />}
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">${price?.toLocaleString() || '0'}</div>
              <p className="text-xs text-muted-foreground">
                {socketConnected ? 'Live price' : 'Last known price'}
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">USDT Balance</CardTitle>
              <DollarSign className="h-4 w-4 text-green-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">${balance.USDT?.toLocaleString() || '0'}</div>
              <p className="text-xs text-muted-foreground">Available USDT</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">BTC Balance</CardTitle>
              <Bitcoin className="h-4 w-4 text-orange-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{balance.BTC?.toFixed(6) || '0.000000'}</div>
              <p className="text-xs text-muted-foreground">Available BTC</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Position</CardTitle>
              <Activity className="h-4 w-4 text-blue-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {position ? (
                  <Badge variant="secondary">{position}</Badge>
                ) : (
                  <Badge variant="outline">No Position</Badge>
                )}
              </div>
              <p className="text-xs text-muted-foreground">Current position</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Updates</CardTitle>
              <BarChart3 className="h-4 w-4 text-purple-500" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{realTimeUpdates}</div>
              <p className="text-xs text-muted-foreground">Real-time updates</p>
            </CardContent>
          </Card>
        </div>

        {/* Technical Indicators */}
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-5">
          <Card>
            <CardHeader>
              <CardTitle className="text-sm flex items-center gap-2">
                RSI (14)
                {socketConnected && <Zap className="h-3 w-3 text-green-500" />}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className={`text-2xl font-bold ${getRSIColor(indicators.rsi)}`}>
                {indicators.rsi?.toFixed(1) || '0.0'}
              </div>
              <p className="text-xs text-muted-foreground">{getRSILabel(indicators.rsi)}</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm">SMA 10</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">${indicators.sma_10?.toFixed(2) || '0.00'}</div>
              <p className="text-xs text-muted-foreground">10-period average</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm">SMA 20</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">${indicators.sma_20?.toFixed(2) || '0.00'}</div>
              <p className="text-xs text-muted-foreground">20-period average</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Bollinger Bands</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-1">
                <div className="text-sm">Upper: ${indicators.bb_upper?.toFixed(2) || '0.00'}</div>
                <div className="text-sm">Lower: ${indicators.bb_lower?.toFixed(2) || '0.00'}</div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm">MACD</CardTitle>
            </CardHeader>
            <CardContent>
              <div className={`text-2xl font-bold ${indicators.macd > 0 ? 'text-green-500' : 'text-red-500'}`}>
                {indicators.macd?.toFixed(4) || '0.0000'}
              </div>
              <p className="text-xs text-muted-foreground">Momentum</p>
            </CardContent>
          </Card>
        </div>

        {/* Real-time Charts */}
        <Tabs defaultValue="price" className="space-y-4">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="price">Live Price & Averages</TabsTrigger>
            <TabsTrigger value="bollinger">Bollinger Bands</TabsTrigger>
            <TabsTrigger value="rsi">RSI Oscillator</TabsTrigger>
            <TabsTrigger value="macd">MACD</TabsTrigger>
          </TabsList>

          <TabsContent value="price">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  Real-time Price Chart
                  {socketConnected && <Badge variant="success" className="text-xs">LIVE</Badge>}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={400}>
                  <LineChart data={chartData}>
                    <XAxis dataKey="time" tick={{ fontSize: 12 }} />
                    <YAxis domain={['dataMin - 100', 'dataMax + 100']} tick={{ fontSize: 12 }} />
                    <Tooltip 
                      formatter={(value, name) => [`$${value?.toFixed(2)}`, name]}
                      labelFormatter={(label) => `Time: ${label}`}
                    />
                    <Line type="monotone" dataKey="price" stroke="#2563eb" strokeWidth={3} dot={false} name="Live Price" />
                    <Line type="monotone" dataKey="sma_10" stroke="#f97316" strokeWidth={2} dot={false} name="SMA 10" />
                    <Line type="monotone" dataKey="sma_20" stroke="#dc2626" strokeWidth={2} dot={false} name="SMA 20" />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="bollinger">
            <Card>
              <CardHeader>
                <CardTitle>Live Bollinger Bands</CardTitle>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={400}>
                  <ComposedChart data={chartData}>
                    <XAxis dataKey="time" tick={{ fontSize: 12 }} />
                    <YAxis domain={['dataMin - 100', 'dataMax + 100']} tick={{ fontSize: 12 }} />
                    <Tooltip formatter={(value, name) => [`$${value?.toFixed(2)}`, name]} />
                    <Area type="monotone" dataKey="bb_upper" stackId="1" stroke="#9333ea" fill="#9333ea" fillOpacity={0.1} name="BB Upper" />
                    <Area type="monotone" dataKey="bb_lower" stackId="2" stroke="#9333ea" fill="#9333ea" fillOpacity={0.1} name="BB Lower" />
                    <Line type="monotone" dataKey="price" stroke="#2563eb" strokeWidth={3} dot={false} name="Price" />
                    <Line type="monotone" dataKey="bb_middle" stroke="#6b7280" strokeWidth={1} strokeDasharray="3 3" dot={false} name="BB Middle" />
                  </ComposedChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="rsi">
            <Card>
              <CardHeader>
                <CardTitle>Live RSI Oscillator</CardTitle>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={chartData}>
                    <XAxis dataKey="time" tick={{ fontSize: 12 }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                    <Tooltip formatter={(value) => [value?.toFixed(1), "RSI"]} />
                    <ReferenceLine y={70} stroke="#ef4444" strokeDasharray="5 5" label={{ value: "Overbought", position: "right" }} />
                    <ReferenceLine y={30} stroke="#22c55e" strokeDasharray="5 5" label={{ value: "Oversold", position: "right" }} />
                    <ReferenceLine y={50} stroke="#6b7280" strokeDasharray="2 2" label={{ value: "Neutral", position: "right" }} />
                    <Area type="monotone" dataKey="rsi" stroke="#8b5cf6" fill="#8b5cf6" fillOpacity={0.3} />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="macd">
            <Card>
              <CardHeader>
                <CardTitle>Live MACD Indicator</CardTitle>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={chartData}>
                    <XAxis dataKey="time" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip formatter={(value) => [value?.toFixed(4), "MACD"]} />
                    <ReferenceLine y={0} stroke="#6b7280" strokeDasharray="2 2" />
                    <Line type="monotone" dataKey="macd" stroke="#10b981" strokeWidth={3} dot={false} name="MACD" />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>

        {/* Trading Controls & Live Log */}
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                Real-time Trading Controls
                {socketConnected && <Badge variant="success">Socket.IO</Badge>}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex gap-4 justify-center">
                <Button 
                  onClick={() => handleTrade("buy")} 
                  className="bg-green-600 hover:bg-green-700"
                  disabled={!isConnected}
                >
                  <TrendingUp className="mr-2 h-4 w-4" />
                  Buy BTC
                </Button>
                <Button 
                  onClick={() => handleTrade("sell")} 
                  className="bg-red-600 hover:bg-red-700"
                  disabled={!isConnected}
                >
                  <TrendingDown className="mr-2 h-4 w-4" />
                  Sell BTC
                </Button>
                <Button 
                  onClick={() => handleTrade("hold")} 
                  variant="outline"
                  disabled={!isConnected}
                >
                  Hold
                </Button>
              </div>
              <Alert>
                <AlertDescription>
                  {socketConnected 
                    ? "⚡ Trades executed via Socket.IO for instant feedback" 
                    : "⚠️ Using HTTP fallback - Socket.IO unavailable"}
                </AlertDescription>
              </Alert>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                Live Activity Feed
                {socketConnected && <Badge variant="success" className="text-xs">STREAMING</Badge>}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-64 overflow-y-auto space-y-1 text-sm font-mono bg-gray-50 p-4 rounded">
                {tradeLog.length > 0 ? (
                  tradeLog.map((log, idx) => (
                    <div 
                      key={idx} 
                      className={`${log.includes('BUY') ? 'text-green-600' : 
                                 log.includes('SELL') ? 'text-red-600' : 
                                 log.includes('ERROR') ? 'text-red-500' :
                                 log.includes('✅') ? 'text-green-500' :
                                 log.includes('📱') ? 'text-blue-500' :
                                 log.includes('📡') ? 'text-purple-500' :
                                 'text-gray-700'} animate-pulse-once`}
                    >
                      {log}
                    </div>
                  ))
                ) : (
                  <p className="text-gray-500">Waiting for real-time activity...</p>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
