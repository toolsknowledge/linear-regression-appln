
pipeline {
    agent any

    environment {
        DOCKERHUB_USERNAME = 'YOUR_DOCKERHUB_USERNAME'
        IMAGE_NAME = 'linear-regression-api'
        DEV_HOST = 'DEV_PUBLIC_IP'
        DEV_USER = 'ubuntu'
        DEV_CONTAINER = 'linear-regression-dev'
        APP_PORT = '8000'
    }

    stages {

        // 1. Checkout Source Code
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        // 2. Python Syntax Validation
        stage('Python Syntax Check') {
            steps {
                sh 'python3 -m py_compile linear.py'
            }
        }

        // 3. Build Docker Image
        stage('Build Docker Image') {
            steps {
                script {
                    env.IMAGE_TAG = env.GIT_COMMIT.take(7)

                    sh """
                        sudo docker build \
                        -t ${DOCKERHUB_USERNAME}/${IMAGE_NAME}:${IMAGE_TAG} .
                    """
                }
            }
        }

        // 4. Docker Hub Login
        stage('Docker Hub Login') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_TOKEN'
                    )
                ]) {
                    sh '''
                        echo "$DOCKER_TOKEN" | sudo docker login \
                        -u "$DOCKER_USER" \
                        --password-stdin
                    '''
                }
            }
        }

        // 5. Push Image to Docker Hub
        stage('Push Docker Image') {
            steps {
                sh """
                    sudo docker push \
                    ${DOCKERHUB_USERNAME}/${IMAGE_NAME}:${IMAGE_TAG}
                """
            }
        }

        // 6. Deploy to DEV EC2
        stage('Deploy to DEV EC2') {
            steps {
                sshagent(credentials: ['dev-ec2-ssh']) {

                    // Pull latest image
                    sh """
                        ssh -o StrictHostKeyChecking=no \
                        ${DEV_USER}@${DEV_HOST} \
                        'sudo docker pull ${DOCKERHUB_USERNAME}/${IMAGE_NAME}:${IMAGE_TAG}'
                    """

                    // Stop and remove old container
                    sh """
                        ssh -o StrictHostKeyChecking=no \
                        ${DEV_USER}@${DEV_HOST} \
                        'sudo docker rm -f ${DEV_CONTAINER} || true'
                    """

                    // Start new container
                    sh """
                        ssh -o StrictHostKeyChecking=no \
                        ${DEV_USER}@${DEV_HOST} \
                        'sudo docker run -d \
                        --name ${DEV_CONTAINER} \
                        -p ${APP_PORT}:${APP_PORT} \
                        --restart unless-stopped \
                        ${DOCKERHUB_USERNAME}/${IMAGE_NAME}:${IMAGE_TAG}'
                    """
                }
            }
        }
    }


    post {

        success {
            echo 'CI/CD Pipeline Completed Successfully!'
            echo 'Docker image pushed and deployed to DEV EC2.'
        }

        failure {
            echo 'Pipeline Failed. Check Jenkins Console Output.'
        }

        always {
            sh 'sudo docker logout || true'
        }
    }
}
