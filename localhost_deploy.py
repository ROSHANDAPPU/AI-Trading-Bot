#!/usr/bin/env python3
"""
🌐 Localhost Services Dashboard & Deployment Manager
Complete overview of all running AI trading services
"""

import requests
import subprocess
import json
import time
from datetime import datetime

class LocalhostDeploymentManager:
    def __init__(self):
        self.services = {
            "Professional Dashboard": {
                "url": "http://localhost:3001/professional",
                "port": 3001,
                "status": "unknown",
                "description": "Main AI Trading Dashboard"
            },
            "Multi-Symbol Dashboard": {
                "url": "http://localhost:3001/multi_symbol_dashboard.html", 
                "port": 3001,
                "status": "unknown",
                "description": "Multi-Symbol Trading Interface"
            },
            "API Status": {
                "url": "http://localhost:3001/api/status",
                "port": 3001,
                "status": "unknown", 
                "description": "Trading Bot API Endpoint"
            },
            "Raw Dashboard Data": {
                "url": "http://localhost:3001/dashboard_data.json",
                "port": 3001,
                "status": "unknown",
                "description": "Real-time JSON Data Feed"
            }
        }
        
        self.running_processes = []
        
    def check_port_status(self, port):
        """Check if a port is open"""
        try:
            result = subprocess.run(['lsof', '-i', f':{port}'], 
                                  capture_output=True, text=True)
            return len(result.stdout.strip()) > 0
        except:
            return False
    
    def check_service_health(self, service_info):
        """Check if a service is responding"""
        try:
            response = requests.get(service_info["url"], timeout=5)
            if response.status_code == 200:
                return "✅ Online", response.status_code
            else:
                return f"⚠️ HTTP {response.status_code}", response.status_code
        except requests.exceptions.ConnectionError:
            return "❌ Connection Failed", 0
        except requests.exceptions.Timeout:
            return "⏱️ Timeout", 0
        except Exception as e:
            return f"❌ Error: {str(e)[:30]}", 0
    
    def get_running_processes(self):
        """Get all running Python and Node.js processes"""
        try:
            result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
            lines = result.stdout.split('\n')
            
            processes = []
            for line in lines:
                if ('python' in line.lower() or 'node' in line.lower()) and 'grep' not in line:
                    # Extract relevant process info
                    parts = line.split()
                    if len(parts) >= 11:
                        pid = parts[1]
                        cpu = parts[2]
                        mem = parts[3]
                        command = ' '.join(parts[10:])
                        
                        # Filter for our trading bot processes
                        if any(keyword in command.lower() for keyword in ['ai_bot', 'server.js', 'trading', 'binance_bot']):
                            processes.append({
                                'pid': pid,
                                'cpu': cpu,
                                'memory': mem,
                                'command': command[:80] + '...' if len(command) > 80 else command
                            })
            
            return processes
        except:
            return []
    
    def scan_localhost_services(self):
        """Comprehensive localhost service scan"""
        print("🌐 Scanning Localhost Services...")
        print("="*80)
        
        # Check each service
        for service_name, service_info in self.services.items():
            status_text, status_code = self.check_service_health(service_info)
            service_info["status"] = status_text
            service_info["status_code"] = status_code
            
            print(f"{service_name:.<30} {status_text}")
            print(f"   URL: {service_info['url']}")
            print(f"   Description: {service_info['description']}")
            print()
        
        # Check running processes
        print("🔧 Running Trading Bot Processes:")
        print("="*80)
        
        processes = self.get_running_processes()
        if processes:
            for proc in processes:
                print(f"PID {proc['pid']:>6} | CPU: {proc['cpu']:>4}% | Memory: {proc['memory']:>4}% | {proc['command']}")
        else:
            print("No trading bot processes found")
        
        print()
        
    def create_service_launcher(self):
        """Create scripts to start/stop services"""
        
        # Dashboard launcher
        launcher_script = '''#!/bin/bash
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
'''
        
        with open('/Users/hilasmic/binance_bot/services.sh', 'w') as f:
            f.write(launcher_script)
        
        # Make executable
        subprocess.run(['chmod', '+x', '/Users/hilasmic/binance_bot/services.sh'])
        
        print("📝 Service launcher created: ./services.sh")
        print("   Usage: ./services.sh all    # Start everything")
        print("   Usage: ./services.sh status # Check status")
        print("   Usage: ./services.sh stop   # Stop all")
    
    def generate_service_report(self):
        """Generate a comprehensive service report"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "hostname": "localhost",
            "services": {},
            "processes": self.get_running_processes(),
            "summary": {
                "total_services": len(self.services),
                "online_services": 0,
                "offline_services": 0
            }
        }
        
        for service_name, service_info in self.services.items():
            status_text, status_code = self.check_service_health(service_info)
            
            report["services"][service_name] = {
                "url": service_info["url"],
                "status": status_text,
                "status_code": status_code,
                "description": service_info["description"]
            }
            
            if "✅" in status_text:
                report["summary"]["online_services"] += 1
            else:
                report["summary"]["offline_services"] += 1
        
        # Save report
        with open('/Users/hilasmic/binance_bot/localhost_status.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def deploy_all_services(self):
        """Deploy all localhost services"""
        print("🚀 LOCALHOST DEPLOYMENT STARTING...")
        print("="*80)
        
        # Scan current status
        self.scan_localhost_services()
        
        # Create service launcher
        self.create_service_launcher()
        
        # Generate status report
        report = self.generate_service_report()
        
        print("📊 DEPLOYMENT SUMMARY:")
        print("="*80)
        print(f"✅ Online Services: {report['summary']['online_services']}")
        print(f"❌ Offline Services: {report['summary']['offline_services']}")
        print(f"🔧 Running Processes: {len(report['processes'])}")
        print(f"📝 Status Report: localhost_status.json")
        print(f"🛠️ Service Launcher: services.sh")
        
        print("\n🌐 Available Services:")
        print("="*80)
        for service_name, service_data in report["services"].items():
            if "✅" in service_data["status"]:
                print(f"✅ {service_name}")
                print(f"   🔗 {service_data['url']}")
        
        print("\n🎯 Quick Access:")
        print("="*80)
        print("Main Dashboard:     http://localhost:3001/professional")
        print("Multi-Symbol:       http://localhost:3001/multi_symbol_dashboard.html")
        print("API Status:         http://localhost:3001/api/status")
        print("Raw Data:          http://localhost:3001/dashboard_data.json")
        
        print("\n🛠️ Service Management:")
        print("="*80)
        print("Start all:         ./services.sh all")
        print("Check status:      ./services.sh status") 
        print("Stop all:          ./services.sh stop")

def main():
    manager = LocalhostDeploymentManager()
    manager.deploy_all_services()

if __name__ == "__main__":
    main()
