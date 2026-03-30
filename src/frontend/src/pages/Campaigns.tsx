import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { campaignApi, templateApi, departmentApi } from '../services/api';
import { Plus, Play, Pause, Trash2, Mail } from 'lucide-react';
import { useForm } from 'react-hook-form';
import './Campaigns.css';

interface Campaign {
  id: string;
  name: string;
  status: string;
  template_id: string;
  target_group_id: string;
  template?: { name: string };
  stats: { sent: number; opened: number; clicked: number; compromised: number };
}

export default function Campaigns() {
  const [showCreate, setShowCreate] = useState(false);
  const [showTestModal, setShowTestModal] = useState<string | null>(null);
  const [testEmail, setTestEmail] = useState('');
  const queryClient = useQueryClient();

  const { data: campaigns, isLoading } = useQuery({
    queryKey: ['campaigns'],
    queryFn: async () => {
      const response = await campaignApi.getAll();
      return (response.data.campaigns || response.data) as Campaign[];
    },
  });

  const { data: templates } = useQuery({
    queryKey: ['templates'],
    queryFn: async () => {
      const response = await templateApi.getAll();
      return (response.data.templates || response.data);
    },
  });

  const { data: departments } = useQuery({
    queryKey: ['departments'],
    queryFn: async () => {
      const response = await departmentApi.getAll();
      return (response.data.departments || response.data);
    },
  });

  const createMutation = useMutation({
    mutationFn: (data: any) => campaignApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['campaigns'] });
      setShowCreate(false);
    },
  });

  const statusMutation = useMutation({
    mutationFn: ({ id, status }: { id: string; status: string }) => 
      campaignApi.updateStatus(id, status),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['campaigns'] }),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => campaignApi.delete(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['campaigns'] }),
  });

  const testMutation = useMutation({
    mutationFn: ({ id, email }: { id: string; email: string }) =>
      campaignApi.sendTest(id, email),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['campaigns'] });
      setShowTestModal(null);
      setTestEmail('');
    },
  });

  const { register, handleSubmit } = useForm();

  const onCreate = (data: any) => {
    createMutation.mutate(data);
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'success';
      case 'paused': return 'warning';
      case 'completed': return 'info';
      default: return 'default';
    }
  };

  if (isLoading) return <div>Loading...</div>;

  return (
    <div className="campaigns-page">
      <div className="page-header">
        <button className="btn primary" onClick={() => setShowCreate(!showCreate)}>
          <Plus size={18} /> New Campaign
        </button>
      </div>

      {showCreate && (
        <div className="create-form card">
          <h3>Create Campaign</h3>
          <form onSubmit={handleSubmit(onCreate)}>
            <div className="form-row">
              <div className="form-group">
                <label>Campaign Name</label>
                <input {...register('name')} placeholder="Q1 Security Test" />
              </div>
              <div className="form-group">
                <label>Template</label>
                <select {...register('templateId')}>
                  <option value="">Select template</option>
                  {templates?.map((t: any) => (
                    <option key={t.id} value={t.id}>{t.name}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Target Department</label>
                <select {...register('targetGroupId')}>
                  <option value="">Select department</option>
                  {departments?.map((d: any) => (
                    <option key={d.id} value={d.id}>{d.name}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="form-row">
              <button type="submit" className="btn primary">Create</button>
              <button type="button" className="btn" onClick={() => setShowCreate(false)}>Cancel</button>
            </div>
          </form>
        </div>
      )}

      <div className="campaigns-table card">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Template</th>
              <th>Status</th>
              <th>Sent</th>
              <th>Opened</th>
              <th>Clicked</th>
              <th>Compromised</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {campaigns?.map((campaign) => (
              <tr key={campaign.id}>
                <td>{campaign.name}</td>
                <td>{campaign.template?.name || 'N/A'}</td>
                <td><span className={`badge ${getStatusColor(campaign.status)}`}>{campaign.status}</span></td>
                <td>{campaign.stats.sent}</td>
                <td>{campaign.stats.opened}</td>
                <td>{campaign.stats.clicked}</td>
                <td>{campaign.stats.compromised}</td>
                <td>
                  <div className="action-btns">
                    <button className="icon-btn" onClick={() => setShowTestModal(campaign.id)} title="Send Test Email">
                      <Mail size={16} />
                    </button>
                    {campaign.status === 'draft' || campaign.status === 'paused' ? (
                      <button className="icon-btn" onClick={() => statusMutation.mutate({ id: campaign.id, status: 'active' })}>
                        <Play size={16} />
                      </button>
                    ) : null}
                    {campaign.status === 'active' ? (
                      <button className="icon-btn" onClick={() => statusMutation.mutate({ id: campaign.id, status: 'paused' })}>
                        <Pause size={16} />
                      </button>
                    ) : null}
                    <button className="icon-btn danger" onClick={() => deleteMutation.mutate(campaign.id)}>
                      <Trash2 size={16} />
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {showTestModal && (
        <div className="modal-overlay" onClick={() => setShowTestModal(null)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h3>Send Test Email</h3>
            <p>Enter an email address to send a test email for this campaign.</p>
            <div className="form-group">
              <label>Recipient Email</label>
              <input
                type="email"
                value={testEmail}
                onChange={(e) => setTestEmail(e.target.value)}
                placeholder="test@example.com"
              />
            </div>
            <div className="form-row">
              <button
                className="btn primary"
                onClick={() => testMutation.mutate({ id: showTestModal, email: testEmail })}
                disabled={!testEmail || testMutation.isPending}
              >
                {testMutation.isPending ? 'Sending...' : 'Send Test'}
              </button>
              <button className="btn" onClick={() => setShowTestModal(null)}>Cancel</button>
            </div>
            {testMutation.isError && (
              <p className="error">Failed to send test email. Check SMTP configuration.</p>
            )}
            {testMutation.isSuccess && (
              <p className="success">Test email sent successfully!</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
