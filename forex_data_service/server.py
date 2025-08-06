from flask import Flask, jsonify, request
from flask_cors import CORS
import yfinance as yf

app = Flask(__name__)
CORS(app)

@app.route('/api/forex-data')
def get_forex_data():
    pair = request.args.get('pair', 'EURUSD=X')
    try:
        ticker = yf.Ticker(pair)
        data = ticker.history(period='1d', interval='1m')
        if data.empty:
            return jsonify({'error': 'No data found for the given pair.'}), 404
        
        latest_data = data.iloc[-1].to_dict()
        # Convert timestamps to string
        for key, value in latest_data.items():
            if hasattr(value, 'strftime'):
                latest_data[key] = value.strftime('%Y-%m-%d %H:%M:%S')

        return jsonify(latest_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(port=5001, debug=True)
