import React, { useState } from 'react';
import { Shield, AlertTriangle, Target, Clock, DollarSign, TrendingUp, TrendingDown, CheckCircle, XCircle, Info } from 'lucide-react';
import { useUser } from '../contexts/UserContext';
import { useTradingPlan } from '../contexts/TradingPlanContext';

const PropFirmRules: React.FC = () => {
  const { user } = useUser();
  const { propFirm, accountConfig } = useTradingPlan();
  const [selectedCategory, setSelectedCategory] = useState('all');

  if (!propFirm || !accountConfig) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center">
          <h3 className="text-2xl font-bold text-white mb-2">No Trading Plan Found</h3>
          <p className="text-gray-400">Please complete the setup process to see your prop firm rules.</p>
        </div>
      </div>
    );
  }

  const currentPropFirm = propFirm;
  const currentAccountSize = accountConfig.size;

  const ruleCategories = [
    { id: 'all', label: 'All Rules', icon: <Shield className="w-4 h-4" /> },
    { id: 'risk', label: 'Risk Management', icon: <AlertTriangle className="w-4 h-4" /> },
    { id: 'profit', label: 'Profit Targets', icon: <Target className="w-4 h-4" /> },
    { id: 'time', label: 'Time Limits', icon: <Clock className="w-4 h-4" /> },
    { id: 'trading', label: 'Trading Rules', icon: <TrendingUp className="w-4 h-4" /> }
  ];

  const rules = [
    {
      id: 'daily-loss',
      category: 'risk',
      title: 'Daily Loss Limit',
      description: 'Maximum loss allowed in a single trading day',
      value: currentPropFirm.dailyLossLimit,
      status: 'safe',
      icon: <AlertTriangle className="w-5 h-5" />,
      color: 'text-red-400',
      bgColor: 'bg-red-600/20',
      borderColor: 'border-red-600',
    },
    {
      id: 'max-drawdown',
      category: 'risk',
      title: 'Maximum Drawdown',
      description: 'Maximum total loss from the highest equity peak',
      value: currentPropFirm.maximumLoss,
      status: 'safe',
      icon: <TrendingDown className="w-5 h-5" />,
      color: 'text-orange-400',
      bgColor: 'bg-orange-600/20',
      borderColor: 'border-orange-600',
    },
    {
      id: 'profit-target',
      category: 'profit',
      title: 'Profit Target',
      description: 'Required profit to pass the challenge phase',
      value: currentPropFirm.profitTargets,
      status: 'pending',
      icon: <Target className="w-5 h-5" />,
      color: 'text-green-400',
      bgColor: 'bg-green-600/20',
      borderColor: 'border-green-600',
    },
    {
      id: 'min-trading-days',
      category: 'time',
      title: 'Minimum Trading Days',
      description: 'Minimum number of days you must trade',
      value: currentPropFirm.minTradingDays,
      status: 'pending',
      icon: <Clock className="w-5 h-5" />,
      color: 'text-blue-400',
      bgColor: 'bg-blue-600/20',
      borderColor: 'border-blue-600',
    },
    {
      id: 'overnight-positions',
      category: 'trading',
      title: 'Overnight Positions',
      description: 'Holding positions overnight',
      value: currentPropFirm.overnightPositions,
      status: 'info',
      icon: <CheckCircle className="w-5 h-5" />,
      color: 'text-purple-400',
      bgColor: 'bg-purple-600/20',
      borderColor: 'border-purple-600',
    },
    {
      id: 'news-trading',
      category: 'trading',
      title: 'News Trading',
      description: 'Trading during high-impact news events',
      value: currentPropFirm.newsTrading,
      status: 'info',
      icon: <XCircle className="w-5 h-5" />,
      color: 'text-purple-400',
      bgColor: 'bg-purple-600/20',
      borderColor: 'border-purple-600',
    },
  ];

  const filteredRules = selectedCategory === 'all' 
    ? rules 
    : rules.filter(rule => rule.category === selectedCategory);

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'safe':
        return <CheckCircle className="w-4 h-4 text-green-400" />;
      case 'warning':
        return <AlertTriangle className="w-4 h-4 text-yellow-400" />;
      case 'danger':
        return <XCircle className="w-4 h-4 text-red-400" />;
      default:
        return <Info className="w-4 h-4 text-blue-400" />;
    }
  };

  const getCurrentProgress = (ruleId: string) => {
    // This should be calculated from actual trading data
    return { current: 0, percentage: 0 };
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gray-800 rounded-xl border border-gray-700 p-6">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-4">
            <div className="text-4xl">{currentPropFirm.logo}</div>
            <div>
              <h2 className="text-2xl font-bold text-white">{currentPropFirm.name} Rules</h2>
              <p className="text-gray-400">
                Account Size: ${currentAccountSize.toLocaleString()} • 
                Challenge Type: {accountConfig?.challengeType || '2-step'}
              </p>
            </div>
          </div>
          <div className="text-right">
            <div className="text-sm text-gray-400">Compliance Status</div>
            <div className="flex items-center space-x-2">
              <CheckCircle className="w-5 h-5 text-green-400" />
              <span className="text-green-400 font-semibold">All Rules Compliant</span>
            </div>
          </div>
        </div>

        {/* Category Filter */}
        <div className="flex flex-wrap gap-2">
          {ruleCategories.map(category => (
            <button
              key={category.id}
              onClick={() => setSelectedCategory(category.id)}
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors ${
                selectedCategory === category.id
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              {category.icon}
              <span className="text-sm font-medium">{category.label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Rules Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {filteredRules.map(rule => (
          <div key={rule.id} className={`bg-gray-800 rounded-xl border ${rule.borderColor} p-6`}>
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center space-x-3">
                <div className={`p-2 rounded-lg ${rule.bgColor}`}>
                  <div className={rule.color}>
                    {rule.icon}
                  </div>
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-white">{rule.title}</h3>
                  <p className="text-sm text-gray-400">{rule.description}</p>
                </div>
              </div>
              {getStatusIcon(rule.status)}
            </div>
            <div className="mb-4">
              <div className="flex justify-between items-center mb-2">
                <span className="text-2xl font-bold text-white">{rule.value}</span>
              </div>
            </div>
          </div>
        ))}
      </div>


      {/* Risk Management Tips */}
      <div className="bg-blue-600/20 border border-blue-600 rounded-xl p-6">
        <div className="flex items-center space-x-2 text-blue-400 mb-4">
          <Info className="w-5 h-5" />
          <h3 className="text-lg font-semibold">Risk Management Tips</h3>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="space-y-2">
            <h4 className="text-white font-medium">Daily Loss Management</h4>
            <ul className="text-sm text-gray-300 space-y-1">
              <li>• Never risk more than 1-2% per trade</li>
              <li>• Set daily loss limits at 3-4% maximum</li>
              <li>• Stop trading after 2-3 consecutive losses</li>
              <li>• Use proper position sizing always</li>
            </ul>
          </div>
          <div className="space-y-2">
            <h4 className="text-white font-medium">Drawdown Protection</h4>
            <ul className="text-sm text-gray-300 space-y-1">
              <li>• Monitor your highest balance daily</li>
              <li>• Reduce position sizes as you approach limits</li>
              <li>• Use trailing stops to protect profits</li>
              <li>• Never add to losing positions</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PropFirmRules;
