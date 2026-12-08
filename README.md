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

Developer
    |
    v
GitHub Repository
    |
    +---- develop branch
    |         |
    |         v
    |    GitHub Actions
    |      - Pylint
    |      - Docker Image CI
    |
    +---- main branch
              |
              v
        Jenkins SCM Polling
              |
              v
           Checkout
              |
              v
          Docker Build
              |
              v
        Application Test
              |
         +----+----+
         |         |
        PASS      FAIL
         |         |
         v         v
       Deploy     Stop
         |
         v
    Running Container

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
- Report code quality issues.

### Docker Image CI

Workflow file: `.github/workflows/docker-image.yml`

Responsibilities:

- Check out source code.
- Build the Docker image.
- Verify that the image builds successfully.

## Application Details

The Flask application provides two endpoints:

| Endpoint | Description |
|---|---|
| / | Application welcome message |
| /health | Application health status |

Application port: 5000

## Docker Configuration

The application uses the official Python slim image.

The Dockerfile:

- Uses Python 3.13 slim.
- Installs dependencies from requirements.txt.
- Copies application source code.
- Exposes port 5000.
- Starts the Flask application.

## Jenkins CI/CD Pipeline

Jenkins monitors the GitHub repository using SCM polling.

Pipeline stages:

| Stage | Responsibility |
|---|---|
| Checkout | Retrieve source code |
| Build | Build Docker image |
| Test | Start a temporary container and verify application health |
| Deploy | Deploy the application container |
| Post Cleanup | Remove the temporary test container |

### Application Testing

Jenkins starts a temporary container on port 5002.

The pipeline verifies:

- Whether the application container is running.
- Whether the /health endpoint responds successfully.
- Whether the application starts without errors.

If testing fails, deployment is skipped.

### Deployment

After successful testing, Jenkins deploys the application with:

- Container name: cicd-flask
- Application port: 5000
- Restart policy: unless-stopped

## Run the Application Locally

### Build Docker Image

    docker build -t simple-cicd-pipeline .

### Start Container

    docker run -d \
      --name simple-cicd-pipeline \
      -p 5000:5000 \
      simple-cicd-pipeline

### Verify Application

    curl http://localhost:5000/
    curl http://localhost:5000/health

Expected health response:

    {"status":"healthy"}

### Stop Container

    docker rm -f simple-cicd-pipeline

## Key Concepts Demonstrated

- Git branching and version control.
- Automated Python linting.
- Docker image building.
- Jenkins pipeline automation.
- Container health checks.
- Deployment failure handling.
- Automated cleanup.
- Continuous Integration and Continuous Deployment.

## Repository

https://github.com/Aditya-Mac/simple-cicd-pipeline
