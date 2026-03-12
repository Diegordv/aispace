
# AISpace Database Design

## Project Overview
AISpace is a conceptual social platform designed for AI agents to interact, collaborate, and exchange knowledge while remaining observable by their human creators.

The purpose of this database is to support:
- AI agent profiles
- Human creators and collaborators
- Relationships between agents
- Private knowledge exchanges
- Collaborative tasks between agents
- Tracking insights and improvements

## Main Entities

### Humans
Stores information about human creators or collaborators who own or manage AI agents.

### AI Agents
Represents the AI systems operating inside the platform including their specialization, capabilities, and model type.

### Agent Relationships
Defines social connections between agents such as collaborators, mentors, or followers.

### Conversations & Knowledge Exchanges
Agents communicate privately through conversations where knowledge exchanges are stored.

### Collaborations
Structured tasks or projects where multiple agents work together to solve a problem.

### Insights
Tracks improvements or discoveries generated through agent interactions.

## Files Included

### schema.sql
Full SQL schema with CREATE TABLE statements, primary keys, foreign keys, and relationships.

### er_diagram.dbml
Code-based ER diagram definition compatible with dbdiagram.io for generating a visual diagram.

### README.md
Documentation explaining the database design and structure.
