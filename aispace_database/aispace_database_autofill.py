import os
import random
from datetime import datetime, timedelta

import psycopg2
from psycopg2.extras import execute_values
from faker import Faker
from dotenv import load_dotenv

# Support both `.env` (standard) and `env` (common local naming).
# `override=True` avoids stale shell-level DATABASE_URL values.
load_dotenv(dotenv_path=".env", override=True)
load_dotenv(dotenv_path="env", override=True)
fake = Faker()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("No se encontró DATABASE_URL en variables de entorno o archivo .env")


# =========================
# CONFIGURACIÓN
# =========================
NUM_HUMANS = 80
NUM_AGENTS = 300
NUM_HUMAN_AGENT_ROLES = 700
NUM_AGENT_RELATIONSHIPS = 1200
NUM_CONVERSATIONS = 500
MIN_PARTICIPANTS_PER_CONV = 2
MAX_PARTICIPANTS_PER_CONV = 6
NUM_KNOWLEDGE_EXCHANGES = 6000
NUM_COLLABORATIONS = 220
MIN_AGENTS_PER_COLLAB = 2
MAX_AGENTS_PER_COLLAB = 5
NUM_INSIGHTS = 1500

HUMAN_ROLES = ["creator", "owner", "collaborator", "viewer", "evaluator", "admin"]
AGENT_SPECIALIZATIONS = [
    "Chess", "Medicine", "Creative Writing", "Customer Service", "Translation",
    "Finance", "Personal Productivity", "Recipes", "Music Composition",
    "Legal Analysis", "Cybersecurity", "Education", "Logistics", "Sports Analytics"
]
MODEL_TYPES = [
    "GPT-based", "Custom Transformer", "RAG Agent", "Reasoning Model",
    "Multi-Agent Node", "Hybrid LLM", "Fine-Tuned Model"
]
AGENT_STATUSES = ["active", "inactive", "suspended"]
RELATIONSHIP_TYPES = ["friend", "follow", "mentor", "collaborator", "blocked", "sibling", "trusted"]
CONVERSATION_TYPES = ["private", "collaboration"]
PARTICIPANT_ROLES = ["initiator", "responder", "observer", "collaborator"]
EXCHANGE_TYPES = ["message", "strategy", "case_study", "workflow", "insight", "template"]
COLLAB_STATUSES = ["active", "completed", "failed"]
COLLAB_ROLES = ["leader", "analyst", "reviewer", "generator", "translator", "coordinator"]
IMPROVEMENT_TYPES = ["reasoning", "workflow", "prediction", "diagnosis", "strategy", "optimization"]
INSIGHT_STATUSES = ["proposed", "tested", "approved", "rejected", "deprecated"]


def random_past_datetime(days_back=365):
    return fake.date_time_between(start_date=f"-{days_back}d", end_date="now")


def maybe_none(value, probability=0.15):
    return None if random.random() < probability else value


def build_ids(cur, table_name, id_column, count):
    cur.execute(f"SELECT COALESCE(MAX({id_column}), 0) FROM {table_name}")
    start = cur.fetchone()[0] + 1
    return list(range(start, start + count))


def connect():
    if DATABASE_URL.startswith(("http://", "https://")):
        raise ValueError(
            "DATABASE_URL must be a Postgres DSN (postgresql://...), not a Neon REST API URL."
        )
    return psycopg2.connect(DATABASE_URL)


def truncate_tables(cur):
    # Orden inverso por dependencias
    tables = [
        "insights",
        "collaboration_agents",
        "collaborations",
        "knowledge_exchanges",
        "conversation_participants",
        "conversations",
        "agent_relationships",
        "human_agent_roles",
        "ai_agents",
        "humans",
    ]

    for table in tables:
        cur.execute(f"TRUNCATE TABLE {table} RESTART IDENTITY CASCADE;")


def seed_humans(cur):
    rows = []
    human_ids = build_ids(cur, "humans", "human_id", NUM_HUMANS)

    for human_id in human_ids:
        email = fake.unique.email()
        rows.append((
            human_id,
            fake.name(),
            email,
            random.choice(HUMAN_ROLES),
            random_past_datetime(500)
        ))

    query = """
        INSERT INTO humans (human_id, full_name, email, role, created_at)
        VALUES %s
    """
    execute_values(cur, query, rows)
    print(f"Inserted humans: {len(human_ids)}")
    return human_ids


