"""Add departments, doctors, clinic profile, KB docs, FAQs, reminders, handoffs, and auth/audit tables.

Revision ID: 0002_care_plus_platform
Revises: 0001_initial
"""

from alembic import op
import sqlalchemy as sa

revision = "0002_care_plus_platform"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "departments",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("floor_location", sa.String(length=80), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("length(trim(name)) > 0", name="ck_departments_name"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name", name="uq_departments_name"),
        sa.UniqueConstraint("slug", name="uq_departments_slug"),
    )

    op.create_table(
        "doctors",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("profile_image_url", sa.String(length=500), nullable=True),
        sa.Column("qualification", sa.String(length=200), nullable=False),
        sa.Column("specialization", sa.String(length=160), nullable=False),
        sa.Column("experience_years", sa.Integer(), nullable=True),
        sa.Column("department_id", sa.String(length=36), nullable=True),
        sa.Column("available_days", sa.JSON(), nullable=False),
        sa.Column("start_time", sa.String(length=10), nullable=False),
        sa.Column("end_time", sa.String(length=10), nullable=False),
        sa.Column("break_start", sa.String(length=10), nullable=True),
        sa.Column("break_end", sa.String(length=10), nullable=True),
        sa.Column("appointment_duration_minutes", sa.Integer(), server_default="30", nullable=False),
        sa.Column("consultation_fee_cents", sa.Integer(), nullable=True),
        sa.Column("availability_status", sa.String(length=32), server_default="available", nullable=False),
        sa.Column("bio", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("length(trim(full_name)) > 0", name="ck_doctors_full_name"),
        sa.CheckConstraint("appointment_duration_minutes > 0", name="ck_doctors_duration_positive"),
        sa.CheckConstraint(
            "consultation_fee_cents IS NULL OR consultation_fee_cents >= 0",
            name="ck_doctors_fee_nonnegative",
        ),
        sa.CheckConstraint(
            "availability_status IN ('available', 'on_leave', 'unavailable')",
            name="ck_doctors_availability_status",
        ),
        sa.ForeignKeyConstraint(["department_id"], ["departments.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "doctor_services",
        sa.Column("doctor_id", sa.String(length=36), nullable=False),
        sa.Column("service_id", sa.String(length=36), nullable=False),
        sa.ForeignKeyConstraint(["doctor_id"], ["doctors.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["service_id"], ["services.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("doctor_id", "service_id"),
    )

    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(sa.Column("role", sa.String(length=20), server_default="patient", nullable=False))
        batch_op.add_column(sa.Column("password_hash", sa.String(length=256), nullable=True))
        batch_op.add_column(sa.Column("reminder_opt_in", sa.Boolean(), server_default=sa.true(), nullable=False))
        batch_op.add_column(sa.Column("reminder_channel", sa.String(length=20), server_default="email", nullable=False))
        batch_op.add_column(sa.Column("reminder_offset_minutes", sa.Integer(), server_default="1440", nullable=False))
        batch_op.create_check_constraint("ck_users_role", "role IN ('patient', 'staff', 'admin')")
        batch_op.create_check_constraint(
            "ck_users_reminder_channel", "reminder_channel IN ('email', 'sms', 'in_app')"
        )
        batch_op.create_check_constraint("ck_users_reminder_offset_positive", "reminder_offset_minutes > 0")

    with op.batch_alter_table("services") as batch_op:
        batch_op.add_column(sa.Column("department_id", sa.String(length=36), nullable=True))
        batch_op.create_foreign_key(
            "fk_services_department_id", "departments", ["department_id"], ["id"], ondelete="SET NULL"
        )

    with op.batch_alter_table("time_slots") as batch_op:
        batch_op.add_column(sa.Column("doctor_id", sa.String(length=36), nullable=True))
        batch_op.create_foreign_key(
            "fk_time_slots_doctor_id", "doctors", ["doctor_id"], ["id"], ondelete="SET NULL"
        )
        batch_op.drop_constraint("uq_time_slots_service_start", type_="unique")
        batch_op.create_unique_constraint(
            "uq_time_slots_service_doctor_start", ["service_id", "doctor_id", "starts_at"]
        )

    with op.batch_alter_table("appointments") as batch_op:
        batch_op.add_column(sa.Column("doctor_id", sa.String(length=36), nullable=True))
        batch_op.create_foreign_key(
            "fk_appointments_doctor_id", "doctors", ["doctor_id"], ["id"], ondelete="SET NULL"
        )

    op.create_table(
        "clinic_profiles",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("introduction", sa.Text(), nullable=True),
        sa.Column("history", sa.Text(), nullable=True),
        sa.Column("mission", sa.Text(), nullable=True),
        sa.Column("vision", sa.Text(), nullable=True),
        sa.Column("philosophy", sa.Text(), nullable=True),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("phone", sa.String(length=64), nullable=True),
        sa.Column("emergency_phone", sa.String(length=64), nullable=True),
        sa.Column("email", sa.String(length=320), nullable=True),
        sa.Column("opening_hours", sa.String(length=200), nullable=True),
        sa.Column("weekly_holidays", sa.String(length=200), nullable=True),
        sa.Column("timezone_offset", sa.String(length=16), server_default="+00:00", nullable=False),
        sa.Column("facilities", sa.JSON(), nullable=False),
        sa.Column("appointment_procedure", sa.Text(), nullable=True),
        sa.Column("appointment_policy", sa.Text(), nullable=True),
        sa.Column("cancellation_policy", sa.Text(), nullable=True),
        sa.Column("rescheduling_policy", sa.Text(), nullable=True),
        sa.Column("registration_requirements", sa.Text(), nullable=True),
        sa.Column("payment_info", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "knowledge_documents",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("category", sa.String(length=80), server_default="general", nullable=False),
        sa.Column("source_key", sa.String(length=160), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("is_approved", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("length(trim(title)) > 0", name="ck_knowledge_documents_title"),
        sa.CheckConstraint("length(trim(source_key)) > 0", name="ck_knowledge_documents_source_key"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_key", name="uq_knowledge_documents_source_key"),
    )

    op.create_table(
        "faqs",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("question", sa.String(length=300), nullable=False),
        sa.Column("answer", sa.Text(), nullable=False),
        sa.Column("category", sa.String(length=80), server_default="general", nullable=False),
        sa.Column("display_order", sa.Integer(), server_default="0", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("length(trim(question)) > 0", name="ck_faqs_question"),
        sa.CheckConstraint("length(trim(answer)) > 0", name="ck_faqs_answer"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "appointment_reminders",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("appointment_id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.String(length=36), nullable=True),
        sa.Column("remind_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("offset_minutes", sa.Integer(), nullable=False),
        sa.Column("channel", sa.String(length=20), nullable=False),
        sa.Column("status", sa.String(length=32), server_default="scheduled", nullable=False),
        sa.Column("provider_configured", sa.Boolean(), nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("offset_minutes > 0", name="ck_reminders_offset_positive"),
        sa.CheckConstraint("channel IN ('email', 'sms', 'in_app')", name="ck_reminders_channel"),
        sa.CheckConstraint(
            "status IN ('scheduled', 'sent', 'cancelled', 'failed_unconfigured', 'skipped')",
            name="ck_reminders_status",
        ),
        sa.ForeignKeyConstraint(["appointment_id"], ["appointments.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("appointment_id", "offset_minutes", "channel", name="uq_appointment_reminder_key"),
    )
    op.create_index("ix_reminders_status_remind_at", "appointment_reminders", ["status", "remind_at"])

    op.create_table(
        "handoff_requests",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("session_id", sa.String(length=128), nullable=False),
        sa.Column("user_id", sa.String(length=36), nullable=True),
        sa.Column("patient_name", sa.String(length=120), nullable=True),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), server_default="open", nullable=False),
        sa.Column("staff_notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("status IN ('open', 'in_progress', 'resolved')", name="ck_handoffs_status"),
        sa.CheckConstraint("length(trim(session_id)) > 0", name="ck_handoffs_session_id"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("actor_user_id", sa.String(length=36), nullable=True),
        sa.Column("actor_role", sa.String(length=20), nullable=False),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("resource_type", sa.String(length=60), nullable=False),
        sa.Column("resource_id", sa.String(length=64), nullable=True),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["actor_user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("handoff_requests")
    op.drop_index("ix_reminders_status_remind_at", table_name="appointment_reminders")
    op.drop_table("appointment_reminders")
    op.drop_table("faqs")
    op.drop_table("knowledge_documents")
    op.drop_table("clinic_profiles")

    with op.batch_alter_table("appointments") as batch_op:
        batch_op.drop_constraint("fk_appointments_doctor_id", type_="foreignkey")
        batch_op.drop_column("doctor_id")

    with op.batch_alter_table("time_slots") as batch_op:
        batch_op.drop_constraint("uq_time_slots_service_doctor_start", type_="unique")
        batch_op.create_unique_constraint("uq_time_slots_service_start", ["service_id", "starts_at"])
        batch_op.drop_constraint("fk_time_slots_doctor_id", type_="foreignkey")
        batch_op.drop_column("doctor_id")

    with op.batch_alter_table("services") as batch_op:
        batch_op.drop_constraint("fk_services_department_id", type_="foreignkey")
        batch_op.drop_column("department_id")

    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_constraint("ck_users_reminder_offset_positive", type_="check")
        batch_op.drop_constraint("ck_users_reminder_channel", type_="check")
        batch_op.drop_constraint("ck_users_role", type_="check")
        batch_op.drop_column("reminder_offset_minutes")
        batch_op.drop_column("reminder_channel")
        batch_op.drop_column("reminder_opt_in")
        batch_op.drop_column("password_hash")
        batch_op.drop_column("role")

    op.drop_table("doctor_services")
    op.drop_table("doctors")
    op.drop_table("departments")
