import React, { createContext, useContext, useState, ReactNode } from 'react';

interface PropFirm {
  name: string;
  logo?: string;
  description?: string;
  dailyLossLimit: string;
  maximumLoss: string;
  profitTargets: string;
  minTradingDays: string;
  overnightPositions: string;
  newsTrading: string;
  consistencyRule?: boolean;
  consistencyPercentage?: number;
  rules?: {
    dailyLoss: number;
    maxDrawdown: number;
    profitTarget: number;
    minTradingDays: number;
    maxPositionSize: number;
    scalingTarget: number;
    challengeTypes: string[];
    accountSizes: number[];
    overnightPositions?: boolean;
    newsTrading?: boolean;
    weekendHolding?: boolean;
    consistencyRule?: boolean;
  };
  popular?: boolean;
}

interface PropFirmAccount {
  id: string;
  propFirm: string;
  accountSize: number;
  currentBalance: number;
  phase: 'Challenge' | 'Verification' | 'Funded';
  profitTarget: number;
  currentProfit: number;
  dailyLoss: number;
  maxDrawdown: number;
  currentDrawdown: number;
  tradingDays: number;
  minTradingDays: number;
  status: 'active' | 'passed' | 'failed' | 'pending';
  lastUpdate: Date;
}

interface AccountConfig {
  size: number;
  challengeType: string;
}

interface RiskConfig {
  riskPercentage: number;
  riskRewardRatio: number;
  tradingExperience?: string;
  dailyTradingTime?: string;
  maxConsecutiveLosses?: number;
  preferredSession?: string;
  tradesPerDay?: string;
  winRate?: number;
}

interface TradingPlan {
  trades: Array<{
    id: number;
    risk: number;
    reward: number;
    outcome: string;
    expectedReturn: number;
    lotSize: number;
    description: string;
    timeframe: string;
    pairs: string[];
    stopLoss: number;
    takeProfit: number;
  }>;
  timeline: {
    estimatedDays: number;
    tradesNeeded: number;
    avgTradesPerDay: number;
    total: number;
  };
  targets: {
    totalTarget: number;
    expectedProfit: number;
    winningTrades: number;
    losingTrades: number;
    finalWinRate: number;
  };
}

interface TradingPlanContextType {
  propFirm: PropFirm | null;
  accountConfig: AccountConfig | null;
  riskConfig: RiskConfig | null;
  tradingPlan: TradingPlan | null;
  accounts: PropFirmAccount[];
  updatePropFirm: (firm: PropFirm) => void;
  updateAccountConfig: (config: AccountConfig) => void;
  updateRiskConfig: (config: RiskConfig) => void;
  updateTradingPlan: (plan: TradingPlan) => void;
  addAccount: (account: PropFirmAccount) => void;
  resetPlan: () => void;
}

const TradingPlanContext = createContext<TradingPlanContextType | undefined>(undefined);

export const TradingPlanProvider = ({ children }: { children: ReactNode }) => {
  const [propFirm, setPropFirm] = useState<PropFirm | null>(() => {
    const saved = localStorage.getItem('propFirm');
    return saved ? JSON.parse(saved) : null;
  });
  const [accountConfig, setAccountConfig] = useState<AccountConfig | null>(() => {
    const saved = localStorage.getItem('accountConfig');
    return saved ? JSON.parse(saved) : null;
  });
  const [riskConfig, setRiskConfig] = useState<RiskConfig | null>(() => {
    const saved = localStorage.getItem('riskConfig');
    return saved ? JSON.parse(saved) : null;
  });
  const [tradingPlan, setTradingPlan] = useState<TradingPlan | null>(null);
  const [accounts, setAccounts] = useState<PropFirmAccount[]>([]);

  const addAccount = (account: PropFirmAccount) => {
    setAccounts(prev => [...prev, account]);
  };

  const updatePropFirm = (firm: PropFirm) => {
    setPropFirm(firm);
    localStorage.setItem('propFirm', JSON.stringify(firm));
  };

  const updateAccountConfig = (config: AccountConfig) => {
    setAccountConfig(config);
    localStorage.setItem('accountConfig', JSON.stringify(config));
  };

  const updateRiskConfig = (config: RiskConfig) => {
    setRiskConfig(config);
    localStorage.setItem('riskConfig', JSON.stringify(config));
  };

  const updateTradingPlan = (plan: TradingPlan) => {
    setTradingPlan(plan);
  };

  const resetPlan = () => {
    setPropFirm(null);
    setAccountConfig(null);
    setRiskConfig(null);
    setTradingPlan(null);
    localStorage.removeItem('propFirm');
    localStorage.removeItem('accountConfig');
    localStorage.removeItem('riskConfig');
  };

  return (
    <TradingPlanContext.Provider value={{
      propFirm,
      accountConfig,
      riskConfig,
      tradingPlan,
      updatePropFirm,
      updateAccountConfig,
      updateRiskConfig,
      updateTradingPlan,
      accounts,
      addAccount,
      resetPlan
    }}>
      {children}
    </TradingPlanContext.Provider>
  );
};

export const useTradingPlan = () => {
  const context = useContext(TradingPlanContext);
  if (context === undefined) {
    throw new Error('useTradingPlan must be used within a TradingPlanProvider');
  }
  return context;
};
