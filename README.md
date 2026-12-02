# DeployMate – Automated CI/CD and Cloud Monitoring Platform

**Automating application deployment using Jenkins, Docker, and AWS.**

Deploying an application manually every time code changes can become repetitive and error-prone. Developers need to pull the latest code, install dependencies, run tests, build the application, and deploy it again.

I built **DeployMate** to automate this process and gain practical experience with CI/CD pipelines, containerization, cloud deployment, database integration, and infrastructure monitoring.

DeployMate uses a Flask-based Task Manager application to demonstrate an end-to-end deployment workflow, from source code management with GitHub to deployment on AWS EC2, with Amazon RDS for persistent database storage and CloudWatch for infrastructure monitoring.

---

## Table of Contents

1. Project Overview
2. Key Features
3. Technologies Used
4. System Architecture
5. CI/CD Workflow
6. Project Structure
7. Application and API
8. Database Architecture
9. Running the Application Locally
10. Running Automated Tests
11. Running with Docker Compose
12. AWS Deployment
13. Monitoring with Amazon CloudWatch
14. Useful Commands
15. Troubleshooting
16. What I Learned
17. Future Improvements
18. Author

---

## 1. Project Overview

DeployMate demonstrates how a developer's code changes can be automatically tested, containerized, deployed, and verified through a CI/CD pipeline.

The project consists of two main parts:

- **Task Manager Application:** A Flask application that provides task management functionality and demonstrates database integration.
- **DevOps Automation:** A Jenkins pipeline that automates testing, Docker builds, deployment to AWS EC2, and post-deployment health verification.

The production environment uses:

- AWS EC2 for application hosting.
- Amazon RDS MySQL for persistent database storage.
- Docker and Docker Compose for container management.
- Nginx as a reverse proxy.
- Amazon CloudWatch for infrastructure monitoring.

## 2. Key Features

- **Automated CI/CD Pipeline:** Uses Jenkins to automate application testing, Docker builds, and deployment.
- **Automated Testing:** Runs application tests using Pytest before deployment.
- **Docker Containerization:** Packages the Flask application using Docker.
- **Deployment on AWS EC2:** Deploys the application on an Ubuntu EC2 instance through SSH.
- **Reverse Proxy:** Uses Nginx to handle incoming HTTP requests and forward them to the Flask application.
- **Managed Database:** Uses Amazon RDS with MySQL to store application data.
- **Database Integration:** Uses Flask-SQLAlchemy to interact with the MySQL database.
- **Infrastructure Monitoring:** Uses the CloudWatch Agent to collect EC2 resource metrics.
- **Health Check:** Verifies application availability after deployment.
- **Automated Cleanup:** Removes unused Docker images on the EC2 instance after deployment.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.11 | Application development |
| Flask | Backend Task Manager application |
| Flask-SQLAlchemy | Database ORM and integration |
| MySQL 8.4 | Relational database |
| SQLite | Local fallback database |
| PyMySQL | MySQL database driver |
| Pytest | Automated application testing |
| Gunicorn | Production WSGI application server |
| Jenkins | CI/CD pipeline automation |
| Git & GitHub | Source code management |
| Docker | Application containerization |
| Docker Compose | Managing application and Nginx containers |
| Nginx | Reverse proxy |
| AWS EC2 | Application hosting |
| AWS RDS | Managed MySQL database |
| Amazon CloudWatch | Infrastructure monitoring |
| Linux / Ubuntu 24.04 | EC2 server environment |

---

## 4. System Architecture

### 4.1 High-Level Architecture

The following diagram illustrates how the different technologies work together in DeployMate.

