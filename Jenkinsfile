
pipeline {
    agent any

    environment {
        IMAGE_NAME = "deploymate-app"
    }

    stages {

        stage("Checkout") {
            steps {
                checkout scm
            }
        }

        stage("Install Dependencies") {
            steps {
                sh """
                    python3 -m venv venv
                    venv/bin/pip install -r requirements.txt
                """
            }
        }

        stage("Run Tests") {
            steps {
                sh """
                    echo "Checking application directory"
                    ls -la app

                    echo "Running tests"
                    PYTHONPATH="$WORKSPACE" venv/bin/python -m pytest
                """
            }
        }

        stage("Docker Build") {
            steps {
                sh """
                    docker build \
                    -t ${IMAGE_NAME}:${BUILD_NUMBER} \
                    -t ${IMAGE_NAME}:latest \
                    .
                """
            }
        }
    }

    post {
        success {
            echo "DeployMate CI pipeline completed successfully!"
        }

        failure {
            echo "DeployMate pipeline failed!"
        }
    }
}
