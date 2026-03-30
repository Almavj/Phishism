import { useQuery } from '@tanstack/react-query';
import { Bar, Doughnut } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend, ArcElement, PointElement, LineElement } from 'chart.js';
import { dashboardApi } from '../services/api';
import { Users, Target, AlertTriangle, TrendingUp } from 'lucide-react';
import './Dashboard.css';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend, ArcElement, PointElement, LineElement);

interface Metrics {
  totalUsers: number;
  totalCampaigns: number;
  overallSusceptibilityRate: number;
  departmentMetrics: Array<{
    departmentId: string;
    departmentName: string;
    userCount: number;
    susceptibilityRate: number;
  }>;
  topTemplates: Array<{
    templateName: string;
    sent: number;
    opened: number;
    clicked: number;
    compromised: number;
  }>;
}

export default function Dashboard() {
  const { data, isLoading } = useQuery<Metrics>({
    queryKey: ['dashboardMetrics'],
    queryFn: async () => {
      const response = await dashboardApi.getMetrics();
      const apiData = response.data;
      return {
        totalUsers: apiData.total_users,
        totalCampaigns: apiData.total_campaigns,
        overallSusceptibilityRate: apiData.overall_susceptibility_rate,
        departmentMetrics: apiData.department_metrics.map((d: { department_id: string; department_name: string; user_count: number; susceptibility_rate: number }) => ({
          departmentId: d.department_id,
          departmentName: d.department_name,
          userCount: d.user_count,
          susceptibilityRate: d.susceptibility_rate,
        })),
        topTemplates: apiData.top_templates.map((t: { template_name: string; sent: number; opened: number; clicked: number; compromised: number }) => ({
          templateName: t.template_name,
          sent: t.sent,
          opened: t.opened,
          clicked: t.clicked,
          compromised: t.compromised,
        })),
      };
    },
  });

  if (isLoading) return <div>Loading...</div>;
  if (!data) return <div>No data available</div>;

  const susceptibilityData = {
    labels: ['Low Risk', 'Medium Risk', 'High Risk', 'Critical'],
    datasets: [{
      data: [
        100 - data.overallSusceptibilityRate,
        data.overallSusceptibilityRate * 0.3,
        data.overallSusceptibilityRate * 0.5,
        data.overallSusceptibilityRate * 0.2,
      ],
      backgroundColor: ['#22c55e', '#eab308', '#f97316', '#ef4444'],
    }],
  };

  const departmentData = {
    labels: data.departmentMetrics.map(d => d.departmentName),
    datasets: [{
      label: 'Susceptibility Rate %',
      data: data.departmentMetrics.map(d => d.susceptibilityRate),
      backgroundColor: '#3b82f6',
    }],
  };

  const campaignPerformance = {
    labels: data.topTemplates.map(t => t.templateName.substring(0, 15)),
    datasets: [
      {
        label: 'Sent',
        data: data.topTemplates.map(t => t.sent),
        backgroundColor: '#94a3b8',
      },
      {
        label: 'Opened',
        data: data.topTemplates.map(t => t.opened),
        backgroundColor: '#60a5fa',
      },
      {
        label: 'Clicked',
        data: data.topTemplates.map(t => t.clicked),
        backgroundColor: '#f97316',
      },
    ],
  };

  return (
    <div className="dashboard">
      <div className="stats-grid">
        <div className="stat-card">
          <Users className="stat-icon" />
          <div className="stat-content">
            <span className="stat-value">{data.totalUsers}</span>
            <span className="stat-label">Total Users</span>
          </div>
        </div>
        <div className="stat-card">
          <Target className="stat-icon" />
          <div className="stat-content">
            <span className="stat-value">{data.totalCampaigns}</span>
            <span className="stat-label">Campaigns</span>
          </div>
        </div>
        <div className="stat-card warning">
          <AlertTriangle className="stat-icon" />
          <div className="stat-content">
            <span className="stat-value">{data.overallSusceptibilityRate}%</span>
            <span className="stat-label">Susceptibility Rate</span>
          </div>
        </div>
        <div className="stat-card success">
          <TrendingUp className="stat-icon" />
          <div className="stat-content">
            <span className="stat-value">{100 - data.overallSusceptibilityRate}%</span>
            <span className="stat-label">Report Rate</span>
          </div>
        </div>
      </div>

      <div className="charts-grid">
        <div className="chart-card">
          <h3>Risk Distribution</h3>
          <div className="chart-container doughnut">
            <Doughnut data={susceptibilityData} options={{ plugins: { legend: { position: 'bottom' } } }} />
          </div>
        </div>

        <div className="chart-card">
          <h3>Department Susceptibility</h3>
          <div className="chart-container">
            <Bar data={departmentData} options={{ responsive: true, plugins: { legend: { display: false } } }} />
          </div>
        </div>

        <div className="chart-card wide">
          <h3>Template Performance</h3>
          <div className="chart-container">
            <Bar data={campaignPerformance} options={{ responsive: true }} />
          </div>
        </div>
      </div>
    </div>
  );
}
