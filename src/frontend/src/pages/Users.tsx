import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { userApi, departmentApi } from '../services/api';
import { Search } from 'lucide-react';

interface User {
  id: string;
  email: string;
  name: string;
  role: string;
  department_id?: string;
}

interface Department {
  id: string;
  name: string;
  risk_level: string;
}

export default function Users() {
  const [search, setSearch] = useState('');
  const [selectedDept, setSelectedDept] = useState('');

  const { data: users, isLoading } = useQuery({
    queryKey: ['users', selectedDept],
    queryFn: async () => {
      const response = await userApi.getAll(selectedDept || undefined);
      return (response.data.users || response.data) as User[];
    },
  });

  const { data: departments } = useQuery({
    queryKey: ['departments'],
    queryFn: async () => {
      const response = await departmentApi.getAll();
      return (response.data.departments || response.data) as Department[];
    },
  });

  const filteredUsers = users?.filter(u => 
    u.name.toLowerCase().includes(search.toLowerCase()) ||
    u.email.toLowerCase().includes(search.toLowerCase())
  );

  if (isLoading) return <div>Loading...</div>;

  return (
    <div className="users-page">
      <div className="filters">
        <div className="search-box">
          <Search size={18} />
          <input
            type="text"
            placeholder="Search users..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <select value={selectedDept} onChange={(e) => setSelectedDept(e.target.value)}>
          <option value="">All Departments</option>
          {departments?.map(dept => (
            <option key={dept.id} value={dept.id}>{dept.name}</option>
          ))}
        </select>
      </div>

      <div className="users-table card">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Role</th>
              <th>Department</th>
              <th>Risk Level</th>
            </tr>
          </thead>
          <tbody>
            {filteredUsers?.map((user) => (
              <tr key={user.id}>
                <td>{user.name}</td>
                <td>{user.email}</td>
                <td><span className="badge default">{user.role}</span></td>
                <td>{departments?.find(d => d.id === user.department_id)?.name || 'N/A'}</td>
                <td>
                  <span className="badge default">View Profile</span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
