
pipeline {
    agent any

    environment {
        DOCKERHUB_USERNAME = 'excelr'
        IMAGE_NAME = 'linear-regression-api'
        IMAGE_TAG = 'dev'

        DEV_SERVER = '98.87.222.42'
        DEV_CONTAINER = 'linear-regression-dev'
        DEV_CREDENTIALS = 'dev-ec2-ssh'
    }

    stages {

        stage('Checkout GitHub') {
            steps {
                checkout scm
                echo 'GitHub source code checked out successfully'
            }
        }

        stage('Python Syntax Check') {
            steps {
                sh 'python3 -m py_compile linear.py'
                echo 'Python syntax check completed'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh """
                    docker build \
                    -t ${DOCKERHUB_USERNAME}/${IMAGE_NAME}:${IMAGE_TAG} .
                """
                echo 'Docker image built successfully'
            }
        }

        stage('Docker Hub Login and Push') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_TOKEN'
                    )
                ]) {
                    sh '''
                        set -e

                        echo "$DOCKER_TOKEN" | docker login \
                        -u "$DOCKER_USER" --password-stdin

                        docker push "$DOCKER_USER/linear-regression-api:dev"

                        docker logout
                    '''
                }
            }
        }

        stage('Deploy to DEV EC2') {
            steps {
                sshagent(credentials: [DEV_CREDENTIALS]) {

                    sh """
                        set -e

                        ssh -o StrictHostKeyChecking=no \
                        ubuntu@${DEV_SERVER} \
                        "sudo docker pull ${DOCKERHUB_USERNAME}/${IMAGE_NAME}:dev &&
                         (sudo docker rm -f ${DEV_CONTAINER} || true) &&
                         sudo docker run -d \
                         --name ${DEV_CONTAINER} \
                         -p 8010:8010 \
                         --restart unless-stopped \
                         ${DOCKERHUB_USERNAME}/${IMAGE_NAME}:dev"
                    """

                    echo 'DEV EC2 deployment completed successfully'
                }
            }
        }
    }

    post {
        success {
            echo 'CI/CD Pipeline SUCCESS!'
            echo 'Latest Docker image pushed and DEV deployment completed.'
        }

        failure {
            echo 'CI/CD Pipeline FAILED. Check Console Output.'
        }

        always {
            sh 'docker logout || true'
        }
    }
}
