from flask import Flask, jsonify, request
from flask_cors import CORS
import yfinance as yf
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta
import threading
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Global variables for caching and real-time data
price_cache = {}
cache_timestamps = {}
CACHE_DURATION = 30  # seconds

# Smart Money Concepts Analysis Engine
class SmartMoneyAnalyzer:
    def __init__(self):
        self.swing_highs = {}
        self.swing_lows = {}
        self.trend_bias = {}
        self.order_blocks = {}
        self.fair_value_gaps = {}
        
    def detect_swing_points(self, data, lookback=10):
        """Detect swing highs and lows"""
        if len(data) < lookback * 2 + 1:
            return {'highs': [], 'lows': []}
            
        highs = []
        lows = []
        
        for i in range(lookback, len(data) - lookback):
            # Check for swing high
            is_swing_high = True
            for j in range(i - lookback, i + lookback + 1):
                if j != i and data.iloc[j]['High'] >= data.iloc[i]['High']:
                    is_swing_high = False
                    break
            
            if is_swing_high:
                highs.append({
                    'price': data.iloc[i]['High'],
                    'index': i,
                    'timestamp': data.index[i]
                })
            
            # Check for swing low
            is_swing_low = True
            for j in range(i - lookback, i + lookback + 1):
                if j != i and data.iloc[j]['Low'] <= data.iloc[i]['Low']:
                    is_swing_low = False
                    break
            
            if is_swing_low:
                lows.append({
                    'price': data.iloc[i]['Low'],
                    'index': i,
                    'timestamp': data.index[i]
                })
        
        return {'highs': highs, 'lows': lows}
    
    def detect_break_of_structure(self, symbol, current_price, swing_points):
        """Detect Break of Structure (BOS) or Change of Character (CHoCH)"""
        if symbol not in self.swing_highs:
            self.swing_highs[symbol] = None
            self.swing_lows[symbol] = None
            self.trend_bias[symbol] = 0
        
        signals = []
        
        # Check for bullish BOS/CHoCH
        if swing_points['highs']:
            latest_swing_high = swing_points['highs'][-1]['price']
            if current_price > latest_swing_high:
                if self.trend_bias[symbol] == -1:  # Previous bearish bias
                    signals.append({
                        'type': 'CHoCH',
                        'direction': 'BULLISH',
                        'level': latest_swing_high,
                        'strength': 'STRONG'
                    })
                else:
                    signals.append({
                        'type': 'BOS',
                        'direction': 'BULLISH',
                        'level': latest_swing_high,
                        'strength': 'MODERATE'
                    })
                self.trend_bias[symbol] = 1
                self.swing_highs[symbol] = latest_swing_high
        
        # Check for bearish BOS/CHoCH
        if swing_points['lows']:
            latest_swing_low = swing_points['lows'][-1]['price']
            if current_price < latest_swing_low:
                if self.trend_bias[symbol] == 1:  # Previous bullish bias
                    signals.append({
                        'type': 'CHoCH',
                        'direction': 'BEARISH',
                        'level': latest_swing_low,
                        'strength': 'STRONG'
                    })
                else:
                    signals.append({
                        'type': 'BOS',
                        'direction': 'BEARISH',
                        'level': latest_swing_low,
                        'strength': 'MODERATE'
                    })
                self.trend_bias[symbol] = -1
                self.swing_lows[symbol] = latest_swing_low
        
        return signals
    
    def detect_fair_value_gaps(self, data):
        """Detect Fair Value Gaps (FVG)"""
        if len(data) < 3:
            return []
        
        gaps = []
        
        for i in range(2, len(data)):
            # Bullish FVG: High of bar i-2 < Low of bar i
            if data.iloc[i-2]['High'] < data.iloc[i]['Low']:
                gaps.append({
                    'type': 'BULLISH_FVG',
                    'top': data.iloc[i]['Low'],
                    'bottom': data.iloc[i-2]['High'],
                    'index': i
                })
            
            # Bearish FVG: Low of bar i-2 > High of bar i
            if data.iloc[i-2]['Low'] > data.iloc[i]['High']:
                gaps.append({
                    'type': 'BEARISH_FVG',
                    'top': data.iloc[i-2]['Low'],
                    'bottom': data.iloc[i]['High'],
                    'index': i
                })
        
        return gaps[-5:]  # Return last 5 gaps
    
    def calculate_atr(self, data, period=14):
        """Calculate Average True Range"""
        if len(data) < period + 1:
            return data['Close'].iloc[-1] * 0.001 if len(data) > 0 else 0.001
        
        high = data['High']
        low = data['Low']
        close = data['Close'].shift(1)
        
        tr1 = high - low
        tr2 = abs(high - close)
        tr3 = abs(low - close)
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean().iloc[-1]
        
        return atr if not pd.isna(atr) else data['Close'].iloc[-1] * 0.001
    
    def generate_signal(self, symbol, data):
        """Generate trading signal based on SMC analysis"""
        try:
            if len(data) < 50:
                return None
            
            current_price = data['Close'].iloc[-1]
            swing_points = self.detect_swing_points(data)
            bos_signals = self.detect_break_of_structure(symbol, current_price, swing_points)
            fvg_signals = self.detect_fair_value_gaps(data)
            atr = self.calculate_atr(data)
            
            if not bos_signals:
                return None
            
            # Get the strongest signal
            primary_signal = bos_signals[0]
            direction = primary_signal['direction']
            
            # Calculate entry, stop loss, and take profit
            entry_price = current_price
            
            if direction == 'BULLISH':
                # For bullish signals
                stop_loss = primary_signal['level'] - (atr * 0.5)
                if stop_loss >= entry_price:
                    stop_loss = entry_price - (atr * 1.0)
                
                risk_distance = entry_price - stop_loss
                take_profit_1 = entry_price + (risk_distance * 2.0)
                take_profit_2 = entry_price + (risk_distance * 3.0)
                take_profit_3 = entry_price + (risk_distance * 4.0)
                
                signal_type = 'BUY'
            else:
                # For bearish signals
                stop_loss = primary_signal['level'] + (atr * 0.5)
                if stop_loss <= entry_price:
                    stop_loss = entry_price + (atr * 1.0)
                
                risk_distance = stop_loss - entry_price
                take_profit_1 = entry_price - (risk_distance * 2.0)
                take_profit_2 = entry_price - (risk_distance * 3.0)
                take_profit_3 = entry_price - (risk_distance * 4.0)
                
                signal_type = 'SELL'
            
            # Calculate confidence based on confirmations
            confidence = 60  # Base confidence
            
            # Add confidence for BOS/CHoCH
            if primary_signal['type'] == 'BOS':
                confidence += 20
            elif primary_signal['type'] == 'CHoCH':
                confidence += 25
            
            # Add confidence for FVG alignment
            if fvg_signals:
                for fvg in fvg_signals:
                    if (direction == 'BULLISH' and fvg['type'] == 'BULLISH_FVG') or \
                       (direction == 'BEARISH' and fvg['type'] == 'BEARISH_FVG'):
                        confidence += 10
                        break
            
            # Add confidence for trend strength
            if primary_signal['strength'] == 'STRONG':
                confidence += 10
            
            confidence = min(confidence, 95)  # Cap at 95%
            
            # Generate confirmations list
            confirmations = [f"{primary_signal['type']} - {direction}"]
            if fvg_signals:
                confirmations.extend([f"{fvg['type']}" for fvg in fvg_signals[-2:]])
            
            # Generate analysis text
            analysis = f"{primary_signal['type']} detected at {primary_signal['level']:.5f}. "
            analysis += f"Current price {current_price:.5f} shows {direction.lower()} momentum. "
            analysis += f"ATR: {atr:.5f}. "
            
            if fvg_signals:
                analysis += f"Fair Value Gap confluence detected. "
            
            analysis += f"Recommended {signal_type} position with proper risk management."
            
            return {
                'symbol': symbol,
                'signalType': signal_type,
                'direction': signal_type,
                'entryPrice': round(entry_price, 5),
                'stopLoss': round(stop_loss, 5),
                'takeProfit': round(take_profit_1, 5),
                'targets': {
                    'target1': round(take_profit_1, 5),
                    'target2': round(take_profit_2, 5),
                    'target3': round(take_profit_3, 5)
                },
                'confidence': confidence,
                'confirmations': confirmations,
                'analysis': analysis,
                'timestamp': datetime.now().isoformat(),
                'timeframe': '15m',
                'sessionQuality': self.get_session_quality(),
                'primaryRiskReward': f"1:{round(risk_distance * 2 / risk_distance, 1)}",
                'atr': round(atr, 5),
                'brokenLevel': primary_signal['level']
            }
            
        except Exception as e:
            logger.error(f"Error generating signal for {symbol}: {str(e)}")
            return None
    
    def get_session_quality(self):
        """Determine current trading session quality"""
        current_hour = datetime.utcnow().hour
        
        if 7 <= current_hour <= 16:
            return 'London Session - High'
        elif 12 <= current_hour <= 21:
            return 'New York Session - High'
        elif 12 <= current_hour <= 16:
            return 'London/NY Overlap - Very High'
        else:
            return 'Asian Session - Medium'