```mermaid
flowchart TB
    DEV["Developer"]
    GIT["GitHub Repository"]
    JENKINS["Jenkins CI/CD<br/>Local Docker Container"]

    subgraph PIPELINE["CI/CD Pipeline"]
        CHECKOUT["Checkout Source Code"]
        INSTALL["Install Dependencies"]
        TEST["Run Pytest"]
        BUILD["Build Docker Image"]
    end

    SSH["SSH Connection"]
    
    subgraph AWS["AWS Cloud - us-east-1"]
        subgraph EC2["EC2 - Ubuntu 24.04"]
            COMPOSE["Docker Compose"]
            NGINX["Nginx Container<br/>Port 80"]
            APP["Flask + Gunicorn<br/>Port 5000"]
        end

        RDS[("Amazon RDS<br/>MySQL 8.4")]
        
        CW["CloudWatch Agent"]
        DASH["CloudWatch Dashboard"]
    end

    DEV -->|"git push"| GIT
    GIT -->|"Webhook / Manual Build Now"| JENKINS
    JENKINS --> CHECKOUT
    CHECKOUT --> INSTALL
    INSTALL --> TEST
    TEST --> BUILD
    BUILD --> SSH
    SSH --> EC2
    EC2 --> COMPOSE
    COMPOSE --> NGINX
    COMPOSE --> APP
    NGINX --> APP
    APP -->|"SQLAlchemy / MySQL"| RDS
    EC2 --> CW
    CW --> DASH
```

### 4.2 Application Request Flow

This diagram explains what happens when a user accesses the deployed application.

```mermaid
flowchart TD
    USER["User Browser"]
    NGINX["Nginx Reverse Proxy<br/>Port 80"]
    FLASK["Flask Application<br/>Gunicorn - Port 5000"]
    ORM["Flask-SQLAlchemy"]
    DB[("Amazon RDS MySQL<br/>Port 3306")]

    USER -->|"HTTP Request"| NGINX
    NGINX -->|"Forward Request"| FLASK
    FLASK --> ORM
    ORM -->|"SQL Query"| DB
    DB -->|"Query Result"| ORM
    ORM --> FLASK
    FLASK -->|"HTTP Response"| NGINX
    NGINX --> USER
```

**Request explanation:**

1. A user accesses the application through the EC2 public IP.
2. Nginx receives the incoming HTTP request on port 80.
3. Nginx forwards the request to the Flask application running through Gunicorn on port 5000.
4. Flask processes the request.
5. If database access is required, SQLAlchemy communicates with Amazon RDS MySQL.
6. The result is returned through Flask and Nginx to the user's browser.

### 4.3 CI/CD Pipeline Architecture

```mermaid
flowchart TD
    A["Developer Pushes Code"]
    B["GitHub Repository"]
    C["Jenkins Pipeline Triggered"]
    D["Checkout Source"]
    E["Create Python Virtual Environment"]
    F["Install Dependencies"]
    G["Run Pytest"]
    H{"Tests Passed?"}
    I["Build Docker Image on Jenkins"]
    J["Load SSH Credentials"]
    K["Connect to EC2"]
    L["Pull Latest Code from GitHub"]
    M["Docker Compose Build and Deploy"]
    N["Check Container Status"]
    O["HTTP Health Check"]
    P{"Deployment Successful?"}
    SUCCESS["Pipeline Success"]
    FAIL["Pipeline Failure"]

    A --> B --> C --> D --> E --> F --> G --> H
    H -->|"Yes"| I --> J --> K --> L --> M --> N --> O --> P
    H -->|"No"| FAIL
    P -->|"Yes"| SUCCESS
    P -->|"No"| FAIL
```

### 4.4 AWS Infrastructure Architecture

```mermaid
flowchart TB
    INTERNET["Internet / User Browser"]

    subgraph AWS["AWS - us-east-1"]
        subgraph EC2["EC2 Instance - Ubuntu"]
            NGINX["Nginx Container"]
            APP["Flask Application Container"]
            NGINX --> APP
        end

        subgraph RDS["Amazon RDS"]
            MYSQL[("MySQL Database<br/>deploymate")]
        end

        CW["CloudWatch Agent"]
        DASH["DeployMate-Monitoring Dashboard"]

        APP -->|"TCP 3306"| MYSQL
        EC2 --> CW
        CW --> DASH
    end

    INTERNET -->|"HTTP :80"| NGINX
```

**Important implementation detail:** Jenkins runs locally inside Docker, not on EC2. Jenkins builds a Docker image on the Jenkins host. During deployment, EC2 pulls the latest source code from GitHub and builds the application image again using Docker Compose. The current implementation does not push images to Docker Hub or another container registry.

---

## 5. CI/CD Workflow

DeployMate uses Jenkins to automate the deployment process.

### Step-by-step workflow

