import React, { useEffect } from 'react';
import { useTradingPlan } from '../contexts/TradingPlanContext';
import { useUser } from '../contexts/UserContext';
import { useNavigate } from 'react-router-dom';
import { AlertTriangle, TrendingUp, Target, DollarSign } from 'lucide-react';

const RiskManagement = () => {
  const navigate = useNavigate();
  const { propFirm, accountConfig, riskConfig } = useTradingPlan();
  const { user } = useUser();
  const [initialBalance, setInitialBalance] = React.useState<number>(0);

  useEffect(() => {
    console.log('RiskManagement mounted');
    console.log('propFirm:', propFirm);
    console.log('accountConfig:', accountConfig);
    console.log('riskConfig:', riskConfig);
    if (!propFirm || !accountConfig || !riskConfig) {
      console.log('Redirecting to /setup/prop-firm');
      navigate('/setup/prop-firm');
      return;
    }

    const savedAnswers = localStorage.getItem('questionnaireAnswers');
    if (savedAnswers) {
      const answers = JSON.parse(savedAnswers);
      if (answers.hasAccount === 'yes' && answers.accountEquity) {
        setInitialBalance(parseFloat(answers.accountEquity));
      } else {
        setInitialBalance(accountConfig.size);
      }
    } else {
      setInitialBalance(accountConfig.size);
    }
  }, [propFirm, accountConfig, riskConfig, navigate]);

  if (!propFirm || !accountConfig || !riskConfig) {
    return null;
  }

  const accountSize = initialBalance;

  const getRiskTolerance = (riskPercentage: number): 'conservative' | 'moderate' | 'aggressive' => {
    if (riskPercentage <= 0.5) return 'conservative';
    if (riskPercentage <= 1) return 'moderate';
    return 'aggressive';
  };

  const riskTolerance = getRiskTolerance(riskConfig.riskPercentage);


  const rules = {
    dailyLoss: propFirm.rules?.dailyLoss ?? 5, // Default to 5%
    maxDrawdown: propFirm.rules?.maxDrawdown ?? 10, // Default to 10%
    profitTarget: propFirm.rules?.profitTarget ?? 10, // Default to 10%
  };

  const riskParams = {
    conservative: { baseRisk: 0.5, maxRisk: 1.0, targetMultiplier: 2 },
    moderate: { baseRisk: 1.0, maxRisk: 1.5, targetMultiplier: 2.5 },
    aggressive: { baseRisk: 1.5, maxRisk: 2.0, targetMultiplier: 3 }
  };

  const params = riskParams[riskTolerance];

  const generateDynamicPlan = () => {
    const profitTargetValue = (accountSize * rules.profitTarget) / 100;
    let currentBalance = accountSize;
    let riskPercentage = riskConfig.riskPercentage;
    const riskRewardRatio = riskConfig.riskRewardRatio;
    const maxConsecutiveLosses = riskConfig.maxConsecutiveLosses || 3;
    let consecutiveLosses = 0;
    const trades = [];
    let days = 0;
    const tradesPerDay = parseFloat(riskConfig.tradesPerDay || '1') || 1;

    while (currentBalance < accountSize + profitTargetValue) {
      days++;
      for (let i = 0; i < tradesPerDay; i++) {
        const riskAmount = (currentBalance * riskPercentage) / 100;
        const lotSize = riskAmount / 1000; // Simplified lot size calculation

        // Simulate trade
        const isWin = Math.random() < 0.6; // 60% win rate

        if (isWin) {
          const profit = riskAmount * riskRewardRatio;
          currentBalance += profit;
          consecutiveLosses = 0;
          // Increase risk slightly after a win
          riskPercentage = Math.min(params.maxRisk, riskPercentage + 0.1);
          trades.push({
            day: days,
            tradeNumber: trades.length + 1,
            action: 'Trade',
            details: `Trade-${trades.length + 1} with ${riskPercentage.toFixed(2)}% risk.`,
            lotSize: lotSize.toFixed(2),
            outcome: 'TP',
            balance: currentBalance.toFixed(2),
          });
        } else {
          currentBalance -= riskAmount;
          consecutiveLosses++;
          // Decrease risk after consecutive losses
          if (consecutiveLosses >= maxConsecutiveLosses) {
            riskPercentage = Math.max(0.25, riskPercentage * 0.8);
            consecutiveLosses = 0;
          }
          trades.push({
            day: days,
            tradeNumber: trades.length + 1,
            action: 'Trade',
            details: `Trade-${trades.length + 1} with ${riskPercentage.toFixed(2)}% risk.`,
            lotSize: lotSize.toFixed(2),
            outcome: 'SL',
            balance: currentBalance.toFixed(2),
          });
        }

        if (currentBalance >= accountSize + profitTargetValue) {
          break;
        }
      }
    }
    return { trades, duration: days };
  };

  const calculatePotentialProfit = (duration: number) => {
    let currentBalance = accountSize;
    let riskPercentage = riskConfig.riskPercentage;
    const riskRewardRatio = riskConfig.riskRewardRatio;
    const maxConsecutiveLosses = riskConfig.maxConsecutiveLosses || 3;
    let consecutiveLosses = 0;
    const tradesPerDay = 1;
    const winRate = riskConfig.winRate || 60; // Default to 60% if not provided

    for (let day = 1; day <= duration; day++) {
      for (let i = 0; i < tradesPerDay; i++) {
        const riskAmount = (currentBalance * riskPercentage) / 100;

        // Simulate trade
        const isWin = Math.random() < winRate / 100;

        if (isWin) {
          const profit = riskAmount * riskRewardRatio;
          currentBalance += profit;
          consecutiveLosses = 0;
          // Increase risk slightly after a win
          riskPercentage = Math.min(params.maxRisk, riskPercentage + 0.1);
        } else {
          currentBalance -= riskAmount;
          consecutiveLosses++;
          // Decrease risk after consecutive losses
          if (consecutiveLosses >= maxConsecutiveLosses) {
            riskPercentage = Math.max(0.25, riskPercentage * 0.8);
            consecutiveLosses = 0;
          }
        }
      }
    }
    return currentBalance - accountSize;
  };

  const { trades, duration } = generateDynamicPlan();
  const potentialProfit30 = calculatePotentialProfit(30);
  const potentialProfit45 = calculatePotentialProfit(45);
  const potentialProfit60 = calculatePotentialProfit(60);

  useEffect(() => {
    const saveRiskPlan = async () => {
      if (user) {
        try {
          await fetch('/api/risk-plan', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({
              user_id: user.id,
              potential_profit_30_days: potentialProfit30,
              potential_profit_45_days: potentialProfit45,
              potential_profit_60_days: potentialProfit60,
              has_60_day_guarantee: true,
            }),
          });
        } catch (error) {
          console.error('Failed to save risk plan:', error);
        }
      }
    };
    saveRiskPlan();
  }, [user, potentialProfit30, potentialProfit45, potentialProfit60]);

  return (
    <div className="space-y-6">
      <div className="bg-gray-800 rounded-xl border border-gray-700 p-6">
        <h3 className="text-lg font-semibold text-white mb-4">Dynamic Risk Management Plan</h3>
        <p className="text-gray-400 mb-4">
          This plan is dynamically generated based on your inputs and the prop firm's rules. It adapts to your performance.
        </p>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
          <div className="bg-gray-700 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <Target className="w-4 h-4 text-blue-400" />
              <span className="text-white font-medium">Profit Target</span>
            </div>
            <p className="text-sm text-gray-400">{rules.profitTarget}%</p>
          </div>
          <div className="bg-gray-700 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <AlertTriangle className="w-4 h-4 text-yellow-400" />
              <span className="text-white font-medium">Risk Per Trade</span>
            </div>
            <p className="text-sm text-gray-400">{riskConfig.riskPercentage}% (initial)</p>
          </div>
          <div className="bg-gray-700 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <TrendingUp className="w-4 h-4 text-green-400" />
              <span className="text-white font-medium">Estimated Duration</span>
            </div>
            <p className="text-sm text-gray-400">{duration} days</p>
          </div>
          <div className="bg-gray-700 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <DollarSign className="w-4 h-4 text-green-400" />
              <span className="text-white font-medium">30-Day Potential</span>
            </div>
            <p className="text-sm text-gray-400">${potentialProfit30.toFixed(2)}</p>
          </div>
          <div className="bg-gray-700 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <DollarSign className="w-4 h-4 text-green-400" />
              <span className="text-white font-medium">45-Day Potential</span>
            </div>
            <p className="text-sm text-gray-400">${potentialProfit45.toFixed(2)}</p>
          </div>
          <div className="bg-gray-700 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <DollarSign className="w-4 h-4 text-green-400" />
              <span className="text-white font-medium">60-Day Potential</span>
            </div>
            <p className="text-sm text-gray-400">${potentialProfit60.toFixed(2)}</p>
          </div>
        </div>
        <div className="bg-green-600/20 border border-green-600 rounded-lg p-4 mb-4">
          <h4 className="text-green-400 font-semibold mb-2">Our Guarantee</h4>
          <p className="text-gray-300 text-sm">
            We are committed to your success. Even if your plan is for a shorter period, we will support you for up to 60 days to ensure you pass your prop firm challenge.
          </p>
        </div>
        <div className="bg-blue-600/20 border border-blue-600 rounded-lg p-4 mb-4">
          <h4 className="text-blue-400 font-semibold mb-2">Adaptive Risk Protocol</h4>
          <p className="text-gray-300 text-sm">
            Your risk per trade will adjust based on your performance. After {riskConfig.maxConsecutiveLosses || 3} consecutive losses, risk is reduced. After a win, risk is slightly increased.
          </p>
        </div>
        <div className="space-y-2">
          {trades.slice(0, 10).map((trade, index) => (
            <div key={index} className="bg-gray-700 rounded-lg p-3">
              <div className="grid grid-cols-5 gap-4 items-center text-sm">
                <div className="font-semibold text-white">Day {trade.day}</div>
                <div className="text-gray-300">{trade.details}</div>
                <div className="text-gray-300">Lot Size: {trade.lotSize}</div>
                <div className={`font-semibold ${trade.outcome === 'TP' ? 'text-green-400' : 'text-red-400'}`}>
                  {trade.outcome}
                </div>
                <div className="text-white">Balance: ${trade.balance}</div>
              </div>
            </div>
          ))}
           {trades.length > 10 && (
              <div className="text-center text-gray-400 text-sm pt-2">
                ... and {trades.length - 10} more trades to reach the target.
              </div>
            )}
        </div>
      </div>
    </div>
  );
};

export default RiskManagement;
