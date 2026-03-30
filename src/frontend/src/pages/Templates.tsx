import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { templateApi } from '../services/api';
import { Plus, Edit, Trash2 } from 'lucide-react';
import { useForm } from 'react-hook-form';

interface Template {
  id: string;
  name: string;
  subject: string;
  phishing_type: string;
  from_name: string;
  from_email: string;
}

const phishingTypes = [
  { value: 'credential_harvesting', label: 'Credential Harvesting' },
  { value: 'malicious_attachment', label: 'Malicious Attachment' },
  { value: 'suspicious_link', label: 'Suspicious Link' },
  { value: 'urgent_authority', label: 'Urgent Authority' },
  { value: 'social_engineering', label: 'Social Engineering' },
];

export default function Templates() {
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const queryClient = useQueryClient();

  const { data: templates, isLoading } = useQuery({
    queryKey: ['templates'],
    queryFn: async () => {
      const response = await templateApi.getAll();
      return (response.data.templates || response.data) as Template[];
    },
  });

  const createMutation = useMutation({
    mutationFn: (data: any) => templateApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['templates'] });
      setShowForm(false);
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: string; data: any }) => templateApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['templates'] });
      setShowForm(false);
      setEditingId(null);
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => templateApi.delete(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['templates'] }),
  });

  const { register, handleSubmit, reset } = useForm();

  const onSubmit = (data: any) => {
    if (editingId) {
      updateMutation.mutate({ id: editingId, data });
    } else {
      createMutation.mutate(data);
    }
  };

  const handleEdit = (template: Template) => {
    setEditingId(template.id);
    setShowForm(true);
    reset(template);
  };

  if (isLoading) return <div>Loading...</div>;

  return (
    <div className="templates-page">
      <div className="page-header">
        <button className="btn primary" onClick={() => { setShowForm(!showForm); setEditingId(null); reset(); }}>
          <Plus size={18} /> New Template
        </button>
      </div>

      {showForm && (
        <div className="create-form card">
          <h3>{editingId ? 'Edit Template' : 'Create Template'}</h3>
          <form onSubmit={handleSubmit(onSubmit)}>
            <div className="form-row">
              <div className="form-group">
                <label>Template Name</label>
                <input {...register('name')} placeholder="Password Reset" />
              </div>
              <div className="form-group">
                <label>Phishing Type</label>
                <select {...register('phishing_type')}>
                  {phishingTypes.map(t => (
                    <option key={t.value} value={t.value}>{t.label}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>From Name</label>
                <input {...register('from_name')} placeholder="IT Support" />
              </div>
              <div className="form-group">
                <label>From Email</label>
                <input {...register('from_email')} placeholder="support@company.com" />
              </div>
            </div>
            <div className="form-group">
              <label>Subject</label>
              <input {...register('subject')} placeholder="Urgent: Password Reset Required" />
            </div>
            <div className="form-group">
              <label>Email Body (HTML)</label>
              <textarea {...register('body')} rows={8} placeholder="<html>...</html>" />
            </div>
            <div className="form-row">
              <button type="submit" className="btn primary">{editingId ? 'Update' : 'Create'}</button>
              <button type="button" className="btn" onClick={() => { setShowForm(false); setEditingId(null); }}>Cancel</button>
            </div>
          </form>
        </div>
      )}

      <div className="templates-grid">
        {templates?.map((template) => (
          <div key={template.id} className="template-card card">
            <div className="template-header">
              <h4>{template.name}</h4>
              <span className="badge default">{template.phishing_type.replace('_', ' ')}</span>
            </div>
            <p className="template-subject">{template.subject}</p>
            <div className="template-meta">
              <span>From: {template.from_name} &lt;{template.from_email}&gt;</span>
            </div>
            <div className="template-actions">
              <button className="icon-btn" onClick={() => handleEdit(template)}>
                <Edit size={16} />
              </button>
              <button className="icon-btn danger" onClick={() => deleteMutation.mutate(template.id)}>
                <Trash2 size={16} />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
