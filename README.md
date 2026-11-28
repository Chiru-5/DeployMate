# DeployMate 

**Automating application deployment and monitoring using Jenkins, Docker, and AWS.**

Deploying an application manually every time we make a code change can become repetitive. We have to pull the latest code, install dependencies, run tests, build the application, and deploy it again.

I built **DeployMate** to automate this process and understand how a CI/CD workflow works in a real deployment environment.

The project uses a Flask-based Task Manager application to demonstrate the complete workflow, from pushing code to GitHub to deploying it on an AWS EC2 instance.

## What does it do?

Whenever I push changes to my GitHub repository, a webhook triggers Jenkins automatically.

Jenkins then takes care of the following:

- Fetches the latest code from GitHub.
- Installs the required Python dependencies.
- Runs automated tests using Pytest.
- Builds a Docker image of the application.
- Connects to the EC2 instance through SSH and deploys the updated application.
- Checks whether the application is running properly.
- Removes unused Docker images after deployment.

I also integrated Amazon CloudWatch to monitor the EC2 instance and keep track of its resource usage.

## Technologies Used

| Technology | How I used it |
|---|---|
| Python & Flask | Built the Task Manager application |
| Pytest | Tested application functionality |
| Jenkins | Automated the CI/CD pipeline |
| Git & GitHub | Managed source code and triggered builds |
| Docker | Containerized the application |
| Docker Compose | Managed application and Nginx containers |
| Nginx | Configured as a reverse proxy |
| AWS EC2 | Hosted the deployed application |
| Amazon CloudWatch | Monitored CPU, memory, and disk usage |

## How the workflow works

1. I push a code change to GitHub.
2. GitHub sends a webhook notification to Jenkins.
3. Jenkins checks out the latest source code.
4. Dependencies are installed and automated tests are executed.
5. If the tests pass, Jenkins builds the Docker image.
6. Jenkins connects to the EC2 instance using SSH and updates the deployment.
7. A health check verifies that the application is responding.
8. CloudWatch collects infrastructure metrics from the EC2 instance.

## Project Structure

```text
DeployMate/
│
├── app/
│   ├── __init__.py
│   ├── routes.py
│   ├── models.py
│   └── templates/
│       └── index.html
│
├── tests/
│   └── test_app.py
│
├── jenkins/
│   └── Dockerfile
│
├── Dockerfile
├── docker-compose.yml
├── Jenkinsfile
├── requirements.txt
├── run.py
└── README.md
```

## Running the application locally

Want to try the application on your machine? Follow these steps.

**1. Clone the repository**

```bash
git clone https://github.com/Chiru-5/DeployMate.git
cd DeployMate
```

**2. Create a virtual environment**

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

On Linux/macOS:

```bash
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Start the application**

```bash
python run.py
```

Open `http://localhost:5000` in your browser.

## Running tests

I used Pytest to write automated tests for the application.

Run them using:

```bash
python -m pytest
```

## Running with Docker

The application and Nginx are configured through Docker Compose.

Build and start the containers:

```bash
docker compose up -d --build
```

Check the running containers:

```bash
docker compose ps
```

Stop the containers:

```bash
docker compose down
```

## Monitoring with CloudWatch

I integrated the Amazon CloudWatch Agent with the EC2 instance to collect system-level metrics.

The metrics are published under a custom CloudWatch namespace called `DeployMate`.

Currently, I monitor:

- CPU usage
- Memory usage
- Disk usage

I also created a CloudWatch dashboard named **DeployMate-Monitoring** to view these metrics in one place.

## What I learned

Working on DeployMate helped me understand how different DevOps tools fit together in an actual deployment workflow.

Some of the things I got hands-on experience with include:

- Creating Jenkins pipelines using a Jenkinsfile.
- Configuring GitHub webhooks to trigger builds automatically.
- Running automated tests as part of CI/CD.
- Building and managing Docker containers.
- Deploying applications on AWS EC2 through SSH.
- Configuring Nginx as a reverse proxy.
- Setting up CloudWatch Agent and monitoring infrastructure metrics.
- Troubleshooting deployment and pipeline failures.

## Future Improvements

There are still a few things I'd like to add:

- SNS notifications for monitoring alerts.
- Automatic rollback when a deployment fails.
- More application and integration tests.
- Security and vulnerability scanning in the pipeline.

## Author

**Chiru Chandan**

GitHub: [Chiru-5](https://github.com/Chiru-5)

---

*Built as an individual project to gain practical experience with CI/CD, Docker, AWS, and cloud monitoring.*