# Initialize the analyzer
smc_analyzer = SmartMoneyAnalyzer()

def get_forex_symbol_mapping(pair):
    """Map common forex symbols to yfinance format"""
    symbol_map = {
        'EURUSD': 'EURUSD=X',
        'GBPUSD': 'GBPUSD=X', 
        'USDJPY': 'USDJPY=X',
        'USDCHF': 'USDCHF=X',
        'AUDUSD': 'AUDUSD=X',
        'USDCAD': 'USDCAD=X',
        'NZDUSD': 'NZDUSD=X',
        'EURJPY': 'EURJPY=X',
        'GBPJPY': 'GBPJPY=X',
        'EURGBP': 'EURGBP=X',
        'EURAUD': 'EURAUD=X',
        'GBPAUD': 'GBPAUD=X',
        'AUDCAD': 'AUDCAD=X',
        'CADJPY': 'CADJPY=X',
        'CHFJPY': 'CHFJPY=X',
        'AUDCHF': 'AUDCHF=X',
        'CADCHF': 'CADCHF=X',
        'EURCHF': 'EURCHF=X',
        'GBPCHF': 'GBPCHF=X',
        'NZDCAD': 'NZDCAD=X',
        'NZDJPY': 'NZDJPY=X',
        'AUDNZD': 'AUDNZD=X',
        'XAUUSD': 'GC=F',  # Gold
        'XAGUSD': 'SI=F',  # Silver
        'USOIL': 'CL=F',   # Crude Oil
        'US30': '^DJI',    # Dow Jones
    }
    
    # Handle different input formats
    clean_pair = pair.replace('/', '').replace('-', '').upper()
    
    # Try direct mapping first
    if clean_pair in symbol_map:
        return symbol_map[clean_pair]
    
    # Try with =X suffix for forex pairs
    if len(clean_pair) == 6 and clean_pair not in ['XAUUSD', 'XAGUSD']:
        return f"{clean_pair}=X"
    
    return pair

