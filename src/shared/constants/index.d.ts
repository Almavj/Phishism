export declare const PHISHING_TYPES: {
    readonly CREDENTIAL_HARVESTING: "credential_harvesting";
    readonly MALICIOUS_ATTACHMENT: "malicious_attachment";
    readonly SUSPICIOUS_LINK: "suspicious_link";
    readonly URGENT_AUTHORITY: "urgent_authority";
    readonly SOCIAL_ENGINEERING: "social_engineering";
};
export declare const CAMPAIGN_STATUS: {
    readonly DRAFT: "draft";
    readonly SCHEDULED: "scheduled";
    readonly ACTIVE: "active";
    readonly PAUSED: "paused";
    readonly COMPLETED: "completed";
};
export declare const EVENT_TYPES: {
    readonly EMAIL_OPENED: "email_opened";
    readonly LINK_CLICKED: "link_clicked";
    readonly ATTACHMENT_OPENED: "attachment_opened";
    readonly CREDENTIALS_ENTERED: "credentials_entered";
    readonly REPORTED: "reported";
};
export declare const USER_ROLES: {
    readonly SUPER_ADMIN: "super_admin";
    readonly CAMPAIGN_MANAGER: "campaign_manager";
    readonly DEPARTMENT_VIEWER: "department_viewer";
    readonly TRAINER: "trainer";
};
export declare const RISK_LEVELS: {
    readonly LOW: "low";
    readonly MEDIUM: "medium";
    readonly HIGH: "high";
    readonly CRITICAL: "critical";
};
export declare const TRAINING_STATUS: {
    readonly ASSIGNED: "assigned";
    readonly IN_PROGRESS: "in_progress";
    readonly COMPLETED: "completed";
    readonly FAILED: "failed";
};
export declare const DEFAULT_RISK_THRESHOLDS: {
    LOW: number;
    MEDIUM: number;
    HIGH: number;
    CRITICAL: number;
};
export declare const TRAINING_FAILURE_THRESHOLDS: {
    BASIC_VIDEO: number;
    INTERACTIVE_QUIZ: number;
    MANDATORY_CLASSROOM: number;
};
export declare const HTTP_STATUS_CODES: {
    OK: number;
    CREATED: number;
    BAD_REQUEST: number;
    UNAUTHORIZED: number;
    FORBIDDEN: number;
    NOT_FOUND: number;
    INTERNAL_SERVER_ERROR: number;
};
export declare const PAGINATION_DEFAULTS: {
    PAGE: number;
    LIMIT: number;
    MAX_LIMIT: number;
};
//# sourceMappingURL=index.d.ts.map