1. A developer makes changes to the application.
2. Changes are committed and pushed to the GitHub `main` branch.
3. A configured GitHub webhook can notify Jenkins to trigger the pipeline. Builds can also be started manually using Jenkins **Build Now**.
4. Jenkins checks out the latest source code.
5. Python dependencies are installed inside a virtual environment.
6. Automated tests are executed using Pytest.
7. If the tests pass, Jenkins builds a Docker image.
8. Jenkins connects to the EC2 instance using SSH credentials.
9. EC2 pulls the latest source code from GitHub.
10. Docker Compose rebuilds and starts the application and Nginx containers.
11. Jenkins checks the deployment by requesting the application's health endpoint.
12. Unused Docker images are cleaned up on EC2.

### Pipeline stages

| Stage | Description |
|---|---|
| Checkout | Retrieves the latest GitHub source code |
| Install Dependencies | Creates a Python virtual environment and installs requirements |
| Test | Executes automated Pytest tests |
| Docker Build | Builds the application Docker image on Jenkins |
| SSH Setup | Loads the EC2 private-key credential |
| Deploy | Connects to EC2 and updates the application |
| Docker Compose | Rebuilds and starts production services |
| Verification | Checks container status and application health |
| Cleanup | Removes unused Docker images on EC2 |

**Note:** The current implementation builds the Docker image in Jenkins and also builds the application image on EC2 through Docker Compose. It does not currently publish images to Docker Hub, Amazon ECR, or another container registry.

### GitHub Webhook and Jenkins

Jenkins is running locally, so a public webhook endpoint is needed for GitHub to notify it. The project uses an ngrok tunnel for this purpose.

The free ngrok URL may change when the tunnel is restarted. If it changes, the GitHub webhook URL must be updated. Jenkins **Build Now** can be used as a manual fallback.

---

## 6. Project Structure

```text
DeployMate/
│
├── app/
│   ├── __init__.py          # Flask app factory and database initialization
│   ├── routes.py            # Application routes and REST API
│   ├── models.py            # SQLAlchemy database models
│   └── templates/
│       └── index.html       # Task Manager UI
│
├── tests/
│   └── test_app.py          # Pytest test cases
│
├── jenkins/
│   └── Dockerfile           # Custom Jenkins image definition
│
├── nginx/
│   └── nginx.conf           # Nginx reverse proxy configuration
│
├── Dockerfile               # Flask application Docker image
├── docker-compose.yml       # Application and Nginx services
├── Jenkinsfile              # CI/CD pipeline definition
├── requirements.txt         # Python dependencies
├── run.py                   # Flask application entry point
├── .gitignore
└── README.md
```

The `.env` file is created locally and on EC2. It is intentionally not committed to GitHub because it contains database connection details.

---

## 7. Application and API

The Task Manager application is used as the sample workload for demonstrating the DevOps workflow.

It supports task creation, retrieval, updating, and deletion.

### API Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Displays the Task Manager interface |
| GET | `/health` | Checks application health |
| GET | `/api/tasks` | Retrieves all tasks |
| POST | `/api/tasks` | Creates a new task |
| PUT | `/api/tasks/<id>` | Updates an existing task |
| DELETE | `/api/tasks/<id>` | Deletes a task |

### Health Check

The `/health` endpoint is used by Jenkins to verify whether the application is responding after deployment.

Example response:

```json
{
  "service": "DeployMate",
  "status": "UP"
}
```

### Example API Request

Create a task:

```http
POST /api/tasks
Content-Type: application/json
```

```json
{
  "title": "Prepare DeployMate presentation"
}
```

---

## 8. Database Architecture

DeployMate uses a relational database to store Task Manager records.

The application uses **Flask-SQLAlchemy** as its ORM, allowing Python objects to interact with relational database tables.

### 8.1 Database Technologies

| Environment | Database | Purpose |
|---|---|---|
| Local development | MySQL 8.4 in Docker | Local development database |
| Production | Amazon RDS for MySQL 8.4 | Persistent production database |
| Fallback | SQLite | Used when `DATABASE_URL` is not configured |

The application reads its database connection from the `DATABASE_URL` environment variable.

### 8.2 Database Model

The application currently uses a `Task` model.

