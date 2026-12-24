// Runs once at Jenkins start-up: email settings and the pipeline job.
import hudson.plugins.emailext.ExtendedEmailPublisherDescriptor
import hudson.plugins.git.BranchSpec
import hudson.plugins.git.GitSCM
import jenkins.model.Jenkins
import jenkins.model.JenkinsLocationConfiguration
import org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition
import org.jenkinsci.plugins.workflow.job.WorkflowJob

def jenkins = Jenkins.get()

// Mail goes to Mailpit, a mail server on this machine (see jenkins/setup.sh).
def mail = jenkins.getDescriptorByType(ExtendedEmailPublisherDescriptor)
mail.mailAccount.address = 'jenkins@notice-board.local'
mail.mailAccount.smtpHost = 'localhost'
mail.mailAccount.smtpPort = '1025'
mail.defaultRecipients = 'developer@notice-board.local'
mail.save()
def location = JenkinsLocationConfiguration.get()
location.adminAddress = 'jenkins@notice-board.local'
location.save()
println 'notice-board: email configured'

if (!jenkins.getItem('notice-board')) {
    def job = jenkins.createProject(WorkflowJob, 'notice-board')
    def scm = new GitSCM('https://github.com/abdullahghaffar9/notice-board.git')
    scm.branches = [new BranchSpec('*/main')]
    job.definition = new CpsScmFlowDefinition(scm, 'Jenkinsfile')
    job.save()
    println 'notice-board: job created'
}
