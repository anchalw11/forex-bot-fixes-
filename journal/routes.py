from flask import Blueprint, request, jsonify
from .models import db, Trade, User, RiskPlan
from datetime import datetime
from .auth_middleware import session_required

trades_bp = Blueprint('trades', __name__)
risk_plan_bp = Blueprint('risk_plan', __name__)

@trades_bp.route('/trades', methods=['POST'])
@session_required
def add_trade():
    data = request.get_json()

    if not data or not all(k in data for k in ['pair', 'type', 'entry', 'stopLoss', 'takeProfit']):
        return jsonify({'error': 'Missing required trade data'}), 400

    user_id = data.get('user_id', 1)
    user = User.query.get(user_id)
    if not user:
        user = User(id=user_id, username=f'user{user_id}', email=f'user{user_id}@example.com')
        db.session.add(user)

    new_trade = Trade(
        signal_id=data['id'],
        date=datetime.utcnow().date(),
        asset=data['pair'],
        direction=data['type'].lower(),
        entry_price=float(data['entry']),
        sl=float(data['stopLoss']),
        tp=float(data['takeProfit'][0]),
        outcome='pending',
        lot_size=0,
        exit_price=0,
        user_id=user.id
    )
    
    db.session.add(new_trade)
    db.session.commit()
    
    return jsonify({'message': 'Trade added successfully', 'trade_id': new_trade.id}), 201

@trades_bp.route('/trades', methods=['GET'])
@session_required
def get_trades():
    trades = Trade.query.order_by(Trade.date.desc()).all()
    return jsonify([{
        'id': trade.id,
        'signal_id': trade.signal_id,
        'date': trade.date.isoformat(),
        'asset': trade.asset,
        'direction': trade.direction,
        'entry_price': trade.entry_price,
        'sl': trade.sl,
        'tp': trade.tp,
        'outcome': trade.outcome,
        'pips': 0, # Placeholder
        'profit': 0, # Placeholder
        'rsr': 0 # Placeholder
    } for trade in trades])

@trades_bp.route('/trades/<int:signal_id>', methods=['DELETE'])
@session_required
def delete_trade(signal_id):
    trade_to_delete = Trade.query.filter_by(signal_id=signal_id).first()
    
    if not trade_to_delete:
        return jsonify({'error': 'Trade not found'}), 404
        
    db.session.delete(trade_to_delete)
    db.session.commit()
    
    return jsonify({'message': 'Trade deleted successfully'}), 200

@risk_plan_bp.route('/risk-plan', methods=['POST'])
@session_required
def create_or_update_risk_plan():
    data = request.get_json()
    if not data or 'user_id' not in data:
        return jsonify({'error': 'User ID is required'}), 400

    user_id = data['user_id']
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    risk_plan = RiskPlan.query.filter_by(user_id=user_id).first()
    if not risk_plan:
        risk_plan = RiskPlan(user_id=user_id)
        db.session.add(risk_plan)

    risk_plan.potential_profit_30_days = data.get('potential_profit_30_days')
    risk_plan.potential_profit_45_days = data.get('potential_profit_45_days')
    risk_plan.potential_profit_60_days = data.get('potential_profit_60_days')
    risk_plan.has_60_day_guarantee = data.get('has_60_day_guarantee', True)

    db.session.commit()
    return jsonify({'message': 'Risk plan saved successfully'}), 200

@risk_plan_bp.route('/risk-plan/<int:user_id>', methods=['GET'])
@session_required
def get_risk_plan(user_id):
    risk_plan = RiskPlan.query.filter_by(user_id=user_id).first()
    if not risk_plan:
        return jsonify({'error': 'Risk plan not found for this user'}), 404

    return jsonify({
        'user_id': risk_plan.user_id,
        'potential_profit_30_days': risk_plan.potential_profit_30_days,
        'potential_profit_45_days': risk_plan.potential_profit_45_days,
        'potential_profit_60_days': risk_plan.potential_profit_60_days,
        'has_60_day_guarantee': risk_plan.has_60_day_guarantee
    })