```python
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    title = db.Column(
        db.String(255),
        nullable=False
    )

    completed = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )
```

### 8.3 Database Table Structure

**Table name: `tasks`**

| Column | Data Type | Constraint | Description |
|---|---|---|---|
| `id` | INT | Primary Key, Auto Increment | Unique task ID |
| `title` | VARCHAR(255) | NOT NULL | Task description |
| `completed` | BOOLEAN | NOT NULL, Default FALSE | Task completion status |

### 8.4 Entity Relationship Diagram

The current application has one database table.

```mermaid
erDiagram
    TASKS {
        INT id PK
        VARCHAR title
        BOOLEAN completed
    }
```

There are currently no foreign-key relationships because the application does not implement multiple users or separate task-related tables.

### 8.5 Production Database – Amazon RDS

The production database is hosted using Amazon RDS for MySQL.

| Configuration | Value |
|---|---|
| RDS Instance Identifier | `deploymate-db` |
| Database Engine | MySQL 8.4 |
| Database Name | `deploymate` |
| Application Database User | `deploymate_user` |
| Endpoint | `deploymate-db.c2d6kcgw0ne6.us-east-1.rds.amazonaws.com` |
| Port | `3306` |
| AWS Region | `us-east-1` |

The Flask application connects to RDS using the application database user and the `DATABASE_URL` environment variable.

### 8.6 How the Application Connects to RDS

```mermaid
flowchart TD
    APP["Flask Application Container"]
    ENV["EC2 .env File<br/>DATABASE_URL"]
    SQL["SQLAlchemy ORM"]
    DRIVER["PyMySQL Driver"]
    SG["RDS Security Group<br/>Allows EC2 Security Group"]
    DB[("Amazon RDS MySQL<br/>deploymate database")]

    ENV --> APP
    APP --> SQL
    SQL --> DRIVER
    DRIVER -->|"TCP Port 3306"| SG
    SG --> DB
```

The connection process works as follows:

1. The Flask application reads `DATABASE_URL` from the EC2 environment.
2. SQLAlchemy uses the configured database connection.
3. PyMySQL provides the MySQL driver.
4. The application connects to the RDS endpoint over port `3306`.
5. The RDS security group permits connections from the EC2 security group.
6. SQLAlchemy executes queries against the `deploymate` database.

### 8.7 Database Configuration

The connection string is stored in an environment variable.

Example `.env` configuration:

```env
DATABASE_URL=mysql+pymysql://DB_USER:URL_ENCODED_PASSWORD@DB_ENDPOINT:3306/deploymate
```

Replace the placeholders with the appropriate local or production database details.

Do not commit `.env` to GitHub or share database passwords.

On EC2, the environment file is located in the project directory:

```bash
cd ~/DeployMate
nano .env
```

Restrict access to the file:

```bash
chmod 600 .env
```

**Important:** Do not overwrite an existing production `.env` file when deploying new application code. It contains runtime database configuration and should remain on EC2.

### 8.8 Inspecting the Production Database

To connect to the RDS database from EC2, use the MySQL client:

```bash
mysql -h deploymate-db.c2d6kcgw0ne6.us-east-1.rds.amazonaws.com \
-P 3306 \
-u DB_ADMIN_USER \
-p deploymate
```

The `-p` option prompts for the password.

Once connected, execute:

```sql
SHOW TABLES;
```

View the stored tasks:

```sql
SELECT id, title, completed FROM tasks;
```

Exit MySQL:

```sql
EXIT;
```

### 8.9 Why Amazon RDS?

Using RDS separates application hosting from database hosting.

- Database storage is managed independently of the application container.
- Application containers can be rebuilt without removing production task records.
- The database is accessible to the application through a controlled network connection.
- Database administration and application hosting are handled separately.

The production application uses RDS for persistent task storage. The Docker named volume in Compose is not the production task database.

---

## 9. Running the Application Locally

### Prerequisites

- Python 3.11+
- Git
- MySQL (if using MySQL locally)
- Docker Desktop (optional, for containerized execution)

### 9.1 Clone the Repository

```bash
git clone https://github.com/Chiru-5/DeployMate.git
cd DeployMate
```

### 9.2 Create a Virtual Environment

```bash
python -m venv venv
```

Activate on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Activate on Linux/macOS:

