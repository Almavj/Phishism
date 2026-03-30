export type UserRole = 'super_admin' | 'campaign_manager' | 'department_viewer' | 'trainer';
export interface User {
    id: string;
    email: string;
    name: string;
    role: UserRole;
    departmentId?: string;
    createdAt: Date;
    updatedAt: Date;
}
export interface Department {
    id: string;
    name: string;
    description?: string;
    riskLevel: 'low' | 'medium' | 'high';
    createdAt: Date;
}
export interface TargetGroup {
    id: string;
    name: string;
    departmentIds: string[];
    userIds: string[];
    exclusionList: string[];
    createdAt: Date;
}
export type PhishingType = 'credential_harvesting' | 'malicious_attachment' | 'suspicious_link' | 'urgent_authority' | 'social_engineering';
export interface EmailTemplate {
    id: string;
    name: string;
    subject: string;
    body: string;
    phishingType: PhishingType;
    fromName: string;
    fromEmail: string;
    attachments?: AttachmentConfig[];
    landingPageId?: string;
    variables: TemplateVariable[];
    createdAt: Date;
    updatedAt: Date;
}
export interface TemplateVariable {
    name: string;
    type: 'text' | 'date' | 'number' | 'select';
    defaultValue?: string;
    options?: string[];
    required: boolean;
}
export interface AttachmentConfig {
    name: string;
    type: 'pdf' | 'excel' | 'word' | 'image';
    content: string;
}
export interface LandingPage {
    id: string;
    name: string;
    type: 'login' | 'form' | 'document';
    html: string;
    captureFields: string[];
    redirectUrl?: string;
    createdAt: Date;
}
export interface Campaign {
    id: string;
    name: string;
    description?: string;
    status: 'draft' | 'scheduled' | 'active' | 'paused' | 'completed';
    templateId: string;
    targetGroupId: string;
    scheduledAt?: Date;
    startedAt?: Date;
    endedAt?: Date;
    settings: CampaignSettings;
    createdBy: string;
    createdAt: Date;
    updatedAt: Date;
}
export interface CampaignSettings {
    sendInterval: number;
    maxEmails: number;
    enableABTest: boolean;
    variants?: ABTestVariant[];
}
export interface ABTestVariant {
    id: string;
    templateId: string;
    weight: number;
}
export type CampaignEventType = 'email_opened' | 'link_clicked' | 'attachment_opened' | 'credentials_entered' | 'reported';
export interface CampaignEvent {
    id: string;
    campaignId: string;
    targetEmail: string;
    eventType: CampaignEventType;
    timestamp: Date;
    metadata: Record<string, unknown>;
    userAgent?: string;
    ipAddress?: string;
}
export interface ABTestResult {
    campaignId: string;
    variantId: string;
    sent: number;
    opened: number;
    clicked: number;
    compromised: number;
    reported: number;
}
export type TrainingModuleType = 'video' | 'quiz' | 'interactive' | 'document';
export interface TrainingModule {
    id: string;
    title: string;
    description: string;
    type: TrainingModuleType;
    content: string;
    duration: number;
    requiredForLevel: number;
    createdAt: Date;
}
export interface TrainingAssignment {
    id: string;
    userId: string;
    moduleId: string;
    campaignId?: string;
    status: 'assigned' | 'in_progress' | 'completed' | 'failed';
    score?: number;
    assignedAt: Date;
    completedAt?: Date;
}
export interface UserRiskProfile {
    userId: string;
    riskScore: number;
    totalCampaigns: number;
    compromisedCount: number;
    reportedCount: number;
    trainingCompleted: number;
    lastActivity?: Date;
    riskLevel: 'low' | 'medium' | 'high' | 'critical';
}
export interface DashboardMetrics {
    totalUsers: number;
    totalCampaigns: number;
    overallSusceptibilityRate: number;
    departmentMetrics: DepartmentMetric[];
    recentActivity: CampaignEvent[];
    topTemplates: TemplatePerformance[];
}
export interface DepartmentMetric {
    departmentId: string;
    departmentName: string;
    userCount: number;
    susceptibilityRate: number;
    averageRiskScore: number;
    trend: number;
}
export interface TemplatePerformance {
    templateId: string;
    templateName: string;
    sent: number;
    opened: number;
    clicked: number;
    compromised: number;
    effectiveness: number;
}
export interface AuditLog {
    id: string;
    userId: string;
    action: string;
    resource: string;
    resourceId?: string;
    details: Record<string, unknown>;
    ipAddress: string;
    timestamp: Date;
}
//# sourceMappingURL=index.d.ts.map