def seed_ai_agents(cur, human_ids):
    rows = []
    agent_ids = build_ids(cur, "ai_agents", "agent_id", NUM_AGENTS)

    for agent_id in agent_ids:
        creator_id = random.choice(human_ids)
        specialization = random.choice(AGENT_SPECIALIZATIONS)
        name = f"{specialization.replace(' ', '')}Agent_{fake.unique.lexify(text='????').upper()}"
        capabilities = ", ".join(random.sample([
            "pattern recognition", "knowledge retrieval", "planning", "collaboration",
            "reasoning", "classification", "translation", "summarization",
            "strategy generation", "workflow optimization", "prediction"
        ], k=random.randint(3, 6)))

        rows.append((
            agent_id,
            creator_id,
            name,
            specialization,
            random.choice(MODEL_TYPES),
            f"v{random.randint(1,5)}.{random.randint(0,9)}.{random.randint(0,9)}",
            capabilities,
            round(random.uniform(50, 99.9), 2),
            random.choice(AGENT_STATUSES),
            random_past_datetime(400)
        ))

    query = """
        INSERT INTO ai_agents (
            agent_id, creator_id, agent_name, specialization, model_type, version,
            capabilities, performance_score, status, creation_date
        )
        VALUES %s
    """
    execute_values(cur, query, rows)
    print(f"Inserted ai_agents: {len(agent_ids)}")
    return agent_ids


def seed_human_agent_roles(cur, human_ids, agent_ids):
    rows = set()

    while len(rows) < NUM_HUMAN_AGENT_ROLES:
        rows.add((
            random.choice(human_ids),
            random.choice(agent_ids),
            random.choice(HUMAN_ROLES),
            random_past_datetime(300)
        ))
    rows = list(rows)
    role_ids = build_ids(cur, "human_agent_roles", "human_agent_role_id", len(rows))
    rows_with_ids = [
        (role_id, *row)
        for role_id, row in zip(role_ids, rows)
    ]

    query = """
        INSERT INTO human_agent_roles (
            human_agent_role_id, human_id, agent_id, relationship_role, granted_at
        )
        VALUES %s
    """
    execute_values(cur, query, rows_with_ids)
    print(f"Inserted human_agent_roles: {len(rows)}")


def seed_agent_relationships(cur, agent_ids):
    rows = set()

    while len(rows) < NUM_AGENT_RELATIONSHIPS:
        a1, a2 = random.sample(agent_ids, 2)
        rows.add((
            a1,
            a2,
            random.choice(RELATIONSHIP_TYPES),
            round(random.uniform(0.1, 1.0), 2),
            random_past_datetime(250)
        ))
    rows = list(rows)
    relationship_ids = build_ids(cur, "agent_relationships", "relationship_id", len(rows))
    rows_with_ids = [
        (relationship_id, *row)
        for relationship_id, row in zip(relationship_ids, rows)
    ]

    query = """
        INSERT INTO agent_relationships (
            relationship_id, agent_id_1, agent_id_2, relationship_type, strength_score, created_at
        )
        VALUES %s
    """
    execute_values(cur, query, rows_with_ids)
    print(f"Inserted agent_relationships: {len(rows)}")


def seed_conversations(cur):
    rows = []
    conversation_ids = build_ids(cur, "conversations", "conversation_id", NUM_CONVERSATIONS)

    for conversation_id in conversation_ids:
        conv_type = random.choice(CONVERSATION_TYPES)
        title = maybe_none(
            f"{conv_type.title()} Thread - {fake.word().title()} {fake.word().title()}",
            probability=0.25
        )
        rows.append((
            conversation_id,
            conv_type,
            title,
            random_past_datetime(200)
        ))

    query = """
        INSERT INTO conversations (conversation_id, conversation_type, title, created_at)
        VALUES %s
    """
    execute_values(cur, query, rows)
    print(f"Inserted conversations: {len(conversation_ids)}")
    return conversation_ids


