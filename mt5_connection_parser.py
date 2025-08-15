#!/usr/bin/env python3
"""
MT5 Connection String Decoder and Integration
"""

import base64
import urllib.parse
from urllib.parse import urlparse, parse_qs

def decode_mt5_connection_string(connection_string):
    """Decode MT5 connection string and extract credentials"""
    try:
        # Parse the URL
        parsed = urlparse(connection_string)
        
        # Extract query parameters
        params = parse_qs(parsed.query)
        
        print("🔍 **MT5 Connection String Analysis:**")
        print(f"Scheme: {parsed.scheme}")
        print(f"Path: {parsed.path}")
        
        # Extract credentials
        if 'credentials' in params:
            encoded_creds = params['credentials'][0]
            print(f"Encoded Credentials: {encoded_creds[:20]}...")
            
            try:
                # Try to decode base64
                decoded_bytes = base64.b64decode(encoded_creds + '==')  # Add padding if needed
                decoded_str = decoded_bytes.decode('utf-8', errors='ignore')
                print(f"Decoded (partial): {decoded_str[:50]}...")
            except Exception as e:
                print(f"Credential decoding note: {e}")
        
        # Extract symbols
        if 'symbols' in params:
            symbols = params['symbols'][0].split(',')
            print(f"Trading Symbols: {symbols}")
            return symbols
        
        return None
        
    except Exception as e:
        print(f"Error parsing connection string: {e}")
        return None

def main():
    # The connection string you provided
    connection_string = "metatrader5://account?credentials=GTt62sUOs84r1tcc2fUi0SNRllpPZ7iP/jxinS5djU+R2vptDZojRN99&symbols=GBPJPY,EURUSD"
    
    print("🔧 **MT5 CONNECTION SETUP**\n")
    
    symbols = decode_mt5_connection_string(connection_string)
    
    print(f"\n📊 **Trading Setup Recommendations:**")
    
    if symbols:
        print(f"✅ Detected trading symbols: {', '.join(symbols)}")
        print(f"📈 Primary pairs: {symbols}")
        
        # Generate configuration update
        print(f"\n🔧 **Configuration Updates Needed:**")
        print(f"1. Update TRADING_CONFIG['symbols'] = {symbols}")
        print(f"2. Update your MT5 account credentials in config_mt5.py")
        print(f"3. Test connection with these specific symbols")
        
        # Check if our current symbols match
        current_symbols = ["BTCUSD", "EURUSD", "XAUUSD"]
        new_symbols = symbols
        
        if 'EURUSD' in new_symbols:
            print(f"✅ EURUSD already configured")
        if 'GBPJPY' in new_symbols:
            print(f"🆕 GBPJPY - new symbol to add")
            
    else:
        print("⚠️ Could not extract symbols from connection string")
    
    print(f"\n🚀 **Next Steps:**")
    print(f"1. I'll update your config with the new symbols")
    print(f"2. Configure your actual MT5 account credentials")
    print(f"3. Test the connection with your broker")
    print(f"4. Update trade tracking to use these symbols")

if __name__ == "__main__":
    main()