def fetch_real_time_data(symbol, period='1d', interval='1m'):
    """Fetch real-time data from yfinance with caching"""
    try:
        cache_key = f"{symbol}_{interval}"
        current_time = time.time()
        
        # Check cache first
        if cache_key in price_cache and cache_key in cache_timestamps:
            if current_time - cache_timestamps[cache_key] < CACHE_DURATION:
                logger.info(f"Using cached data for {symbol}")
                return price_cache[cache_key]
        
        # Map symbol to yfinance format
        yf_symbol = get_forex_symbol_mapping(symbol)
        logger.info(f"Fetching data for {symbol} -> {yf_symbol}")
        
        # Create ticker object
        ticker = yf.Ticker(yf_symbol)
        
        # Fetch historical data
        data = ticker.history(period=period, interval=interval, timeout=10)
        
        if data.empty:
            logger.warning(f"No data returned for {yf_symbol}")
            return None
        
        # Get the latest price data
        latest_data = {
            'symbol': symbol,
            'price': float(data['Close'].iloc[-1]),
            'open': float(data['Open'].iloc[-1]),
            'high': float(data['High'].iloc[-1]),
            'low': float(data['Low'].iloc[-1]),
            'close': float(data['Close'].iloc[-1]),
            'volume': int(data['Volume'].iloc[-1]) if 'Volume' in data.columns else 0,
            'timestamp': data.index[-1].isoformat(),
            'change': float(data['Close'].iloc[-1] - data['Close'].iloc[-2]) if len(data) > 1 else 0,
            'change_percent': float(((data['Close'].iloc[-1] - data['Close'].iloc[-2]) / data['Close'].iloc[-2]) * 100) if len(data) > 1 else 0,
            'provider': 'yfinance',
            'status': 'live'
        }
        
        # Cache the data
        price_cache[cache_key] = latest_data
        cache_timestamps[cache_key] = current_time
        
        logger.info(f"Successfully fetched data for {symbol}: {latest_data['price']}")
        return latest_data
        
    except Exception as e:
        logger.error(f"Error fetching data for {symbol}: {str(e)}")
        return None

def analyze_symbol_for_signals(symbol):
    """Analyze symbol using Smart Money Concepts"""
    try:
        # Fetch more historical data for analysis
        yf_symbol = get_forex_symbol_mapping(symbol)
        ticker = yf.Ticker(yf_symbol)
        
        # Get 1-hour data for better analysis
        data = ticker.history(period='5d', interval='1h', timeout=15)
        
        if data.empty or len(data) < 50:
            logger.warning(f"Insufficient data for analysis: {symbol}")
            return None
        
        # Generate signal using SMC analyzer
        signal = smc_analyzer.generate_signal(symbol, data)
        
        if signal:
            logger.info(f"Signal generated for {symbol}: {signal['signalType']} with {signal['confidence']}% confidence")
        
        return signal
        
    except Exception as e:
        logger.error(f"Error analyzing {symbol}: {str(e)}")
        return None

