#!/bin/bash
# AI Trading Bot Service Launcher

echo "🚀 Starting AI Trading Bot Services..."

# Function to start dashboard server
start_dashboard() {
    echo "📊 Starting Dashboard Server..."
    cd /Users/hilasmic/binance_bot
    
    if ! pgrep -f "server.js" > /dev/null; then
        nohup node server.js > dashboard.log 2>&1 &
        echo "✅ Dashboard server started on http://localhost:3001"
    else
        echo "⚠️ Dashboard server already running"
    fi
}

# Function to start AI bot
start_ai_bot() {
    echo "🧠 Starting AI Trading Bot..."
    cd /Users/hilasmic/binance_bot
    
    if ! pgrep -f "ai_bot_simple.py" > /dev/null; then
        nohup python ai_bot_simple.py > ai_bot.log 2>&1 &
        echo "✅ AI Bot started"
    else
        echo "⚠️ AI Bot already running"
    fi
}

# Function to start multi-symbol bot
start_multi_bot() {
    echo "🌍 Starting Multi-Symbol Bot..."
    cd /Users/hilasmic/binance_bot
    
    if ! pgrep -f "multi_symbol_bot.py" > /dev/null; then
        nohup python multi_symbol_bot.py > multi_bot.log 2>&1 &
        echo "✅ Multi-Symbol Bot started"
    else
        echo "⚠️ Multi-Symbol Bot already running"
    fi
}

# Start services based on argument
case "$1" in
    dashboard)
        start_dashboard
        ;;
    ai)
        start_ai_bot
        ;;
    multi)
        start_multi_bot
        ;;
    all)
        start_dashboard
        sleep 2
        start_ai_bot
        sleep 2
        start_multi_bot
        ;;
    status)
        echo "📊 Service Status:"
        echo "Dashboard: $(pgrep -f server.js > /dev/null && echo 'Running' || echo 'Stopped')"
        echo "AI Bot: $(pgrep -f ai_bot_simple.py > /dev/null && echo 'Running' || echo 'Stopped')"
        echo "Multi Bot: $(pgrep -f multi_symbol_bot.py > /dev/null && echo 'Running' || echo 'Stopped')"
        ;;
    stop)
        echo "🛑 Stopping all services..."
        pkill -f server.js
        pkill -f ai_bot_simple.py
        pkill -f multi_symbol_bot.py
        echo "✅ All services stopped"
        ;;
    *)
        echo "Usage: $0 {dashboard|ai|multi|all|status|stop}"
        echo ""
        echo "Commands:"
        echo "  dashboard - Start dashboard server only"
        echo "  ai        - Start AI bot only"
        echo "  multi     - Start multi-symbol bot only"
        echo "  all       - Start all services"
        echo "  status    - Check service status"
        echo "  stop      - Stop all services"
        ;;
esac

echo ""
echo "🌐 Access your services at:"
echo "   Professional Dashboard: http://localhost:3001/professional"
echo "   Multi-Symbol Dashboard: http://localhost:3001/multi_symbol_dashboard.html"
echo "   API Status: http://localhost:3001/api/status"
echo ""