```bash
source venv/bin/activate
```

### 9.3 Install Dependencies

```bash
pip install -r requirements.txt
```

### 9.4 Configure Environment Variables

Create a `.env` file in the project root.

Example:

```env
DATABASE_URL=your_database_connection_string
```

For the local MySQL Docker configuration, the host port is `3307`, mapped to the MySQL container's port `3306`.

Example connection string format:

```env
DATABASE_URL=mysql+pymysql://DB_USER:URL_ENCODED_PASSWORD@127.0.0.1:3307/deploymate
```

The application also has a SQLite fallback when `DATABASE_URL` is not configured.

### 9.5 Start the Application

```bash
python run.py
```

Open:

```text
http://localhost:5000
```

---

## 10. Running Automated Tests

DeployMate uses Pytest to test application functionality.

Run the tests:

```bash
python -m pytest -v
```

The tests are also executed automatically as part of the Jenkins pipeline.

The currently verified Jenkins pipeline run completed with two tests passing.

---

## 11. Running with Docker Compose

The application and Nginx are configured using Docker Compose.

### Build and Start Containers

```bash
docker compose up -d --build
```

### Check Running Services

```bash
docker compose ps
```

### View Application Logs

```bash
docker logs deploymate-app
```

### View Nginx Logs

```bash
docker logs deploymate-nginx
```

### View Compose Logs

```bash
docker compose logs --tail 50
```

### Stop Containers

```bash
docker compose down
```

Avoid using `docker compose down -v` unless you intentionally want to remove the named volumes.

### Docker Compose Services

| Service | Container Name | Purpose |
|---|---|---|
| `app` | `deploymate-app` | Runs Flask through Gunicorn |
| `nginx` | `deploymate-nginx` | Reverse proxy and public HTTP entry point |

Nginx publishes port 80 on the host. The Flask application exposes port 5000 to the other Compose service rather than publishing it directly to the internet.

---

## 12. AWS Deployment

The production application is hosted on an Ubuntu EC2 instance.

### 12.1 AWS Infrastructure

| Resource | Configuration |
|---|---|
| AWS Region | `us-east-1` |
| EC2 Operating System | Ubuntu 24.04 |
| EC2 Instance Type | `t3.small` |
| EC2 Login User | `ubuntu` |
| Application Directory | `~/DeployMate` |
| RDS Instance | `deploymate-db` |
| RDS Engine | MySQL 8.4 |
| RDS Database | `deploymate` |

The EC2 public IPv4 address may change after stopping and starting the instance. Verify the current IP in the AWS Console before using it.

### 12.2 Connect to EC2

From Windows PowerShell:

```powershell
ssh -i "C:\Users\Dell\Downloads\deploymate-key.pem" ubuntu@EC2_PUBLIC_IP
```

Replace `EC2_PUBLIC_IP` with the current public IP address.

### 12.3 EC2 Security Group

The EC2 security group uses these inbound rules:

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 22 | TCP | Your public IP `/32` | SSH access |
| 80 | TCP | `0.0.0.0/0` | Public HTTP access |

SSH should not be exposed to the entire internet.

### 12.4 RDS Security Group

The RDS security group allows:

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 3306 | TCP | EC2 security group | MySQL connectivity |

The database should not be publicly accessible to arbitrary IP addresses.

### 12.5 Deployment Process

The Jenkins deployment stage performs the following operations:

```bash
cd ~/DeployMate
git pull origin main
docker compose up -d --build
docker compose ps
```

The application is then accessible through the EC2 public IP:

```text
http://EC2_PUBLIC_IP
```

### 12.6 Verify Application Health

From the EC2 terminal:

```bash
curl -f http://localhost/health
```

Expected response:

```json
{
  "service": "DeployMate",
  "status": "UP"
}
```

---

## 13. Monitoring with Amazon CloudWatch

The Amazon CloudWatch Agent is installed on the EC2 instance to collect system-level metrics.

### Monitoring Configuration

| Configuration | Value |
|---|---|
| CloudWatch Namespace | `DeployMate` |
| Dashboard Name | `DeployMate-Monitoring` |
| Monitored Resources | CPU, Memory, Disk |

### Monitoring Architecture