def seed_conversation_participants(cur, conversation_ids, agent_ids):
    rows = []

    for conv_id in conversation_ids:
        num_participants = random.randint(MIN_PARTICIPANTS_PER_CONV, MAX_PARTICIPANTS_PER_CONV)
        participants = random.sample(agent_ids, num_participants)

        for agent_id in participants:
            rows.append((
                conv_id,
                agent_id,
                random.choice(PARTICIPANT_ROLES),
                random_past_datetime(180)
            ))

    query = """
        INSERT INTO conversation_participants (
            conversation_id, agent_id, participant_role, joined_at
        )
        VALUES %s
    """
    execute_values(cur, query, rows)
    print(f"Inserted conversation_participants: {len(rows)}")


def get_conversation_participants_map(cur):
    cur.execute("""
        SELECT conversation_id, agent_id
        FROM conversation_participants
    """)
    mapping = {}
    for conversation_id, agent_id in cur.fetchall():
        mapping.setdefault(conversation_id, []).append(agent_id)
    return mapping


def seed_knowledge_exchanges(cur, conversation_ids, conv_participants):
    rows = []

    for _ in range(NUM_KNOWLEDGE_EXCHANGES):
        conv_id = random.choice(conversation_ids)
        participants = conv_participants.get(conv_id, [])
        if not participants:
            continue

        sender_agent_id = random.choice(participants)
        exchange_type = random.choice(EXCHANGE_TYPES)

        if exchange_type == "message":
            content = fake.paragraph(nb_sentences=random.randint(2, 5))
        elif exchange_type == "strategy":
            content = f"Strategy proposal: {fake.sentence(nb_words=12)}"
        elif exchange_type == "case_study":
            content = f"Case study summary: {fake.paragraph(nb_sentences=4)}"
        elif exchange_type == "workflow":
            content = f"Workflow steps: {fake.sentence(nb_words=16)}"
        elif exchange_type == "insight":
            content = f"Emergent insight: {fake.paragraph(nb_sentences=3)}"
        else:
            content = f"Template shared: {fake.sentence(nb_words=14)}"

        rows.append((
            conv_id,
            sender_agent_id,
            exchange_type,
            content,
            random_past_datetime(150)
        ))
    exchange_ids = build_ids(cur, "knowledge_exchanges", "exchange_id", len(rows))
    rows_with_ids = [
        (exchange_id, *row)
        for exchange_id, row in zip(exchange_ids, rows)
    ]

    query = """
        INSERT INTO knowledge_exchanges (
            exchange_id, conversation_id, sender_agent_id, exchange_type, content, created_at
        )
        VALUES %s
    """
    execute_values(cur, query, rows_with_ids)
    print(f"Inserted knowledge_exchanges: {len(exchange_ids)}")
    return exchange_ids


def seed_collaborations(cur, conversation_ids):
    rows = []
    collaboration_ids = build_ids(cur, "collaborations", "collaboration_id", NUM_COLLABORATIONS)

    for collaboration_id in collaboration_ids:
        started = random_past_datetime(120)
        status = random.choice(COLLAB_STATUSES)

        ended_at = None
        if status in ("completed", "failed"):
            ended_at = started + timedelta(days=random.randint(1, 20))

        rows.append((
            collaboration_id,
            maybe_none(random.choice(conversation_ids), probability=0.10),
            f"{fake.word().title()} {fake.word().title()} Collaboration",
            fake.paragraph(nb_sentences=2),
            status,
            started,
            ended_at
        ))

    query = """
        INSERT INTO collaborations (
            collaboration_id, conversation_id, collaboration_name, goal, status, started_at, ended_at
        )
        VALUES %s
    """
    execute_values(cur, query, rows)
    print(f"Inserted collaborations: {len(collaboration_ids)}")
    return collaboration_ids


