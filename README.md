
# Simple CI/CD Pipeline

## Project Overview

This project demonstrates a CI/CD pipeline for a Python Flask application using Git, GitHub Actions, Jenkins and Docker.

The pipeline automates Python code quality checks, Docker image builds, application testing and deployment.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Application runtime |
| Flask | Web framework |
| Git | Version control |
| GitHub | Source code management |
| GitHub Actions | Automated CI checks |
| Pylint | Python code analysis |
| Docker | Application containerization |
| Jenkins | CI/CD automation |

## Architecture

```mermaid
flowchart TD
    A[Developer] --> B[GitHub Repository]
    B --> C[develop branch]
    C --> D[GitHub Actions]
    D --> E[Pylint]
    D --> F[Docker Image CI]
    E --> G[Review and Merge]
    F --> G
    G --> H[main branch]
    H --> I[Jenkins SCM Polling]
    I --> J[Checkout]
    J --> K[Docker Build]
    K --> L[Application Test]
    L -->|PASS| M[Deploy]
    L -->|FAIL| N[Stop Pipeline]
    M --> O[TaskFlow Container]
    O --> P[Persistent SQLite Data]
```

## Git Branching Strategy

Two branches are maintained:

- develop: Development and code changes.
- main: Main integration and deployment branch.

Development workflow:

1. Make code changes in develop.
2. Push changes to GitHub.
3. GitHub Actions runs the configured checks.
4. Review and merge changes into main.
5. Jenkins detects changes on main and starts the pipeline.

## GitHub Actions

Two workflows are configured.

### Python Lint - Pylint

Workflow file: `.github/workflows/pylint.yml`

Responsibilities:

- Set up Python.
- Install application dependencies.
- Install Pylint.
- Analyze Python source files.
- Run application unit tests.
- Report code quality issues.

### Docker Image CI

Workflow file: `.github/workflows/docker-image.yml`

Responsibilities:

- Check out source code.
- Build the Docker image.
- Verify that the image builds successfully.

## Application Details

TaskFlow is a Flask-based task management application with:

- Task creation and deletion.
- Task status updates.
- Search by task title.
- Filtering by task status.
- Dashboard summary cards.
- SQLite database persistence.

Application port: 5000

Health endpoint: `/health`

## Docker Configuration

The application uses the official Python slim image.

The Dockerfile:

- Uses Python 3.13 slim.
- Installs dependencies from requirements.txt.
- Copies application source code and frontend files.
- Creates the data directory.
- Exposes port 5000.
- Uses `/data` for persistent application data.
- Starts the Flask application.

## Jenkins CI/CD Pipeline

Jenkins monitors the GitHub repository using SCM polling.

Pipeline stages:

| Stage | Responsibility |
|---|---|
| Checkout | Retrieve source code |
| Build | Build Docker image |
| Test | Start a temporary container and verify application health |
| Deploy | Deploy the TaskFlow container |
| Cleanup Old Images | Retain the latest three application images |

### Application Testing

Jenkins starts a temporary container named `flask-test` on port 5002.

The pipeline verifies:

- Whether the application container is running.
- Whether the `/health` endpoint responds successfully.
- Whether the application starts without errors.

If testing fails, deployment is skipped.

The temporary test container is removed after pipeline execution.

### Deployment

After successful testing, Jenkins deploys the application with:

| Configuration | Value |
|---|---|
| Container name | `taskflow` |
| Previous container name | `taskflow-previous` |
| Docker image | `cicd-flask:<BUILD_NUMBER>` |
| Application port | 5000 |
| Restart policy | `unless-stopped` |
| Database volume | `task-data:/data` |

### Rollback

If deployment fails:

- The failed TaskFlow container is removed.
- The previous container is restored.
- The previous container is restarted.

### Persistent Storage

The application uses a Docker named volume:

`task-data`

The volume stores the SQLite database at `/data`.

Application data remains available across container replacements and deployments.

## Run the Application Locally

### Build Docker Image

    docker build -t simple-cicd-pipeline .

### Start Container

    docker run -d \
      --name simple-cicd-pipeline \
      -p 5000:5000 \
      simple-cicd-pipeline

### Verify Application

    curl http://localhost:5000/health

Expected health response:

    {"status":"healthy"}

### Stop Container

    docker rm -f simple-cicd-pipeline

## Key Concepts Demonstrated

- Git branching and version control.
- Automated Python linting and unit testing.
- Docker image building.
- Jenkins pipeline automation.
- Container health checks.
- Deployment failure handling and rollback.
- Persistent Docker volumes.
- Automated image cleanup.
- Continuous Integration and Continuous Deployment.

## Repository

https://github.com/Aditya-Mac/simple-cicd-pipeline