```mermaid
flowchart TD
    EC2["AWS EC2 Instance"]
    AGENT["CloudWatch Agent"]
    METRICS["CloudWatch Metrics<br/>Namespace: DeployMate"]
    DASH["DeployMate-Monitoring Dashboard"]

    EC2 --> AGENT
    AGENT --> METRICS
    METRICS --> DASH
```

### View the Dashboard

1. Open the AWS Management Console.
2. Select the `us-east-1` region.
3. Open CloudWatch.
4. Select **Dashboards**.
5. Open **DeployMate-Monitoring**.

The dashboard provides a centralized view of the configured EC2 CPU, memory, and disk metrics.

SNS notifications and automated alert delivery are not currently implemented.

---

## 14. Useful Commands

### Git Commands

```bash
git status
git add .
git commit -m "Describe your changes"
git push origin main
git log --oneline -5
```

### Jenkins Docker Container

Run from Windows PowerShell:

```powershell
docker start deploymate-jenkins
docker ps
docker logs --tail 50 deploymate-jenkins
```

Jenkins URL:

```text
http://localhost:8081
```

### EC2 Commands

Run from the EC2 terminal:

```bash
# Navigate to the project
cd ~/DeployMate

# Check running containers
docker ps

# Check all containers
docker ps -a

# Check Compose services
docker compose ps

# Check Docker images
docker images

# View application logs
docker logs --tail 30 deploymate-app

# View Nginx logs
docker logs --tail 20 deploymate-nginx

# Check application health
curl -f http://localhost/health

# Validate Compose configuration without printing resolved secrets
docker compose config --quiet
```

### Database Commands

Connect to MySQL:

```bash
mysql -h DB_ENDPOINT -P 3306 -u DB_ADMIN_USER -p deploymate
```

Inside MySQL:

```sql
SHOW TABLES;

SELECT id, title, completed FROM tasks;

EXIT;
```

### Jenkins Pipeline

1. Open `http://localhost:8081`.
2. Select the `DeployMate` job.
3. Click **Build Now**.
4. Open the latest build.
5. Select **Console Output** to inspect each pipeline stage.

---

## 15. Troubleshooting

| Issue | What to Check |
|---|---|
| Jenkins page not opening | Check `docker ps -a` and start `deploymate-jenkins` |
| GitHub push not triggering Jenkins | Check ngrok status and whether the webhook URL is current |
| Jenkins SSH connection failure | Verify EC2 public IP, SSH security group, username, and Jenkins credentials |
| `ssh-keyscan` failure | Check whether the EC2 IP in the Jenkinsfile is current |
| Jenkins tests failing | Inspect Console Output and run `python -m pytest -v` locally |
| Docker build failure | Check Docker daemon, Dockerfile, and requirements |
| EC2 application not running | Run `docker compose ps` and inspect application logs |
| Nginx 502 Bad Gateway | Check app container status and Nginx upstream configuration |
| Health check failure | Check application logs, Nginx logs, EC2 IP, and port 80 |
| RDS connection failure | Check `DATABASE_URL`, endpoint, port 3306, credentials, and security-group rules |
| Database records not persisting | Verify that the application is using the RDS connection rather than the SQLite fallback |
| CloudWatch graphs empty | Check CloudWatch Agent configuration, IAM permissions, namespace, and metric timestamps |

**Security reminder:** Avoid sharing the full output of `docker compose config`, because resolved environment variables may include database credentials. Use `docker compose config --quiet` for a safer configuration validation.


---

## 17. Future Improvements

- Integrate Amazon SNS for monitoring notifications.
- Implement automatic rollback when deployments fail.
- Add more unit and integration tests.
- Introduce security and vulnerability scanning into the CI/CD pipeline.
- Push versioned Docker images to Amazon ECR.
- Deploy the exact tested image from a container registry instead of rebuilding on EC2.
- Configure HTTPS using a domain name and TLS certificate.
- Add database migrations using Flask-Migrate/Alembic.
- Improve deployment automation and infrastructure configuration.
- Add a staging environment before production deployment.

---

## 18. Author

**Chiru Chandan**

GitHub: [Chiru-5](https://github.com/Chiru-5)

Project Repository: [DeployMate](https://github.com/Chiru-5/DeployMate)

