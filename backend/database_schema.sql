-- =========================================
-- EXTENSIONS
-- =========================================
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =========================================
-- ENUM TYPES
-- =========================================
DO $$ BEGIN
    CREATE TYPE user_role_enum AS ENUM ('admin', 'member', 'viewer');
EXCEPTION WHEN duplicate_object THEN null; END $$;

DO $$ BEGIN
    CREATE TYPE app_role_enum AS ENUM ('manager', 'team-leader', 'developer');
EXCEPTION WHEN duplicate_object THEN null; END $$;

DO $$ BEGIN
    CREATE TYPE task_status_enum AS ENUM (
        'draft','todo','approved','assigned','in-progress',
        'review','completed','blocked','done'
    );
EXCEPTION WHEN duplicate_object THEN null; END $$;

DO $$ BEGIN
    CREATE TYPE task_priority_enum AS ENUM ('low','medium','high','urgent');
EXCEPTION WHEN duplicate_object THEN null; END $$;

DO $$ BEGIN
    CREATE TYPE project_status_enum AS ENUM ('active','completed','on-hold','archived');
EXCEPTION WHEN duplicate_object THEN null; END $$;

DO $$ BEGIN
    CREATE TYPE activity_event_type_enum AS ENUM (
        'project_created','task_updated','task_deleted','task_created',
        'user_assigned','ai_tasks_generated','task_approved','task_rejected'
    );
EXCEPTION WHEN duplicate_object THEN null; END $$;

-- =========================================
-- TRIGGER FUNCTION
-- =========================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
   NEW.updated_at = CURRENT_TIMESTAMP;
   RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- =========================================
-- USERS
-- =========================================
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    avatar VARCHAR(500),
    role user_role_enum DEFAULT 'member',
    app_role app_role_enum DEFAULT 'developer',
    active BOOLEAN DEFAULT TRUE,
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_active ON users(active);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_users_not_deleted ON users(id) WHERE is_deleted = FALSE;

CREATE TRIGGER trg_users_updated
BEFORE UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =========================================
-- TEMPLATES
-- =========================================
CREATE TABLE IF NOT EXISTS templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    created_by UUID REFERENCES users(id) ON DELETE CASCADE,
    is_public BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_templates_created_by ON templates(created_by);
CREATE INDEX IF NOT EXISTS idx_templates_public ON templates(is_public);

CREATE TRIGGER trg_templates_updated
BEFORE UPDATE ON templates
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =========================================
-- TEMPLATE TASKS
-- =========================================
CREATE TABLE IF NOT EXISTS template_tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    template_id UUID REFERENCES templates(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    priority task_priority_enum DEFAULT 'medium',
    estimated_time VARCHAR(50),
    suggested_role app_role_enum,
    "order" INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_template_tasks_template ON template_tasks(template_id);

-- =========================================
-- PROJECTS
-- =========================================
CREATE TABLE IF NOT EXISTS projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    status project_status_enum DEFAULT 'active',
    template_id UUID REFERENCES templates(id) ON DELETE SET NULL,
    start_date TIMESTAMP,
    end_date TIMESTAMP,
    progress INTEGER DEFAULT 0,
    has_ai_tasks BOOLEAN DEFAULT FALSE,
    is_deleted BOOLEAN DEFAULT FALSE,
    created_by UUID REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(status);
CREATE INDEX IF NOT EXISTS idx_projects_created_by ON projects(created_by);
CREATE INDEX IF NOT EXISTS idx_projects_not_deleted ON projects(id) WHERE is_deleted = FALSE;

CREATE TRIGGER trg_projects_updated
BEFORE UPDATE ON projects
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =========================================
-- PROJECT USER MAPPING
-- =========================================
CREATE TABLE IF NOT EXISTS project_user_mapping (
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    role app_role_enum DEFAULT 'developer',
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (project_id, user_id)
);

CREATE INDEX IF NOT EXISTS idx_pum_user ON project_user_mapping(user_id);

-- =========================================
-- TASKS
-- =========================================
CREATE TABLE IF NOT EXISTS tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    status task_status_enum DEFAULT 'draft',
    priority task_priority_enum DEFAULT 'medium',
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    parent_id UUID REFERENCES tasks(id) ON DELETE CASCADE,
    is_milestone BOOLEAN DEFAULT FALSE,
    is_deleted BOOLEAN DEFAULT FALSE,
    ai_generated BOOLEAN DEFAULT FALSE,
    estimated_time INTEGER,
    suggested_role app_role_enum,
    start_date TIMESTAMP,
    end_date TIMESTAMP,
    created_by UUID REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_tasks_project ON tasks(project_id);
CREATE INDEX IF NOT EXISTS idx_tasks_project_status ON tasks(project_id, status);
CREATE INDEX IF NOT EXISTS idx_tasks_status_priority ON tasks(status, priority);
CREATE INDEX IF NOT EXISTS idx_tasks_parent ON tasks(parent_id);
CREATE INDEX IF NOT EXISTS idx_tasks_not_deleted ON tasks(id) WHERE is_deleted = FALSE;
CREATE INDEX IF NOT EXISTS idx_tasks_active ON tasks(project_id, status) WHERE is_deleted = FALSE;
CREATE INDEX IF NOT EXISTS idx_tasks_end_date ON tasks(end_date);

CREATE TRIGGER trg_tasks_updated
BEFORE UPDATE ON tasks
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =========================================
-- TASK DEPENDENCIES
-- =========================================
CREATE TABLE IF NOT EXISTS task_dependencies (
    task_id UUID REFERENCES tasks(id) ON DELETE CASCADE,
    depends_on_task_id UUID REFERENCES tasks(id) ON DELETE CASCADE,
    PRIMARY KEY (task_id, depends_on_task_id)
);

CREATE INDEX IF NOT EXISTS idx_task_dep_task ON task_dependencies(task_id);

-- =========================================
-- USER TASK MAPPING
-- =========================================
CREATE TABLE IF NOT EXISTS user_task_mapping (
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    task_id UUID REFERENCES tasks(id) ON DELETE CASCADE,
    assigned_by UUID REFERENCES users(id),
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, task_id)
);