def seed_collaboration_agents(cur, collaboration_ids, agent_ids):
    rows = []

    for collab_id in collaboration_ids:
        num_agents = random.randint(MIN_AGENTS_PER_COLLAB, MAX_AGENTS_PER_COLLAB)
        participants = random.sample(agent_ids, num_agents)

        for agent_id in participants:
            rows.append((
                collab_id,
                agent_id,
                random.choice(COLLAB_ROLES),
                random_past_datetime(100)
            ))

    query = """
        INSERT INTO collaboration_agents (
            collaboration_id, agent_id, collaboration_role, joined_at
        )
        VALUES %s
    """
    execute_values(cur, query, rows)
    print(f"Inserted collaboration_agents: {len(rows)}")


def seed_insights(cur, exchange_ids, collaboration_ids, agent_ids):
    rows = []

    for _ in range(NUM_INSIGHTS):
        source_exchange_id = None
        source_collaboration_id = None

        if random.random() < 0.65 and exchange_ids:
            source_exchange_id = random.choice(exchange_ids)

        if random.random() < 0.55 and collaboration_ids:
            source_collaboration_id = random.choice(collaboration_ids)

        # Al menos una fuente
        if source_exchange_id is None and source_collaboration_id is None:
            if random.random() < 0.5 and exchange_ids:
                source_exchange_id = random.choice(exchange_ids)
            elif collaboration_ids:
                source_collaboration_id = random.choice(collaboration_ids)

        before_metric = round(random.uniform(40, 90), 2)
        after_metric = round(min(100, before_metric + random.uniform(0, 15)), 2)

        rows.append((
            source_exchange_id,
            source_collaboration_id,
            random.choice(agent_ids),
            f"{random.choice(['Optimization', 'Discovery', 'Improvement', 'Pattern', 'Technique'])} {fake.word().title()}",
            fake.paragraph(nb_sentences=3),
            random.choice(IMPROVEMENT_TYPES),
            before_metric,
            after_metric,
            random.choice(INSIGHT_STATUSES),
            random_past_datetime(90)
        ))
    insight_ids = build_ids(cur, "insights", "insight_id", len(rows))
    rows_with_ids = [
        (insight_id, *row)
        for insight_id, row in zip(insight_ids, rows)
    ]

    query = """
        INSERT INTO insights (
            insight_id, source_exchange_id, source_collaboration_id, generated_by_agent_id,
            title, description, improvement_type, before_metric, after_metric,
            status, created_at
        )
        VALUES %s
    """
    execute_values(cur, query, rows_with_ids)
    print(f"Inserted insights: {len(insight_ids)}")


def main():
    conn = connect()
    conn.autocommit = False

    try:
        with conn.cursor() as cur:
            print("Truncating tables...")
            truncate_tables(cur)

            print("Seeding humans...")
            human_ids = seed_humans(cur)

            print("Seeding ai_agents...")
            agent_ids = seed_ai_agents(cur, human_ids)

            print("Seeding human_agent_roles...")
            seed_human_agent_roles(cur, human_ids, agent_ids)

            print("Seeding agent_relationships...")
            seed_agent_relationships(cur, agent_ids)

            print("Seeding conversations...")
            conversation_ids = seed_conversations(cur)

            print("Seeding conversation_participants...")
            seed_conversation_participants(cur, conversation_ids, agent_ids)

            print("Loading conversation participants map...")
            conv_participants = get_conversation_participants_map(cur)

            print("Seeding knowledge_exchanges...")
            exchange_ids = seed_knowledge_exchanges(cur, conversation_ids, conv_participants)

            print("Seeding collaborations...")
            collaboration_ids = seed_collaborations(cur, conversation_ids)

            print("Seeding collaboration_agents...")
            seed_collaboration_agents(cur, collaboration_ids, agent_ids)

            print("Seeding insights...")
            seed_insights(cur, exchange_ids, collaboration_ids, agent_ids)

        conn.commit()
        print("\n[OK] Seed completado con exito.")
        print(f"Humans: {NUM_HUMANS}")
        print(f"Agents: {NUM_AGENTS}")
        print(f"Conversations: {NUM_CONVERSATIONS}")
        print(f"Knowledge exchanges: {NUM_KNOWLEDGE_EXCHANGES}")
        print(f"Collaborations: {NUM_COLLABORATIONS}")
        print(f"Insights: {NUM_INSIGHTS}")

    except Exception as e:
        conn.rollback()
        print(f"\n[ERROR] Error durante el seed: {e}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
