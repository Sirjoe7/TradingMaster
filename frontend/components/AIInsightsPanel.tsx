import { Brain, CheckCircle, XCircle, AlertTriangle } from 'lucide-react';

interface AIInsightsPanelProps {
  aiValidation: {
    approved: boolean;
    confidence: number;
    reason: string;
    risk_factors: string[];
    strengths: string[];
    recommendation: string;
    ai_enabled: boolean;
  };
}

export default function AIInsightsPanel({ aiValidation }: AIInsightsPanelProps) {
  const getConfidenceColor = () => {
    if (aiValidation.confidence >= 70) return 'text-green-400';
    if (aiValidation.confidence >= 40) return 'text-yellow-400';
    return 'text-red-400';
  };

  const getRecommendationColor = () => {
    switch (aiValidation.recommendation) {
      case 'APPROVE':
        return 'text-green-400';
      case 'REJECT':
        return 'text-red-400';
      case 'CAUTION':
        return 'text-yellow-400';
      default:
        return 'text-gray-400';
    }
  };

  const getRecommendationIcon = () => {
    switch (aiValidation.recommendation) {
      case 'APPROVE':
        return <CheckCircle className="w-4 h-4 text-green-400" />;
      case 'REJECT':
        return <XCircle className="w-4 h-4 text-red-400" />;
      case 'CAUTION':
        return <AlertTriangle className="w-4 h-4 text-yellow-400" />;
      default:
        return <Brain className="w-4 h-4 text-gray-400" />;
    }
  };

  return (
    <div className="card">
      <div className="card-header">
        <div className="flex items-center space-x-2">
          <Brain className="w-5 h-5 text-purple-400" />
          <h3 className="text-lg font-semibold">AI Insights</h3>
        </div>
      </div>

      <div className="space-y-4">
        {/* AI Status */}
        <div className="flex items-center justify-between">
          <span className="text-sm text-gray-400">AI Status</span>
          <span className={`badge ${
            aiValidation.ai_enabled ? 'badge-success' : 'badge-neutral'
          }`}>
            {aiValidation.ai_enabled ? 'Enabled' : 'Disabled'}
          </span>
        </div>

        {/* Recommendation */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-gray-300">Recommendation</span>
            <div className="flex items-center space-x-2">
              {getRecommendationIcon()}
              <span className={`text-sm font-medium ${getRecommendationColor()}`}>
                {aiValidation.recommendation}
              </span>
            </div>
          </div>
        </div>

        {/* Confidence Score */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-gray-300">Confidence</span>
            <span className={`text-lg font-bold ${getConfidenceColor()}`}>
              {aiValidation.confidence}%
            </span>
          </div>
          <div className="w-full bg-slate-700 rounded-full h-2">
            <div 
              className={`h-2 rounded-full transition-all duration-300 ${
                aiValidation.confidence >= 70 ? 'bg-green-500' :
                aiValidation.confidence >= 40 ? 'bg-yellow-500' : 'bg-red-500'
              }`}
              style={{ width: `${aiValidation.confidence}%` }}
            ></div>
          </div>
        </div>

        {/* AI Reasoning */}
        <div>
          <h4 className="text-sm font-medium text-gray-300 mb-2">AI Reasoning</h4>
          <p className="text-xs text-gray-400 leading-relaxed">
            {aiValidation.reason}
          </p>
        </div>

        {/* Strengths */}
        {aiValidation.strengths.length > 0 && (
          <div>
            <h4 className="text-sm font-medium text-green-400 mb-2">Strengths</h4>
            <ul className="space-y-1">
              {aiValidation.strengths.map((strength, index) => (
                <li key={index} className="text-xs text-gray-300 flex items-start space-x-2">
                  <CheckCircle className="w-3 h-3 text-green-400 mt-0.5 flex-shrink-0" />
                  <span>{strength}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Risk Factors */}
        {aiValidation.risk_factors.length > 0 && (
          <div>
            <h4 className="text-sm font-medium text-red-400 mb-2">Risk Factors</h4>
            <ul className="space-y-1">
              {aiValidation.risk_factors.map((risk, index) => (
                <li key={index} className="text-xs text-gray-300 flex items-start space-x-2">
                  <AlertTriangle className="w-3 h-3 text-yellow-400 mt-0.5 flex-shrink-0" />
                  <span>{risk}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Approval Status */}
        <div className={`p-3 rounded-lg border ${
          aiValidation.approved 
            ? 'bg-green-900/20 border-green-700' 
            : 'bg-red-900/20 border-red-700'
        }`}>
          <div className="flex items-center space-x-2">
            {aiValidation.approved ? (
              <CheckCircle className="w-4 h-4 text-green-400" />
            ) : (
              <XCircle className="w-4 h-4 text-red-400" />
            )}
            <span className={`text-sm font-medium ${
              aiValidation.approved ? 'text-green-400' : 'text-red-400'
            }`}>
              {aiValidation.approved ? 'Trade Approved' : 'Trade Rejected'}
            </span>
          </div>
        </div>

        {/* Disclaimer */}
        <div className="text-xs text-gray-500 text-center border-t border-slate-700 pt-3">
          AI analysis provides additional insights but should not replace human judgment.
        </div>
      </div>
    </div>
  );
}