@app.route('/api/forex-data')
def get_forex_data():
    """Get real-time forex data for a specific pair"""
    pair = request.args.get('pair', 'EURUSD')
    
    # Clean the pair format
    clean_pair = pair.replace('=X', '').replace('/', '').upper()
    
    try:
        data = fetch_real_time_data(clean_pair)
        
        if data:
            return jsonify(data)
        else:
            return jsonify({
                'error': f'No data found for {pair}',
                'symbol': clean_pair,
                'status': 'error'
            }), 404
            
    except Exception as e:
        logger.error(f"Error in get_forex_data for {pair}: {str(e)}")
        return jsonify({
            'error': str(e),
            'symbol': clean_pair,
            'status': 'error'
        }), 500

@app.route('/api/analyze-symbol', methods=['POST'])
def analyze_symbol():
    """Analyze symbol and generate trading signals"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        symbol = data.get('symbol')
        timeframe = data.get('timeframe', '15m')
        
        if not symbol:
            return jsonify({'error': 'Symbol is required'}), 400
        
        # Clean symbol format
        clean_symbol = symbol.replace('/', '').replace('-', '').upper()
        
        logger.info(f"Analyzing {clean_symbol} on {timeframe}")
        
        # Generate signal
        signal = analyze_symbol_for_signals(clean_symbol)
        
        if signal:
            return jsonify(signal)
        else:
            return jsonify({
                'symbol': clean_symbol,
                'timeframe': timeframe,
                'direction': 'NEUTRAL',
                'signalType': 'NEUTRAL',
                'analysis': 'No clear trading opportunity detected based on current market structure.',
                'confidence': 45,
                'timestamp': datetime.now().isoformat(),
                'sessionQuality': smc_analyzer.get_session_quality()
            })
            
    except Exception as e:
        logger.error(f"Error in analyze_symbol: {str(e)}")
        return jsonify({
            'error': 'Analysis failed',
            'details': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/multiple-pairs')
def get_multiple_pairs():
    """Get data for multiple forex pairs"""
    pairs = request.args.get('pairs', 'EURUSD,GBPUSD,USDJPY').split(',')
    
    results = {}
    
    for pair in pairs:
        clean_pair = pair.strip().replace('/', '').upper()
        try:
            data = fetch_real_time_data(clean_pair)
            if data:
                results[clean_pair] = data
            else:
                results[clean_pair] = {'error': 'No data available'}
        except Exception as e:
            results[clean_pair] = {'error': str(e)}
    
    return jsonify(results)

@app.route('/api/generate-signals', methods=['POST'])
def generate_signals():
    """Generate signals for multiple symbols"""
    try:
        data = request.get_json()
        symbols = data.get('symbols', ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD'])
        
        signals = []
        
        for symbol in symbols:
            clean_symbol = symbol.replace('/', '').replace('-', '').upper()
            try:
                signal = analyze_symbol_for_signals(clean_symbol)
                if signal and signal.get('signalType') != 'NEUTRAL':
                    signals.append(signal)
                    logger.info(f"Generated signal for {clean_symbol}: {signal['signalType']}")
            except Exception as e:
                logger.error(f"Error generating signal for {clean_symbol}: {str(e)}")
                continue
        
        return jsonify({
            'signals': signals,
            'total_analyzed': len(symbols),
            'signals_generated': len(signals),
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in generate_signals: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'yfinance-forex-data-service',
        'timestamp': datetime.now().isoformat(),
        'cache_size': len(price_cache),
        'version': '2.0.0'
    })

@app.route('/api/clear-cache', methods=['POST'])
def clear_cache():
    """Clear price cache"""
    global price_cache, cache_timestamps
    price_cache.clear()
    cache_timestamps.clear()
    
    return jsonify({
        'message': 'Cache cleared successfully',
        'timestamp': datetime.now().isoformat()
    })

# Background task to keep cache warm
def cache_warmer():
    """Background task to keep popular pairs cached"""
    popular_pairs = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'USDCHF', 'AUDUSD', 'USDCAD']
    
    while True:
        try:
            for pair in popular_pairs:
                fetch_real_time_data(pair)
                time.sleep(2)  # Small delay between requests
            
            time.sleep(60)  # Wait 1 minute before next cycle
            
        except Exception as e:
            logger.error(f"Cache warmer error: {str(e)}")
            time.sleep(30)

if __name__ == '__main__':
    # Start cache warmer in background
    cache_thread = threading.Thread(target=cache_warmer, daemon=True)
    cache_thread.start()
    
    logger.info("🚀 yfinance Forex Data Service starting...")
    logger.info("📊 Smart Money Concepts analyzer initialized")
    logger.info("🔄 Background cache warmer started")
    
    app.run(host='0.0.0.0', port=5001, debug=False, threaded=True)