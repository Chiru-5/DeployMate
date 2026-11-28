
pipeline {
    agent any

    environment {
        IMAGE_NAME = 'deploymate-app'
        EC2_HOST = '184.198.172.181'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv venv
                    venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Run Tests') {
            steps {
                sh '''
                    echo "Checking application directory"
                    ls -la app

                    echo "Running tests"
                    PYTHONPATH="$WORKSPACE" venv/bin/python -m pytest
                '''
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    docker build \
                    -t ${IMAGE_NAME}:${BUILD_NUMBER} \
                    -t ${IMAGE_NAME}:latest \
                    .
                '''
            }
        }

        stage('Deploy to EC2') {
            steps {
                withCredentials([
                    file(
                        credentialsId: 'deploymate-ec2-key',
                        variable: 'SSH_KEY'
                    )
                ]) {
                    sh '''
                        mkdir -p ~/.ssh
                        chmod 700 ~/.ssh

                        ssh-keyscan -H "$EC2_HOST" >> ~/.ssh/known_hosts
                        chmod 600 ~/.ssh/known_hosts

                        ssh -i "$SSH_KEY" \
                            -o BatchMode=yes \
                            -o StrictHostKeyChecking=yes \
                            ubuntu@"$EC2_HOST" '
                                set -e
                                cd ~/DeployMate
                                git pull origin main
                                docker compose up -d --build
                                docker compose ps
                            '
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'DeployMate CI/CD pipeline completed successfully!'
        }

        failure {
            echo 'DeployMate pipeline failed!'
        }
    }
}
