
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
                    docker rm -f flask-test || true

                    docker run -d \
                      --name flask-test \
                      -p 5002:5000 \
                      "$IMAGE"

                    for i in $(seq 1 10); do
                        if ! docker inspect -f '{{.State.Running}}' flask-test | grep -q true; then
                            echo "Application container exited!"
                            docker logs flask-test
                            exit 1
                        fi

                        if curl -fsS http://localhost:5002/health; then
                            echo "Application test passed"
                            exit 0
                        fi

                        sleep 2
                    done

                    echo "Application health check failed"
                    docker logs flask-test
                    exit 1
                '''
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    docker rm -f taskflow-previous || true

                    if docker container inspect taskflow >/dev/null 2>&1; then
                        docker stop taskflow
                        docker rename taskflow taskflow-previous

                    elif docker container inspect cicd-flask >/dev/null 2>&1; then
                        echo "Migrating old container name to taskflow..."
                        docker stop cicd-flask
                        docker rename cicd-flask taskflow-previous
                    fi

                    if docker run -d \
                        --name taskflow \
                        --restart unless-stopped \
                        -v task-data:/data \
                        -p 5000:5000 \
                        "$IMAGE"; then

                        DEPLOYED=0

                        for i in $(seq 1 10); do
                            if curl -fsS http://localhost:5000/health; then
                                DEPLOYED=1
                                break
                            fi
                            sleep 2
                        done

                        if [ "$DEPLOYED" -eq 1 ]; then
                            echo "TaskFlow deployment successful"
                            docker rm -f taskflow-previous || true
                            docker rm -f cicd-flask || true
                        else
                            echo "Deployment failed. Rolling back..."
                            docker logs taskflow || true
                            docker rm -f taskflow || true

                            if docker container inspect taskflow-previous >/dev/null 2>&1; then
                                docker rename taskflow-previous taskflow
                                docker start taskflow
                            fi

                            exit 1
                        fi

                    else
                        echo "Container startup failed. Rolling back..."

                        if docker container inspect taskflow-previous >/dev/null 2>&1; then
                            docker rename taskflow-previous taskflow
                            docker start taskflow
                        fi

                        exit 1
                    fi
                '''
            }
        }

        stage('Cleanup Old Images') {
            steps {
                sh '''
                    echo "Keeping the latest 3 application images..."

                    docker images cicd-flask \
                        --format '{{.Tag}}' |
                        grep -E '^[0-9]+$' |
                        sort -rn |
                        tail -n +4 |
                        while read tag; do
                            docker rmi "cicd-flask:$tag" || true
                        done

                    echo "Image cleanup completed"
                    docker images cicd-flask
                '''
            }
        }
    }

    post {
        success {
            echo '''
            =================================
                 PIPELINE SUCCESSFUL
            =================================
            Build: ${BUILD_NUMBER}
            Application: taskflow
            Status: Deployment completed
            =================================
            '''
        }

        failure {
            echo '''
            =================================
                 PIPELINE FAILED
            =================================
            Build: ${BUILD_NUMBER}
            Check the Jenkins console for errors.
            =================================
            '''
        }

        always {
            sh 'docker rm -f flask-test || true'
            echo "Pipeline execution finished. Build: ${BUILD_NUMBER}"
        }
    }
}

