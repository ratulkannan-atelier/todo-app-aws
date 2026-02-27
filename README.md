# Todo App | AWS Architecture Project

A cloud architecture project demonstrating how to deploy a stateless web application on AWS using EC2, Application Load Balancer, and RDS. The focus is on designing a scalable, production-ready infrastructure — the todo API serves as the application to deploy.

## Architecture

![AWS Architecture](AWS_ToDo.png)

### Design Decisions

- **Stateless application layer** — no session storage or local files, enabling horizontal scaling across multiple EC2 instances
- **Private subnets for compute and data** — EC2 and RDS are not directly internet-accessible
- **ALB in public subnet** — single entry point handling traffic distribution and health monitoring
- **Security group isolation** — ALB only accepts 80/443, EC2 only accepts 8080 from ALB, RDS only accepts DB traffic from EC2
- **Auto Scaling group** — instances scale based on demand
- **CloudWatch integration** — application logs to stdout, captured automatically for monitoring and alerting
- **Health check endpoint** — `GET /health` used by ALB to detect and remove unhealthy instances

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Compute | AWS EC2 (t3.micro) with Auto Scaling |
| Load Balancer | AWS Application Load Balancer |
| Database | AWS RDS — MySQL 8.0 / PostgreSQL 15 |
| Monitoring | AWS CloudWatch |
| Application | Python Flask + Gunicorn + SQLAlchemy |
| Frontend | Single-page HTML/CSS/JS (served by Flask) |

## Application

The todo API is a simple CRUD REST API built to be deployment-ready:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check for ALB |
| `GET` | `/todos` | List all todos |
| `POST` | `/todos` | Create a todo |
| `PUT` | `/todos/<id>` | Update a todo |
| `DELETE` | `/todos/<id>` | Delete a todo |

### Running Locally

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # Set DATABASE_URL
flask db upgrade
python run.py          # http://localhost:8080
```

## AWS Deployment

The `start.sh` script handles production startup — runs database migrations, then starts Gunicorn with 4 workers bound to `0.0.0.0:8080`.

### Security Groups

| Resource | Inbound Rule |
|----------|-------------|
| ALB | 80/443 from internet |
| EC2 | 8080 from ALB security group only |
| RDS | 3306/5432 from EC2 security group only |

### Key Infrastructure Details

- **VPC**: 10.0.0.0/16 with public and private subnets
- **ALB health check**: `GET /health` every 30s, 2 healthy / 3 unhealthy threshold
- **Connection pooling**: Optimized for RDS (pre-ping, hourly recycle, configurable pool size)
- **Logging**: All application output to stdout → CloudWatch Logs
