pipeline {
    agent any

    stages {
        stage('Clone Repository') {
            steps {
                git branch: 'main', url: 'https://github.com/<YOUR_GITHUB_USERNAME>/aceest-fitness-gym.git'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh 'pip install -r requirements.txt'
            }
        }

        stage('Lint') {
            steps {
                sh 'flake8 app.py --max-line-length=120 --count --show-source --statistics'
            }
        }

        stage('Run Tests') {
            steps {
                sh 'pytest test_app.py -v'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t aceest-fitness-gym:latest .'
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
