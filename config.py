"""Central configuration and platform definitions."""

from dataclasses import dataclass

OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_MODEL = "llama3.2"


@dataclass
class Platform:
    """Metadata describing a CI/CD platform supported by the generator."""

    id: str
    name: str
    file_extension: str
    default_filename: str
    description: str
    format_hint: str


# Supported platforms ordered from most to least commonly requested.
PLATFORMS = [
    Platform(
        id="github_actions",
        name="GitHub Actions",
        file_extension="yml",
        default_filename=".github/workflows/ci.yml",
        description="GitHub Actions workflows for CI/CD automation",
        format_hint="YAML workflow with `on`, `jobs`, and `steps` keys",
    ),
    Platform(
        id="gitlab_ci",
        name="GitLab CI/CD",
        file_extension="yml",
        default_filename=".gitlab-ci.yml",
        description="GitLab CI/CD pipelines with stages and jobs",
        format_hint="YAML with `stages`, `variables`, and job definitions using `script`",
    ),
    Platform(
        id="jenkins",
        name="Jenkins",
        file_extension="groovy",
        default_filename="Jenkinsfile",
        description="Jenkins Declarative or Scripted Pipeline",
        format_hint="Groovy Jenkinsfile with `pipeline { agent any; stages { ... } }`",
    ),
    Platform(
        id="circleci",
        name="CircleCI",
        file_extension="yml",
        default_filename=".circleci/config.yml",
        description="CircleCI configuration for orbs, workflows, and jobs",
        format_hint="YAML with `version`, `orbs`, `jobs`, and `workflows` keys",
    ),
    Platform(
        id="azure_devops",
        name="Azure DevOps",
        file_extension="yml",
        default_filename="azure-pipelines.yml",
        description="Azure Pipelines YAML for Microsoft-hosted or self-hosted agents",
        format_hint="YAML with `trigger`, `pool`, `stages`, `jobs`, and `steps` keys",
    ),
    Platform(
        id="aws_codepipeline",
        name="AWS CodePipeline",
        file_extension="json",
        default_filename="pipeline.json",
        description="AWS CodePipeline with CodeBuild and CloudFormation/CodeDeploy stages",
        format_hint="JSON pipeline definition with `pipeline` and `stages` arrays",
    ),
    Platform(
        id="teamcity",
        name="TeamCity",
        file_extension="xml",
        default_filename=".teamcity/settings.kts",
        description="JetBrains TeamCity Kotlin DSL or XML configuration",
        format_hint="Kotlin DSL (`settings.kts`) with `project`, `buildType`, and `steps`",
    ),
    Platform(
        id="harness",
        name="Harness",
        file_extension="yml",
        default_filename="harness/pipeline.yml",
        description="Harness NextGen CD/CI pipeline YAML",
        format_hint="YAML with `pipeline`, `stages`, and `execution` sections",
    ),
    Platform(
        id="bitbucket",
        name="Bitbucket Pipelines",
        file_extension="yml",
        default_filename="bitbucket-pipelines.yml",
        description="Atlassian Bitbucket Pipelines for CI/CD",
        format_hint="YAML with `image`, `pipelines`, `default`, and `step` definitions",
    ),
    Platform(
        id="argocd",
        name="Argo CD",
        file_extension="yml",
        default_filename="application.yml",
        description="Argo CD Application manifest for GitOps continuous delivery",
        format_hint="Kubernetes-style YAML `Application` CRD with `spec.source` and `spec.destination`",
    ),
]

PLATFORM_MAP = {p.id: p for p in PLATFORMS}
