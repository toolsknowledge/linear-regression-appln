
pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    environment {
        DOCKERHUB_USERNAME = 'excelr'
        IMAGE_NAME = 'linear-regression-api'
        IMAGE_TAG = 'dev'

        DEV_SERVER = '98.87.222.42'
        DEV_CONTAINER = 'linear-regression-dev'
        DEV_CREDENTIALS = 'dev-ec2-ssh'

        PROD_SERVER = '184.196.108.10'
        PROD_CONTAINER = 'linear-regression-prod'
        PROD_CREDENTIALS = 'prod-ec2-ssh'
    }

    stages {

        stage('Checkout GitHub') {
            steps {
                checkout scm
            }
        }

        stage('Python Syntax Check') {
            steps {
                sh 'python3 -m py_compile linear.py'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh """
                    docker build \
                    -t ${DOCKERHUB_USERNAME}/${IMAGE_NAME}:${IMAGE_TAG} .
                """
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

                script {
                    env.IMAGE_DIGEST = sh(
                        script: "docker inspect --format='{{index .RepoDigests 0}}' ${DOCKERHUB_USERNAME}/${IMAGE_NAME}:${IMAGE_TAG}",
                        returnStdout: true
                    ).trim()
                }

                echo "Pushed image digest: ${IMAGE_DIGEST}"
            }
        }

        stage('Deploy to DEV EC2') {
            steps {
                sshagent(credentials: [DEV_CREDENTIALS]) {
                    sh """
                        ssh -o StrictHostKeyChecking=no \
                        ubuntu@${DEV_SERVER} \
                        'sudo docker pull ${IMAGE_DIGEST} &&
                         (sudo docker rm -f ${DEV_CONTAINER} || true) &&
                         sudo docker run -d \
                         --name ${DEV_CONTAINER} \
                         -p 8010:8010 \
                         --restart unless-stopped \
                         ${IMAGE_DIGEST}'
                    """
                }
            }
        }

        stage('Automated API Testing') {
            steps {
                sh '''
                    docker run --rm \
                        -e BASE_URL=http://98.87.222.42:8010 \
                        -v "$WORKSPACE:/tests" \
                        -w /tests \
                        python:3.12.7-slim \
                        sh -c "pip install --no-cache-dir pytest httpx && pytest -v test_api.py"
                '''
            }
        }

        // NEW STAGE: MANUAL APPROVAL BEFORE PROD
        stage('Manual Approval for PROD') {
            steps {
                timeout(time: 30, unit: 'MINUTES') {
                    input(
                        message: 'DEV deployment and API tests passed. Approve deployment to PROD?',
                        ok: 'Approve PROD Deployment'
                    )
                }
            }
        }

        stage('Deploy to PROD EC2') {
            steps {
                sshagent(credentials: [PROD_CREDENTIALS]) {
                    sh """
                        ssh -o StrictHostKeyChecking=no \
                        ubuntu@${PROD_SERVER} \
                        'sudo docker pull ${IMAGE_DIGEST} &&
                         (sudo docker rm -f ${PROD_CONTAINER} || true) &&
                         sudo docker run -d \
                         --name ${PROD_CONTAINER} \
                         -p 8010:8010 \
                         --restart unless-stopped \
                         ${IMAGE_DIGEST}'
                    """
                }
            }
        }

        stage('PROD Smoke Testing') {
            steps {
                sh '''
                    docker run --rm \
                        -e BASE_URL=http://184.196.108.10:8010 \
                        -v "$WORKSPACE:/tests" \
                        -w /tests \
                        python:3.12.7-slim \
                        sh -c "pip install --no-cache-dir pytest httpx && pytest -v test_api.py"
                '''
            }
        }
    }

    post {
        success {
            echo 'CI/CD SUCCESS: DEV and PROD deployment completed.'
        }

        failure {
            echo 'CI/CD FAILED. Check Console Output.'
        }

        always {
            sh 'docker logout || true'
        }
    }
}
