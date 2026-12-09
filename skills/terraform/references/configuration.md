# Configuration: Project Layout, Providers, CLI Config

## Typical Root Module Layout

```text
.
├── main.tf              # resources / module calls
├── variables.tf         # input variables
├── outputs.tf           # outputs
├── providers.tf         # provider configs
├── versions.tf          # terraform + required_providers
├── backend.tf           # backend block (partial)
├── terraform.tfvars     # non-secret defaults (often per-env *.tfvars)
├── .terraform.lock.hcl  # COMMIT this
└── .terraform/          # DO NOT commit
```

Recommended `.gitignore`:

```text
.terraform/
*.tfstate
*.tfstate.*
*.tfplan
tfplan
crash.log
*.auto.tfvars    # if they hold secrets
```

## Version Pinning

```hcl
terraform {
  required_version = ">= 1.14.0, < 2.0.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"     # allows 6.x, not 7.0
    }
  }
}
```

Run `terraform init -upgrade` after changing constraints. It rewrites `.terraform.lock.hcl`, so review and commit the change.

## Provider Configuration (AWS example with tagging)

```hcl
provider "aws" {
  region = var.region

  default_tags {
    tags = {
      Project     = "my-app"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}

# Second region/account via alias
provider "aws" {
  alias  = "use1"
  region = "us-east-1"
}

resource "aws_acm_certificate" "cdn" {
  provider = aws.use1
  # ...
}
```

Leave credentials out of the provider block. The AWS provider reads `AWS_PROFILE`, `AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY`/`AWS_SESSION_TOKEN`, `AWS_REGION` and the shared `~/.aws` config. Use a scoped IAM role, not root credentials.

## Variables, Outputs, Sensitive Data

```hcl
variable "db_password" {
  type      = string
  sensitive = true          # redacted in plan/apply output (still stored in state!)
}

variable "environment" {
  type    = string
  default = "dev"
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be dev, staging or prod."
  }
}

output "endpoint" {
  value = aws_lb.main.dns_name
}

output "db_conn" {
  value     = local.conn_string
  sensitive = true          # `terraform output` shows <sensitive>; -json/-raw show plain text
}
```

## Lifecycle Guards

```hcl
resource "aws_db_instance" "main" {
  # ...
  lifecycle {
    prevent_destroy       = true     # plan errors if it would destroy this
    create_before_destroy = true
    ignore_changes        = [tags["LastModified"]]
  }
}
```

## Modules

```hcl
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 5.0"
  # inputs...
}

module "local_thing" {
  source = "./modules/thing"
}
```

Run `terraform init` (or `terraform get`) after adding or changing module sources.

## CLI Configuration File

Location: `~/.terraformrc` (Unix) or `%APPDATA%\terraform.rc` (Windows). Override it with `TF_CLI_CONFIG_FILE` (the file must match `*.tfrc`).

```hcl
plugin_cache_dir   = "$HOME/.terraform.d/plugin-cache"   # directory must exist
disable_checkpoint = true                                  # no version-check calls

credentials "app.terraform.io" {
  token = "xxxxxx.atlasv1.zzzzzzzzzzzzz"   # user/team token, not org token
}
```

On Windows, use forward slashes in paths.

`terraform login` writes tokens to `credentials.tfrc.json` in plain text. Alternatives are `TF_TOKEN_<host>` environment variables (`TF_TOKEN_app_terraform_io`) or a credentials helper.

The `provider_installation` block in the CLI config can point Terraform at filesystem or network mirrors instead of the public registry.
