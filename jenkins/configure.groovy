// Runs once at Jenkins start-up: email settings and the pipeline job.
import com.cloudbees.plugins.credentials.CredentialsProvider
import com.cloudbees.plugins.credentials.common.StandardUsernamePasswordCredentials
import hudson.plugins.emailext.ExtendedEmailPublisherDescriptor
import hudson.plugins.git.BranchSpec
import hudson.plugins.git.GitSCM
import jenkins.model.Jenkins
import jenkins.model.JenkinsLocationConfiguration
import org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition
import org.jenkinsci.plugins.workflow.job.WorkflowJob

def jenkins = Jenkins.get()

// The Gmail address and app password are added by hand in Jenkins as "gmail-smtp".
def login = CredentialsProvider.lookupCredentialsInItemGroup(
    StandardUsernamePasswordCredentials, jenkins, null, null).find { it.id == 'gmail-smtp' }
if (login) {
    def mail = jenkins.getDescriptorByType(ExtendedEmailPublisherDescriptor)
    mail.mailAccount.address = login.username
    mail.mailAccount.smtpHost = 'smtp.gmail.com'
    mail.mailAccount.smtpPort = '465'
    mail.mailAccount.useSsl = true
    mail.mailAccount.credentialsId = 'gmail-smtp'
    mail.defaultRecipients = login.username
    mail.save()
    def location = JenkinsLocationConfiguration.get()
    location.adminAddress = login.username
    location.save()
    println 'notice-board: email configured'
} else {
    println 'notice-board: credential gmail-smtp not found, email not configured'
}

if (!jenkins.getItem('notice-board')) {
    def job = jenkins.createProject(WorkflowJob, 'notice-board')
    def scm = new GitSCM('https://github.com/abdullahghaffar9/notice-board.git')
    scm.branches = [new BranchSpec('*/main')]
    job.definition = new CpsScmFlowDefinition(scm, 'Jenkinsfile')
    job.save()
    println 'notice-board: job created'
}