CREATE INDEX IF NOT EXISTS idx_utm_user ON user_task_mapping(user_id);

-- =========================================
-- LABELS
-- =========================================
CREATE TABLE IF NOT EXISTS labels (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    color VARCHAR(7) NOT NULL,
    category VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_labels_category ON labels(category);

-- =========================================
-- LABEL MAPPINGS
-- =========================================
CREATE TABLE IF NOT EXISTS label_task_mapping (
    label_id UUID REFERENCES labels(id) ON DELETE CASCADE,
    task_id UUID REFERENCES tasks(id) ON DELETE CASCADE,
    PRIMARY KEY (label_id, task_id)
);

CREATE TABLE IF NOT EXISTS label_project_mapping (
    label_id UUID REFERENCES labels(id) ON DELETE CASCADE,
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    PRIMARY KEY (label_id, project_id)
);

-- =========================================
-- COMMENTS
-- =========================================
CREATE TABLE IF NOT EXISTS comments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    task_id UUID REFERENCES tasks(id),
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_comments_task ON comments(task_id);

-- =========================================
-- ATTACHMENTS
-- =========================================
CREATE TABLE IF NOT EXISTS attachments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID REFERENCES tasks(id),
    file_url TEXT NOT NULL,
    uploaded_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_attachments_task ON attachments(task_id);

-- =========================================
-- PERMISSIONS
-- =========================================
CREATE TABLE IF NOT EXISTS permissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    resource_type VARCHAR(50),
    resource_id UUID,
    read BOOLEAN DEFAULT FALSE,
    write BOOLEAN DEFAULT FALSE,
    admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, resource_type, resource_id)
);

CREATE INDEX IF NOT EXISTS idx_permissions_user ON permissions(user_id);

-- =========================================
-- ACTIVITIES
-- =========================================
CREATE TABLE IF NOT EXISTS activities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    type activity_event_type_enum,
    message TEXT,
    user_id UUID REFERENCES users(id),
    entity_type VARCHAR(50),
    entity_id UUID,
    meta_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_activities_entity ON activities(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_activities_created ON activities(created_at DESC);

-- =========================================
-- NOTIFICATIONS
-- =========================================
CREATE TABLE IF NOT EXISTS notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    message TEXT,
    read BOOLEAN DEFAULT FALSE,
    notification_type VARCHAR(50),
    related_id UUID,
    related_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    read_at TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_unread ON notifications(user_id) WHERE read = FALSE;

-- =========================================
-- VIEWS
-- =========================================

CREATE OR REPLACE VIEW active_tasks_by_project AS
SELECT p.id, p.name,
       COUNT(t.id) AS total_tasks,
       SUM(CASE WHEN t.status IN ('in-progress','assigned') THEN 1 ELSE 0 END) AS active_tasks,
       SUM(CASE WHEN t.status IN ('done','completed') THEN 1 ELSE 0 END) AS completed_tasks
FROM projects p
LEFT JOIN tasks t ON p.id = t.project_id AND t.is_deleted = FALSE
GROUP BY p.id;

CREATE OR REPLACE VIEW user_workload AS
SELECT u.id, u.name,
       COUNT(utm.task_id) AS total_tasks,
       SUM(CASE WHEN t.status NOT IN ('done','completed') THEN 1 ELSE 0 END) AS pending_tasks
FROM users u
LEFT JOIN user_task_mapping utm ON u.id = utm.user_id
LEFT JOIN tasks t ON utm.task_id = t.id
GROUP BY u.id;

CREATE OR REPLACE VIEW project_statistics AS
SELECT p.id, p.name,
       COUNT(DISTINCT pum.user_id) AS team_size,
       COUNT(DISTINCT t.id) AS total_tasks,
       ROUND(
         SUM(CASE WHEN t.status IN ('done','completed') THEN 1 ELSE 0 END)::decimal
         / NULLIF(COUNT(t.id),0) * 100, 2
       ) AS completion_percentage
FROM projects p
LEFT JOIN project_user_mapping pum ON p.id = pum.project_id
LEFT JOIN tasks t ON p.id = t.project_id
GROUP BY p.id;