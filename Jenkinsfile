pipeline {
    agent any

    options {
        timestamps()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Setup Python') {
            steps {
                sh '''
                    python3 --version
                    python3 -m venv .venv
                    . .venv/bin/activate
                    python -m pip install --upgrade pip
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    . .venv/bin/activate
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Run Tests') {
            steps {
                sh '''
                    . .venv/bin/activate
                    mkdir -p reports/html logs
                    pytest --html=reports/html/report.html --self-contained-html
                '''
            }
        }

        stage('Archive Reports') {
            steps {
                sh '''
                    mkdir -p logs reports/html
                    touch logs/system.log
                '''
                archiveArtifacts artifacts: 'reports/html/report.html, logs/system.log', allowEmptyArchive: true
            }
        }
    }
}
