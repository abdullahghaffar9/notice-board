pipeline {
    agent any

    triggers { githubPush() }

    options {
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
    }

    environment {
        WEB_PORT = '8081'
        HOME = "${WORKSPACE}"
    }

    stages {
        stage('Code Linting') {
            agent { docker { image 'python:3.12-slim'; reuseNode true } }
            steps {
                sh 'rm -rf reports .venv && mkdir -p reports'
                sh '''
                    python -m venv .venv
                    .venv/bin/pip install -q flake8==7.1.1
                    .venv/bin/flake8 --tee --output-file=reports/flake8.txt app selenium-tests
                    echo "Linting: no problems found"
                '''
            }
            post {
                always {
                    recordIssues enabledForFailure: true, tools: [flake8(pattern: 'reports/flake8.txt')]
                    archiveArtifacts artifacts: 'reports/flake8.txt', allowEmptyArchive: true
                }
            }
        }

        stage('Code Build') {
            agent { docker { image 'python:3.12-slim'; reuseNode true } }
            steps {
                sh '''
                    .venv/bin/pip install -q -r app/requirements.txt
                    .venv/bin/pip check
                    .venv/bin/python -m compileall -q app
                    cd app && ../.venv/bin/python -c "import app; print('Build: application imports correctly')"
                '''
            }
        }

        stage('Containerized Deployment') {
            steps {
                script { docker.build("notice-web:${BUILD_NUMBER}", 'app') }
                sh './deploy.sh "notice-web:$BUILD_NUMBER" "$WEB_PORT"'
            }
        }

        stage('Containerized Selenium Testing') {
            steps {
                script { docker.build('notice-tests', 'selenium-tests') }
                sh '''
                    docker rm -f notice-tests 2>/dev/null || true
                    result=0
                    docker run --name notice-tests --network notice-net notice-tests || result=$?
                    docker cp notice-tests:/reports/report.xml reports/report.xml
                    docker rm notice-tests
                    exit $result
                '''
            }
            post {
                always { junit 'reports/report.xml' }
            }
        }
    }

    post {
        always {
            script {
                // A failure before the tests still sends a report, saying they did not run.
                if (!fileExists('reports/report.xml')) {
                    writeFile file: 'reports/report.xml', text: '''<?xml version="1.0" encoding="utf-8"?>
<testsuites><testsuite name="selenium" tests="1" skipped="1" failures="0" errors="0">
<testcase classname="pipeline" name="selenium_tests"><skipped message="Not run: an earlier stage failed"/></testcase>
</testsuite></testsuites>
'''
                }
            }
            archiveArtifacts artifacts: 'reports/report.xml'
            emailext to: '$DEFAULT_RECIPIENTS',
                subject: "${JOB_NAME} build #${BUILD_NUMBER}: ${currentBuild.currentResult}",
                body: """Build number: ${BUILD_NUMBER}
Status: ${currentBuild.currentResult}
Build URL: ${BUILD_URL}

The Selenium test report (report.xml, JUnit XML) is attached.
""",
                attachmentsPattern: 'reports/report.xml'
        }
    }
}
