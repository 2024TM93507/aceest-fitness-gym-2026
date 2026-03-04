pipeline {
    agent any

    stages {
        stage('Clone Repository') {
            steps {
                git branch: 'main', url: 'https://github.com/2024TM93507/aceest-fitness-gym.git'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh 'pip3 install -r requirements.txt'
            }
        }

        stage('Lint') {
            steps {
                sh 'python3 -m flake8 app.py --max-line-length=120 --count --show-source --statistics'
            }
        }

        stage('Run Tests') {
            steps {
                sh 'python3 -m pytest test_app.py -v'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh """
                    export DOCKER_CONFIG=/tmp/.docker
                    mkdir -p /tmp/.docker
                    echo '{}' > /tmp/.docker/config.json
                    /usr/local/bin/docker build -t aceest-fitness-gym:latest .
                """
            }
        }
    }

    post {
        success {
            echo 'BUILD SUCCESSFUL - All stages passed.'
        }
        failure {
            echo 'BUILD FAILED - Check the logs above.'
        }
    }
}
