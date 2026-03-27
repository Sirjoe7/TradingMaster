interface StatusCardProps {
  title: string;
  value: string;
  status: 'online' | 'offline' | 'success' | 'warning' | 'info' | 'neutral';
}

export default function StatusCard({ title, value, status }: StatusCardProps) {
  const getStatusColor = () => {
    switch (status) {
      case 'online':
        return 'bg-green-500';
      case 'offline':
        return 'bg-red-500';
      case 'success':
        return 'bg-green-500';
      case 'warning':
        return 'bg-yellow-500';
      case 'info':
        return 'bg-blue-500';
      case 'neutral':
        return 'bg-gray-500';
      default:
        return 'bg-gray-500';
    }
  };

  const getTextColor = () => {
    switch (status) {
      case 'online':
        return 'text-green-400';
      case 'offline':
        return 'text-red-400';
      case 'success':
        return 'text-green-400';
      case 'warning':
        return 'text-yellow-400';
      case 'info':
        return 'text-blue-400';
      case 'neutral':
        return 'text-gray-400';
      default:
        return 'text-gray-400';
    }
  };

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-sm font-medium text-gray-400">{title}</h3>
        <div className={`w-2 h-2 rounded-full ${getStatusColor()}`}></div>
      </div>
      <p className={`text-2xl font-bold ${getTextColor()}`}>{value}</p>
    </div>
  );
}
