"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.PAGINATION_DEFAULTS = exports.HTTP_STATUS_CODES = exports.TRAINING_FAILURE_THRESHOLDS = exports.DEFAULT_RISK_THRESHOLDS = exports.TRAINING_STATUS = exports.RISK_LEVELS = exports.USER_ROLES = exports.EVENT_TYPES = exports.CAMPAIGN_STATUS = exports.PHISHING_TYPES = void 0;
exports.PHISHING_TYPES = {
    CREDENTIAL_HARVESTING: 'credential_harvesting',
    MALICIOUS_ATTACHMENT: 'malicious_attachment',
    SUSPICIOUS_LINK: 'suspicious_link',
    URGENT_AUTHORITY: 'urgent_authority',
    SOCIAL_ENGINEERING: 'social_engineering',
};
exports.CAMPAIGN_STATUS = {
    DRAFT: 'draft',
    SCHEDULED: 'scheduled',
    ACTIVE: 'active',
    PAUSED: 'paused',
    COMPLETED: 'completed',
};
exports.EVENT_TYPES = {
    EMAIL_OPENED: 'email_opened',
    LINK_CLICKED: 'link_clicked',
    ATTACHMENT_OPENED: 'attachment_opened',
    CREDENTIALS_ENTERED: 'credentials_entered',
    REPORTED: 'reported',
};
exports.USER_ROLES = {
    SUPER_ADMIN: 'super_admin',
    CAMPAIGN_MANAGER: 'campaign_manager',
    DEPARTMENT_VIEWER: 'department_viewer',
    TRAINER: 'trainer',
};
exports.RISK_LEVELS = {
    LOW: 'low',
    MEDIUM: 'medium',
    HIGH: 'high',
    CRITICAL: 'critical',
};
exports.TRAINING_STATUS = {
    ASSIGNED: 'assigned',
    IN_PROGRESS: 'in_progress',
    COMPLETED: 'completed',
    FAILED: 'failed',
};
exports.DEFAULT_RISK_THRESHOLDS = {
    LOW: 20,
    MEDIUM: 40,
    HIGH: 60,
    CRITICAL: 80,
};
exports.TRAINING_FAILURE_THRESHOLDS = {
    BASIC_VIDEO: 1,
    INTERACTIVE_QUIZ: 2,
    MANDATORY_CLASSROOM: 3,
};
exports.HTTP_STATUS_CODES = {
    OK: 200,
    CREATED: 201,
    BAD_REQUEST: 400,
    UNAUTHORIZED: 401,
    FORBIDDEN: 403,
    NOT_FOUND: 404,
    INTERNAL_SERVER_ERROR: 500,
};
exports.PAGINATION_DEFAULTS = {
    PAGE: 1,
    LIMIT: 20,
    MAX_LIMIT: 100,
};
//# sourceMappingURL=index.js.map