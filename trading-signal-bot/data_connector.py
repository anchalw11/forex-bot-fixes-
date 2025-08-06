import yfinance as yf
import pandas as pd
import sys
import json

def get_historical_data(symbol, timeframe):
    """
    Fetches historical market data from Yahoo Finance.
    """
    # yfinance uses specific formats for tickers. This function attempts to format the symbol correctly.
    symbol_map = {
        # Forex
        'EUR/USD': 'EURUSD=X', 'GBP/USD': 'GBPUSD=X', 'USD/JPY': 'JPY=X', 'USD/CHF': 'CHF=X',
        'AUD/USD': 'AUDUSD=X', 'USD/CAD': 'CAD=X', 'NZD/USD': 'NZDUSD=X',
        'EUR/JPY': 'EURJPY=X', 'GBP/JPY': 'GBPJPY=X', 'EUR/GBP': 'EURGBP=X',
        'AUD/JPY': 'AUDJPY=X', 'CAD/JPY': 'CADJPY=X', 'CHF/JPY': 'CHFJPY=X',
        'EUR/AUD': 'EURAUD=X', 'EUR/CHF': 'EURCHF=X', 'EUR/CAD': 'EURCAD=X',
        'GBP/AUD': 'GBPAUD=X', 'GBP/CAD': 'GBPCAD=X', 'GBP/CHF': 'GBPCHF=X',
        'AUD/CAD': 'AUDCAD=X', 'AUD/CHF': 'AUDCHF=X', 'AUD/NZD': 'AUDNZD=X',
        'CAD/CHF': 'CADCHF=X', 'NZD/CAD': 'NZDCAD=X', 'NZD/CHF': 'NZDCHF=X',
        'NZD/JPY': 'NZDJPY=X',

        # Commodities
        'XAU/USD': 'GC=F',  # Gold
        'XAG/USD': 'SI=F',  # Silver
        'USOIL': 'CL=F',    # Crude Oil

        # Indices
        'US30': '^DJI',     # Dow Jones
        'SPX500': '^GSPC',  # S&P 500
        'NAS100': '^IXIC',  # NASDAQ
    }
    
    formatted_symbol = symbol_map.get(symbol, symbol) # Default to symbol if not in map

    # Fallback for any other forex pairs
    if '/' in symbol and not symbol in symbol_map:
        formatted_symbol = f"{symbol.replace('/', '')}=X"
    # Handle crypto symbols
    elif symbol.endswith('USDT'):
        formatted_symbol = f"{symbol[:-4]}-USD"

    # Map our timeframe to yfinance format
    # yfinance has limited standard intervals
    timeframe_map = {
        '5m': '5m',
        '15m': '15m',
        '30m': '30m',
        '1h': '60m', # yfinance uses '60m' for 1 hour
        '1d': '1d',
    }
    yf_timeframe = timeframe_map.get(timeframe)
    if not yf_timeframe:
        return {"error": f"Unsupported timeframe for yfinance: {timeframe}. Supported: 5m, 15m, 30m, 1h, 1d"}

    # Define the period based on the timeframe to get enough data
    period = "7d" if yf_timeframe in ['5m', '15m', '30m', '60m'] else "1y"

    try:
        # Verify the ticker exists before downloading
        ticker_info = yf.Ticker(formatted_symbol)
        if not ticker_info.info:
            return {"error": f"Invalid ticker symbol for yfinance: {formatted_symbol}"}

        # Download the data
        data = yf.download(tickers=formatted_symbol, period=period, interval=yf_timeframe, progress=False)
        
        if data.empty:
            return {"error": f"No data returned for symbol {formatted_symbol}. It might be an invalid ticker for Yahoo Finance, or no data for the requested period/interval."}

        # Reset index to make the date/time information a column
        data.reset_index(inplace=True)
        
        # Rename columns to match what the SmartMoneyAnalyzer expects
        if 'Datetime' in data.columns:
            data.rename(columns={'Datetime': 'date'}, inplace=True)
        elif 'Date' in data.columns:
            data.rename(columns={'Date': 'date'}, inplace=True)
        else:
            # Fallback for when the date column has a different name
            date_col_name = data.columns[0]
            data.rename(columns={date_col_name: 'date'}, inplace=True)

        # Dynamically create the rename mapping for OHLCV columns
        rename_map = {}
        for col in data.columns:
            col_lower = col.lower()
            if col_lower.startswith('open'):
                rename_map[col] = 'open'
            elif col_lower.startswith('high'):
                rename_map[col] = 'high'
            elif col_lower.startswith('low'):
                rename_map[col] = 'low'
            elif col_lower.startswith('close'):
                rename_map[col] = 'close'
            elif col_lower.startswith('volume'):
                rename_map[col] = 'volume'
        
        data.rename(columns=rename_map, inplace=True)

        # Convert DataFrame to JSON
        result = data[['date', 'open', 'high', 'low', 'close', 'volume']].to_dict('records')
        
        # Convert datetime objects to ISO 8601 string format
        for record in result:
            # Ensure the 'date' key exists before trying to convert it
            if 'date' in record and record['date'] is not None:
                record['date'] = pd.to_datetime(record['date']).isoformat()
            
        return result

    except Exception as e:
        # Be more descriptive about the error
        import traceback
        return {"error": f"An error occurred while processing data for {formatted_symbol}: {str(e)}", "trace": traceback.format_exc()}


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(json.dumps({"error": "Invalid arguments. Usage: python data_connector.py <symbol> <timeframe>"}))
        sys.exit(1)

    symbol_arg = sys.argv[1]
    timeframe_arg = sys.argv[2]

    data = get_historical_data(symbol_arg, timeframe_arg)
    
    print(json.dumps(data))
