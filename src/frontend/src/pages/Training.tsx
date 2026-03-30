import { useQuery } from '@tanstack/react-query';
import { trainingApi } from '../services/api';
import { Play, Clock, Award } from 'lucide-react';

interface Module {
  id: string;
  title: string;
  description: string;
  type: string;
  duration: number;
  required_for_level: number;
}

export default function Training() {
  const { data: modules, isLoading } = useQuery({
    queryKey: ['trainingModules'],
    queryFn: async () => {
      const response = await trainingApi.getModules();
      return (response.data.modules || response.data) as Module[];
    },
  });

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'video': return '🎬';
      case 'quiz': return '❓';
      case 'interactive': return '🎮';
      default: return '📄';
    }
  };

  if (isLoading) return <div>Loading...</div>;

  return (
    <div className="training-page">
      <div className="training-stats">
        <div className="stat-card">
          <Play className="stat-icon" />
          <div className="stat-content">
            <span className="stat-value">{modules?.length || 0}</span>
            <span className="stat-label">Total Modules</span>
          </div>
        </div>
        <div className="stat-card">
          <Clock className="stat-icon" />
          <div className="stat-content">
            <span className="stat-value">{modules?.reduce((acc, m) => acc + m.duration, 0) || 0}</span>
            <span className="stat-label">Minutes Total</span>
          </div>
        </div>
        <div className="stat-card">
          <Award className="stat-icon" />
          <div className="stat-content">
            <span className="stat-value">{modules?.filter(m => m.required_for_level >= 3).length || 0}</span>
            <span className="stat-label">Advanced Modules</span>
          </div>
        </div>
      </div>

      <div className="modules-grid">
        {modules?.map((module) => (
          <div key={module.id} className="module-card card">
            <div className="module-icon">{getTypeIcon(module.type)}</div>
            <div className="module-content">
              <h4>{module.title}</h4>
              <p>{module.description}</p>
              <div className="module-meta">
                <span className="badge default">{module.type}</span>
                <span>{module.duration} min</span>
                <span>Level {module.required_for_level}</span>
              </div>
            </div>
            <button className="btn primary">
              <Play size={16} /> Start
            </button>
          </div>
        ))}
      </div>

      {(!modules || modules.length === 0) && (
        <div className="empty-state">
          <p>No training modules available. Create your first module to get started.</p>
        </div>
      )}
    </div>
  );
}
