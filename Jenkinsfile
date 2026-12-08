pipeline {
    agent any

    environment {
        IMAGE = "cicd-flask:${BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Source code checked out'
            }
        }

        stage('Build') {
            steps {
                sh 'docker build -t $IMAGE .'
            }
        }

        stage('Test') {
            steps {
                sh '''
                    docker run -d \
                      --name flask-test \
                      -p 5002:5000 \
                      $IMAGE

                    sleep 3

                    curl -f http://localhost:5002/health

                    docker rm -f flask-test
                '''
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    docker rm -f cicd-flask || true

                    docker run -d \
                      --name cicd-flask \
                      --restart unless-stopped \
                      -p 5000:5000 \
                      $IMAGE
                '''
            }
        }
        stage('Cleanup') {
            steps {
                sh 'docker image prune -f'
            }
        }
     }
}
